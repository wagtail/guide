import importlib.util
import json
import unittest

from django.core.cache import cache
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from wagtail.models import Site

from apps.core.factories import ContentPageFactory, HomePageFactory, LocaleFactory
from apps.llms_txt.views import (
    LLMS_FULL_TXT_TEMPLATE,
    LLMS_TXT_TEMPLATE,
    SKILL_DESCRIPTION,
    get_cache_key,
)


class TestLLMsTxtViews(TestCase):
    def setUp(self):
        self.home_page = HomePageFactory()
        self.content_page = ContentPageFactory(parent=self.home_page)
        self.site = Site.objects.get(is_default_site=True)
        cache.clear()

    def cache_key(self, template_name, locale_code="en"):
        return get_cache_key(self.site.pk, locale_code, template_name)

    def create_translation(self, language_code, title):
        locale = LocaleFactory(language_code=language_code)
        home = self.home_page.copy_for_translation(locale)
        home.title = title
        home.save()
        home.save_revision().publish()
        page = self.content_page.copy_for_translation(locale)
        page.title = f"{title} page"
        page.slug = f"page-{language_code}"
        page.save()
        page.save_revision().publish()
        home.refresh_from_db()
        page.refresh_from_db()
        return home, page

    def test_llms_txt_renders_pages(self):
        response = self.client.get("/llms.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/markdown;charset=utf-8")
        self.assertIn(self.content_page.title.encode(), response.content)

    def test_llms_txt_includes_usage_guidance(self):
        response = self.client.get(reverse("llms_txt"))
        self.assertContains(response, "**When to use this guide:**")
        self.assertContains(response, "**When not to use this guide:**")
        self.assertContains(response, "**How to use this guide:**")
        self.assertContains(response, "https://docs.wagtail.org/")

    def test_llms_txt_links_to_optional_resources(self):
        response = self.client.get(reverse("llms_txt"))
        root_url = self.site.root_url
        for name in ("llms_full_txt", "agent_skill", "agent_skills_index", "mcp"):
            with self.subTest(name=name):
                self.assertContains(response, f"]({root_url}{reverse(name)})")

    def test_english_localized_files_match_root(self):
        for path in ("/llms.txt", "/llms-full.txt"):
            with self.subTest(path=path):
                root_response = self.client.get(path)
                localized_response = self.client.get(f"/en{path}")
                self.assertEqual(root_response.status_code, 200)
                self.assertEqual(localized_response.status_code, 200)
                self.assertEqual(root_response.content, localized_response.content)

    def test_localized_llms_files_use_translated_trees(self):
        for language_code, title in (("fr", "Guide français"), ("ar", "دليل Wagtail")):
            home, page = self.create_translation(language_code, title)
            with self.subTest(language_code=language_code, template="index"):
                response = self.client.get(f"/{language_code}/llms.txt")
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, f"# {home.title}")
                self.assertContains(
                    response,
                    f"]({page.full_url}{page.reverse_subpage('markdown')})",
                )
                self.assertContains(
                    response,
                    f"]({self.site.root_url}/{language_code}/llms-full.txt)",
                )
                self.assertNotContains(response, self.content_page.title)
            with self.subTest(language_code=language_code, template="full"):
                response = self.client.get(f"/{language_code}/llms-full.txt")
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, f"# {home.title}")
                self.assertContains(response, page.title)
                self.assertContains(response, f"Page URL: {page.full_url}")
                self.assertNotContains(response, self.content_page.title)

    def test_localized_caches_are_isolated(self):
        translations = {"fr": "Guide français", "ar": "دليل Wagtail"}
        for language_code, title in translations.items():
            self.create_translation(language_code, title)

        for filename, template_name in (
            ("llms.txt", LLMS_TXT_TEMPLATE),
            ("llms-full.txt", LLMS_FULL_TXT_TEMPLATE),
        ):
            for language_code, title in {
                "en": self.home_page.title,
                **translations,
            }.items():
                path = (
                    f"/{filename}"
                    if language_code == "en"
                    else f"/{language_code}/{filename}"
                )
                response = self.client.get(path)
                cached = cache.get(self.cache_key(template_name, language_code))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.content.decode(), cached)
                self.assertIn(title, cached)

            cached_values = [
                cache.get(self.cache_key(template_name, language_code))
                for language_code in ("en", "fr", "ar")
            ]
            self.assertEqual(len(set(cached_values)), 3)

    def test_missing_translation_returns_404(self):
        for path in ("/de/llms.txt", "/de/llms-full.txt"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)

    def test_unroutable_translated_page_is_omitted(self):
        home, page = self.create_translation("fr", "Guide français")
        type(page).objects.filter(pk=page.pk).update(url_path="/orphan/")
        page.refresh_from_db()
        self.assertIsNone(page.full_url)

        for path in ("/fr/llms.txt", "/fr/llms-full.txt"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, home.title)
                self.assertNotContains(response, page.title)
                self.assertNotContains(response, "Page URL: None")
                self.assertNotContains(response, "](None")

    def test_unroutable_translated_root_returns_404(self):
        home, _ = self.create_translation("fr", "Guide français")
        type(home).objects.filter(pk=home.pk).update(url_path="/orphan/")
        home.refresh_from_db()
        self.assertIsNone(home.full_url)

        for path in ("/fr/llms.txt", "/fr/llms-full.txt"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)

    def test_llms_txt_h2_sections_are_link_lists(self):
        # The llms.txt spec reserves H2 sections for link lists.
        ContentPageFactory(
            parent=self.home_page, search_description="First line.\r\nSecond line."
        )
        cache.clear()
        response = self.client.get(reverse("llms_txt"))
        lines = response.content.decode().splitlines()
        headings = [line for line in lines if line.startswith("## ")]
        self.assertEqual(headings, ["## Table of Contents", "## Optional"])
        start = lines.index(headings[0])
        for line in lines[start:]:
            if line and not line.startswith("## "):
                with self.subTest(line=line):
                    # Nested pages are indented, and the indentation must be a
                    # multiple of 4 for Markdown to read the item as nested.
                    self.assertRegex(line, r"^(?:    )*- \[")

    def test_llms_txt_nests_pages_by_depth(self):
        # Section pages are one level below the site root, and their children
        # one level below them, so the table of contents mirrors the page tree.
        section = ContentPageFactory(parent=self.home_page, title="Tutorial")
        child = ContentPageFactory(parent=section, title="Getting started")
        cache.clear()
        response = self.client.get(reverse("llms_txt"))
        lines = response.content.decode().splitlines()
        self.assertIn(
            f"    - [{section.title}]({section.full_url}"
            f"{section.reverse_subpage('markdown')})",
            lines,
        )
        self.assertIn(
            f"        - [{child.title}]({child.full_url}"
            f"{child.reverse_subpage('markdown')})",
            lines,
        )

    @unittest.skipUnless(
        importlib.util.find_spec("markdown_it"),
        "needs markdown-it-py, a Wagtail dependency",
    )
    def test_llms_txt_table_of_contents_parses_as_a_nested_list(self):
        """A CommonMark parser reads section pages as parents of their pages."""
        section = ContentPageFactory(parent=self.home_page, title="Tutorial")
        ContentPageFactory(parent=section, title="Getting started")
        cache.clear()
        content = self.client.get(reverse("llms_txt")).content.decode()
        toc = content.split("## Table of Contents\n")[1].split("\n## Optional")[0]
        from markdown_it import MarkdownIt

        html = MarkdownIt().render(toc)
        # One nested list per level below the site root: the home page, then
        # its section pages, then their child pages.
        self.assertEqual(html.count("<ul>"), 3)
        self.assertIn(
            f'<a href="{section.full_url}{section.reverse_subpage("markdown")}">', html
        )
        self.assertNotIn("<p>", html)

    def test_agent_skills_index_description(self):
        response = self.client.get(reverse("agent_skills_index"))
        skill = response.json()["skills"][0]
        self.assertEqual(skill["description"], SKILL_DESCRIPTION)

    def test_agent_skill_mentions_mcp_server(self):
        response = self.client.get(reverse("agent_skill"))
        self.assertContains(response, f"MCP server at {self.site.root_url}/mcp")

    def test_llms_full_txt_renders_pages(self):
        response = self.client.get("/llms-full.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/markdown;charset=utf-8")
        self.assertIn(self.content_page.title.encode(), response.content)
        self.assertContains(response, f"Page URL: {self.content_page.full_url}")

    def test_llms_full_txt_does_not_fetch_body_per_page(self):
        names = ("Second", "Third", "Fourth")
        for name in names:
            ContentPageFactory(
                parent=self.home_page,
                title=f"{name} page",
                body=json.dumps(
                    [{"type": "text", "value": f"<p>{name} page body content.</p>"}]
                ),
            )
        cache.clear()

        with CaptureQueriesContext(connection) as ctx:
            response = self.client.get("/llms-full.txt")

        self.assertEqual(response.status_code, 200)
        body_queries = [
            query
            for query in ctx.captured_queries
            if 'FROM "core_contentpage"' in query["sql"] and '"body"' in query["sql"]
        ]
        self.assertEqual(len(body_queries), 1)
        for name in names:
            self.assertIn(f"{name} page body content.".encode(), response.content)

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.db.DatabaseCache",
                "LOCATION": "database_cache",
            }
        }
    )
    def test_url_generation_reuses_site_root_paths(self):
        for name in ("Second", "Third", "Fourth"):
            ContentPageFactory(parent=self.home_page, title=f"{name} page")

        for path in ("/llms.txt", "/llms-full.txt"):
            cache.clear()
            with self.subTest(path=path), CaptureQueriesContext(connection) as ctx:
                response = self.client.get(path)

            self.assertEqual(response.status_code, 200)
            # One read for the rendered response and one for site root paths.
            # Request-less URL generation repeats the latter for every page.
            cache_read_queries = [
                query
                for query in ctx.captured_queries
                if query["sql"].startswith("SELECT")
                and 'FROM "database_cache"' in query["sql"]
                and 'WHERE "cache_key" IN' in query["sql"]
            ]
            self.assertLessEqual(len(cache_read_queries), 2, cache_read_queries)

    def test_responses_are_cached(self):
        for path, template_name in (
            ("/llms.txt", LLMS_TXT_TEMPLATE),
            ("/llms-full.txt", LLMS_FULL_TXT_TEMPLATE),
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIsNotNone(cache.get(self.cache_key(template_name)))

    def test_cached_response_is_reused(self):
        self.client.get("/llms-full.txt")
        cache.set(self.cache_key(LLMS_FULL_TXT_TEMPLATE), "cached content", 60)

        response = self.client.get("/llms-full.txt")

        self.assertIn(b"cached content", response.content)

    def test_publish_invalidates_cache(self):
        _, fr_page = self.create_translation("fr", "Guide français")
        self.client.get("/llms-full.txt")
        self.client.get("/fr/llms-full.txt")
        fr_page.save_revision().publish()

        self.assertIsNone(cache.get(self.cache_key(LLMS_FULL_TXT_TEMPLATE)))
        self.assertIsNone(cache.get(self.cache_key(LLMS_FULL_TXT_TEMPLATE, "fr")))
        self.assertIsNone(cache.get(self.cache_key(LLMS_TXT_TEMPLATE)))
        self.assertIsNone(cache.get(self.cache_key(LLMS_TXT_TEMPLATE, "fr")))

    def test_unpublish_invalidates_cache(self):
        _, fr_page = self.create_translation("fr", "Guide français")
        self.client.get("/llms.txt")
        self.client.get("/fr/llms.txt")
        fr_page.unpublish()

        self.assertIsNone(cache.get(self.cache_key(LLMS_TXT_TEMPLATE)))
        self.assertIsNone(cache.get(self.cache_key(LLMS_TXT_TEMPLATE, "fr")))

    def test_delete_invalidates_cache(self):
        self.client.get("/llms.txt")
        self.content_page.delete()

        self.assertIsNone(cache.get(self.cache_key(LLMS_TXT_TEMPLATE)))

    def test_move_invalidates_cache(self):
        fr_home, fr_page = self.create_translation("fr", "Guide français")
        second_page = ContentPageFactory(parent=fr_home, title="Second French page")
        self.client.get("/llms.txt")
        self.client.get("/fr/llms.txt")
        fr_page.move(second_page, pos="right")

        self.assertIsNone(cache.get(self.cache_key(LLMS_TXT_TEMPLATE)))
        self.assertIsNone(cache.get(self.cache_key(LLMS_TXT_TEMPLATE, "fr")))
