from django.conf import settings
from django.db import models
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


def suggestions_enabled():
    provider = settings.WAGTAIL_AI["PROVIDERS"].get("embedding", {})
    return (
        settings.DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql"
        and provider.get("model")
        and provider.get("api_key")
    )


def related_pages_panel():
    options = {
        "chooser_field_name": "related_page",
        "heading": _("Related pages"),
        "label": _("Page"),
        "max_num": 5,
    }
    if suggestions_enabled():
        return AIMultipleChooserPanel(
            "related_pages", vector_index="PageIndex", **options
        )
    return MultipleChooserPanel("related_pages", **options)


class RelatedPagesMixin:
    @property
    def visible_related_pages(self):
        # Use the in-memory relation so previews reflect unsaved changes.
        ids = dict.fromkeys(link.related_page_id for link in self.related_pages.all())
        pages = Page.objects.live().public().exclude(pk=self.pk).in_bulk(ids)
        return [pages[pk] for pk in ids if pk in pages]
