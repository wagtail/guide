from http import HTTPStatus

from django.conf import settings
from django.test import RequestFactory, TestCase
from django.utils import translation
from wagtail.models import Site

from apps.core.factories import ContentPageFactory, HomePageFactory, LocaleFactory

MISSING_PATH = "/en/some-path-that-does-not-exist/"


class TestPageNotFound(TestCase):
    def setUp(self):
        HomePageFactory()

    def test_html_by_default(self):
        response = self.client.get(MISSING_PATH)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertTrue(response["Content-Type"].startswith("text/html"))
        self.assertIn("Accept", response["Vary"])

    def test_markdown_when_requested(self):
        response = self.client.get(MISSING_PATH, headers={"Accept": "text/markdown"})
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertEqual(response["Content-Type"], "text/markdown;charset=utf-8")
        self.assertIn("Accept", response["Vary"])
        self.assertIn("private", response["Cache-Control"])
        root_url = Site.objects.get().root_url
        self.assertIn(f"[llms.txt]({root_url}/llms.txt)", response.content.decode())

    def test_unknown_locale_returns_404_directly(self):
        for path in ("/xx/", "/xx", "/xx/missing/", "/xx-zz/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
                self.assertNotIn("Location", response)

    def test_unprefixed_routes(self):
        ContentPageFactory(slug="ux")
        for path, target in (
            ("/", "/en/"),
            ("/ux/?q=1", "/en/ux/?q=1"),
            ("/ux", "/en/ux/"),
            ("/search/", "/en/search/"),
        ):
            with self.subTest(path=path):
                self.assertRedirects(self.client.get(path), target)
        self.assertEqual(self.client.get("/llms.txt").status_code, HTTPStatus.OK)

    def test_jsi18n_returns_404_directly(self):
        self.assertEqual(
            self.client.get("/en/jsi18n/").status_code, HTTPStatus.NOT_FOUND
        )


def create_english_only_page():
    home_en = HomePageFactory(locale=LocaleFactory(language_code="en"))
    page_en = ContentPageFactory(parent=home_en, slug="only-in-english")
    home_de = home_en.copy_for_translation(LocaleFactory(language_code="de"))
    home_de.save_revision().publish()
    return page_en


class TestPageNotFoundFallbackPages(TestCase):
    def setUp(self):
        self.page_en = create_english_only_page()

    def test_html_lists_fallback_pages(self):
        response = self.client.get("/de/only-in-english/")
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertContains(
            response, self.page_en.url, status_code=HTTPStatus.NOT_FOUND
        )

    def test_unprefixed_home_uses_requested_language(self):
        response = self.client.get("/", headers={"Accept-Language": "de"})
        self.assertRedirects(response, "/de/")

    def test_unprefixed_404_varies_by_language_cookie(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "de"
        response = self.client.get(
            "/only-in-english/", headers={"Accept": "text/markdown"}
        )
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertEqual(response["Content-Language"], "de")
        self.assertIn("Cookie", response["Vary"])

        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        self.assertRedirects(self.client.get("/only-in-english/"), self.page_en.url)

    def test_markdown_lists_fallback_pages(self):
        response = self.client.get(
            "/de/only-in-english/", headers={"Accept": "text/markdown"}
        )
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertTrue(self.page_en.full_url.startswith("http"))
        self.assertIn(
            f"[{self.page_en.title} - {self.page_en.locale}]({self.page_en.full_url})",
            response.content.decode(),
        )


class TestLanguageWithoutHomePage(TestCase):
    """
    Without a live homepage in a language, Wagtail routes to the default
    language's homepage. Those pages aren't served again under that language.
    """

    def setUp(self):
        self.home_en = HomePageFactory(locale=LocaleFactory(language_code="en"))
        self.page_en = ContentPageFactory(parent=self.home_en, slug="only-in-english")
        LocaleFactory(language_code="de")

    def test_pages_return_404(self):
        for path in ("/de/", "/de/only-in-english/", "/de/only-in-english/markdown/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
                self.assertEqual(response["Content-Language"], "de")

    def test_404_lists_default_language_page(self):
        response = self.client.get("/de/only-in-english/")
        self.assertContains(
            response, self.page_en.url, status_code=HTTPStatus.NOT_FOUND
        )

    def test_draft_homepage_translation(self):
        self.home_en.copy_for_translation(LocaleFactory(language_code="ar"))
        response = self.client.get("/ar/only-in-english/")
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)

    def test_unprefixed_urls_redirect_to_default_language(self):
        for path, target in (
            ("/", "/en/"),
            ("/only-in-english/", "/en/only-in-english/"),
        ):
            with self.subTest(path=path):
                response = self.client.get(path, headers={"Accept-Language": "de"})
                self.assertRedirects(response, target)
                self.assertIn("Accept-Language", response["Vary"])

    def test_default_language_pages_are_still_served(self):
        response = self.client.get(self.page_en.url)
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_routing_outside_language_prefixes(self):
        # The API's `find` endpoints route from the default site root, in
        # whichever language the request activates.
        request = RequestFactory().get("/api/v3-preview/pages/find/")
        with translation.override("de"):
            result = self.home_en.route(request, ["only-in-english"])
        self.assertEqual(result.page.pk, self.page_en.pk)
