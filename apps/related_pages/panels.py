from django import forms
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import MultipleChooserPanel
from wagtail_ai.panels import AIMultipleChooserPanel

from .conf import suggestions_enabled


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
            return super().media + forms.Media(js=["related_pages/chooser.js"])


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
