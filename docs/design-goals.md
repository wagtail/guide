# Design goals

What the site aims for and where each goal is enforced, to weigh trade-offs when making or reviewing a change. For how the site is built, see [Architecture](development/architecture.md).

## Written for CMS users

The guide’s readers are content editors, moderators and administrators: people who use Wagtail but don’t write code for it. Site features serve reading and finding content. The [documentation style guide](content/style-guide.md) covers the content itself.

## A real-world Wagtail site

The site doubles as a test bed and demo for Wagtail features, with real content, editors and translators. So it:

- Runs a recent Wagtail release, pinned in `pyproject.toml`.
- Uses Wagtail’s own features and packages where they exist: workflows, redirects, search promotions, the API, [Wagtail Localize](https://wagtail-localize.org/) and [Wagtail AI](https://wagtail.org/wagtail-ai/).
- Gives people [demo access](demo-access.md) to try those features.

## Browser support

We support the browsers in the `browserslist` of `package.json`:

- The last two versions of Chrome, Chrome for Android, Edge and iOS Safari.
- The last three versions of Safari.
- The latest version of Firefox, and Firefox ESR.

The list sets the build target in `vite.config.ts`, so CSS features those browsers all support, like `light-dark()`, ship as written. Check new CSS and JavaScript features against the list before using them.

Pages are rendered on the server, and their content is readable without JavaScript. JavaScript adds the search dialog, the feedback form, the theme toggle and the copy buttons.

## Language support

We want the guide to ultimately be available in as many languages as Wagtail itself. For each supported language, we aim to translate 100% of the site’s content and user interface.

- Make all interface text translatable. Prefer defining strings in Django templates with `{% trans %}` or `{% blocktranslate %}`, and let JavaScript or TypeScript read the translated text from the rendered page. Run `just translations` after changing interface strings.
- Layouts work in left-to-right and right-to-left languages. Use logical CSS properties like `margin-inline-start` rather than `margin-left`. If you’re unsure whether something should mirror or stay fixed, ask in [GitHub Discussions](https://github.com/wagtail/guide/discussions).
- Languages are enabled one at a time in `WAGTAIL_GUIDE_LANGUAGES`, once their content is published.
- When a page isn’t translated yet, the 404 page links to its versions in other languages, rather than showing a dead end.

## Accessibility

The guide documents Wagtail’s accessibility features, and has to be usable with a keyboard and assistive technologies itself. Test changes with a keyboard, as the manual [QA scenarios](development/testing.md#manual-qa) do.

The end-to-end tests include automated [accessibility scans](development/testing.md#end-to-end-and-accessibility-tests) of the site’s templates. There’s no formal conformance target yet: see [#547](https://github.com/wagtail/guide/issues/547) for an accessibility statement, and [#179](https://github.com/wagtail/guide/issues/179) for audit feedback.

## Readable by AI agents

People increasingly reach documentation through AI tools, so the content is also served in [formats for agents](development/architecture.md#agent-facing-features). The [agent readiness evals](../content/evals/agent-readiness/README.md) measure how well agents answer questions with the site. Run them when changing those features.

## Stable URLs

Links to the guide keep working:

- Pages of the former editor manual on docs.wagtail.org should redirect to the guide. As of December 2026, most of them return a 404 instead. See [Redirects from docs.wagtail.org](development/testing.md#redirects-from-docswagtailorg).
- URLs from the former per-version copies of the content, like `/en-6.0.x/`, redirect to the current pages.

## Low maintenance

Keeping the site and its content up to date with Wagtail takes a lot of time, and its infrastructure is monitored but [not supported](development/hosting-environment.md#support). We favor automation and fewer moving parts:

- One supported version of Python and Node, in `.python-version` and `.node-version`.
- Dependency updates by Renovate about every two weeks, merged automatically for lower-risk updates. See `.github/renovate.jsonc`.
- Formatting, linting, tests and migration checks in CI on every pull request.
- Automatic deployment of `main`, and review apps for pull requests.
- LLM help for repetitive content work: release notes, translations, page descriptions and image descriptions. A person reviews the result.

## Security

- Report security issues privately. See [SECURITY.md](../SECURITY.md).
- The site sends a Content Security Policy and a Permissions Policy, in `apps/guide/settings/base.py`. Add to them only what a feature needs.
- Access to production is given only when needed. See [Access](development/hosting-environment.md#access).
