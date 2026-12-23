import re
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from html import escape
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

import requests
import yaml
from bs4 import BeautifulSoup
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify
from markdown_it import MarkdownIt
from PIL import Image
from wagtail.documents import get_document_model
from wagtail.images import get_image_model
from wagtail.models import Collection, Locale, Page
from wagtail.rich_text import RichText

from apps.core.factories import ContentPageFactory, HomePageFactory

GUIDE = "https://guide.wagtail.org/en/"
MEDIA = "https://guide-media.wagtail.org/images/"
SECTION_ICONS = {
    "getting-started": "tutorial",
    "how-to-guides": "how-to",
    "concepts": "explanation",
    "reference": "reference",
}


def read_pages():
    # The index lists parents before children, in navigation order.
    directory = settings.BASE_DIR / "content" / "en"
    index = (directory / "llms.txt").read_text()
    markdown = MarkdownIt(options_update={"html": False})
    pages = {}
    for path in re.findall(re.escape(GUIDE) + r"((?:[\w-]+/)*)markdown/\)", index):
        source = directory / f"{path.rstrip('/') or 'markdown'}.md"
        _, metadata, content = source.read_text().split("---", 2)
        # Discard the exported Page URL and H1, which the site generates.
        _, body = re.split(r"^# .*?$", content, maxsplit=1, flags=re.MULTILINE)
        pages[GUIDE + path] = (
            yaml.safe_load(metadata),
            BeautifulSoup(markdown.render(body), "html.parser"),
        )
    if GUIDE not in pages:
        raise CommandError("Missing homepage in content/en/llms.txt")
    return pages


def download_image(url):
    filename = Path(urlsplit(url).path).name
    cache = settings.MEDIA_ROOT / "fixture-downloads" / filename
    try:
        if cache.exists():
            return cache.read_bytes()
        response = requests.get(url, timeout=10, allow_redirects=False)
        response.raise_for_status()
        data = response.content
        with Image.open(BytesIO(data)) as image:
            image.verify()
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
        return data
    except requests.RequestException, OSError, ValueError, SyntaxError:
        return None


def rich_text(soup, pages, images):
    anchors = set()
    for heading in soup.select("h2,h3,h4,h5,h6"):
        base = slugify(heading.get_text(), allow_unicode=True) or "section"
        anchor = base
        suffix = 2
        while anchor in anchors:
            anchor = f"{base}-{suffix}"
            suffix += 1
        anchors.add(anchor)
        heading["id"] = anchor
    for link in soup.select("a[href]"):
        url = link["href"]
        if url in pages:
            link.attrs = {"linktype": "page", "id": str(pages[url].pk)}
        elif url.startswith(GUIDE):
            link["href"] = url.removeprefix("https://guide.wagtail.org")
    for tag in soup.select("img"):
        alt = tag.get("alt", "")
        image = images.get(tag["src"])
        if image is None:
            tag.replace_with(alt)
            continue
        embed = soup.new_tag(
            "embed",
            attrs={
                "embedtype": "image",
                "id": str(image.pk),
                "format": "fullwidth",
                "alt": alt,
            },
        )
        if tag.parent.name == "p" and len(tag.parent.contents) == 1:
            tag.parent.replace_with(embed)
        else:
            tag.replace_with(embed)
    # Wagtail only recognises double-quoted attributes, even for alt text
    # containing double quotes. Beautiful Soup otherwise switches to single quotes.
    return RichText(
        soup.decode(
            formatter=lambda text: escape(text, quote=False).replace('"', "&quot;")
        )
    )


class Command(BaseCommand):
    help = "Rebuild development fixtures from content/en"

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-images",
            action="store_true",
            help="Use alt text instead of downloading images",
        )

    @staticmethod
    def cleanup_existing_data():
        Page.objects.exclude(path="0001").delete()
        Collection.objects.exclude(id=Collection.get_first_root_node().id).delete()
        get_image_model().objects.all().delete()
        get_document_model().objects.all().delete()

    def create_pages(self, sources, images):
        locale, _ = Locale.objects.get_or_create(language_code=settings.LANGUAGE_CODE)
        home = HomePageFactory(locale=locale)
        # Keep snapshot dates for the byline, sitemap, JSON-LD and Markdown.
        dates = {
            url: datetime.fromisoformat(meta["last_modified"]).replace(tzinfo=UTC)
            for url, (meta, _) in sources.items()
            if meta.get("last_modified")
        }
        metadata, soup = sources.pop(GUIDE)
        home.title = metadata["title"]
        home.search_description = metadata["description"]
        home.introduction = str(soup.p)
        home.save()
        # Allocate IDs first so forward references become editable page links.
        pages = {GUIDE: home}
        for url, (metadata, _) in sources.items():
            parent, slug = url.rstrip("/").rsplit("/", 1)
            pages[url] = ContentPageFactory(
                parent=pages[parent + "/"],
                slug=slug,
                title=metadata["title"],
                search_description=metadata["description"],
                body=[],
            )
        for url, (_, body) in sources.items():
            page = pages[url]
            page.body = [("text", rich_text(body, pages, images))]
            page.save_revision().publish()

        # A translated landing page and one section exercise both direct
        # translations and the language selector's fallback to the homepage.
        for code, title, intro, section_title, description in [
            (
                "fr",
                "Guide d’utilisation de Wagtail",
                "Ce guide vous aide à créer, modérer et gérer du contenu dans Wagtail.",
                "Premiers pas",
                "Découvrez les concepts de Wagtail grâce à nos tutoriels pas à pas.",
            ),
            (
                "pt-br",
                "Guia do usuário do Wagtail",
                "Este guia ajuda você a criar, moderar e gerenciar conteúdo no Wagtail.",
                "Primeiros passos",
                "Aprenda os conceitos do Wagtail com nossos tutoriais passo a passo.",
            ),
            (
                "ar",
                "دليل مستخدم Wagtail",
                "يساعدك هذا الدليل على إنشاء المحتوى ومراجعته وإدارته في Wagtail.",
                "الخطوات الأولى",
                "تعرّف على مفاهيم Wagtail من خلال دروسنا خطوة بخطوة.",
            ),
            (
                "de",
                "Wagtail-Handbuch",
                "Dieses Handbuch hilft Ihnen, Inhalte in Wagtail zu erstellen, zu prüfen und zu verwalten.",
                "Erste Schritte",
                "Lernen Sie die Grundlagen von Wagtail Schritt für Schritt kennen.",
            ),
            (
                "is",
                "Handbók Wagtail",
                "Þessi handbók hjálpar þér að búa til, yfirfara og stjórna efni í Wagtail.",
                "Fyrstu skrefin",
                "Lærðu grunnatriði Wagtail skref fyrir skref.",
            ),
        ]:
            target, _ = Locale.objects.get_or_create(language_code=code)
            translated = home.copy_for_translation(target)
            section = pages[GUIDE + "getting-started/"].copy_for_translation(target)
            section.title = section_title
            section.search_description = description
            section.body = [("text", RichText(f"<p>{description}</p>"))]
            section.save_revision().publish()
            # Copying a child updates the parent through a separate instance.
            # Refresh before publishing so its child count survives the save.
            translated.refresh_from_db()
            translated.title = title
            translated.search_description = intro
            translated.introduction = f"<p>{intro}</p>"
            card = {
                "section": "tutorial",
                "page": section,
                "title": section_title,
                "text": description,
            }
            translated.sections = [("section_grid", [card])]
            translated.save_revision().publish()

        sections = []
        for heading in soup.select("h2"):
            page = pages[heading.a["href"]]
            sections.append(
                {
                    "section": SECTION_ICONS[page.slug],
                    "page": page,
                    "title": heading.get_text(),
                    "text": heading.find_next_sibling("p").get_text(),
                }
            )
        home.sections = [("section_grid", sections)]
        home.save_revision().publish()
        for url, timestamp in dates.items():
            Page.objects.filter(pk=pages[url].pk).update(
                first_published_at=None, last_published_at=timestamp
            )

    def create_superuser(self):
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="admin@example.com",
                password="changeme",
            )

    def handle(self, *args, **options):
        sources = read_pages()
        downloads = {}
        if not options["skip_images"]:
            urls = {
                tag["src"]: tag.get("alt")
                for _, soup in sources.values()
                for tag in soup.select("img[src]")
                if tag["src"].startswith(MEDIA)
            }
            self.stdout.write(f"Fetching {len(urls)} images.")
            with ThreadPoolExecutor(max_workers=6) as pool:
                for url, data in zip(urls, pool.map(download_image, urls), strict=True):
                    if data:
                        downloads[url] = urls[url], data
                    else:
                        self.stderr.write(f"Using alt text for {url}")

        with transaction.atomic():
            self.cleanup_existing_data()
            images = {}
            for url, (alt, data) in downloads.items():
                name = Path(urlsplit(url).path).name
                images[url] = get_image_model().objects.create(
                    title=(alt or name)[:255], file=ContentFile(data, name=name)
                )
            self.create_pages(sources, images)
            self.create_superuser()
        self.stdout.write(f"Built fixtures with {len(images)} images.")
