# Translations

How the guide’s content is translated, and how to keep English content translatable. For how translations work in the code, see [Languages and translations](../development/architecture.md#languages-and-translations).

We aim for 100% translation coverage of the guide’s content and interface in each supported language. See [Language support](../design-goals.md#language-support).

## Join a translation team

If you want to help with translations, start a thread in [GitHub Discussions](https://github.com/wagtail/guide/discussions) or join the #editor-guide channel of the [Wagtail Slack workspace](https://github.com/wagtail/wagtail/wiki/Slack). We will then create an account for you in the CMS, with access to the right parts of the content.

## How translations work

Pages are written in English, then translated in the CMS with [Wagtail Localize](https://wagtail-localize.org/). Each language has its own copy of the pages, kept in sync with the English ones. Version-specific details are noted with annotations within pages, as described in [Wagtail release updates](wagtail-releases.md), rather than with separate copies.

We set up a separate translation team for each language, with their own group able to submit changes to all pages and images in their language. For example, the group for Icelandic translators has access to:

- Translation: Can submit translations
- Can access Wagtail admin: Yes
- Pages: Notendahandbók Wagtail (the Icelandic homepage): Add, Edit, Lock, Unlock
- Images: the Icelandic collection: Add, Edit, Choose

A language shows on the site once its content is published and a developer has enabled it. When a page isn’t translated yet, the site links to its versions in other languages.

## Machine translation

The CMS can draft a translation with an LLM, through the machine translation feature of Wagtail Localize. Treat the result as a first draft, for a translator to review and correct.

For labels from the Wagtail interface, like button names, the translator uses Wagtail’s official translation in your language when there is one. It recognizes labels from their bold or italic formatting.

## Keep English content translatable

When working on the English source content:

- Avoid removing and adding StreamField blocks unnecessarily, so block references are stable between revisions. Edit the existing block instead.
- Format labels from the Wagtail interface as described in the [style guide](style-guide.md#ui-references-and-examples), with the exact wording of the interface. Otherwise, the machine translation can’t match them with Wagtail’s official translations.
