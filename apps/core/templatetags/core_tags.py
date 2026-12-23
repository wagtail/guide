import json

from django import template
from django.conf import settings
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.translation import get_language
from wagtail.models import Page

from apps.core.models import FooterContent, HomePage
from apps.core.structured_data import build_graph

register = template.Library()


@register.inclusion_tag("components/header.html", takes_context=True)
def header(context):
    home = HomePage.objects.filter(locale__language_code=get_language()).first()

    # Translation may not have been activated (e.g. accessing the root path)
    if not home:
        home = HomePage.objects.first()

    page = context.get("page")
    return {
        "home": home,
        "page": page,
        "request": context.get("request"),
    }


@register.simple_tag
def navigation_links(home):
    pages = (
        Page.objects.descendant_of(home)
        .filter(depth__gt=2, depth__lte=5)
        .live()
        .public()
        .in_menu()
    )
    return Page.get_annotated_list_qs(pages)


@register.inclusion_tag("components/hreflangs.html", takes_context=True)
def hreflangs(context):
    page = context.get("page")
    request = context.get("request")
    if not page or (request and request.GET.get("target_version") == "latest"):
        return {}

    # Each language version must list itself as well as all other versions,
    # using its own localised URL (slugs are translated per locale). A page can
    # be live and public yet have no URL (full_url is None) when it isn't
    # reachable through a site, so only list versions that resolve to a URL.
    translations = [page, *page.get_translations().live().public()]

    alternates = [
        (translation.locale.language_code, translation.full_url)
        for translation in translations
        if translation.full_url
    ]

    # Fallback for users whose language doesn't match any version: prefer the
    # default language, else fall back to this page's own URL when it has one.
    x_default = next(
        (
            url
            for language_code, url in alternates
            if language_code == settings.LANGUAGE_CODE
        ),
        page.full_url,
    )

    return {
        "translations": alternates,
        "x_default": x_default,
    }


@register.inclusion_tag("components/language_selector.html", takes_context=True)
def language_selector(context, mobile=False):
    page = context.get("page")
    home = context.get("home")
    request = context.get("request")

    def available(source):
        if not source:
            return []
        return [
            item
            for item in source.get_translations()
            .live()
            .public()
            .select_related("locale")
            if item.get_url(request)
        ]

    translations = available(page)
    translated = {item.locale_id for item in translations}
    homes = [
        item
        for item in available(home if home != page else None)
        if item.locale_id not in translated
    ]
    return {
        "request": request,
        "translations": translations,
        "homes": homes,
        "mobile": mobile,
    }


@register.inclusion_tag("components/footer.html")
def footer():
    obj = FooterContent.objects.filter(locale__language_code=get_language()).first()
    if not obj:
        obj = FooterContent.objects.first()

    return {"footer": obj}


# Same escapes as Django's json_script, so content can't close the script tag.
JSON_SCRIPT_ESCAPES = {ord(">"): "\\u003E", ord("<"): "\\u003C", ord("&"): "\\u0026"}


@register.simple_tag(takes_context=True)
def structured_data(context, site):
    if not site:
        return ""

    data = build_graph(site, page=context.get("page"), request=context.get("request"))
    payload = json.dumps(data).translate(JSON_SCRIPT_ESCAPES)
    return format_html(
        '<script type="application/ld+json">{}</script>', mark_safe(payload)
    )


@register.simple_tag
def edit_url(page):
    """Only offer edits for pages included in the repository snapshot."""
    path = (page.url or "").strip("/")
    if path.startswith("en/") and (settings.BASE_DIR / f"content/{path}.md").is_file():
        return f"https://github.com/wagtail/guide/edit/main/content/{path}.md"
    return ""
