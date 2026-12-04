from dataclasses import dataclass
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.http import Http404
from django.template import Context, Template
from django.test import RequestFactory
from django.urls import Resolver404, resolve
from django.utils import translation
from wagtail.documents import get_document_model
from wagtail.images import get_image_model
from wagtail.models import Locale, Page, Site

from apps.core.models import ContentPage, HomePage

IGNORED_SCHEMES = {"mailto", "tel", "javascript", "data", "sms"}
TEMPLATE_LANDMARK_IDS = frozenset({"main-content"})


@dataclass(frozen=True)
class BrokenLink:
    source_page: Page
    location: str
    target: str
    reason: str

    def format_line(self):
        source_url = self.source_page.url or f"(page id={self.source_page.pk})"
        return (
            f"[{self.source_page.locale.language_code}] "
            f"{source_url} ({self.location}): {self.target} -> {self.reason}"
        )


class Command(BaseCommand):
    help = (
        "Audit internal links, anchor fragments, and Wagtail media references "
        "across live, public pages."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--locale",
            help="Only audit pages in the given locale language code (e.g. en, fr).",
        )
        parser.add_argument(
            "--fail-on-broken",
            action="store_true",
            help="Exit with a non-zero status code when broken links are found.",
        )

    def handle(self, *args, **options):
        locale_code = options.get("locale")
        fail_on_broken = options.get("fail_on_broken", False)

        if (
            locale_code is not None
            and not Locale.objects.filter(language_code=locale_code).exists()
        ):
            available = ", ".join(
                Locale.objects.order_by("language_code").values_list(
                    "language_code", flat=True
                )
            )
            raise CommandError(
                f"Unknown locale {locale_code!r}. Available: {available}."
            )

        auditor = InternalLinkAuditor(locale_code=locale_code)
        issues = auditor.audit()

        self.stdout.write(
            f"Audited {auditor.pages_checked} page(s) and "
            f"{auditor.references_checked} reference(s)."
        )

        if issues:
            self.stderr.write(f"Found {len(issues)} broken link(s)/reference(s):")
            for issue in issues:
                self.stderr.write(f"  - {issue.format_line()}")
            if fail_on_broken:
                raise CommandError(
                    f"Found {len(issues)} broken internal link(s) or reference(s)."
                )
        else:
            self.stdout.write(self.style.SUCCESS("No broken internal links found."))


class InternalLinkAuditor:
    """Walks live public pages and validates internal links, anchors, and media."""

    def __init__(self, locale_code=None):
        self.locale_code = locale_code
        self.pages_checked = 0
        self.references_checked = 0
        self.issues: list[BrokenLink] = []

        self.image_model = get_image_model()
        self.document_model = get_document_model()
        self.default_site = (
            Site.objects.filter(is_default_site=True)
            .select_related("root_page")
            .first()
            or Site.objects.select_related("root_page").first()
        )
        self.site_hostnames = {
            hostname.lower()
            for hostname in Site.objects.values_list("hostname", flat=True)
            if hostname
        }
        self._public_page_ids = set(
            Page.objects.live().public().values_list("pk", flat=True)
        )
        self._anchor_cache: dict[int, set[str]] = {}
        self._request_factory = RequestFactory()

    def audit(self) -> list[BrokenLink]:
        home_pages = (
            HomePage.objects.live().public().select_related("locale").order_by("path")
        )
        content_pages = (
            ContentPage.objects.live()
            .public()
            .select_related("locale")
            .order_by("path")
        )

        if self.locale_code is not None:
            home_pages = home_pages.filter(locale__language_code=self.locale_code)
            content_pages = content_pages.filter(locale__language_code=self.locale_code)

        for page in home_pages:
            self.pages_checked += 1
            self._audit_home_page(page)

        for page in content_pages:
            self.pages_checked += 1
            self._audit_content_page(page)

        return self.issues

    def _record_issue(self, source_page, location, target, reason):
        self.issues.append(
            BrokenLink(
                source_page=source_page,
                location=location,
                target=str(target),
                reason=reason,
            )
        )

    def _audit_home_page(self, page: HomePage):
        if page.introduction:
            self._audit_richtext(page, "introduction", page.introduction)

        for block_idx, block in enumerate(page.sections):
            if block.block_type != "section_grid":
                continue
            for item_idx, section in enumerate(block.value):
                self.references_checked += 1
                location = f"sections[{block_idx}].section_grid[{item_idx}].page"
                target_page = section.get("page")
                if target_page is None:
                    self._record_issue(
                        page, location, "(empty)", "Section target page is missing"
                    )
                    continue
                self._validate_page_object(
                    page, location, f"page:{target_page.pk}", target_page
                )

    def _audit_content_page(self, page: ContentPage):
        for idx, block in enumerate(page.body):
            location = f"body[{idx}] ({block.block_type})"
            if block.block_type == "text":
                html = self._richtext_source(block.value)
            elif block.block_type == "text_annotated":
                html = self._richtext_source(block.value.get("content"))
            elif block.block_type == "alert":
                html = self._richtext_source(block.value.get("alert_body"))
            else:
                continue

            if html:
                self._audit_richtext(page, location, html)

    @staticmethod
    def _richtext_source(value) -> str:
        if value is None:
            return ""
        return getattr(value, "source", value) or ""

    def _audit_richtext(self, source_page: Page, location: str, html: str):
        soup = BeautifulSoup(html, "html.parser")

        for tag in soup.find_all("a"):
            linktype = tag.get("linktype")
            if linktype == "page":
                self._audit_page_link_tag(source_page, location, tag)
            elif linktype == "document":
                self._audit_document_id(
                    source_page, location, tag.get("id"), f"document:{tag.get('id')}"
                )
            elif linktype in ("email", "phone"):
                continue
            else:
                self._audit_href_link(source_page, location, tag.get("href"))

        for embed in soup.find_all("embed"):
            embedtype = embed.get("embedtype")
            obj_id = embed.get("id")
            if embedtype == "image":
                self._audit_image_id(source_page, location, obj_id)
            elif embedtype == "document":
                self._audit_document_id(
                    source_page, location, obj_id, f"document:{obj_id}"
                )

    def _audit_page_link_tag(self, source_page: Page, location: str, tag):
        self.references_checked += 1
        raw_id = tag.get("id")
        target_label = f"page:{raw_id}"
        page_id = self._parse_int(raw_id)
        if page_id is None:
            self._record_issue(source_page, location, target_label, "Invalid page ID")
            return

        page = Page.objects.filter(pk=page_id).first()
        if page is None:
            self._record_issue(
                source_page, location, target_label, f"Page {page_id} does not exist"
            )
            return

        with translation.override(source_page.locale.language_code):
            localized_page = page.localized.specific

        if not self._validate_page_object(
            source_page, location, target_label, localized_page
        ):
            return

        href = (tag.get("href") or "").strip()
        if href:
            fragment = unquote(urlsplit(href).fragment)
            if fragment:
                self._validate_anchor(
                    source_page,
                    location,
                    f"{target_label}#{fragment}",
                    localized_page,
                    fragment,
                )

    def _audit_document_id(
        self, source_page: Page, location: str, raw_id, target_label: str
    ):
        self.references_checked += 1
        doc_id = self._parse_int(raw_id)
        if doc_id is None:
            self._record_issue(
                source_page, location, target_label, "Invalid document ID"
            )
            return

        if not self.document_model.objects.filter(pk=doc_id).exists():
            self._record_issue(
                source_page,
                location,
                target_label,
                f"Document {doc_id} does not exist",
            )

    def _audit_image_id(self, source_page: Page, location: str, raw_id):
        self.references_checked += 1
        target_label = f"image:{raw_id}"
        image_id = self._parse_int(raw_id)
        if image_id is None:
            self._record_issue(source_page, location, target_label, "Invalid image ID")
            return

        if not self.image_model.objects.filter(pk=image_id).exists():
            self._record_issue(
                source_page,
                location,
                target_label,
                f"Image {image_id} does not exist",
            )

    def _audit_href_link(self, source_page: Page, location: str, raw_href):
        href = (raw_href or "").strip()
        if not href:
            return

        parts = urlsplit(href)
        if parts.scheme and parts.scheme.lower() in IGNORED_SCHEMES:
            return
        if parts.scheme and parts.scheme.lower() not in ("http", "https"):
            return
        if parts.netloc:
            hostname = (parts.hostname or "").lower()
            if hostname not in self.site_hostnames:
                return

        self.references_checked += 1

        if href.startswith("#"):
            fragment = unquote(parts.fragment)
            if fragment:
                self._validate_anchor(
                    source_page, location, href, source_page, fragment
                )
            return

        base_url = source_page.url or f"/{source_page.locale.language_code}/"
        resolved_href = urljoin(base_url, href)
        resolved = urlsplit(resolved_href)
        path = resolved.path or "/"
        fragment = unquote(resolved.fragment)

        django_match = self._resolve_django_url(path)
        if django_match is not None and django_match.url_name != "wagtail_serve":
            if django_match.url_name == "wagtaildocs_serve":
                doc_id = django_match.kwargs.get("document_id") or (
                    django_match.args[0] if django_match.args else None
                )
                doc_id_int = self._parse_int(doc_id)
                if (
                    doc_id_int is None
                    or not self.document_model.objects.filter(pk=doc_id_int).exists()
                ):
                    self._record_issue(
                        source_page,
                        location,
                        href,
                        f"Document {doc_id} does not exist",
                    )
            return

        target_page = self._resolve_wagtail_page(source_page, path)
        if target_page is None:
            self._record_issue(source_page, location, href, "Page not found (404)")
            return

        if not self._validate_page_object(source_page, location, href, target_page):
            return

        if fragment:
            self._validate_anchor(source_page, location, href, target_page, fragment)

    def _resolve_django_url(self, path: str):
        for candidate in (path, f"{path}/") if not path.endswith("/") else (path,):
            try:
                return resolve(candidate)
            except Resolver404:
                continue
        return None

    def _resolve_wagtail_page(self, source_page: Page, path: str) -> Page | None:
        site = source_page.get_site() or self.default_site
        if site is None:
            return None

        language_code = (
            translation.get_language_from_path(path) or settings.LANGUAGE_CODE
        )
        if path == f"/{language_code}":
            page_path = "/"
        elif path.startswith(f"/{language_code}/"):
            page_path = path.removeprefix(f"/{language_code}")
        else:
            page_path = path

        components = [component for component in page_path.split("/") if component]
        request = self._request_factory.get(path, HTTP_HOST=site.hostname)
        request.site = site

        with translation.override(language_code):
            root_page = site.root_page.localized.specific
            try:
                result = Page.route(root_page, request, components)
            except Http404:
                return None

        return result.page.specific

    def _validate_page_object(
        self, source_page: Page, location: str, target_label: str, target_page: Page
    ) -> bool:
        if target_page.pk not in self._public_page_ids:
            if not target_page.live:
                reason = f"Target page '{target_page.title}' is not live"
            else:
                reason = f"Target page '{target_page.title}' is not publicly accessible"
            self._record_issue(source_page, location, target_label, reason)
            return False

        if target_page.get_ancestors().filter(depth__gt=1, live=False).exists():
            self._record_issue(
                source_page,
                location,
                target_label,
                f"Target page '{target_page.title}' has an unpublished ancestor",
            )
            return False

        if target_page.url is None:
            self._record_issue(
                source_page,
                location,
                target_label,
                f"Target page '{target_page.title}' has no routable URL",
            )
            return False

        return True

    def _validate_anchor(
        self,
        source_page: Page,
        location: str,
        target_label: str,
        target_page: Page,
        fragment: str,
    ):
        anchor_ids = self._get_page_anchor_ids(target_page)
        if fragment not in anchor_ids:
            self._record_issue(
                source_page,
                location,
                target_label,
                f"Anchor '#{fragment}' not found on page '{target_page.title}'",
            )

    def _get_page_anchor_ids(self, page: Page) -> set[str]:
        if page.pk in self._anchor_cache:
            return self._anchor_cache[page.pk]

        page = page.specific
        rendered_html = ""
        if isinstance(page, ContentPage):
            template = Template("{% load wagtailcore_tags %}{% include_block body %}")
            rendered_html = template.render(Context({"body": page.body}))
        elif isinstance(page, HomePage):
            template = Template(
                "{% load wagtailcore_tags %}"
                "{{ introduction|richtext }}"
                "{% include_block sections %}"
            )
            rendered_html = template.render(
                Context(
                    {
                        "introduction": page.introduction,
                        "sections": page.sections,
                    }
                )
            )

        soup = BeautifulSoup(rendered_html, "html.parser")
        anchor_ids = {
            element["id"] for element in soup.find_all(id=True) if element["id"]
        }
        anchor_ids.update(TEMPLATE_LANDMARK_IDS)
        self._anchor_cache[page.pk] = anchor_ids
        return anchor_ids

    @staticmethod
    def _parse_int(value) -> int | None:
        try:
            return int(value)
        except TypeError, ValueError:
            return None
