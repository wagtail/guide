from django.test import TestCase
from wagtail.models import Page

from apps.core.factories import ContentPageFactory, HomePageFactory, LocaleFactory


class TestSitemap(TestCase):
    def setUp(self):
        self.home = HomePageFactory()
        self.en_page = ContentPageFactory(parent=self.home, slug="getting-started")

        fr_locale = LocaleFactory(language_code="fr")
        fr_home = self.home.copy_for_translation(fr_locale)
        fr_home.save_revision().publish()
        self.fr_page = self.en_page.copy_for_translation(fr_locale)
        self.fr_page.slug = "commencement"
        self.fr_page.save()
        self.fr_page.save_revision().publish()

        ar_locale = LocaleFactory(language_code="ar")
        self.ar_home = self.home.copy_for_translation(ar_locale)
        self.ar_home.save_revision().publish()
        self.ar_page = self.en_page.copy_for_translation(ar_locale)
        self.ar_page.slug = "al-bidaya"
        self.ar_page.save()
        self.ar_page.save_revision().publish()

        # A live, public translation outside every Site root has no full URL.
        self.ar_page.move(Page.get_first_root_node(), pos="last-child")
        self.ar_page.refresh_from_db()
        self.assertIsNone(self.ar_page.full_url)
        self.assertTrue(self.ar_page.live)

    def test_translation_without_url_is_omitted(self):
        response = self.client.get("/sitemap.xml")

        self.assertNotContains(response, 'href="None"')
        self.assertContains(
            response,
            f'rel="alternate" hreflang="ar" href="{self.ar_home.full_url}"',
        )

    def test_valid_translation_uses_absolute_url(self):
        response = self.client.get("/sitemap.xml")

        for page in (self.en_page, self.fr_page):
            full_url = page.full_url
            self.assertTrue(full_url.startswith(("http://", "https://")))
            self.assertContains(response, f"<loc>{full_url}</loc>", count=1)
            self.assertContains(
                response,
                f'rel="alternate" hreflang="{page.locale.language_code}" href="{full_url}"',
                count=2,
            )
