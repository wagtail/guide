from bs4 import BeautifulSoup
from django.test import TestCase

from apps.core.factories import HomePageFactory


class TestCopyButton(TestCase):
    def setUp(self):
        self.home = HomePageFactory()

    def test_new_tab_links_are_announced_in_both_widgets(self):
        response = self.client.get(self.home.url)
        soup = BeautifulSoup(response.content, "html.parser")
        widgets = soup.select("[data-copy-widget]")

        self.assertEqual(len(widgets), 2)
        for widget in widgets:
            links = widget.select('a[target="_blank"]')
            self.assertEqual(
                [link.get_text(" ", strip=True) for link in links],
                [
                    "View page Markdown (opens in new tab)",
                    "View llms.txt (opens in new tab)",
                    "View llms-full.txt (opens in new tab)",
                ],
            )
