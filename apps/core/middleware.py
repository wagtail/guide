import re
from http import HTTPStatus
from urllib.parse import parse_qsl, urlencode, urlsplit

from django.conf import settings
from django.shortcuts import redirect

from apps.core import redirects

PATTERN = re.compile(
    r"^/(?P<lang>[a-z-]+)-(?P<ver>latest|\d+\.\d+\.x|\d+\.x)(?P<rest>/.*)?$"
)
DOCS_STYLE_LATEST_PATTERN = re.compile(r"^/(?P<lang>[a-z-]+)/latest(?P<rest>/.*)?$")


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
