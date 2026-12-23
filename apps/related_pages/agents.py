from django_ai_core.contrib.agents import registry
from wagtail.admin.admin_url_finder import AdminURLFinder
from wagtail_ai.agents.suggested_content import MAX_LIMIT, SuggestedContentAgent

from apps.core.models import ContentPage

from .conf import suggestions_enabled
from .vector_indexes import SUMMARY_LENGTH, PageIndex, page_summary


@registry.register()
class LocalizedSuggestedContentAgent(SuggestedContentAgent):
    """Use the page's language and skip site navigation in the preview."""

    def execute(
        self,
        vector_index: str,
        exclude_pks: list[str],
        content: str,
        limit: int = 3,
        chunk_size: int = 1000,
    ) -> list:
        if (
            not suggestions_enabled()
            or vector_index != "PageIndex"
            or not 0 < limit <= MAX_LIMIT - len(exclude_pks)
            or not exclude_pks
        ):
            return []

        # Wagtail AI sends the current page first, followed by seen and chosen IDs.
        current_id = exclude_pks[0]
        query = " ".join(content.split())[:SUMMARY_LENGTH]
        if current_id.startswith("new:"):
            locale_id = current_id.removeprefix("new:")
            if not locale_id.isdecimal():
                return []
        elif current_id.isdecimal():
            page = ContentPage.objects.public().filter(pk=current_id).first()
            if page is None:
                return []
            locale_id = page.locale_id
            if page.live:
                query = page_summary(page)
        else:
            return []
        if not query:
            return []

        finder = AdminURLFinder()
        return [
            {
                "id": str(match.pk),
                "title": match.title,
                "editUrl": finder.get_edit_url(match),
            }
            for match in PageIndex().related_pages(query, locale_id, exclude_pks, limit)
        ]
