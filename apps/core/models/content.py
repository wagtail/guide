import json
from uuid import UUID

from bs4 import BeautifulSoup
from django.http import Http404, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.functional import cached_property
from django.utils.html import format_html
from django.utils.text import slugify
from wagtail.admin.panels import FieldPanel
from wagtail.api import APIField
from wagtail.blocks import StructValue
from wagtail.fields import StreamField
from wagtail.models import Page
from wagtail.rich_text import RichText
from wagtail.search import index
from wagtail_ai.panels import AITitleFieldPanel

from apps.core.models.feedback import Feedback
from apps.core.page_queries import public_pages_for_request
from apps.llms_txt.mixins import MarkdownRouteMixin
from apps.related_pages.models import RelatedPagesMixin
from apps.related_pages.panels import related_pages_panel

from ..blocks import CONTENT_BLOCKS


def get_rich_text_sources(body):
    for block in body:
        if isinstance(block.value, StructValue):
            values = block.value.values()
        else:
            values = [block.value]
        for value in values:
            if isinstance(value, RichText):
                yield value.source


def create_table_of_contents(body):
    # Headings and their ids are stored in the rich text HTML, so read them
    # directly to avoid repeating the database lookups from rendering the body.
    soup = BeautifulSoup("".join(get_rich_text_sources(body)), "html.parser")
    headings = soup.select("h2,h3,h4")
    if not headings:
        return ""

    # Nest h3 within h2, and h4 within h3. The first heading is always the
    # top level, and a heading can only be one level deeper than the previous
    # one, so content skipping levels (e.g. h2 to h4) nests a single level
    # rather than leaving an empty list item.
    toc = "<ul>"
    open_items = []  # Heading levels of the <li> elements still open, deepest last.
    for heading in headings:
        level = int(heading.name[1])
        if open_items:
            if level > open_items[-1]:
                # Deeper heading: nest a new list within the previous item.
                open_items.append(level)
                toc += "<ul>"
            else:
                # Same or shallower heading: close the lists of the deeper
                # items, up to the closest ancestor shallower than this one.
                while len(open_items) > 1 and level <= open_items[-2]:
                    open_items.pop()
                    toc += "</li></ul>"
                toc += "</li>"
                # The new item replaces the current one, so record its level
                # for the next heading’s comparison.
                open_items[-1] = level
        else:
            open_items.append(level)
        anchor = heading.attrs.get("id", slugify(heading.text))
        toc += format_html('<li><a href="#{}">{}</a>', anchor, heading.text)
    toc += "</li>"
    for _ in open_items[1:]:
        toc += "</ul></li>"
    toc += "</ul>"
    return toc


def first_page_link(pages, request):
    for page in pages.iterator(chunk_size=16):
        if url := page.get_url(request=request):
            return page, url
    return None, None


class ContentPage(RelatedPagesMixin, MarkdownRouteMixin, Page):
    show_in_menus_default = True
    subpage_types = ["core.ContentPage"]

    body = StreamField(CONTENT_BLOCKS)

    @cached_property
    def breadcrumb_ancestors(self):
        return self.get_ancestors().filter(depth__gt=1).live()

    @cached_property
    def table_of_contents(self):
        return create_table_of_contents(self.body)

    content_panels = [
        AITitleFieldPanel("title"),
        FieldPanel("body"),
        related_pages_panel(),
    ]

    search_fields = Page.search_fields + [index.SearchField("body")]

    api_fields = [
        APIField("body", writable=True),
    ]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)

        if self.live and self.show_in_menus:
            pages = public_pages_for_request(request).in_menu()
            context["previous"], context["previous_url"] = first_page_link(
                pages.filter(path__lt=self.path).order_by("-path"), request
            )
            context["next"], context["next_url"] = first_page_link(
                pages.filter(path__gt=self.path).order_by("path"), request
            )

        return context

    def serve(self, request, *args, **kwargs):
        if request.method != "POST":
            return super().serve(request, *args, **kwargs)

        try:
            data = json.loads(request.body)
        except json.JSONDecodeError, UnicodeDecodeError:
            return HttpResponseBadRequest()
        if not isinstance(data, dict):
            return HttpResponseBadRequest()

        if "token" in data:
            raw_token = data["token"]
            if not isinstance(raw_token, str):
                raise Http404
            try:
                token = UUID(raw_token)
            except ValueError as error:
                raise Http404 from error

            feedback_text = data.get("feedback_text")
            if not isinstance(feedback_text, str):
                return HttpResponseBadRequest()
            feedback = get_object_or_404(Feedback, token=token, page=self)
            feedback.feedback_text = feedback_text
            feedback.save(update_fields=["feedback_text"])
        else:
            vote = data.get("feedback")
            if vote not in ("happy", "unhappy"):
                return HttpResponseBadRequest()
            feedback = Feedback.objects.create(feedback=vote, page=self)

        return JsonResponse({"token": feedback.token})
