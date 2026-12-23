from django_ai_core.contrib.agents import registry
from wagtail.admin.admin_url_finder import AdminURLFinder
from wagtail.models import Page
from wagtail_ai.agents.suggested_content import MAX_LIMIT, SuggestedContentAgent

from apps.core.models import ContentPage, HomePage
from apps.core.models.related_pages import suggestions_enabled
from apps.core.vector_indexes import PageIndex, page_summary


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
        query = content.strip()[:1000]
        if current_id.startswith("new:"):
            locale_id = current_id.removeprefix("new:")
            if not locale_id.isdecimal():
                return []
        elif current_id.isdecimal():
            page = Page.objects.public().filter(pk=current_id).specific().first()
            if not isinstance(page, (ContentPage, HomePage)):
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
