from django.db import models
from modelcluster.fields import ParentalKey
from wagtail.models import Orderable, Page


class RelatedPage(Orderable):
    source_page = ParentalKey(
        "core.ContentPage", related_name="related_pages", on_delete=models.CASCADE
    )
    related_page = models.ForeignKey(
        "wagtailcore.Page", related_name="+", on_delete=models.CASCADE
    )


class RelatedPagesMixin:
    @property
    def visible_related_pages(self):
        # Use the in-memory relation so previews reflect unsaved changes.
        ids = dict.fromkeys(link.related_page_id for link in self.related_pages.all())
        if not ids:
            return []
        pages = Page.objects.live().public().exclude(pk=self.pk).in_bulk(ids)
        return [pages[pk] for pk in ids if pk in pages]
