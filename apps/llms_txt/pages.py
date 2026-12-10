from django.conf import settings
from django.urls import reverse
from django.utils import translation
from wagtail.models import Locale


def get_root_page(site, localized):
    """Return the site's root or its translation in the active locale."""
    if not localized:
        return site.root_page
    try:
        locale = Locale.objects.get_for_language(translation.get_language())
    except (Locale.DoesNotExist, LookupError):
        return None
    return site.root_page.get_translation_or_none(locale)


def get_pages(root_page, request, defer_streamfields):
    """Return live, public, routable pages below the selected root."""
    pages = root_page.get_descendants(inclusive=True).live().public().order_by("path")
    if defer_streamfields:
        pages = pages.defer_streamfields()
    return [page for page in pages.specific() if page.get_full_url(request) is not None]


def get_llms_url(url_name, locale_code, localized):
    """Build a localized llms URL while keeping English URLs unprefixed."""
    if localized and locale_code != settings.LANGUAGE_CODE:
        with translation.override(locale_code):
            return reverse(f"localized_{url_name}")
    return reverse(url_name)
