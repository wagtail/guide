from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django_ai_core.contrib.index.storage.pgvector.models import PgVectorEmbedding
from wagtail.models import Locale, PageViewRestriction
from wagtail_ai.panels import AIMultipleChooserPanel

from apps.core.factories import ContentPageFactory, HomePageFactory
from apps.related_pages.panels import related_pages_panel
from apps.related_pages.vector_indexes import page_summary


class TestPageSummary(TestCase):
    def test_summary_without_description(self):
        page = ContentPageFactory(
            title="Images",
            body=[("text_annotated", {"content": "<p>Resize <b>images</b></p>"})],
        )
        self.assertEqual(page_summary(page), "Images\nResize images")

    def test_summary_fits_one_chunk(self):
        page = ContentPageFactory(
            title="Images",
            search_description="Add images",
            body=[("text", "<p>" + "Text " * 500 + "</p>")],
        )
        summary = page_summary(page)
        self.assertTrue(summary.startswith("Images\nAdd images\nText"))
        self.assertEqual(len(summary), 1000)

    @override_settings(WAGTAIL_AI={"PROVIDERS": {}})
    def test_manual_chooser_without_provider(self):
        panel = related_pages_panel()
        self.assertNotIsInstance(panel, AIMultipleChooserPanel)
        self.assertEqual(panel.max_num, 5)


@override_settings(
    WAGTAIL_AI={"PROVIDERS": {"embedding": {"model": "test", "api_key": "test"}}}
)
class TestPageIndex(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_superuser("admin"))
        self.home = HomePageFactory()
        self.source = ContentPageFactory(title="Images")
        # Create the weaker match first so insertion order cannot pass the test.
        self.second = ContentPageFactory(title="Documents")
        self.first = ContentPageFactory(title="Images and captions")
        self.chosen = ContentPageFactory(title="Images already selected")

    def suggest(self, limit=3, current_id=None):
        response = self.client.post(
            reverse("wagtail_ai:suggested_content"),
            {
                "arguments": {
                    "vector_index": "PageIndex",
                    "exclude_pks": [
                        current_id or str(self.source.pk),
                        str(self.chosen.pk),
                    ],
                    "content": "Preview with navigation",
                    "limit": limit,
                }
            },
            content_type="application/json",
        )
        return [item["id"] for item in response.json()["data"]]

    @patch("apps.related_pages.vector_indexes.get_llm_service")
    def test_home_page_does_not_request_suggestions(self, service):
        self.assertEqual(self.suggest(current_id=str(self.home.pk)), [])
        service.assert_not_called()

    @patch("apps.related_pages.vector_indexes.get_llm_service")
    def test_rebuild_and_query_through_chooser(self, service):
        # Only stub the external API. Use the real registry, migrations, storage,
        # metadata filter and cosine distance ordering.
        def embed(texts):
            if isinstance(texts, str):
                texts = [texts]
            return SimpleNamespace(
                data=[
                    SimpleNamespace(
                        embedding=[1.0, 0.0]
                        if text.startswith("Images")
                        else [2.0, 3.0]
                    )
                    for text in texts
                ]
            )

        service.return_value.embedding.side_effect = embed
        self.assertIsInstance(related_pages_panel(), AIMultipleChooserPanel)
        ContentPageFactory(title="Draft", live=False)
        french = self.home.copy_for_translation(
            Locale.objects.create(language_code="fr")
        )
        translation = ContentPageFactory(
            parent=french, locale=french.locale, title="Images en français"
        )
        private = ContentPageFactory(title="Images private")
        removed = ContentPageFactory(title="Images removed")
        call_command("rebuild_indexes", "PageIndex", stdout=StringIO())
        self.assertEqual(PgVectorEmbedding.objects.count(), 7)
        removed.delete()
        PageViewRestriction.objects.create(
            page=private, restriction_type=PageViewRestriction.LOGIN
        )
        self.assertEqual(self.suggest(), [str(self.first.pk), str(self.second.pk)])
        self.assertEqual(self.suggest(limit=1), [str(self.first.pk)])
        self.assertEqual(
            self.suggest(current_id=f"new:{french.locale_id}"), [str(translation.pk)]
        )
        self.first.unpublish()
        self.assertEqual(self.suggest(), [str(self.second.pk)])
        call_command("rebuild_indexes", "PageIndex", stdout=StringIO())
        self.assertEqual(PgVectorEmbedding.objects.count(), 4)
