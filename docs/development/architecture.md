# Architecture

A map of how the site is built, to find your way around the code and understand how a change in one part affects the others. For why it’s built this way, see [Design goals](../design-goals.md).

## Overview

The guide is a [Wagtail](https://wagtail.org/) site. Pages are rendered on the server from Django templates, with a small amount of JavaScript on top. Content is written and translated in the CMS and stored in the database: nothing under `content/` is served by the site.

See [Hosting environment](hosting-environment.md) for a diagram of the production services, and deployment.

## Repository layout

| Path                 | Contents                                                                                                         |
| -------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `apps/guide`         | Project configuration: settings per environment, URLs, API routers, WSGI entry point, Jinja2 environment.        |
| `apps/core`          | Page models, StreamField blocks, templates, navigation, cache invalidation, structured data, CMS customizations. |
| `apps/related_pages` | Related page links, their chooser and suggestions, and the HTML list.                                            |
| `apps/frontend`      | Styles, scripts and images in `static_src`, built into `static`.                                                 |
| `apps/search`        | Search results page and JSON endpoint.                                                                           |
| `apps/llms_txt`      | The `llms.txt` index, Markdown versions of pages, and the agent skill.                                           |
| `apps/mcp_server`    | The [MCP server](mcp.md).                                                                                        |
| `apps/richtext`      | Adds `id` attributes to rich text headings, for in-page links.                                                   |
| `apps/custom_user`   | Custom user model.                                                                                               |
| `apps/custom_media`  | Custom image, rendition and document models.                                                                     |
| `content`            | A versioned copy of the published content, and LLM evals. See its [README](../../content/README.md).             |
| `tests/e2e`          | End-to-end and accessibility tests, with Playwright.                                                             |
| `locale`             | Translations of the site’s interface strings.                                                                    |
| `public`             | Files served from the site root: `robots.txt`, `favicon.ico`, and discovery files under `.well-known`.           |
| `cloudflare`         | A Cloudflare Worker script for edge caching.                                                                     |
| `docs`, `.agents`    | Contributor documentation, and skills for AI coding agents.                                                      |

Each app keeps its tests in a `tests` folder. TypeScript tests sit next to the code they cover. End-to-end tests are in `tests/e2e`, configured in `playwright.config.ts`.

## Content model

Models are in `apps/core/models`, and blocks in `apps/core/blocks.py`.

- `HomePage`: one per language, with an introduction and a grid of links to the main sections.
- `ContentPage`: every other page. Content pages nest, so a section like “How-to guides” is a content page with child pages. Its `body` is a StreamField with three blocks:
  - `text`: rich text.
  - `text_annotated`: rich text with an optional Wagtail version and change type, shown as a badge like “Added in Wagtail 7.3”.
  - `alert`: a note or a warning.
- `FooterContent` and `FooterItem`: translatable snippets for the footer.
- `Feedback`: the “Was this page helpful?” answers. The page’s own URL accepts them as `POST` requests (`ContentPage.serve`), and they are listed in the CMS. The vote response returns a UUID token that the feedback form and WebMCP use to add a comment on the same page.

Navigation comes from the page tree rather than from separate menu models:

- The filterable sidebar lists the live pages shown in menus, down to three levels below the homepage (`header` in `apps/core/templatetags/core_tags.py`).
- The browser stores section choices in local storage by page path. Filtering temporarily expands branches and keeps ancestors of matching titles visible.
- The article and its structured data share the same breadcrumb ancestors. The GitHub edit link appears when the English URL matches a synced Markdown file in `content/en/`. Edits there are suggestions for maintainers to apply in the CMS. The next sync replaces the snapshot.
- “Previous” and “next” links follow the tree Wagtail routes for the current site and language, skipping pages without public links (`ContentPage.get_context`).
- “On this page” is built from the `h2` to `h4` headings in the page body's stored rich text (`create_table_of_contents`), which link to the `id` attributes added by `apps/richtext`. Reading the stored HTML avoids resolving rich-text links again.

CMS customizations are in `apps/core/wagtail_hooks.py`: the dashboard panel and Help menu links to the contributor documentation, extra rich text features, and the Wagtail AI panels.

## Languages and translations

- Page URLs start with a language code, like `/en/` or `/pt-br/` (`i18n_patterns` in `apps/guide/urls.py`).
- For unprefixed URLs, `GuideLocaleMiddleware` checks that the language-prefixed Wagtail URL can route to a page or redirect before sending visitors there. If the visitor’s language has no live homepage, it sends them to the default language instead.
- A language without a live homepage serves no pages. Wagtail would otherwise route its URLs to the default language’s pages, so `HomePage.route` returns a 404 for them (`HomePage.is_language_fallback`).
- The base template sets `<html lang>` from the Wagtail page’s locale or, for views such as search and 404s, the active request language.
- `WAGTAIL_GUIDE_LANGUAGES` in `apps/guide/settings/base.py` lists the languages the site serves. To enable a language, publish its content, uncomment it, and deploy.
- Content is translated with [Wagtail Localize](https://wagtail-localize.org/): each language has its own page tree, synced from the English pages.
- Machine translation uses `LLMTranslator` in `apps/core/translator.py`. It treats bold and italic text as labels from the Wagtail interface, and gives the model Wagtail’s official translations of those labels as a glossary.
- When a page isn’t translated, the 404 page links to the same page in other languages (`get_fallback_pages` in `apps/core/views.py`).
- The XML sitemap omits alternate links for translations that Wagtail cannot resolve to a URL (`GuideSitemap` in `apps/core/sitemaps.py`).
- Interface strings are in `locale` (`django.po`). The search dialog and feedback form provide translated messages for JavaScript in their templates. Use `just makemessages` to extract changes, edit the `.po` files, then run `just translations` to refresh and compile them. Catalogs cover disabled languages too, including Haitian Creole, Māori and generic Chinese. These three need additional Django language support before activation. Use Django’s locale directory casing, including `pt_BR`, `zh_Hans` and `zh_Hant`. Review machine translations with a fluent speaker before releasing a locale. `yesglot.toml` configures their machine translation with Yesglot.
- Right-to-left languages get `dir="rtl"` on the page. Styles use logical properties like `margin-inline`, so most layouts mirror without separate rules.
- The guide used to have one copy of its content per Wagtail version, with URLs like `/en-6.0.x/`. `VersionedUrlRedirectMiddleware` redirects those to the current URLs.
- HTML pages requested with `target_version=latest` still link to the clean canonical URL and omit hreflang links in the HTML head.

## Redirects in code

Add exact redirects to `PERMANENT_REDIRECTS` or `TEMPORARY_REDIRECTS` in [`apps/core/redirects.py`](../../apps/core/redirects.py). Add a Python comment above a rule when it helps explain the move.

```python
PERMANENT_REDIRECTS = [
    # Merged into the main snippets guide.
    "/en/how-to-guides/{snippets → manage-snippets}/",
    "/en/old-guide/ → /en/reference/new-guide/",
]
```

An inline diff replaces one part of the path. Leave either side of `→` empty inside the braces to insert or remove text. A single site-relative source matches with or without a trailing slash. Destinations can be site-relative paths or absolute HTTP(S) URLs, and are used with the trailing slash and fragment as written. Incoming query strings carry over to site-relative destinations that have no query string of their own.

For `GET` and `HEAD`, an exact code rule takes precedence over the versioned URL patterns and handles a 404 before Wagtail checks its database redirects. Live pages continue to serve normally. Duplicate sources, chains and loops within the code registry raise an error at startup.

Use the unversioned path as the source for a page move that applies to all former versions. For example, a rule for `/is/explanation/page-status/` also catches `/is-4.1.x/explanation/page-status/` after the version middleware removes the version from the path.

The version middleware redirects legacy language homepages with or without a trailing slash. Add an exact `/markdown/` redirect when an old Markdown URL should keep serving that format at its new address.

## Caching

Changes to pages have to reach each of these caches:

| Cache              | What is cached                                                                    | How it’s invalidated                                                       |
| ------------------ | --------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| Template fragments | The navigation links, per language. The language selector, per language and page. | Signal handlers in `apps/core/signals.py`.                                 |
| `llms.txt`         | The rendered documentation index.                                                 | Signal handlers in `apps/llms_txt/signals.py`.                             |
| Cloudflare         | Responses at the edge, in front of the site.                                      | Wagtail’s front-end cache module purges a page’s URLs when it’s published. |

HTML pages aren’t cached at the edge for now. See [#519](https://github.com/wagtail/guide/issues/519) and [#498](https://github.com/wagtail/guide/issues/498) for the decisions in progress.

Both language selectors list public, live translations with a reachable URL. Where only the homepage is available, the link is labelled “Home” and omitted from the page’s SEO alternates. Search and error views also offer these homepage links. Desktop and mobile fragments have separate cache keys. Publishing, unpublishing or moving a homepage invalidates selectors across the site.

Read the docstring of `apps/core/signals.py` before changing what the cached navigation links or language selector display: anything they show has to be covered by a signal.

Template fragments and `llms.txt` output are stored in Django’s cache: Redis in production, and otherwise a database table, which `just backend` creates.

## Agent-facing features

The site serves its content to AI agents in several ways:

- `/llms.txt` and `/en/llms.txt`: the English index. Other language prefixes, such as `/fr/llms.txt`, list live, public pages with Markdown URLs in the corresponding translation. The indexes are cached per site and language (`apps/llms_txt/views.py`).
- Markdown for every page, converted from the page’s HTML (`MarkdownRouteMixin` in `apps/llms_txt/mixins.py`). Add `/markdown/` to a page’s URL, or request the page with an `Accept: text/markdown` header. Elements with a `data-markdown-ignore` attribute are left out, including breadcrumbs, inline actions and feedback. WebMCP reads the localized Markdown index from the page’s `rel="index"` link and offers feedback only on pages with a feedback form.
- An agent skill, under `/.well-known/agent-skills/`.
- The [MCP server](mcp.md) at `/mcp`, and [WebMCP](https://webmachinelearning.github.io/webmcp/) tools registered in the browser (`apps/frontend/static_src/js/webmcp`).
- The Wagtail API: read-only at `/api/v2/`, and the v3 preview at `/api/v3-preview/`.
- Discovery files: an API catalog at `/.well-known/api-catalog` (`apps/core/views.py`), static catalogs in `public/.well-known`, and JSON-LD structured data in pages (`apps/core/structured_data.py`).

Wagtail generates the [v3 OpenAPI schema](https://guide.wagtail.org/api/v3-preview/openapi.json) from its API routers. Anyone can [search the published English pages for images](https://guide.wagtail.org/api/v3-preview/pages/?locale=en&search=images) with `GET /api/v3-preview/pages/?locale=en&search=images`. The response includes the total `count` and an `items` array.

- `locale` limits results to a language code such as `en`. Omit it to include all languages.
- `search` runs a full-text search, ordered by relevance by default. Omit it to list pages without a search term.
- `ancestor_of` takes a numeric page ID from `items` and returns its ancestors, excluding the page itself. Use `descendant_of` to look below it instead.
- `limit` defaults to 20 results. Increase `offset` from zero by the number of items returned to fetch the next page.

Markdown responses chosen from the `Accept` header are marked as private, because Cloudflare ignores `Vary: Accept` by default and could otherwise serve Markdown to browsers.

## Search

Search uses Wagtail’s database search backend, on live public pages in the current language that have URLs in the tree Wagtail serves for the active site (`apps/search/views.py`):

- `/<language>/search/` is the results page.
- `/<language>/search_json/` returns results as JSON, matching partial words in titles first. If there are no matches, it searches the full text, including page bodies. The search dialog template supplies the localized URL to both the dialog and WebMCP.

Both record searches as query hits, which the CMS uses for promoted search results. Searches through MCP aren’t recorded.

## Front end

- Templates are in `apps/core/templates`, with one file per component in `components`. `base.html` is the layout for every page.
- Keep interface SVGs in `apps/core/templates/components/svg/` and include them from Django templates so styles and scripts can target individual paths. CSS background images live in `apps/frontend/static_src/images/`.
- Wagtail's image app config defaults renditions to native lazy loading, including images in rich text.
- The Markdown and `llms.txt` templates are Jinja2 templates, in `apps/llms_txt/jinja2`. `apps/guide/jinja2.py` turns off HTML escaping for them.
- Styles are written in Sass, with one file per component in `apps/frontend/static_src/scss/components`. The copy and language dropdowns use native popovers with CSS anchor positioning, and search uses a native modal dialog.
- Shared viewport queries and responsive font sizes live in `apps/frontend/static_src/scss/variables.scss`. Vite runs Lightning CSS after Sass to expand the named media queries in development and builds. The root follows the browser’s default font size, and the `rem` type scale gives body text an 18px size at the usual 16px browser default.
- Scripts are strict TypeScript modules. `blocking.ts` sets the light or dark theme before the page renders. `main.ts` loads everything else. Django still resolves the compiled assets as `blocking.js` and `main.js` in the manifest.
- Vite+ (`vp`) builds, lints, formats and tests the front end, configured in `vite.config.ts`. The build writes a manifest that templates read with the `{% manifest %}` tag, so file names can include a hash. Production reads the manifest bundled with each release so its asset names match that release’s collected static files.
- The site sets a Content Security Policy. Inline scripts need the `csp_nonce` from the template context.

## AI features in the CMS

The CMS uses [Wagtail AI](https://wagtail.org/wagtail-ai/) to suggest page titles, descriptions and related pages, and to describe images. `WAGTAIL_AI` in the base settings configures the `default`, `translator`, `vision` and `embedding` providers.

`apps/related_pages` registers `PageIndex` and the suggestion agent. Editors can always choose links manually. With the [embedding provider configured](setup.md#related-page-suggestions), the chooser can suggest public pages in the same language.

## Environments

| Environment | Settings                         | Notes                                                                   |
| ----------- | -------------------------------- | ----------------------------------------------------------------------- |
| Development | `apps.guide.settings.dev`        | `DEBUG` is on, which adds the `/test404/` and `/test500/` preview URLs. |
| Tests       | `apps.guide.settings.test`       | Used by `just test` and CI.                                             |
| Production  | `apps.guide.settings.production` | Also used by review apps, with `DEBUG` on and fixtures as content.      |
