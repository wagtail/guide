import importlib.util
import unittest

from django.core.cache import cache
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from wagtail.models import PageViewRestriction, Site

from apps.core.factories import ContentPageFactory, HomePageFactory, LocaleFactory
from apps.llms_txt.views import SKILL_DESCRIPTION, get_cache_key


class TestLLMsTxtViews(TestCase):
    def setUp(self):
        cache.clear()
        self.home_page = HomePageFactory()
        self.content_page = ContentPageFactory(parent=self.home_page)
        self.site = Site.objects.get(is_default_site=True)

    @property
    def cache_key(self):
        return get_cache_key(self.site.pk, "en")

    def create_translation(self, language_code, title):
        locale = LocaleFactory(language_code=language_code)
        home = self.home_page.copy_for_translation(locale)
        home.title = title
        home.save_revision().publish()
        page = self.content_page.copy_for_translation(locale)
        page.title = f"{title} page"
        page.slug = f"page-{language_code}"
        page.save_revision().publish()
        page.refresh_from_db()
        return home, page

    def test_english_index_matches_root(self):
        localized = self.client.get("/en/llms.txt")
        root = self.client.get("/llms.txt", HTTP_ACCEPT_LANGUAGE="fr")

        self.assertEqual(localized.status_code, 200)
        self.assertEqual(root.status_code, 200)
        self.assertEqual(localized.content, root.content)
        self.assertEqual(
            root.headers["Cache-Control"], localized.headers["Cache-Control"]
        )

    def test_localized_indexes_use_translated_trees_and_separate_cache_entries(self):
        for language_code, title in (("fr", "Guide français"), ("ar", "دليل Wagtail")):
            with self.subTest(language_code=language_code):
                home, page = self.create_translation(language_code, title)
                response = self.client.get(f"/{language_code}/llms.txt")
                self.assertContains(response, f"# {home.title}")
                self.assertContains(response, f"]({page.full_url}markdown/)")
                self.assertNotContains(response, self.content_page.title)
                cached = cache.get(get_cache_key(self.site.pk, language_code))
                self.assertEqual(response.content.decode(), cached)

        root = self.client.get("/llms.txt")
        self.assertContains(root, self.content_page.title)
        self.assertNotContains(root, "Guide français")

    def test_missing_translation_returns_404(self):
        self.assertEqual(self.client.get("/de/llms.txt").status_code, 404)

    def test_unroutable_translated_page_is_omitted(self):
        home, page = self.create_translation("fr", "Guide français")
        type(page).objects.filter(pk=page.pk).update(url_path="/orphan/")

        response = self.client.get("/fr/llms.txt")

        self.assertContains(response, home.title)
        self.assertNotContains(response, page.title)

    def test_unroutable_translated_root_returns_404(self):
        home, _ = self.create_translation("fr", "Guide français")
        type(home).objects.filter(pk=home.pk).update(url_path="/orphan/")

        self.assertEqual(self.client.get("/fr/llms.txt").status_code, 404)

    def test_localized_index_excludes_drafts_and_restricted_pages(self):
        home, page = self.create_translation("fr", "Guide français")
        page.unpublish()
        restricted = ContentPageFactory(
            parent=home, locale=home.locale, title="Restricted French page"
        )
        PageViewRestriction.objects.create(
            page=restricted, restriction_type=PageViewRestriction.LOGIN
        )

        response = self.client.get("/fr/llms.txt")

        self.assertContains(response, home.title)
        self.assertNotContains(response, page.title)
        self.assertNotContains(response, restricted.title)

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
        self.assertNotContains(response, "llms-full.txt")

    def test_llms_txt_links_to_optional_resources(self):
        response = self.client.get(reverse("llms_txt"))
        root_url = self.site.root_url
        for name in ("agent_skill", "agent_skills_index", "mcp"):
            with self.subTest(name=name):
                self.assertContains(response, f"]({root_url}{reverse(name)})")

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

    def test_removed_full_document_returns_404(self):
        for prefix in ("", "/en", "/fr"):
            with self.subTest(prefix=prefix):
                response = self.client.get(f"{prefix}/llms-full.txt")
                self.assertEqual(response.status_code, 404)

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

        cache.clear()
        with CaptureQueriesContext(connection) as ctx:
            response = self.client.get("/llms.txt")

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

    def test_response_is_cached(self):
        response = self.client.get("/llms.txt")
        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(cache.get(self.cache_key))

    def test_cached_response_is_reused(self):
        self.client.get("/llms.txt")
        cache.set(self.cache_key, "cached content", 60)

        response = self.client.get("/llms.txt")

        self.assertIn(b"cached content", response.content)

    def test_publish_invalidates_cache(self):
        _, page = self.create_translation("fr", "Guide français")
        self.client.get("/llms.txt")
        self.assertContains(self.client.get("/fr/llms.txt"), page.title)
        french_cache_key = get_cache_key(self.site.pk, "fr")
        self.assertIsNotNone(cache.get(french_cache_key))

        page.title = "Titre actualisé"
        page.save_revision().publish()

        self.assertIsNone(cache.get(self.cache_key))
        self.assertIsNone(cache.get(french_cache_key))
        self.assertContains(self.client.get("/fr/llms.txt"), page.title)

    def test_unpublish_invalidates_cache(self):
        self.client.get("/llms.txt")
        self.content_page.unpublish()

        self.assertIsNone(cache.get(self.cache_key))

    def test_delete_invalidates_cache(self):
        self.client.get("/llms.txt")
        self.content_page.delete()

        self.assertIsNone(cache.get(self.cache_key))

    def test_move_invalidates_cache(self):
        second_page = ContentPageFactory(parent=self.home_page, title="Second page")
        self.client.get("/llms.txt")
        self.content_page.move(second_page, pos="right")

        self.assertIsNone(cache.get(self.cache_key))
