from unittest.mock import patch

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from wagtail.models import Page, Site
from wagtail.rich_text import RichText

from apps.core.factories import ContentPageFactory, HomePageFactory, LocaleFactory

SEARCH_JSON_URL = "/en/search_json/"


class TestSearchJson(TestCase):
    def setUp(self):
        self.home = HomePageFactory()
        self.section = ContentPageFactory(parent=self.home, title="Section")

    def search(self, query):
        response = self.client.get(SEARCH_JSON_URL, {"query": query})
        self.assertEqual(response.status_code, 200)
        return response.json()

    def get_query_count(self, query):
        with CaptureQueriesContext(connection) as ctx:
            self.search(query)
        return len(ctx.captured_queries)

    def test_no_query(self):
        response = self.client.get(SEARCH_JSON_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_body_search_when_no_title_matches(self):
        page = ContentPageFactory(
            parent=self.section,
            title="Page history",
            body=[("text", RichText("<p>Autosave preserves draft changes.</p>"))],
        )
        self.assertEqual([r["id"] for r in self.search("autosave")], [page.pk])

    def test_parent_section(self):
        page = ContentPageFactory(parent=self.section, title="Zebra page")
        ContentPageFactory(parent=page, title="Zebra subpage")
        ContentPageFactory(parent=self.home, title="Zebra section")

        results = self.search("zebra")

        self.assertEqual(
            sorted((result["title"], result["parent_section"]) for result in results),
            [
                ("Zebra page", "Section"),
                ("Zebra section", "Home"),
                ("Zebra subpage", "Section"),
            ],
        )

    def test_missing_section_falls_back_to_home(self):
        page = ContentPageFactory(
            parent=self.section,
            title="Zebra page",
            search_description="About zebras",
        )

        with (
            patch("apps.search.views.get_section_titles", return_value={}),
            patch("apps.search.views._", return_value="Translated Home") as translate,
        ):
            results = self.search("zebra")

        self.assertEqual(
            results,
            [
                {
                    "id": page.pk,
                    "title": page.title,
                    "search_description": page.search_description,
                    "full_url": page.full_url,
                    "parent_section": "Translated Home",
                }
            ],
        )
        translate.assert_called_once_with("Home")

    def test_results_do_not_add_queries(self):
        ContentPageFactory(parent=self.section, title="Zebra 0")
        self.search("zebra")
        expected = self.get_query_count("zebra")

        other_section = ContentPageFactory(parent=self.home, title="Other")
        for i in range(1, 20):
            ContentPageFactory(parent=other_section, title=f"Zebra {i}")

        self.assertEqual(len(self.search("zebra")), 20)
        self.assertEqual(self.get_query_count("zebra"), expected)


class TestLocalizedSearch(TestCase):
    @classmethod
    def setUpTestData(cls):
        home = HomePageFactory(locale=LocaleFactory(language_code="en"))
        arabic = LocaleFactory(language_code="ar")
        home_ar = home.copy_for_translation(arabic)
        home_ar.save_revision().publish()
        cls.valid_pages = [
            ContentPageFactory(parent=home_ar, locale=arabic, title=f"Zebra {i}")
            for i in range(11)
        ]
        ContentPageFactory(parent=home_ar, title="Zebra English")
        ContentPageFactory(parent=home, title="Zebra English home")
        ContentPageFactory(
            parent=home.get_parent(), locale=arabic, title="Zebra detached"
        )
        other_site = ContentPageFactory(
            parent=home.get_parent(), locale=arabic, title="Other site"
        )
        Site.objects.create(hostname="other.example", root_page=other_site)
        ContentPageFactory(parent=other_site, locale=arabic, title="Zebra other site")
        malformed = ContentPageFactory(
            parent=home_ar, locale=arabic, title="Zebra malformed", show_in_menus=False
        )
        Page.objects.filter(pk=malformed.pk).update(
            url_path=f"{home_ar.url_path}invalid%slug/"
        )

    def test_html_paginates_only_linkable_results(self):
        results = []
        for page_number, size in [(1, 10), (2, 1)]:
            response = self.client.get(
                "/ar/search/", {"query": "zebra", "page": page_number}
            )
            self.assertEqual(response.status_code, 200)
            page = response.context["search_results"]
            self.assertEqual(page.paginator.count, 11)
            self.assertEqual(len(page), size)
            self.assertEqual(page.has_next(), page_number == 1)
            self.assertNotContains(response, 'href="None"')
            for result, url in page:
                self.assertContains(response, f'href="{url}"')
                results.append(result.pk)
        self.assertCountEqual(results, [page.pk for page in self.valid_pages])

    def test_json_returns_only_results_with_urls_on_this_site(self):
        response = self.client.get("/ar/search_json/", {"query": "zeb"})

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            [(item["id"], item["full_url"]) for item in response.json()],
            [(page.pk, page.full_url) for page in self.valid_pages],
        )
