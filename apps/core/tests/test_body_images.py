from bs4 import BeautifulSoup
from django.test import TestCase

from apps.core.factories import ContentPageFactory, HomePageFactory
from apps.custom_media.factories import ImageFactory


class TestBodyImages(TestCase):
    def test_content_images_after_the_first_are_lazy_loaded(self):
        home = HomePageFactory()
        first = ImageFactory(title="First screenshot")
        second = ImageFactory(title="Second screenshot")
        page = ContentPageFactory(
            parent=home,
            body=[
                (
                    "text",
                    f'<embed embedtype="image" id="{first.pk}" format="fullwidth" '
                    'alt="Editor &amp; preview"/>',
                ),
                (
                    "text_annotated",
                    {
                        "content": (
                            f'<embed embedtype="image" id="{second.pk}" '
                            'format="left" alt=""/>'
                        ),
                        "version": "7.4",
                        "change_type": "added",
                    },
                ),
            ],
        )

        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        soup = BeautifulSoup(response.content, "html.parser")
        first_img, second_img = soup.select(".streamfield img")
        self.assertEqual(first_img["loading"], "eager")
        self.assertEqual(first_img["alt"], "Editor & preview")
        self.assertEqual(first_img["src"], first.get_rendition("width-900").url)
        self.assertEqual(second_img["loading"], "lazy")
        self.assertEqual(second_img["alt"], "")
        self.assertEqual(second_img["src"], second.get_rendition("width-500").url)
        self.assertEqual((second_img["width"], second_img["height"]), ("300", "300"))

        markdown = self.client.get(f"{page.url}markdown/")
        self.assertContains(markdown, f"[Editor & preview]({page.get_site().root_url}")

    def test_first_homepage_introduction_image_is_eager(self):
        image = ImageFactory()
        home = HomePageFactory()
        home.introduction = (
            f'<embed embedtype="image" id="{image.pk}" format="fullwidth" alt=""/>'
        )
        home.save()

        response = self.client.get(home.url)
        self.assertEqual(response.status_code, 200)
        soup = BeautifulSoup(response.content, "html.parser")
        self.assertEqual(soup.select_one(".introduction img")["loading"], "eager")
