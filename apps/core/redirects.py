import re
from urllib.parse import unquote, urlsplit

CONTRIBUTING_URL = "https://github.com/wagtail/guide/blob/main/CONTRIBUTING.md"
CONTRIBUTING_MARKDOWN_URL = (
    "https://raw.githubusercontent.com/wagtail/guide/main/CONTRIBUTING.md"
)
LATEST_RELEASE_PATH = r"en(?:-latest)?/releases/latest/?"

# Use `/old/ → /new/` or `/section/{old → new}/`.
# A source matches with or without its trailing slash.
# Add a comment above a rule when the reason would help future editors.
PERMANENT_REDIRECTS = [
    # The English homepage replaces the old unversioned `latest` entry point.
    "/latest → /en/",
    # The repository's CONTRIBUTING.md now holds the contributor instructions.
    f"/en-latest/about/contributing → {CONTRIBUTING_URL}",
    f"/en-latest/contributing → {CONTRIBUTING_URL}",
    f"/en/about/contributing → {CONTRIBUTING_URL}",
    f"/en/contributing → {CONTRIBUTING_URL}",
    f"/en/about/contributing/markdown → {CONTRIBUTING_MARKDOWN_URL}",
    f"/en/contributing/markdown → {CONTRIBUTING_MARKDOWN_URL}",
    # Used within the CMS to point users to docs.
    "/content-checks → /en/reference/content-checks/",
    # The old versioned guide used different slugs for these pages.
    "/{en-latest/how-to/creating-and-editing-pages → en/how-to-guides/manage-pages}/",
    "/{en-latest/reference/browser-issues → en/reference/browser-compatibility}/",
    "/{en-latest/how-to/configuring-moderation-workflows → en/how-to-guides/configure-workflows-for-moderation}/",
    "/{en-latest/how-to/finding-your-way-around → en/how-to-guides/find-your-way-around}/",
    # Unversioned sources also catch URLs after the version prefix is removed.
    "/en/{how-to/creating-and-editing-pages → how-to-guides/manage-pages}/",
    "/en/reference/{browser-issues → browser-compatibility}/",
    "/en/{how-to/configuring-moderation-workflows → how-to-guides/configure-workflows-for-moderation}/",
    "/en/{how-to/finding-your-way-around → how-to-guides/find-your-way-around}/",
    "/en/{how-to/how-to-promote-search-results → how-to-guides/promote-search-results}/",
    "/en/{how-to/managing-documents → how-to-guides/manage-documents}/",
    "/en/{how-to/managing-collections → how-to-guides/manage-collections}/",
    "/en/{how-to/managing-users-and-roles → how-to-guides/manage-users-and-roles}/",
    "/en/{reference/wagtail-page-status-definitions → concepts/page-status}/",
    "/en/{reference/page-status-definitions → concepts/page-status}/",
    "/en/{tutorials/getting-started → getting-started/overview}/",
    "/en/{how-to/managing-redirects → how-to-guides/manage-redirects}/",
    "/en/{how-to/managing-snippets → how-to-guides/manage-snippets}/",
    "/en/{how-to/managing-images → how-to-guides/manage-images}/",
    "/en/{how-to → how-to-guides}/",
    "/en/{explanation → concepts}/",
    "/en/{tutorials → getting-started}/",
    # The Icelandic How-to guides section moved from how-to to how-to-guides.
    "/is/{how-to → how-to-guides}/",
    "/is/{how-to → how-to-guides}/configuring-moderation-workflows/",
    "/is/{how-to → how-to-guides}/copying-and-aliasing-pages/",
    "/is/{how-to → how-to-guides}/creating-and-editing-pages/",
    "/is/{how-to → how-to-guides}/finding-your-way-around/",
    "/is/{how-to → how-to-guides}/how-to-promote-search-results/",
    "/is/{how-to → how-to-guides}/manage-forms/",
    "/is/{how-to → how-to-guides}/managing-collections/",
    "/is/{how-to → how-to-guides}/managing-documents/",
    "/is/{how-to → how-to-guides}/managing-images/",
    "/is/{how-to → how-to-guides}/managing-redirects/",
    "/is/{how-to → how-to-guides}/managing-snippets/",
    "/is/{how-to → how-to-guides}/managing-users-and-roles/",
    # The Icelandic Concepts section moved from explanation to concepts.
    "/is/{explanation → concepts}/",
    "/is/{explanation → concepts}/page-status/",
    "/is/{explanation → concepts}/reports/",
    "/is/{explanation → concepts}/users-status/",
    "/is/{explanation → concepts}/wagtail-interfaces/",
    "/is/{explanation → concepts}/pages/",
    # Keep Markdown URLs in the same format for these old page paths.
    "/en/{reference/wagtail-page-status-definitions → concepts/page-status}/markdown/",
    "/is/{explanation → concepts}/markdown/",
    "/is/{explanation → concepts}/page-status/markdown/",
    "/is/{explanation → concepts}/reports/markdown/",
    "/is/{explanation → concepts}/users-status/markdown/",
    "/is/{explanation → concepts}/wagtail-interfaces/markdown/",
    "/is/{explanation → concepts}/pages/markdown/",
    # These aliases refer to specific releases.
    "/en/releases/{8.0 → new-in-wagtail-8-0}/",
    "/en/releases/new-in-wagtail-{62 → 6-2}/",
    "/en/releases/new-in-wagtail-{60 → 6-0}/",
]
TEMPORARY_REDIRECTS = [
    "/try-api → https://guide.wagtail.org/en/about/documentation-formats/#api",
]

INLINE_DIFF = re.compile(r"([^{}→]*)\{([^{}→]*)→([^{}→]*)\}([^{}→]*)")


def build_redirect_lookup(permanent_rules, temporary_rules):
    lookup = {}
    for permanent, rules in ((True, permanent_rules), (False, temporary_rules)):
        for rule in rules:
            diff = INLINE_DIFF.fullmatch(rule)
            if diff:
                prefix, old, new, suffix = diff.groups()
                source = prefix + old.strip() + suffix
                target = prefix + new.strip() + suffix
            elif rule.count("→") == 1 and "{" not in rule and "}" not in rule:
                source, target = (part.strip() for part in rule.split("→"))
            else:
                raise ValueError(f"Invalid redirect rule: {rule!r}")

            for url in (source, target):
                if "\\" in url or any(ord(character) < 32 for character in url):
                    raise ValueError(f"Invalid URL in {rule!r}")
            if not is_site_relative(source) or "?" in source or "#" in source:
                raise ValueError(f"Expected a source path in {rule!r}")
            if not is_site_relative(target):
                parts = urlsplit(target)
                if parts.scheme not in ("http", "https") or not parts.hostname:
                    raise ValueError(
                        f"Expected a site-relative or HTTP(S) target in {rule!r}"
                    )
            source_key = _source_key(unquote(source))
            if source_key in lookup:
                raise ValueError(f"Duplicate redirect source: {source!r}")
            lookup[source_key] = (target, permanent)

    for source, (target, _) in lookup.items():
        if (
            is_site_relative(target)
            and _source_key(unquote(urlsplit(target).path)) in lookup
        ):
            raise ValueError(f"Redirect chain or loop: {source!r} → {target!r}")
    return lookup


def is_site_relative(url):
    return url.startswith("/") and not url.startswith("//")


def _source_key(path):
    return path.removesuffix("/") or "/"


def get_redirect(path):
    return REDIRECT_LOOKUP.get(_source_key(path))


REDIRECT_LOOKUP = build_redirect_lookup(PERMANENT_REDIRECTS, TEMPORARY_REDIRECTS)
