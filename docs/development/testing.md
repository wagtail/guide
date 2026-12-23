# Testing and QA

How to run the automated checks, and how to test changes manually.

## Automated checks

| Command              | Purpose                                                      |
| -------------------- | ------------------------------------------------------------ |
| `just test`          | Run the backend and frontend tests.                          |
| `just test-backend`  | Run the Django tests, with the test settings.                |
| `just test-frontend` | Run the TypeScript and Cloudflare Worker tests.              |
| `just typecheck`     | Check TypeScript for the frontend and tests.                 |
| `just test-coverage` | Run the Django tests and report on coverage.                 |
| `just lint`          | Check code style and formatting, including Markdown.         |
| `just e2e`           | Run the end-to-end and accessibility tests, with Playwright. |

To run a subset of the tests:

```sh
# One Django test module.
DJANGO_SETTINGS_MODULE=apps.guide.settings.test uv run python manage.py test apps.core.tests.test_header
# TypeScript tests matching a name.
pnpm test debounce
# Cloudflare Worker tests only.
node --test cloudflare/caching-worker.test.js
```

Django tests are in each app’s `tests` folder, in modules named `test_*.py`. They create their data with the factories in `apps/core/factories.py` and `apps/custom_media/factories.py`. TypeScript tests are `*.test.ts` files next to the code they cover. The Cloudflare Worker tests use Node’s test runner with a mocked Cache API.

CI runs on every pull request, and on `main`. It checks the Dockerfiles, builds and lints the front end, then runs both test suites, Django’s system checks, and a check for missing migrations, with PostgreSQL as the database. See `.github/workflows/ci.yml`.

Add or update tests with every change in behavior.

## End-to-end and accessibility tests

End-to-end tests run the site with Playwright in Chromium and Firefox, on the sample content from `just buildfixtures`. They’re in `tests/e2e`.

- Install the browsers once with `just e2e-install`.
- Stop any development server on port 8000 before running `just e2e`: the tests start their own, with the `apps.guide.settings.e2e` settings and a separate database.
- `just e2e-ui` runs them interactively, and `just e2e-report` opens the last report.

The [axe-core scans](../../tests/e2e/accessibility.spec.ts) run in Chromium at desktop and mobile widths, including on the Arabic homepage. They fail on violations absent from the [baseline](../../tests/e2e/axe-baseline.json). Check interactive states separately in [manual QA](#manual-qa).

Fix regressions. After fixing a known violation, run `just a11y-baseline` and commit the removal so a recurrence fails CI. Review the baseline diff and explain any newly recorded pre-existing violations in the pull request.

CI cancels superseded runs when a pull request is updated. It runs the end-to-end tests with headless Chromium and Firefox using two workers, and keeps the Playwright report as an artifact of the run.

## Manual QA

Use these browser scenarios to check the parts of the site your change affects.

### Where to test

- **Locally**, with the sample content from `just buildfixtures`. See [Development setup](setup.md).
- **On a review app**. Pull requests from branches of this repository get one, with the same sample content. Log in to its CMS as the `admin` user from the fixtures.
- **In production**, after a deployment. Only make changes there that you would make as an editor.

The sample content includes a homepage and Getting started section in every enabled language. The rest of the synced guide is in English.

### What to test

| Change                                     | Scenarios                                                      |
| ------------------------------------------ | -------------------------------------------------------------- |
| Templates, styles or scripts               | Site navigation, site search, feedback form, themes, languages |
| Page models, blocks or CMS customizations  | Content editing and moderation                                 |
| URLs, middleware or error pages            | Legacy URLs, error pages                                       |
| Markdown, `llms.txt`, MCP or API           | Formats for agents                                             |
| Caching or signals                         | Cache invalidation                                             |
| Wagtail or Django upgrades, infrastructure | All of them                                                    |

Use the keyboard only for the scenarios that happen on the site, to check focus order and focus styles as you go.

## Scenarios

### Site navigation

Check that the sidebar is announced as “Main menu”. On desktop, tab from the logo through wagtail.org, dev docs, Search, the theme toggle and the language selector. Check that search stays within the viewport in English and Arabic. Check that each footer heading is followed by a list in the accessibility tree. Confirm that “About Wagtail” and “Wagtail API docs” lead to the project website and developer documentation respectively, while “About” and “Wagtail API” in the main menu stay in the guide. Verify that the five footer groups wrap on smaller screens and that “This Week in Wagtail” opens the newsletter signup page.

Check that the mobile menu icon stays centered in the header when opened and closed. On the homepage and articles, check that Copy page sits beside the title when space allows and wraps below it on narrow screens.

At desktop and ultrawide widths, check that the sidebar meets the viewport edge while the text stays at a comfortable reading width. Compare the homepage and an article at the same width. Their headings should share a starting edge, including in Arabic, and line up vertically when breadcrumbs fit on one line. With scrollbars always visible, check the page list scrollbar sits against the sidebar edge. On the homepage, tab to each card and confirm the link name contains just its heading. Clicking the description or illustration should follow the same link.

Open the language menu in both themes. Check that the selected language has a check mark and that links to translated homepages have a Home label when the page is unavailable.

Collapse a section and reload. Filter for a page inside it, then clear the filter. The section should return to its collapsed state. Repeat with the mobile menu. Use Ctrl+/ or Command+/ to focus the filter. Check the highlighted text, press Down to reach the first match, then refocus the filter and press Escape to clear it. Check that Ctrl+K or Command+K opens search.

On desktop, tab from the breadcrumbs through “On this page”, the sidebar actions and the copy controls before reaching the article body. On mobile, check that the title controls precede the outline and feedback follows the article. Confirm “Last updated” appears just above the previous and next links and that the copy menu still offers “View page Markdown”.

On a long page, check that the current heading is highlighted as you scroll. Scroll to the end of the article and check that the final section is active, then scroll back up. With reduced motion enabled, the marker and sidebar sections should change immediately. Check that “Edit this page” opens the corresponding synced English Markdown file, when available, and that “Report an issue” opens the guide issue form on GitHub with the current page URL in the “Guide page” field.

1. Go to the homepage.
2. Go to the “How-to” page.
3. Go to the first content page within “How-to”.
4. Go to the next page.
5. Go back to the previous page.
6. Go to the first section under “On this page”.
7. Open the copy options and Tab through them. Focus should be able to leave the popover. Reopen it and press <kbd>Escape</kbd> to close it and return focus to its button.
8. Narrow the window to the width of a phone, open the menu, and go to another page.
9. Open the mobile menu again. Shift+Tab to “Skip to main content” and press Enter. The menu should close and focus should move to the main content.
10. On a desktop 404 page at 1024px wide, check that the bird illustration does not cause horizontal scrolling.

### Site search

1. Go to the homepage.
2. Open the search form by focusing on the header search icon and pressing <kbd>Enter</kbd>. Check that the dialog opens below the button without covering it. With always-visible scrollbars enabled, the header and page content should stay in place when the dialog opens and closes.
3. Type “collections” in the search field. Check that results appear and focus stays in the field. With a screen reader, check that the result count is announced.
4. Type “potato” and check that the count is zero. Press <kbd>Escape</kbd> and check that focus returns to the search button.
5. Focus an article link, press Ctrl+K or Command+K, then Escape. Focus should return to the link.
6. After getting results, block the `search_json` request in browser developer tools and change the query. Check that a retry instruction replaces the old results and Enter still opens the full search page.

### Feedback form

1. Go to a content page.
2. Find the feedback form below the page outline on desktop or after the article on mobile.
3. Check that “Yes” and “No” appear next to the faces without tooltips. Activate “Yes” with the keyboard. Focus should move to the confirmation, and pressing Tab should reach the comment field.
4. Add further details and submit the comment. Focus should return to the confirmation if it was still on the form.
5. With network throttling enabled, repeat each submission and Tab to a link outside the feedback area while the request is pending. Focus should stay there when the response arrives.
6. In the CMS, check that the feedback and its details are saved, under “Feedback items” in the snippets.
7. Block each feedback request in turn. Check that a retry message appears, the comment survives and the next successful submission restores the confirmation.
8. Resize across 1150px with focus in the comment field. Check that typing continues in the same field. When narrowing the page with an outline link focused, focus should move to “On this page”.

### Themes

1. Switch theme with the toggle in the header. The whole page should change, with readable text and visible focus styles.
2. Reload the page. The theme should stay the same, without a flash of the other theme.
3. Check a content page with a note, a warning and both “Added” and “Changed” version badges in both themes. Check that the badge text has at least 4.5:1 contrast. The Markdown fixtures omit badge markup, so the automated axe test adds sample badges.

### Languages

1. On the homepage, switch to French with the language selector. The French homepage should show, with the interface in French. Try the same switch from Getting started. It should open “Premiers pas”. On Manage pages, verify that the French option explicitly points to the homepage. Repeat with the mobile menu and keyboard.
   Check the focus ring on the filter, the result count announcement and the zero-results message. Switch themes and confirm that the pressed state follows dark mode. Open search, tab to the close button and activate it. Focus should return to the control used to open search.
2. Go to a page that isn’t translated. In production, change `/en/` to `/fr/` in the URL of a page that only exists in English. Locally, go to `/fr/test404/how-to-guides/manage-users-and-roles/`. The “page not found” page should link to the English page.
3. Check a right-to-left layout. Go to an Arabic page, like the homepage at `/ar/`. Check for overlaps and clipped text. Check that the Wagtail logo keeps its orientation. If an Arabic page has directional artwork such as the tutorial icon, check that it follows the reading direction.

### Content editing and moderation

1. In the CMS, go to the “How-to” page.
2. Edit the first page under “How-to”.
3. Preview the page’s contents. The preview should work as expected.
4. Submit the page to the “Moderators approval” workflow.
5. Go to the dashboard and “Request changes” on the newly-submitted page.
6. Go to the page editing UI and cancel the workflow.

Sign in as a CMS superuser and open **Reports → Internal links**. Search for a published page by title, check its linking page count, and select the count to open that page’s Wagtail **Usage** view.

### Cache invalidation

1. In the CMS, change the title of a page that shows in the header menu, and publish it.
2. On the site, go to a different page. The header menu should show the new title.
3. Go to `/llms.txt` for English or the corresponding language index for a translation, such as `/fr/llms.txt`. It should show the new title too.
4. Change the title back and publish.

### Formats for agents

Replace the address with the one of the site you are testing.

```sh
# Markdown for a page, from its own URL. Expect `Content-Type: text/markdown`,
# `Vary: Accept`, `Cache-Control: private`, and a canonical `Link` to the HTML URL.
curl -s -D - -o /dev/null -H 'Accept: text/markdown' http://localhost:8000/en/how-to-guides/
# Markdown for a page, from its Markdown URL. Expect the same canonical `Link`.
curl -s -D - -o /dev/null http://localhost:8000/en/how-to-guides/markdown/
# The same page as HTML, for browsers and clients with no preference.
curl -s -D - -o /dev/null -H 'Accept: */*' http://localhost:8000/en/how-to-guides/
# English index, also available at /en/llms.txt.
curl -s http://localhost:8000/llms.txt
# French index. Expect links to French Markdown pages.
curl -s http://localhost:8000/fr/llms.txt
# Discovery files.
curl -s http://localhost:8000/.well-known/api-catalog
curl -s http://localhost:8000/.well-known/agent-skills/index.json
# MCP tools. Expect `search_docs` and `fetch_docs_page`.
curl -s -X POST http://localhost:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

See [MCP server](mcp.md#development) to test the MCP server with a client.

### Legacy URLs

URLs from the former per-version copies of the content redirect to the current pages:

```sh
# Expect a redirect to /en/how-to-guides/?target_version=7.4.x
curl -s -o /dev/null -w '%{redirect_url}\n' http://localhost:8000/en-7.4.x/how-to-guides/
# Expect a redirect to /en/how-to-guides/
curl -s -o /dev/null -w '%{redirect_url}\n' http://localhost:8000/en/latest/how-to-guides/
```

### Error pages

With `DEBUG` on, locally and on review apps:

1. Go to `/en/test404/missing/`. The “page not found” page should show.
2. Request it as Markdown, with `curl -H 'Accept: text/markdown' http://localhost:8000/en/test404/missing/`. A Markdown “page not found” page should show.
3. Go to `/test500/`. The “server error” page should show.

### Redirects from docs.wagtail.org

The site’s initial content came from the editor manual in Wagtail’s developer documentation. Requests to that manual should all redirect to the guide. This script retrieves the pages they redirect to:

```sh
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/intro.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/getting_started.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/finding_your_way_around/index.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/finding_your_way_around/the_dashboard.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/finding_your_way_around/the_explorer_menu.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/finding_your_way_around/using_search.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/finding_your_way_around/the_explorer_page.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/index.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/selecting_a_page_type.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/creating_body_content.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/inserting_images.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/inserting_links.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/inserting_videos.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/inserting_documents.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/adding_multiple_items.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/required_fields.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/the_promote_tab.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/new_pages/previewing_and_submitting_for_moderation.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/editing_existing_pages.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/copying_aliasing_existing_pages.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/documents_images_snippets/index.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/documents_images_snippets/documents.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/documents_images_snippets/images.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/documents_images_snippets/snippets.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/documents_images_snippets/collections.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/managing_redirects.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/administrator_tasks/index.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/administrator_tasks/managing_users.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/administrator_tasks/managing_workflows.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/administrator_tasks/promoted_search_results.html | grep location
curl --silent -I https://docs.wagtail.org/en/stable/editor_manual/browser_issues.html | grep location
```

For each URL returned by this script, make sure it resolves with a 200 on the site.

These redirects are set up in the `wagtail` project on Read the Docs. To change them, edit `DESIRED` in `scripts/rtd_editor_manual_redirects.py`, then run it with a Read the Docs API token in `RTD_API_TOKEN`, either in your environment or in `.env`:

```sh
scripts/rtd_editor_manual_redirects.py            # preview changes
scripts/rtd_editor_manual_redirects.py --wet-run  # apply them
```

The script starts by listing the redirects it finds, so keep its output in case you need to restore them.
