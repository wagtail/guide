import wagtail.admin.rich_text.editors.draftail.features as draftail_features
from django.urls import path, reverse
from wagtail import hooks
from wagtail.admin.menu import AdminOnlyMenuItem, MenuItem
from wagtail.admin.rich_text.converters.html_to_contentstate import (
    InlineStyleElementHandler,
)
from wagtail.admin.ui.components import Component
from wagtail.models import Page
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from wagtail_ai.agents.suggested_content import SuggestedContentAgent  # noqa: F401
from wagtail_ai.panels import AIDescriptionFieldPanel

from apps.core import vector_indexes  # noqa: F401
from apps.core.agents import LocalizedSuggestedContentAgent  # noqa: F401
from apps.core.models.feedback import Feedback
from apps.core.reports import InternalLinksReportView

STYLE_GUIDE_URL = (
    "https://github.com/wagtail/guide/blob/main/docs/content/style-guide.md"
)
CONTRIBUTING_URL = "https://github.com/wagtail/guide/blob/main/CONTRIBUTING.md"


class FeedbackViewSet(SnippetViewSet):
    model = Feedback
    base_url_path = "feedbackadmin"
    icon = "pilcrow"
    list_display = ("feedback", "feedback_text", "page")
    list_filter = ("feedback", "page")
    search_fields = ("feedback_text", "page__title")
    copy_view_enabled = False


register_snippet(FeedbackViewSet)


@hooks.register("register_reports_menu_item")
def register_internal_links_report_menu_item():
    return AdminOnlyMenuItem(
        InternalLinksReportView.page_title,
        reverse(InternalLinksReportView.index_url_name),
        icon_name=InternalLinksReportView.header_icon,
        order=700,
    )


@hooks.register("register_admin_urls")
def register_internal_links_report_urls():
    return [
        path(
            "reports/internal-links/",
            InternalLinksReportView.as_view(),
            name=InternalLinksReportView.index_url_name,
        ),
        path(
            "reports/internal-links/results/",
            InternalLinksReportView.as_view(results_only=True),
            name=InternalLinksReportView.index_results_url_name,
        ),
    ]


class CMSResourcesPanel(Component):
    order = 50
    template_name = "core/admin/cms_resources_panel.html"

    def get_context_data(self, parent_context):
        context = super().get_context_data(parent_context)
        context["style_guide_url"] = STYLE_GUIDE_URL
        context["contributing_url"] = CONTRIBUTING_URL
        return context


@hooks.register("construct_homepage_panels")
def add_cms_resources_panel(request, panels):
    panels.append(CMSResourcesPanel())


@hooks.register("register_help_menu_item")
def register_style_guide_help_menu_item():
    return MenuItem(
        "Documentation style guide",
        STYLE_GUIDE_URL,
        icon_name="edit",
        order=200,
    )


@hooks.register("register_help_menu_item")
def register_llms_txt_help_menu_item():
    return MenuItem(
        "Contributing",
        CONTRIBUTING_URL,
        icon_name="group",
        order=201,
    )


@hooks.register("register_help_menu_item")
def register_contributing_help_menu_item():
    return MenuItem(
        "llms.txt",
        reverse("llms_txt"),
        icon_name="doc-empty",
        order=202,
    )


@hooks.register("register_help_menu_item")
def register_agent_skills_help_menu_item():
    return MenuItem(
        "Agent skills",
        reverse("agent_skills_index"),
        icon_name="doc-empty",
        order=204,
    )


@hooks.register("register_rich_text_features")
def register_inline_code_feature(features):
    features.default_features.append("code")


@hooks.register("register_rich_text_features")
def register_keyboard_input_text_style(features):
    feature_name = "keyboard_input"
    type_ = "KEYBOARDINPUT"
    tag = "kbd"

    control = {
        "type": type_,
        "label": "⌘",
        "description": "Keyboard input style",
        "style": {
            "background-color": "#eee",
            "border-radius": "3px",
            "border": "1px solid #b4b4b4",
            "box-shadow": "0 1px 1px rgba(0, 0, 0, .2), 0 2px 0 0 rgba(255, 255, 255, .7) inset",
            "color": "#333",
            "display": "inline-block",
            "font-size": ".85em",
            "font-weight": "700",
            "line-height": "1",
            "padding": "2px 4px",
            "white-space": "nowrap",
        },
    }

    features.register_editor_plugin(
        "draftail", feature_name, draftail_features.InlineStyleFeature(control)
    )

    db_conversion = {
        "from_database_format": {tag: InlineStyleElementHandler(type_)},
        "to_database_format": {"style_map": {type_: tag}},
    }

    features.register_converter_rule("contentstate", feature_name, db_conversion)

    features.default_features.append("keyboard_input")


# Enable AI prompts on built-in field.
Page.promote_panels[0].args[0][-1] = AIDescriptionFieldPanel("search_description")
