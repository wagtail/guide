from django import forms
from django.conf import settings
from django.db import models
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _
from modelcluster.fields import ParentalKey
from wagtail.admin.panels import MultipleChooserPanel
from wagtail.models import Orderable, Page
from wagtail_ai.panels import AIMultipleChooserPanel


class RelatedPage(Orderable):
    source_page = ParentalKey(
        "wagtailcore.Page", related_name="related_pages", on_delete=models.CASCADE
    )
    related_page = models.ForeignKey(
        "wagtailcore.Page", related_name="+", on_delete=models.CASCADE
    )


class RelatedPagesChooserPanel(AIMultipleChooserPanel):
    class BoundPanel(AIMultipleChooserPanel.BoundPanel):
        @property
        def attrs(self):
            attrs = super().attrs
            # Before the first save there is no page ID to resolve the locale from.
            if self.instance and not self.instance.pk:
                attrs["data-wai-chooser-panel-instance-pk-value"] = (
                    f"new:{self.instance.locale_id}"
                )
            return attrs

        @cached_property
        def media(self):
            return super().media + forms.Media(js=["core/related-pages.js"])


def suggestions_enabled():
    provider = settings.WAGTAIL_AI.get("PROVIDERS", {}).get("embedding", {})
    return (
        settings.DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql"
        and bool(provider.get("model"))
        and bool(provider.get("api_key"))
    )


def related_pages_panel():
    options = {
        "chooser_field_name": "related_page",
        "heading": _("Related pages"),
        "label": _("Page"),
        "max_num": 5,
    }
    if suggestions_enabled():
        return RelatedPagesChooserPanel(
            "related_pages", vector_index="PageIndex", **options
        )
    return MultipleChooserPanel("related_pages", **options)


class RelatedPagesMixin:
    @property
    def visible_related_pages(self):
        # Use the in-memory relation so previews reflect unsaved changes.
        ids = dict.fromkeys(link.related_page_id for link in self.related_pages.all())
        if not ids:
            return []
        pages = Page.objects.live().public().exclude(pk=self.pk).in_bulk(ids)
        return [pages[pk] for pk in ids if pk in pages]
