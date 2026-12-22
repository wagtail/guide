from http import HTTPStatus
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase
from wagtail.contrib.redirects.models import Redirect

from apps.core.factories import HomePageFactory
from apps.core.redirects import build_redirect_lookup


class TestRedirectRules(SimpleTestCase):
    def test_inline_diff_inserts_or_removes_a_segment(self):
        self.assertEqual(
            build_redirect_lookup(
                ["/en/{latest/ → }search/"], ["/en/{ → reference/}pages/"]
            ),
            {
                "/en/latest/search": ("/en/search/", True),
                "/en/pages": ("/en/reference/pages/", False),
            },
        )

    def test_duplicate_sources_across_status_codes(self):
        with self.assertRaisesRegex(ValueError, "Duplicate redirect source"):
            build_redirect_lookup(["/old/ → /new/"], ["/{old → other}"])

    def test_chains_and_loops(self):
        for rules in (
            ["/a/ → /b/#section", "/b → /c/"],
            ["/a/ → /b/", "/b/ → /a/"],
            ["/a/ → /a?q=1"],
        ):
            with (
                self.subTest(rules=rules),
                self.assertRaisesRegex(ValueError, "Redirect chain or loop"),
            ):
                build_redirect_lookup(rules, [])

    def test_invalid_rules(self):
        for rule in (
            "/missing-arrow/",
            "/{old → new}/{a → b}/",
            "/old/ → //example.com/new/",
            "/old/ → ftp://example.com/new/",
            "/old/ → https:/missing-host/",
            "/old/?q=1 → /new/",
        ):
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                build_redirect_lookup([rule], [])


class TestCodeRedirectMiddleware(TestCase):
    def setUp(self):
        HomePageFactory()
        lookup = build_redirect_lookup(
            ["/en/{old/ → new/#section}", "/en/latest/old/ → /en/new/"],
            ["/en/temporary/ → /en/new/?source=temporary", "/en/ → /en/new/"],
        )
        self.enterContext(patch("apps.core.redirects.REDIRECT_LOOKUP", lookup))

    def test_permanent_redirect_takes_precedence_over_wagtail(self):
        Redirect.add_redirect("/en/old/", redirect_to="/en/other/")
        response = self.client.get("/en/old/?q=&q=two")
        self.assertRedirects(
            response,
            "/en/new/?q=&q=two#section",
            status_code=HTTPStatus.MOVED_PERMANENTLY,
            fetch_redirect_response=False,
        )

    def test_temporary_redirect_on_head_uses_explicit_query(self):
        response = self.client.head("/en/temporary?q=ignored")
        self.assertRedirects(
            response, "/en/new/?source=temporary", fetch_redirect_response=False
        )

    def test_exact_rule_takes_precedence_over_version_pattern(self):
        response = self.client.get("/en/latest/old")
        self.assertRedirects(
            response,
            "/en/new/",
            status_code=HTTPStatus.MOVED_PERMANENTLY,
            fetch_redirect_response=False,
        )

    def test_live_pages_and_post_requests_pass_through(self):
        self.assertEqual(self.client.head("/en/").status_code, HTTPStatus.OK)
        self.assertEqual(self.client.post("/en/old/").status_code, HTTPStatus.NOT_FOUND)


class TestLegacyRedirects(TestCase):
    def test_permanent_redirects_with_and_without_trailing_slashes(self):
        HomePageFactory()
        contributing_url = "https://github.com/wagtail/guide/blob/main/CONTRIBUTING.md"
        for source, target in (
            ("/latest", "/en/?q=1"),
            ("/en-latest/about/contributing", contributing_url),
            ("/en/contributing", contributing_url),
        ):
            for suffix in ("", "/"):
                path = source + suffix
                with self.subTest(path=path):
                    response = self.client.get(f"{path}?q=1")
                    self.assertEqual(response.status_code, HTTPStatus.MOVED_PERMANENTLY)
                    self.assertEqual(response["Location"], target)
