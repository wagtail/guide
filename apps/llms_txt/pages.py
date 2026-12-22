from django.conf import settings
from django.urls import reverse
from django.utils import translation
from wagtail.models import Locale


def get_llms_txt_url(language_code):
    if language_code == settings.LANGUAGE_CODE:
        return reverse("llms_txt")
    with translation.override(language_code):
        return reverse("localized_llms_txt")


def get_index_pages(site, request, language_code):
    """Return the selected root and its live, public, routable Markdown pages."""
    root = site.root_page
    if language_code != root.locale.language_code:
        try:
            locale = Locale.objects.get_for_language(language_code)
        except Locale.DoesNotExist, LookupError:
            return []
        root = root.get_translation_or_none(locale)
    if root is None or not root.live or root.get_full_url(request) is None:
        return []

    pages = (
        root.get_descendants(inclusive=True)
        .live()
        .public()
        .filter(locale_id=root.locale_id)
        .order_by("path")
        .defer_streamfields()
        .specific()
    )
    pages = [
        page
        for page in pages
        if getattr(page, "has_markdown_route", False)
        and page.get_full_url(request) is not None
    ]
    return pages if pages and pages[0].pk == root.pk else []
