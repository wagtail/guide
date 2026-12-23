from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.template.response import TemplateResponse
from django.utils.translation import gettext as _
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response
from wagtail.contrib.search_promotions.models import Query
from wagtail.models import Locale, Page

from apps.core.page_queries import public_pages_for_request


def get_searchable_pages(request):
    locale = Locale.get_active()
    return public_pages_for_request(request).filter(locale=locale)


def search(request):
    search_query = request.GET.get("query", None)
    page = request.GET.get("page", 1)

    # Search
    if search_query:
        pages = get_searchable_pages(request).search(search_query)
        # Resolve URLs before paginating so every counted hit is a link.
        search_results = [
            (result, url)
            for result in pages
            if (url := result.get_url(request=request))
        ]
        query = Query.get(search_query)

        # Record hit
        query.add_hit()
    else:
        search_results = []

    # Pagination
    paginator = Paginator(search_results, 10)
    try:
        search_results = paginator.page(page)
    except PageNotAnInteger:
        search_results = paginator.page(1)
    except EmptyPage:
        search_results = paginator.page(paginator.num_pages)

    return TemplateResponse(
        request,
        "search/search.html",
        {
            "search_query": search_query,
            "search_results": search_results,
            "SEO_NOINDEX": True,
        },
    )


# Sections are the children of each locale's homepage, under the tree root.
SECTION_DEPTH = 3


def get_section_path(page):
    return page.path[: Page.steplen * SECTION_DEPTH]


def get_section_titles(pages):
    """Titles of the sections the pages are in, keyed by section path."""
    paths = {get_section_path(page) for page in pages if page.depth > SECTION_DEPTH}
    return dict(Page.objects.filter(path__in=paths).values_list("path", "title"))


class PageSerializer(serializers.ModelSerializer):
    full_url = serializers.SerializerMethodField("get_full_url")
    parent_section = serializers.SerializerMethodField("get_parent_section")

    class Meta:
        model = Page
        fields = ["id", "title", "search_description", "full_url", "parent_section"]

    def get_full_url(self, page):
        # With the request, Wagtail looks up the site root paths once for all
        # results, rather than once per result.
        return page.get_full_url(self.context.get("request"))

    def get_parent_section(self, page):
        if page.depth > SECTION_DEPTH:
            section_title = self.context["section_titles"].get(get_section_path(page))
            if section_title is not None:
                return section_title
        return _("Home")


@api_view(["GET"])
def search_json(request):
    if search_query := request.GET.get("query"):
        pages = get_searchable_pages(request._request)
        search_results = list(pages.autocomplete(search_query))
        # Let the dialog and WebMCP find body text when titles don't match.
        if not search_results:
            search_results = list(pages.search(search_query))
        query = Query.get(search_query)

        # Record hit
        query.add_hit()
    else:
        search_results = []
    # Look up all the parent sections at once, rather than once per result.
    serializer = PageSerializer(
        search_results,
        many=True,
        context={
            "request": request._request,
            "section_titles": get_section_titles(search_results),
        },
    )
    return Response([result for result in serializer.data if result["full_url"]])
