from bs4 import BeautifulSoup
from django.test import TestCase

from apps.core.factories import HomePageFactory


class TestCopyButton(TestCase):
    def setUp(self):
        self.home = HomePageFactory()

    def test_links_open_in_the_current_tab_in_both_widgets(self):
        response = self.client.get(self.home.url)
        soup = BeautifulSoup(response.content, "html.parser")
        widgets = soup.select("[data-copy-widget]")

        self.assertEqual(len(widgets), 2)
        for widget in widgets:
            links = widget.select("a")
            self.assertFalse(widget.select("a[target]"))
            self.assertEqual(
                [link.get_text(" ", strip=True) for link in links],
                [
                    "View page Markdown",
                    "View llms.txt",
                    "View llms-full.txt",
                ],
            )
