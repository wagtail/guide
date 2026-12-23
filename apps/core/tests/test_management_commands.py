from http import HTTPStatus
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from PIL import Image
from wagtail.images import get_image_model
from wagtail.models import Page

from apps.core.management.commands.buildfixtures import download_image, read_pages
from apps.core.models import ContentPage


class TestBuildFixtures(TestCase):
    def test_build_fixtures(self):
        self.assertEqual(Page.objects.all().count(), 2)
        call_command("buildfixtures", skip_images=True)
        page = ContentPage.objects.get(slug="manage-images")
        self.assertEqual(page.url, "/en/how-to-guides/manage-images/")
        response = self.client.get(page.url)
        self.assertContains(response, 'href="/en/concepts/wagtail-interfaces/"')
        self.assertContains(response, 'id="add-edit-and-remove-images"')
        self.assertNotContains(response, "Page URL:")
        self.assertNotContains(self.client.get(page.url + "markdown/"), "Last updated:")
        self.assertEqual(
            page.last_published_at.date().isoformat(),
            read_pages()["https://guide.wagtail.org" + page.url][0]["last_modified"],
        )
        overview = self.client.get("/en/how-to-guides/find-your-way-around/")
        self.assertContains(overview, 'id="the-dashboard-panels"', count=1)
        self.assertContains(overview, 'href="#the-dashboard-panels-2"')
        self.assertNotContains(response, "guide-media.wagtail.org")
        self.assertFalse(get_image_model().objects.exists())
        self.assertEqual(
            ContentPage.objects.get(slug="page-metadata").get_parent().slug,
            "content-checks",
        )
        for page in Page.objects.all().exclude(pk=Page.get_first_root_node().pk):
            self.assertEqual(self.client.get(page.url).status_code, HTTPStatus.OK)

    def test_build_fixtures_creates_admin_superuser(self):
        call_command("buildfixtures", skip_images=True)
        user = get_user_model().objects.get(username="admin")
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.check_password("changeme"))

    @patch("apps.core.management.commands.buildfixtures.requests.get")
    def test_import_image(self, get):
        sources = read_pages()
        url = "https://guide.wagtail.org/en/how-to-guides/manage-images/"
        tag = sources[url][1].img
        image_url = tag["src"]
        tag["alt"] = 'Select "Images" in the sidebar'
        for _, soup in sources.values():
            for other in soup.select("img"):
                other["src"] = image_url
        data = BytesIO()
        Image.new("RGB", (10, 10)).save(data, format="PNG")
        get.return_value.content = data.getvalue()
        with (
            TemporaryDirectory() as directory,
            self.settings(MEDIA_ROOT=Path(directory)),
            patch(
                "apps.core.management.commands.buildfixtures.read_pages",
                return_value=sources,
            ),
        ):
            call_command("buildfixtures")
            self.assertEqual(get_image_model().objects.count(), 1)
            response = self.client.get("/en/how-to-guides/manage-images/")
            self.assertContains(response, 'src="/media/images/')
            self.assertContains(
                response, 'alt="Select &quot;Images&quot; in the sidebar"'
            )
            self.assertEqual(download_image(image_url), data.getvalue())
            get.assert_called_once()
