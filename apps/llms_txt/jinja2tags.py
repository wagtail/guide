import jinja2
from jinja2.ext import Extension
from wagtail.contrib.routable_page.templatetags.wagtailroutablepage_tags import (
    routablefullpageurl,
)

from apps.llms_txt.rich_text import richtext_markdown


class LLMsTxtExtension(Extension):
    def __init__(self, environment):
        super().__init__(environment)

        self.environment.globals.update(
            {"routablefullpageurl": jinja2.pass_context(routablefullpageurl)}
        )
        self.environment.filters.update(
            {
                "richtext_markdown": richtext_markdown,
            }
        )


llms_txt = LLMsTxtExtension
