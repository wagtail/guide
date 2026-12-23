#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx"]
# ///
"""Sync the `editor_manual` redirects of the `wagtail` Read the Docs project.

Like `rtd projects wagtail redirects sync` from nextstrain/readthedocs-cli, scoped to
redirects containing `editor_manual`. Prints the current redirects, then creates the
missing ones from `DESIRED` and deletes the rest. Changes are only made with
`--wet-run`. Needs `RTD_API_TOKEN` in the environment or the repository's `.env`.
"""

import os
import sys
import time
from pathlib import Path

import httpx

API = "https://app.readthedocs.org/api/v3/projects/wagtail/redirects/"
GUIDE = "https://guide.wagtail.org/en"

# `page` redirects apply to every version and language of the docs.
DESIRED = {
    f"/editor_manual/{old}": f"{GUIDE}/{new}"
    for old, new in {
        "intro.html": "getting-started/overview/",
        "getting_started.html": "getting-started/overview/#log-in-to-the-admin-interface",
        "finding_your_way_around/index.html": "how-to-guides/find-your-way-around/",
        "finding_your_way_around/the_dashboard.html": "how-to-guides/find-your-way-around/#the-dashboard",
        "finding_your_way_around/the_explorer_menu.html": "how-to-guides/find-your-way-around/#the-sidebar",
        "finding_your_way_around/the_explorer_page.html": "how-to-guides/find-your-way-around/#the-explorer-page",
        "finding_your_way_around/using_search.html": "how-to-guides/find-your-way-around/#search-wagtail",
        "new_pages/index.html": "how-to-guides/manage-pages/#create-new-pages",
        "new_pages/selecting_a_page_type.html": "concepts/pages/#page-types",
        "new_pages/creating_body_content.html": "how-to-guides/manage-pages/#edit-block-content",
        "new_pages/inserting_images.html": "how-to-guides/manage-images/",
        "new_pages/inserting_links.html": "how-to-guides/manage-pages/#edit-block-content",
        "new_pages/inserting_videos.html": "how-to-guides/manage-pages/#edit-block-content",
        "new_pages/inserting_documents.html": "how-to-guides/manage-documents/",
        "new_pages/adding_multiple_items.html": "how-to-guides/manage-pages/#edit-block-content",
        "new_pages/required_fields.html": "how-to-guides/manage-pages/#validation-errors",
        "new_pages/the_promote_tab.html": "reference/content-checks/page-metadata/",
        "new_pages/previewing_and_submitting_for_moderation.html": "how-to-guides/manage-pages/#workflow",
        "editing_existing_pages.html": "how-to-guides/manage-pages/#edit-existing-pages",
        "copying_aliasing_existing_pages.html": "how-to-guides/manage-pages/#copy-pages",
        "documents_images_snippets/index.html": "how-to-guides/",
        "documents_images_snippets/documents.html": "how-to-guides/manage-documents/",
        "documents_images_snippets/images.html": "how-to-guides/manage-images/",
        "documents_images_snippets/snippets.html": "how-to-guides/manage-snippets/",
        "documents_images_snippets/collections.html": "how-to-guides/manage-collections/",
        "managing_redirects.html": "how-to-guides/manage-redirects/",
        "administrator_tasks/index.html": "how-to-guides/",
        "administrator_tasks/managing_users.html": "how-to-guides/manage-users-and-roles/",
        "administrator_tasks/managing_workflows.html": "how-to-guides/configure-workflows-for-moderation/",
        "administrator_tasks/promoted_search_results.html": "how-to-guides/promote-search-results/",
        "browser_issues.html": "reference/browser-compatibility/",
    }.items()
}


def get_token():
    env_file = Path(__file__).resolve().parent.parent / ".env"
    lines = env_file.read_text().splitlines() if env_file.exists() else []
    values = dict(line.partition("=")[::2] for line in lines if "=" in line)
    token = os.environ.get("RTD_API_TOKEN") or values.get("RTD_API_TOKEN", "")
    return token.strip("'\" ") or sys.exit("RTD_API_TOKEN is not set")


def request(client, method, url, **kwargs):
    # The API is rate-limited: wait and retry when it says so.
    while (response := client.request(method, url, **kwargs)).status_code == 429:
        time.sleep(int(response.headers.get("Retry-After", 60)))
    return response.raise_for_status()


def describe(r):
    return f"{r['type']} {r['http_status']} {r['from_url']} → {r['to_url']}"


def main():
    wet_run = "--wet-run" in sys.argv
    client = httpx.Client(headers={"Authorization": f"Token {get_token()}"}, timeout=30)

    current, url = [], f"{API}?limit=100"
    while url:
        data = request(client, "GET", url).json()
        current += [r for r in data["results"] if "editor_manual" in str(r)]
        url = data["next"]
    print("Current redirects:")
    for r in current:
        print(f"  #{r['pk']} {describe(r)}")

    # Keep exact matches. Delete before creating: projects can have 100 redirects.
    wanted = {"type": "page", "http_status": 301, "force": False, "enabled": True}
    desired = [
        {**wanted, "from_url": old, "to_url": new} for old, new in DESIRED.items()
    ]
    key = lambda r: tuple(r[k] for k in desired[0])  # noqa: E731
    kept = [r for r in current if key(r) in set(map(key, desired))]
    to_create = [r for r in desired if key(r) not in set(map(key, kept))]
    to_delete = [r for r in current if r not in kept]

    print()
    for r in to_delete:
        print(f"delete  #{r['pk']} {describe(r)}")
        if wet_run:
            request(client, "DELETE", f"{API}{r['pk']}/")

    for r in to_create:
        print(f"create  {describe(r)}")
        if wet_run:
            request(client, "POST", API, json=r)
    print(f"\nCreate {len(to_create)}, delete {len(to_delete)}, keep {len(kept)}.")
    if not wet_run:
        print("Dry run: pass --wet-run to apply these changes.")


if __name__ == "__main__":
    main()
