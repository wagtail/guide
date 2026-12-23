from bs4 import BeautifulSoup
from django.core.exceptions import ImproperlyConfigured
from django_ai_core.contrib.index import (
    CoreEmbeddingTransformer,
    ModelSource,
    VectorIndex,
    registry,
)
from django_ai_core.contrib.index.storage.pgvector import PgVectorProvider
from wagtail_ai.agents.base import get_llm_service

from apps.core.models.content import ContentPage, get_rich_text_sources
from apps.core.models.related_pages import suggestions_enabled


def page_summary(page):
    """Keep each page within one 1,000-character ModelSource chunk."""
    if isinstance(page, ContentPage):
        html = " ".join(get_rich_text_sources(page.body))
    else:
        html = page.introduction.source
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    return "\n".join(filter(None, [page.title, page.search_description, text]))[:1000]


class PageSource(ModelSource):
    def get_content(self, obj):
        return page_summary(obj)


@registry.register()
class PageIndex(VectorIndex):
    def __init__(self):
        if not suggestions_enabled():
            raise ImproperlyConfigured(
                "PageIndex requires PostgreSQL and a configured embedding provider."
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

    def related_pages(self, query, locale_id, exclude_pks, limit):
        # Recheck visibility at query time. Pages may have been unpublished,
        # restricted or deleted since the last index rebuild.
        matches = self.search_documents(query).filter(locale_id=str(locale_id))
        ids = [
            match.metadata["pk"]
            for match in matches[:100]
            if str(match.metadata["pk"]) not in exclude_pks
        ]
        pages = self.sources[0].queryset.filter(locale_id=locale_id).in_bulk(ids)
        return [pages[pk] for pk in ids if pk in pages][:limit]
