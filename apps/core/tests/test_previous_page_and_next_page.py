from django.test import TestCase
from wagtail.models import Page, PageViewRestriction

from apps.core.factories import ContentPageFactory, HomePageFactory, LocaleFactory


class TestNavigationButtons(TestCase):
    def setUp(self):
        self.home = HomePageFactory()
        self.first_child = ContentPageFactory(parent=self.home)
        self.subchild1 = ContentPageFactory(parent=self.first_child)
        self.subchild2 = ContentPageFactory(parent=self.first_child)
        self.last_child = ContentPageFactory(parent=self.home)
        self.res_first_child = self.client.get(self.first_child.url)
        self.res_subchild1 = self.client.get(self.subchild1.url)
        self.res_subchild2 = self.client.get(self.subchild2.url)
        self.res_last_child = self.client.get(self.last_child.url)

    def test_previous_page(self):
        self.assertIsNone(self.res_first_child.context["previous"])
        self.assertEqual(
            self.res_subchild1.context["previous"].specific, self.first_child
        )
        self.assertEqual(
            self.res_subchild2.context["previous"].specific, self.subchild1
        )
        self.assertEqual(
            self.res_last_child.context["previous"].specific, self.subchild2
        )

    def test_next_page(self):
        self.assertEqual(self.res_first_child.context["next"].specific, self.subchild1)
        self.assertIsNone(self.res_last_child.context["next"])
        self.assertEqual(self.res_subchild1.context["next"].specific, self.subchild2)
        self.assertEqual(self.res_subchild2.context["next"].specific, self.last_child)

    def test_previous_next_exclude_private_pages(self):
        private_page = ContentPageFactory(parent=self.first_child, title="Private")
        PageViewRestriction.objects.create(
            page=private_page,
            restriction_type=PageViewRestriction.LOGIN,
        )

        res_subchild2 = self.client.get(self.subchild2.url)
        res_last_child = self.client.get(self.last_child.url)

        self.assertEqual(res_subchild2.context["next"].specific, self.last_child)
        self.assertEqual(res_last_child.context["previous"].specific, self.subchild2)


class TestLocalizedNavigation(TestCase):
    def test_neighbors_stay_in_the_localized_tree_and_skip_unlinkable_pages(self):
        home = HomePageFactory(locale=LocaleFactory(language_code="en"))
        home_fr = home.copy_for_translation(LocaleFactory(language_code="fr"))
        home_fr.save_revision().publish()
        ContentPageFactory(parent=home_fr, locale=home_fr.locale, title="French page")
        home_ar = home.copy_for_translation(LocaleFactory(language_code="ar"))
        home_ar.save_revision().publish()
        about = ContentPageFactory(parent=home_ar, locale=home_ar.locale, slug="about")
        malformed = ContentPageFactory(parent=home_ar, locale=home_ar.locale)
        Page.objects.filter(pk=malformed.pk).update(
            url_path=f"{home_ar.url_path}invalid%slug/"
        )
        # Wagtail can serve descendants in the localized tree even if their
        # own locale differs from the homepage's locale.
        next_page = ContentPageFactory(parent=home_ar, slug="english-descendant")
        ContentPageFactory(parent=home.get_parent(), locale=home_ar.locale)

        response = self.client.get("/ar/about/")
        self.assertIsNone(response.context["previous"])
        self.assertEqual(response.context["next"].pk, next_page.pk)
        self.assertContains(
            response,
            'href="/ar/english-descendant/" class="nav-buttons__link" rel="next"',
        )
        self.assertNotContains(response, 'rel="prev"')

        response = self.client.get("/ar/english-descendant/")
        self.assertEqual(response.context["previous"].pk, about.pk)
        self.assertIsNone(response.context["next"])
        self.assertContains(
            response, 'href="/ar/about/" class="nav-buttons__link" rel="prev"'
        )
        self.assertNotContains(response, 'rel="next"')

    def test_neighbors_follow_the_site_root_when_a_translation_is_in_draft(self):
        home = HomePageFactory(locale=LocaleFactory(language_code="en"))
        home.copy_for_translation(LocaleFactory(language_code="ar"))
        ContentPageFactory(parent=home, slug="first")
        next_page = ContentPageFactory(parent=home, slug="second")

        response = self.client.get("/ar/first/")

        self.assertEqual(response.context["next"].pk, next_page.pk)
        self.assertContains(
            response, 'href="/en/second/" class="nav-buttons__link" rel="next"'
        )
