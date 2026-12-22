from http import HTTPStatus
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase
from wagtail.contrib.redirects.models import Redirect
from wagtail.models import PageViewRestriction

from apps.core.factories import ContentPageFactory, HomePageFactory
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

    def test_unprefixed_paths_can_reach_localized_redirects(self):
        Redirect.add_redirect("/en/former/?q=1", redirect_to="/en/new/")
        for path, destination in (
            ("/old/", "/en/old/"),
            ("/former/?q=1", "/en/former/?q=1"),
        ):
            with self.subTest(path=path):
                self.assertRedirects(
                    self.client.get(path), destination, fetch_redirect_response=False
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
    @classmethod
    def setUpTestData(cls):
        HomePageFactory()

    def test_permanent_redirects_with_and_without_trailing_slashes(self):
        contributing_url = "https://github.com/wagtail/guide/blob/main/CONTRIBUTING.md"
        contributing_markdown = (
            "https://raw.githubusercontent.com/wagtail/guide/main/CONTRIBUTING.md"
        )
        for source, target in (
            ("/latest", "/en/?q=1"),
            ("/content-checks", "/en/reference/content-checks/?q=1"),
            ("/en-latest/about/contributing", contributing_url),
            ("/en-latest/contributing", contributing_url),
            ("/en/about/contributing", contributing_url),
            ("/en/contributing", contributing_url),
            ("/en/about/contributing/markdown", contributing_markdown),
            ("/en/contributing/markdown", contributing_markdown),
            ("/en/how-to", "/en/how-to-guides/?q=1"),
            ("/is/how-to", "/is/how-to-guides/?q=1"),
            (
                "/is/how-to/creating-and-editing-pages",
                "/is/how-to-guides/creating-and-editing-pages/?q=1",
            ),
            ("/en/explanation", "/en/concepts/?q=1"),
            ("/en/tutorials", "/en/getting-started/?q=1"),
            (
                "/en-latest/how-to/creating-and-editing-pages",
                "/en/how-to-guides/manage-pages/?q=1",
            ),
            (
                "/en-latest/reference/browser-issues",
                "/en/reference/browser-compatibility/?q=1",
            ),
            (
                "/en-latest/how-to/configuring-moderation-workflows",
                "/en/how-to-guides/configure-workflows-for-moderation/?q=1",
            ),
            (
                "/en-latest/how-to/finding-your-way-around",
                "/en/how-to-guides/find-your-way-around/?q=1",
            ),
        ):
            for suffix in ("", "/"):
                path = source + suffix
                with self.subTest(path=path):
                    response = self.client.get(f"{path}?q=1")
                    self.assertEqual(response.status_code, HTTPStatus.MOVED_PERMANENTLY)
                    self.assertEqual(response["Location"], target)

    def test_versioned_urls_reach_unversioned_registry_rules(self):
        for language, version, old_path, target in (
            (
                "is",
                "4.1.x",
                "/explanation/page-status/",
                "/is/concepts/page-status/",
            ),
            (
                "is",
                "latest",
                "/explanation/wagtail-interfaces/markdown/",
                "/is/concepts/wagtail-interfaces/markdown/",
            ),
            (
                "en",
                "5.0.x",
                "/reference/wagtail-page-status-definitions/markdown/",
                "/en/concepts/page-status/markdown/",
            ),
            (
                "en",
                "latest",
                "/how-to/managing-documents/",
                "/en/how-to-guides/manage-documents/",
            ),
            (
                "en",
                "6.4.x",
                "/how-to/creating-and-editing-pages/",
                "/en/how-to-guides/manage-pages/",
            ),
            (
                "en",
                "latest",
                "/releases/8.0/",
                "/en/releases/new-in-wagtail-8-0/",
            ),
        ):
            path = f"/{language}-{version}{old_path}"
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertRedirects(
                    response,
                    f"/{language}{old_path}?target_version={version}",
                    fetch_redirect_response=False,
                )
                self.assertRedirects(
                    self.client.get(response["Location"]),
                    f"{target}?target_version={version}",
                    status_code=HTTPStatus.MOVED_PERMANENTLY,
                    fetch_redirect_response=False,
                )

    def test_try_api_preserves_temporary_redirect_and_fragment(self):
        self.assertRedirects(
            self.client.get("/try-api/"),
            "https://guide.wagtail.org/en/about/documentation-formats/#api",
            fetch_redirect_response=False,
        )


class TestLatestReleaseRedirect(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.releases = ContentPageFactory(slug="releases")

    def test_aliases_select_highest_public_release_version(self):
        latest = ContentPageFactory(parent=self.releases, slug="new-in-wagtail-9-10")
        ContentPageFactory(parent=self.releases, slug="new-in-wagtail-9-9")
        ContentPageFactory(parent=self.releases, slug="new-in-wagtail-8-99")
        ContentPageFactory(parent=self.releases, slug="new-in-wagtail-90-0-preview")
        ContentPageFactory(parent=latest, slug="new-in-wagtail-90-0")
        restricted = ContentPageFactory(
            parent=self.releases, slug="new-in-wagtail-11-0"
        )
        PageViewRestriction.objects.create(
            page=restricted, restriction_type=PageViewRestriction.LOGIN
        )
        draft = ContentPageFactory(
            parent=self.releases, slug="new-in-wagtail-10-0", live=False
        )
        Redirect.add_redirect("/en-latest/releases/latest/", redirect_to="/en/")

        for alias in ("/en/releases/latest", "/en-latest/releases/latest"):
            for suffix in ("", "/"):
                with self.subTest(alias=alias, suffix=suffix):
                    self.assertRedirects(
                        self.client.head(
                            f"{alias}{suffix}?q=&q=two",
                            headers={"accept-language": "fr"},
                        ),
                        "/en/releases/new-in-wagtail-9-10/?q=&q=two",
                        fetch_redirect_response=False,
                    )

        draft.save_revision().publish()
        self.assertRedirects(
            self.client.get("/en/releases/latest/"),
            "/en/releases/new-in-wagtail-10-0/",
        )

    def test_no_published_release_falls_back_to_the_index(self):
        self.assertRedirects(
            self.client.get("/en-latest/releases/latest/"), "/en/releases/"
        )
