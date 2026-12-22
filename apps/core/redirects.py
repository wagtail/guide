import re
from urllib.parse import unquote, urlsplit

CONTRIBUTING_URL = "https://github.com/wagtail/guide/blob/main/CONTRIBUTING.md"

# Use `/old/ → /new/` or `/section/{old → new}/`.
# A source matches with or without its trailing slash.
# Add a comment above a rule when the reason would help future editors.
PERMANENT_REDIRECTS = [
    # The English homepage replaces the old unversioned `latest` entry point.
    "/latest → /en/",
    # The repository's CONTRIBUTING.md now holds the contributor instructions.
    f"/en-latest/about/contributing → {CONTRIBUTING_URL}",
    f"/en/contributing → {CONTRIBUTING_URL}",
]
TEMPORARY_REDIRECTS = []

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
