from django.conf import settings
from django.http.response import Http404
from django.utils import translation
from wagtail.admin.panels import FieldPanel
from wagtail.api import APIField
from wagtail.coreutils import get_supported_content_language_variant
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Page

from apps.llms_txt.mixins import MarkdownRouteMixin

from ..blocks import HOME_BLOCKS


class HomePage(MarkdownRouteMixin, Page):
    subpage_types = ["core.ContentPage"]
    max_count = 1
    introduction = RichTextField(blank=True)

    sections = StreamField(
        HOME_BLOCKS,
        null=True,
        min_num=1,
        max_num=1,
    )

    content_panels = Page.content_panels + [
        FieldPanel("introduction"),
        FieldPanel("sections"),
    ]

    api_fields = [
        APIField("introduction", writable=True),
        APIField("sections", writable=True),
    ]

    def is_language_fallback(self):
        """
        Whether Wagtail routed to this homepage for another language.

        `Page.localized` falls back to the default language's homepage when the
        active language has no live homepage, which would serve every
        default-language page again under that language's URL prefix.
        """
        language = translation.get_language()
        if not language:
            return False
        try:
            language_code = get_supported_content_language_variant(language)
        except LookupError:
            return False
        return language_code != self.locale.language_code

    def route(self, request, path_components):
        if self.is_language_fallback():
            raise Http404
        return super().route(request, path_components)

    def get_fallback_pages(self, request, path_components):
        if self.is_language_fallback():
            # The active language has no homepage, so offer every other one.
            translations = self.get_translations(inclusive=True)
        elif self.locale.language_code == settings.LANGUAGE_CODE:
            # No fallback for main locale.
            return []
        else:
            translations = self.get_translations(inclusive=False)

        fallback_pages = []
        for page in translations:
            try:
                result = Page.route(page, request, path_components)
            except Http404:
                continue
            else:
                fallback_pages.append(result.page)

        return fallback_pages
