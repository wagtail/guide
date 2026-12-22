from django.test import TestCase

from apps.core.factories import HomePageFactory


class TestSearchTranslation(TestCase):
    @classmethod
    def setUpTestData(cls):
        HomePageFactory()

    def test_search_field_has_a_translated_label(self):
        for language, label in [("fr", "Rechercher"), ("ar", "بحث")]:
            with self.subTest(language=language):
                response = self.client.get(f"/{language}/search/", {"query": "wagtail"})

                self.assertContains(
                    response,
                    f'<label for="search-query" class="u-sr-only">{label}</label>',
                    html=True,
                    count=1,
                )
