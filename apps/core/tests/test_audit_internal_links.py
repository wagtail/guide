import json
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from wagtail.admin.rich_text.converters.contentstate import ContentstateConverter
from wagtail.models import Page, PageViewRestriction

from apps.core.factories import ContentPageFactory, HomePageFactory, LocaleFactory
from apps.custom_media.factories import DocumentFactory, ImageFactory


class TestAuditInternalLinks(TestCase):
    def setUp(self):
        self.en_locale = LocaleFactory(language_code="en")
        self.home = HomePageFactory(locale=self.en_locale)

    def _run_command(self, **options):
        stdout = StringIO()
        stderr = StringIO()
        call_command("audit_internal_links", stdout=stdout, stderr=stderr, **options)
        return stdout.getvalue(), stderr.getvalue()

    def test_valid_links_and_media_pass(self):
        image = ImageFactory()
        document = DocumentFactory()
        target = ContentPageFactory(
            parent=self.home,
            title="Target page",
            slug="target-page",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": '<h2 id="details">Details</h2><p>Content.</p>',
                    }
                ]
            ),
        )
        source = ContentPageFactory(
            parent=self.home,
            title="Source page",
            slug="source-page",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            '<h2 id="intro">Intro</h2>'
                            f'<p><a linktype="page" id="{target.id}">Page link</a></p>'
                            f'<p><a linktype="document" id="{document.id}">Doc</a></p>'
                            f'<p><a href="{document.url}">Direct doc</a></p>'
                            f'<embed embedtype="image" id="{image.id}" '
                            'format="fullwidth" alt="Pic"/>'
                            '<p><a href="/en/target-page/#details">With anchor</a></p>'
                            '<p><a href="#intro">Self anchor</a></p>'
                            '<p><a href="#main-content">Skip link</a></p>'
                            '<p><a href="../target-page/">Relative</a></p>'
                            '<p><a href="/llms.txt">LLMs txt</a></p>'
                            '<p><a href="https://docs.wagtail.org/">External</a></p>'
                            '<p><a href="mailto:test@example.com">Email</a></p>'
                        ),
                    },
                    {
                        "type": "text_annotated",
                        "value": {
                            "version": "7.4",
                            "change_type": "added",
                            "content": '<p><a href="/en/target-page/">Annotated</a></p>',
                        },
                    },
                    {
                        "type": "alert",
                        "value": {
                            "alert_type": "Note",
                            "alert_body": '<p><a href="/en/target-page/">Alert</a></p>',
                        },
                    },
                ]
            ),
        )
        self.home.introduction = (
            f'<p>Welcome! <a href="{source.url}">Start here</a></p>'
        )
        self.home.sections = json.dumps(
            [
                {
                    "type": "section_grid",
                    "value": [
                        {
                            "section": "tutorial",
                            "title": "Source",
                            "text": "Read source.",
                            "page": source.id,
                        }
                    ],
                }
            ]
        )
        self.home.save_revision().publish()

        stdout, stderr = self._run_command(fail_on_broken=True)
        self.assertIn("No broken internal links found.", stdout)
        self.assertEqual(stderr, "")

    def test_catches_broken_content_page_path_from_issue_514(self):
        how_to = ContentPageFactory(
            parent=self.home, title="How-to guides", slug="how-to-guides"
        )
        concepts = ContentPageFactory(
            parent=self.home, title="Concepts", slug="concepts"
        )
        ContentPageFactory(parent=concepts, title="Page status", slug="page-status")
        ContentPageFactory(
            parent=how_to,
            title="Find your way around",
            slug="find-your-way-around",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            '<p>See the <a href="/en/reference/page-status-definitions/">'
                            "current status of the page</a> and "
                            '<a href="/en/concepts/page-status/">valid status</a>.</p>'
                        ),
                    }
                ]
            ),
        )

        stdout, stderr = self._run_command()
        self.assertIn("Found 1 broken link(s)/reference(s):", stderr)
        self.assertIn("/en/reference/page-status-definitions/", stderr)
        self.assertNotIn("/en/concepts/page-status/", stderr)

        with self.assertRaises(CommandError):
            self._run_command(fail_on_broken=True)

    def test_catches_broken_french_homepage_link_from_issue_514(self):
        ContentPageFactory(
            parent=self.home, title="How-to guides", slug="how-to-guides"
        )
        fr_locale = LocaleFactory(language_code="fr")
        fr_home = self.home.copy_for_translation(fr_locale)
        fr_home.introduction = (
            '<p>Consultez nos <a href="/fr/how-to-guides/">guides pratiques</a>.</p>'
        )
        fr_home.save_revision().publish()

        _, stderr = self._run_command()
        self.assertIn("Found 1 broken link(s)/reference(s):", stderr)
        self.assertIn("[fr] /fr/ (introduction): /fr/how-to-guides/", stderr)

        with self.assertRaises(CommandError):
            self._run_command(fail_on_broken=True)

    def test_catches_broken_links_in_annotated_text_and_alert_blocks(self):
        ContentPageFactory(
            parent=self.home,
            title="Blocks page",
            slug="blocks-page",
            body=json.dumps(
                [
                    {
                        "type": "text_annotated",
                        "value": {
                            "version": "8.0",
                            "change_type": "changed",
                            "content": '<p><a href="/en/missing-annotated/">Missing</a></p>',
                        },
                    },
                    {
                        "type": "alert",
                        "value": {
                            "alert_type": "Warning",
                            "alert_body": '<p><a href="/en/missing-alert/">Missing</a></p>',
                        },
                    },
                ]
            ),
        )

        _, stderr = self._run_command()
        self.assertIn("Found 2 broken link(s)/reference(s):", stderr)
        self.assertIn("body[0] (text_annotated)", stderr)
        self.assertIn("/en/missing-annotated/", stderr)
        self.assertIn("body[1] (alert)", stderr)
        self.assertIn("/en/missing-alert/", stderr)

    def test_catches_relative_broken_and_valid_links(self):
        section = ContentPageFactory(parent=self.home, title="How-to", slug="how-to")
        ContentPageFactory(parent=section, title="Sibling", slug="sibling")
        ContentPageFactory(
            parent=section,
            title="Guide",
            slug="guide",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            '<p><a href="../sibling/">Valid sibling</a></p>'
                            '<p><a href="../nonexistent/">Broken relative</a></p>'
                            '<p><a href="missing-child/">Broken child</a></p>'
                        ),
                    }
                ]
            ),
        )

        _, stderr = self._run_command()
        self.assertIn("Found 2 broken link(s)/reference(s):", stderr)
        self.assertIn("../nonexistent/", stderr)
        self.assertIn("missing-child/", stderr)
        self.assertNotIn("../sibling/", stderr)

    def test_catches_same_site_absolute_url_and_ignores_external_urls(self):
        site = self.home.get_site()
        ContentPageFactory(
            parent=self.home,
            title="Absolute URLs",
            slug="absolute-urls",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            f'<p><a href="http://{site.hostname}:{site.port}/en/missing-internal/">'
                            "Broken same site</a></p>"
                            '<p><a href="https://example.org/does-not-exist/">External</a></p>'
                        ),
                    }
                ]
            ),
        )

        _, stderr = self._run_command()
        self.assertIn("Found 1 broken link(s)/reference(s):", stderr)
        self.assertIn("missing-internal/", stderr)
        self.assertNotIn("example.org", stderr)

    def test_catches_unpublished_private_and_unroutable_page_links(self):
        draft_page = ContentPageFactory(
            parent=self.home, title="Draft", slug="draft", live=False
        )
        private_page = ContentPageFactory(
            parent=self.home, title="Private", slug="private"
        )
        PageViewRestriction.objects.create(
            page=private_page, restriction_type=PageViewRestriction.LOGIN
        )
        unroutable_page = ContentPageFactory(
            parent=self.home, title="Detached", slug="detached"
        )
        unroutable_page.move(Page.get_first_root_node(), pos="last-child")

        draft_parent = ContentPageFactory(
            parent=self.home, title="Draft parent", slug="draft-parent", live=False
        )
        live_under_draft = ContentPageFactory(
            parent=draft_parent, title="Hidden child", slug="hidden-child", live=True
        )

        ContentPageFactory(
            parent=self.home,
            title="Checker",
            slug="checker",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            f'<p><a linktype="page" id="{draft_page.id}">Draft</a></p>'
                            f'<p><a linktype="page" id="{private_page.id}">Private</a></p>'
                            f'<p><a linktype="page" id="{unroutable_page.id}">Detached</a></p>'
                            f'<p><a linktype="page" id="{live_under_draft.id}">Hidden</a></p>'
                            '<p><a linktype="page" id="999999">Missing ID</a></p>'
                            '<p><a href="/en/draft/">Draft path</a></p>'
                            '<p><a href="/en/private/">Private path</a></p>'
                        ),
                    }
                ]
            ),
        )

        _, stderr = self._run_command()
        self.assertIn("Found 7 broken link(s)/reference(s):", stderr)
        self.assertIn("is not live", stderr)
        self.assertIn("is not publicly accessible", stderr)
        self.assertIn("has no routable URL", stderr)
        self.assertIn("has an unpublished ancestor", stderr)
        self.assertIn("Page 999999 does not exist", stderr)

    def test_catches_broken_homepage_section_page_chooser(self):
        draft_section = ContentPageFactory(
            parent=self.home, title="Draft section", slug="draft-section", live=False
        )
        self.home.sections = json.dumps(
            [
                {
                    "type": "section_grid",
                    "value": [
                        {
                            "section": "tutorial",
                            "title": "Tutorial",
                            "text": "Draft section.",
                            "page": draft_section.id,
                        }
                    ],
                }
            ]
        )
        self.home.save_revision().publish()

        _, stderr = self._run_command()
        self.assertIn("Found 1 broken link(s)/reference(s):", stderr)
        self.assertIn("sections[0].section_grid[0].page", stderr)
        self.assertIn("is not live", stderr)

    def test_validates_anchor_fragments_including_anchor_block_converter(self):
        # Exercise AnchorBlockConverter with subelements (issue #201 / PR #225).
        converter = ContentstateConverter(features=["h2", "code"])
        converted_heading = converter.to_database_format(
            converter.from_database_format("<h2><code>Copying</code> pages</h2>")
        )
        target = ContentPageFactory(
            parent=self.home,
            title="Copying and aliasing pages",
            slug="copying-and-aliasing-pages",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            f"{converted_heading}"
                            '<h2 id="original-english-id">Titre traduit</h2>'
                        ),
                    }
                ]
            ),
        )
        ContentPageFactory(
            parent=self.home,
            title="Anchor links",
            slug="anchor-links",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            '<h2 id="local-section">Local section</h2>'
                            '<p><a href="#local-section">Valid self</a></p>'
                            '<p><a href="#missing-self">Broken self</a></p>'
                            f'<p><a href="{target.url}#copying-pages">Valid converted</a></p>'
                            f'<p><a href="{target.url}#original-english-id">Valid preserved</a></p>'
                            f'<p><a href="{target.url}#titre-traduit">Broken translated</a></p>'
                        ),
                    }
                ]
            ),
        )

        _, stderr = self._run_command()
        self.assertIn("Found 2 broken link(s)/reference(s):", stderr)
        self.assertIn("#missing-self", stderr)
        self.assertIn("#titre-traduit", stderr)
        self.assertNotIn("#local-section", stderr)
        self.assertNotIn("#copying-pages", stderr)
        self.assertNotIn("#original-english-id", stderr)

    def test_validates_image_and_document_references(self):
        ContentPageFactory(
            parent=self.home,
            title="Media page",
            slug="media-page",
            body=json.dumps(
                [
                    {
                        "type": "text",
                        "value": (
                            '<embed embedtype="image" id="999999" '
                            'format="fullwidth" alt="Missing"/>'
                            '<p><a linktype="document" id="888888">Missing doc</a></p>'
                            '<p><a href="/documents/777777/missing.pdf">Missing doc url</a></p>'
                        ),
                    }
                ]
            ),
        )

        _, stderr = self._run_command()
        self.assertIn("Found 3 broken link(s)/reference(s):", stderr)
        self.assertIn("Image 999999 does not exist", stderr)
        self.assertIn("Document 888888 does not exist", stderr)
        self.assertIn("Document 777777 does not exist", stderr)

    def test_locale_filter_scopes_audited_pages(self):
        ContentPageFactory(
            parent=self.home,
            title="Broken EN",
            slug="broken-en",
            body=json.dumps(
                [{"type": "text", "value": '<p><a href="/en/broken/">Broken</a></p>'}]
            ),
        )
        fr_locale = LocaleFactory(language_code="fr")
        fr_home = self.home.copy_for_translation(fr_locale)
        fr_home.introduction = '<p><a href="/fr/ok/">Valid</a></p>'
        fr_home.save_revision().publish()
        ContentPageFactory(
            parent=fr_home,
            locale=fr_locale,
            title="OK FR",
            slug="ok",
        )

        stdout, stderr = self._run_command(locale="fr", fail_on_broken=True)
        self.assertIn("Audited 2 page(s)", stdout)
        self.assertIn("No broken internal links found.", stdout)
        self.assertEqual(stderr, "")

        with self.assertRaises(CommandError):
            self._run_command(locale="en", fail_on_broken=True)

    def test_invalid_locale_raises_command_error(self):
        with self.assertRaises(CommandError):
            self._run_command(locale="zz")

    def test_ignores_draft_and_restricted_source_pages(self):
        ContentPageFactory(
            parent=self.home,
            title="Draft source",
            slug="draft-source",
            live=False,
            body=json.dumps(
                [{"type": "text", "value": '<p><a href="/en/broken/">Broken</a></p>'}]
            ),
        )
        private_source = ContentPageFactory(
            parent=self.home,
            title="Private source",
            slug="private-source",
            body=json.dumps(
                [{"type": "text", "value": '<p><a href="/en/broken/">Broken</a></p>'}]
            ),
        )
        PageViewRestriction.objects.create(
            page=private_source, restriction_type=PageViewRestriction.LOGIN
        )

        stdout, stderr = self._run_command(fail_on_broken=True)
        self.assertIn("No broken internal links found.", stdout)
        self.assertEqual(stderr, "")
