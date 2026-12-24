import re
from http import HTTPStatus
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit

from django.conf import settings
from django.http import Http404
from django.middleware.locale import LocaleMiddleware
from django.shortcuts import redirect
from django.urls import get_script_prefix, is_valid_path
from django.utils import translation
from django.utils.cache import patch_vary_headers
from wagtail.contrib.redirects.middleware import get_redirect as get_wagtail_redirect
from wagtail.contrib.redirects.models import Redirect
from wagtail.coreutils import get_supported_content_language_variant
from wagtail.models import Site

from apps.core import redirects

PATTERN = re.compile(
    r"^/(?P<lang>[a-z-]+)-(?P<ver>latest|\d+\.\d+\.x|\d+\.x)(?P<rest>/.*)?$"
)
DOCS_STYLE_LATEST_PATTERN = re.compile(r"^/(?P<lang>[a-z-]+)/latest(?P<rest>/.*)?$")


def route_page(request, path):
    """
    Route `path` in the active language, if it has a live homepage.

    Like `Page.route_for_request`, without caching the result on the request,
    so routes can be compared across languages.
    """
    site = Site.find_for_request(request)
    if site is None:
        return None
    root_page = site.root_page.localized.specific
    language = get_supported_content_language_variant(translation.get_language())
    if root_page.locale.language_code != language:
        return None
    path_components = [component for component in path.split("/") if component]
    try:
        return root_page.route(request, path_components)
    except Http404:
        return None


class GuideLocaleMiddleware(LocaleMiddleware):
    def process_response(self, request, response):
        localized = super().process_response(request, response)
        if localized is response:
            return response
        if self.has_redirect_target(request, localized):
            return localized

        # A language without a live homepage can't route any page, so redirect
        # to the default language instead.
        if translation.get_language() != settings.LANGUAGE_CODE and not route_page(
            request, "/"
        ):
            with translation.override(settings.LANGUAGE_CODE):
                default = super().process_response(request, response)
                if default is not response and self.has_redirect_target(
                    request, default
                ):
                    return default

        patch_vary_headers(response, ("Accept-Language", "Cookie"))
        response.headers.setdefault("Content-Language", request.LANGUAGE_CODE)
        return response

    def has_redirect_target(self, request, localized):
        # Django can resolve almost any slug to Wagtail's catch-all URL pattern.
        # Check that the proposed redirect actually has a page or a legacy rule.
        target = urlsplit(localized.url)
        prefix = get_script_prefix()
        path = "/" + unquote(target.path).removeprefix(prefix)
        match = is_valid_path(path, getattr(request, "urlconf", None))
        if match and match.url_name != "wagtail_serve":
            return True
        if match and request.resolver_match is None:
            if route_page(request, match.args[0]):
                return True

        if request.method in ("GET", "HEAD") and (
            redirects.get_redirect(path) or DOCS_STYLE_LATEST_PATTERN.match(path)
        ):
            return True
        for old_path in dict.fromkeys((target.geturl(), target.path)):
            rule = get_wagtail_redirect(
                request, Redirect.normalise_path(old_path, decode_unicode=False)
            )
            if rule and rule.link:
                return True
        return False


class VersionedUrlRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method not in ("GET", "HEAD"):
            return self.get_response(request)

        path = request.path_info
        if redirects.get_redirect(path) is not None:
            # Let the explicit rule handle this path if routing returns a 404.
            return self.get_response(request)
        if re.fullmatch(redirects.LATEST_RELEASE_PATH, path.removeprefix("/")):
            return self.get_response(request)
        query = dict(parse_qsl(request.META.get("QUERY_STRING", "")))

        match = PATTERN.match(path)
        if match:
            lang = match.group("lang")
            ver = match.group("ver")
            rest = match.group("rest")
            if rest is None:
                if lang not in dict(settings.LANGUAGES):
                    return self.get_response(request)
                rest = "/"
            query["target_version"] = ver
            new_url = f"/{lang}{rest}?{urlencode(query)}"
            return redirect(new_url)

        # Developer-docs-style URLs, e.g. `/en/latest/how-to-guides/`.
        match = DOCS_STYLE_LATEST_PATTERN.match(path)
        if match:
            lang = match.group("lang")
            rest = match.group("rest") or "/"
            new_url = f"/{lang}{rest}"
            if query:
                new_url = f"{new_url}?{urlencode(query)}"
            return redirect(new_url)

        return self.get_response(request)


class CodeRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code != HTTPStatus.NOT_FOUND or request.method not in (
            "GET",
            "HEAD",
        ):
            return response

        rule = redirects.get_redirect(request.path_info)
        if rule is None:
            return response

        target, permanent = rule
        query = request.META.get("QUERY_STRING", "")
        if query and redirects.is_site_relative(target):
            parts = urlsplit(target)
            if not parts.query:
                target = parts._replace(query=query).geturl()
        return redirect(target, permanent=permanent)
