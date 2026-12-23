import math

from bs4 import BeautifulSoup
from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django_ai_core.contrib.index import (
    CoreEmbeddingTransformer,
    ModelSource,
    VectorIndex,
    registry,
)
from django_ai_core.contrib.index.storage.pgvector import PgVectorProvider
from wagtail_ai.agents.base import get_llm_service
from wagtail_ai.agents.suggested_content import MAX_LIMIT

from apps.core.models.content import ContentPage, get_rich_text_sources

from .conf import suggestions_enabled

SUMMARY_LENGTH = 1000


def page_summary(page):
    """Keep each page within one ModelSource chunk."""
    html = " ".join(get_rich_text_sources(page.body))
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    summary = "\n".join(filter(None, [page.title, page.search_description, text]))
    return summary[:SUMMARY_LENGTH]


class PageSource(ModelSource):
    def get_content(self, obj):
        return page_summary(obj)


# Wagtail AI expects each project to register its own django-ai-core index.
# We index one summary per live, public ContentPage and store its locale
# so the chooser can suggest pages in the same language.
@registry.register()
class PageIndex(VectorIndex):
    def __init__(self):
        if not suggestions_enabled():
            raise ImproperlyConfigured(
                "PageIndex requires a configured embedding provider."
            )
        self.sources = [
            PageSource(
                queryset=ContentPage.objects.live().public(),
                metadata_fields=["locale_id"],
            )
        ]
        self.storage_provider = PgVectorProvider()
        self.embedding_transformer = CoreEmbeddingTransformer(
            get_llm_service("embedding")
        )
        super().__init__()

    def _matches(self, query, locale_id):
        documents = self.storage_provider.model.objects.filter(
            index_name=self.storage_provider.index_name,
            metadata__locale_id=str(locale_id),
        )
        vector = self.embedding_transformer.embed_string(query)
        if connection.vendor == "postgresql":
            # Rank in PostgreSQL and avoid fetching every vector and summary.
            return (
                documents.annotate_with_distance(vector)
                .order_by("distance")
                .only("metadata")
            )

        # SQLite stores VectorField as text but has no cosine distance operator.
        # For a local demo we can rank the vectors for one language in Python.
        norm = math.hypot(*vector)

        def cosine_distance(document):
            denominator = norm * math.hypot(*document.vector)
            if not denominator:
                return math.inf
            return 1 - math.sumprod(vector, document.vector) / denominator

        return sorted(documents.only("metadata", "vector"), key=cosine_distance)

    def related_pages(self, query, locale_id, exclude_pks, limit):
        # Recheck visibility at query time. Pages may have been unpublished,
        # restricted or deleted since the last index rebuild.
        matches = self._matches(query, locale_id)
        ids = [
            match.metadata["pk"]
            for match in matches[:MAX_LIMIT]
            if str(match.metadata["pk"]) not in exclude_pks
        ]
        visible = self.sources[0].queryset.filter(locale_id=locale_id)
        pages = visible.only("title").in_bulk(ids)
        return [pages[pk] for pk in ids if pk in pages][:limit]
