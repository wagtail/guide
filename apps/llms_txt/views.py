import hashlib

from django.conf import settings
from django.core.cache import cache
from django.http import Http404, HttpResponse, JsonResponse
from django.template import loader
from django.utils import translation
from django.views.decorators.cache import cache_control
from wagtail.contrib.sitemaps import Sitemap
from wagtail.models import Site

from .pages import get_index_pages

SKILL_NAME = "wagtail-guide-support"
SKILL_DESCRIPTION = (
    "A professional support helper for Wagtail CMS users. "
    "Use when answering questions about using the Wagtail CMS admin interface "
    "as an editor, moderator, or administrator, with the Wagtail Guide as "
    "authoritative documentation. Not for Wagtail developer questions."
)
SCHEMA_URI = "https://schemas.agentskills.io/discovery/0.2.0/schema.json"

RESPONSE_CONTENT_TYPE = "text/markdown;charset=utf-8"
LLMS_TXT_TEMPLATE = "llms_txt/llms.txt.jinja"

# The index is cached per site and language and invalidated when its listings change.
# The timeout is a safety net for missed invalidations.
CACHE_TIMEOUT = 60 * 60 * 24  # 24 hours.


def get_cache_key(site_pk, language_code):
    return f"llms_txt:index:{site_pk}:{language_code}"


def invalidate_cache():
    """Drop the cached documentation indexes for all sites and languages."""
    languages = {code for code, _ in settings.LANGUAGES}
    site_roots = Site.objects.values_list("pk", "root_page__locale__language_code")
    cache.delete_many(
        [
            get_cache_key(site_pk, code)
            for site_pk, root_language in site_roots
            for code in languages | {root_language}
        ]
    )


def _render_skill_md(request):
    template = loader.get_template("llms_txt/skill.md.jinja")
    context = {"skill_name": SKILL_NAME, "skill_description": SKILL_DESCRIPTION}
    return template.render(context, request)


def _skill_digest(content):
    return "sha256:" + hashlib.sha256(content.encode("utf-8")).hexdigest()


@cache_control(max_age=3600)
def agent_skill_view(request):
    content = _render_skill_md(request)
    return HttpResponse(content, content_type="text/markdown;charset=utf-8")


@cache_control(max_age=3600)
def agent_skills_index_view(request):
    skill_content = _render_skill_md(request)
    skill_url = f"/.well-known/agent-skills/{SKILL_NAME}/SKILL.md"
    data = {
        "$schema": SCHEMA_URI,
        "skills": [
            {
                "name": SKILL_NAME,
                "type": "skill-md",
                "description": SKILL_DESCRIPTION,
                "url": skill_url,
                "digest": _skill_digest(skill_content),
            }
        ],
    }
    return JsonResponse(data, json_dumps_params={"indent": 2})


@cache_control(max_age=3600)
def llms_txt_view(request, localized=False):
    # Use the same site resolution and page ordering as the sitemap.
    site = Sitemap(request).get_wagtail_site()
    language_code = (
        translation.get_language() if localized else site.root_page.locale.language_code
    )
    key = get_cache_key(site.pk, language_code)
    content = cache.get(key)
    if content is None:
        pages = get_index_pages(site, request, language_code)
        if not pages:
            raise Http404("No llms.txt index is available for this language")
        context = {"site": site, "pages": pages, "skill_name": SKILL_NAME}
        content = loader.get_template(LLMS_TXT_TEMPLATE).render(context, request)
        cache.set(key, content, timeout=CACHE_TIMEOUT)
    return HttpResponse(content, content_type=RESPONSE_CONTENT_TYPE)
