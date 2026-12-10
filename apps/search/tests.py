from django.test import TestCase
from django.utils import translation

from apps.core.factories import HomePageFactory


class TestSearchTranslation(TestCase):
    """The search screen-reader label must be translatable and translated."""

    @classmethod
    def setUpTestData(cls):
        # The base template's header navigation needs a home page.
        HomePageFactory()

    def test_search_label_is_translated_in_french(self):
        with translation.override("fr"):
            response = self.client.get("/fr/search/", {"query": "wagtail"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, '<label for="search" class="u-sr-only">Rechercher</label>'
        )
        # The untranslated string must not leak through.
        self.assertNotContains(
            response, '<label for="search" class="u-sr-only">Search</label>'
        )

    def test_search_label_is_translated_in_arabic(self):
        with translation.override("ar"):
            expected_label = translation.gettext("Search")
            response = self.client.get("/ar/search/", {"query": "wagtail"})

        self.assertNotEqual(expected_label, "Search")
        self.assertContains(
            response,
            f'<label for="search" class="u-sr-only">{expected_label}</label>',
        )
