# Wagtail release updates

How to update the guide’s content when Wagtail has a new release.

The guide documents the current state of Wagtail, with a single copy of the content per language. There’s one page per topic, describing how Wagtail behaves in the latest release, and annotated with the version in which each capability was added, changed or removed. Readers on an older release can still tell which parts apply to them. See Wagtail’s [release schedule](https://github.com/wagtail/wagtail/wiki/Release-schedule) for the versions in support.

There’s no release step that copies content. After a new Wagtail release:

## 1. Write the release page

Add a “New in Wagtail X.Y” page under “Releases”, following the [release notes guidance](style-guide.md#release-notes-guidance) of the style guide.

Use the slug `new-in-wagtail-X-Y`. The `/en/releases/latest/` and `/en-latest/releases/latest/` links temporarily redirect to the public, published English release page with the highest version number. Publishing that page updates both links automatically.

The `write-release-notes` skill in [`.agents/skills`](../../.agents/skills/write-release-notes/SKILL.md) drafts the page from the developer release notes with an AI coding agent. Review the draft and add screenshots before publishing.

## 2. Annotate what changed

Check the [feature inventory](coverage.md) against user-facing changes since the previous release, including refinements to controls, permissions, defaults and messages. Add missing tasks and flag affected instructions for review. Check the guide links supplied with feature work.

Go through the guide’s content and update the pages that describe each new or changed feature. Link to them from the release page.

Repeat the [search and agent checks](quality.md#search-and-agent-checks) for affected tasks. Try the previous wording as well as the new label. Check that the current instructions, version notes and warnings reach readers in HTML and Markdown. For changed actions, test the intended outcome and a blocked case on a disposable site.

Use the “Text (annotated)” block for anything version-specific: paragraphs, list items, and similar rich text. Set its _version_, like `8.1`, and its _change type_: _Added_, _Changed_ or _Removed_. The page shows a badge next to the content, like “Added in Wagtail 8.1”.

- Describe the behavior of the latest release. Keep the guidance a Wagtail user needs regardless of the version they run where possible.
- Annotate changes chronologically, oldest first. Add annotations for the new release rather than rewriting older ones.
- When an existing annotation is no longer accurate, update the surrounding text without removing the annotation. Keep annotations for as long as they are relevant: they’re a good record of past changes.

## 3. Update the screenshots

Images aren’t versioned: there’s a single set, and pages use the current one. When the CMS interface changes, replace images in place rather than adding copies.

1. Use the [Guide screenshot suite](../../screenshots/README.md) with a local copy of [Bakerydemo](https://github.com/wagtail/bakerydemo). Check `just screenshots-list` for coverage. Run `just screenshots` to capture the current interface or `just screenshots-compare` to compare it with the previous release’s local references. Review the results with `just screenshots-report`.
2. Upload the replacement images, in the collection matching their language, with alt text that follows the [style guide](style-guide.md#screenshots).
3. Replace the existing images on the affected pages. Delete the images that are no longer used.

## 4. Sync the translations

For pages with changed content or images, sync translations in the CMS without publishing, then publish the pages once no translations are missing. See [Translations](translations.md).

## 5. Update the copy of the content

Run `./content/fetch_content.py && pnpm run format` to update the versioned copy of the published content. See [Website contents](../../content/README.md).

## Upgrading the site

The website runs on Wagtail too. Upgrading it to the new release is a code change: see the [contributor documentation for developers](../README.md#for-developers).
