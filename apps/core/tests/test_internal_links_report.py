from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from apps.core.factories import ContentPageFactory
from apps.core.models.feedback import Feedback


class TestInternalLinksReport(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(username="admin")
        cls.target = ContentPageFactory(title="Target guide")
        cls.no_links = ContentPageFactory(title="Guide without links")
        link = f'<p><a linktype="page" id="{cls.target.pk}">Target guide</a></p>'
        cls.source = ContentPageFactory(
            title="Source with two links", body=[("text", link), ("text", link)]
        )
        ContentPageFactory(title="Another source", body=[("text", link)])
        cls.draft = ContentPageFactory(
            title="Unpublished source", live=False, body=[("text", link)]
        )
        cls.target.body = [("text", link)]
        cls.target.save_revision().publish()
        Feedback.objects.create(page=cls.target, feedback="happy")

    def setUp(self):
        self.client.force_login(self.admin)

    def test_counts_each_other_published_source_once_and_includes_zeroes(self):
        response = self.client.get(reverse("internal_links_report"))
        pages = list(response.context["object_list"])
        counts = {page.pk: page.linking_pages for page in pages}

        self.assertEqual(counts[self.target.pk], 2)
        self.assertEqual(counts[self.no_links.pk], 0)
        self.assertNotIn(self.draft.pk, counts)
        self.assertEqual(pages[-1].pk, self.target.pk)
        self.assertContains(
            response, reverse("wagtailadmin_pages:usage", args=[self.target.pk])
        )

    def test_searches_destination_titles(self):
        response = self.client.get(
            reverse("internal_links_report_results"), {"q": "target"}
        )
        self.assertEqual(
            [page.pk for page in response.context["object_list"]], [self.target.pk]
        )

    def test_updates_count_after_publishing_change(self):
        self.source.body = [("text", "<p>The links were removed.</p>")]
        self.source.save_revision().publish()

        response = self.client.get(reverse("internal_links_report"), {"q": "target"})
        self.assertEqual(response.context["object_list"][0].linking_pages, 1)

    def test_report_requires_superuser(self):
        editor = get_user_model().objects.create_user(username="editor")
        editor.user_permissions.add(Permission.objects.get(codename="access_admin"))
        self.client.force_login(editor)

        home = self.client.get(reverse("wagtailadmin_home"))
        self.assertNotContains(home, reverse("internal_links_report"))

        for name in ("internal_links_report", "internal_links_report_results"):
            with self.subTest(view=name):
                url = reverse(name)
                self.assertRedirects(self.client.get(url), reverse("wagtailadmin_home"))
                self.assertEqual(
                    self.client.get(
                        url, headers={"X-Requested-With": "XMLHttpRequest"}
                    ).status_code,
                    403,
                )
