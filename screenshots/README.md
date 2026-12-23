# Guide screenshots

These Playwright scenarios capture the English Wagtail admin on [Bakerydemo](https://github.com/wagtail/bakerydemo). Run `just screenshots-list` from the Guide repository to see the generated IDs and labels without starting a browser.

## Design goals

- **Make the whole collection easy to scan.** We expect around 500 screenshots. Keep common scenarios short, group them by feature and derive the catalogue and filenames from the same entries. The labels help contributors find a screen. Write alt text in the CMS for the reader and the surrounding page.
- **Keep release work simple.** We take screenshots about four times a year. A single local Chromium run against stock Bakerydemo keeps setup small and makes individual failures easy to reproduce. We prioritise predictable captures over speed.
- **Show the current interface.** Preserve the task each image illustrates as Wagtail changes. Adjust framing, sample content and highlights when a control moves. Use real interactions and wait for visible results.
- **Keep the DSL small.** Use the Guide’s existing Playwright installation. Common actions have short helpers. Use ordinary Playwright for unusual interactions so contributors can debug them without learning more configuration options.
- **Keep review separate from capture.** Store the scenarios here and keep images out of Git. Compare against local references to find what changed for a release. Only a reviewer replaces approved images.

## Set up Bakerydemo

Use a separate checkout of upstream Bakerydemo with the Wagtail release you want to document. Follow its local setup instructions, including `python manage.py migrate` and `python manage.py load_initial_data` on a fresh database. The scenarios use the sample page IDs and the demo accounts `admin`, `editor` and `moderator`, each with the password `changeme`.

The alias editor example needs an alias, which the stock fixtures don’t include. In the **disposable Bakerydemo checkout**, run this once after loading the fixtures. It creates a live alias of About under the homepage. The screenshot runner looks it up by its URL and never creates it itself.

```sh
python manage.py shell -c "
from wagtail.models import Page
home = Page.objects.get(pk=60)
if not home.get_children().filter(slug='about-alias').exists():
    Page.objects.get(pk=76).specific.create_alias(parent=home, update_slug='about-alias')
"
```

The moderation screenshots need a page with changes requested. On the same disposable site, use the default console email backend and run this once. It submits “Tracking Wild Yeast” for review and returns it to the editor with a comment. Keep “Southern Cornbread” awaiting review. The captures only open the menus and dialogs.

```sh
python manage.py shell -c "
from django.contrib.auth import get_user_model
from wagtail.models import Page
users = get_user_model().objects
page = Page.objects.get(pk=62, title='Tracking Wild Yeast')
if not page.current_workflow_state:
    state = page.get_workflow().start(page, users.get(username='editor'))
    state.current_task_state.reject(
        user=users.get(username='moderator'),
        comment='Please explain what wild yeast is in the introduction.',
    )
"
```

The Skillet Cornbread document in this version of Bakerydemo references a filename with a suffix. Copy the bundled PDF to that name in the local demo so the editor can show its size and download link.

```sh
cp -n bakerydemo/media/documents/Cookbook_Skillet_Cornbread.pdf bakerydemo/media/documents/Cookbook_Skillet_Cornbread_CUlyevp.pdf
```

Start Bakerydemo with `python manage.py runserver`. The default address is `http://127.0.0.1:8000`. If the Guide is using that port, start Bakerydemo on another port and set `BAKERYDEMO_URL` in the Guide shell, for example `export BAKERYDEMO_URL=http://127.0.0.1:8123`. Use a local demo with disposable data. Each scenario gets a fresh browser context, but they share the demo database.

We verified the scenarios with [Bakerydemo at b9db427](https://github.com/wagtail/bakerydemo/tree/b9db42707b62473786a4583d491ecb36aa327972) and Wagtail 8.1. The embedded video example on “Desserts with Benefits” needs network access to load the YouTube thumbnail. The suite uses Wagtail’s default avatar and suppresses update checks to avoid unrelated changes between runs.

## Capture and review

Run `just e2e-install` once in the Guide checkout to install Playwright browsers. The screenshot suite runs in Chromium.

```sh
just screenshots
just screenshots standardpage
just screenshots 'Click Choose an image'
just screenshots-compare
just screenshots-report
```

Both capture commands accept a regular expression matching the Playwright test title, which includes the generated ID and label. The third example selects the image chooser.

- `just screenshots` writes PNGs to `screenshots/output/`. A filtered run leaves unrelated files in place. Check the report for the successful captures from the latest run.
- `just screenshots-compare` takes fresh captures and compares them with matching filenames in `screenshots/reference/`. Missing or changed images fail the check. Neither command updates references.
- `just screenshots-report` opens the last HTML report with the captures and any visual differences. After reviewing the results, manually copy the approved PNGs into the reference folder for the next comparison.

All images, results and reports are ignored by Git. Use the same operating system, browser version and demo data for comparisons. Dates and changes to the demo content can also cause differences.

## Add a scenario

Add an object to a feature file under [scenarios](scenarios/). Register new files in [capture.spec.ts](capture.spec.ts).

```ts
{ url: '/admin/reports/workflow/', frame: '.content' },
{
  url: '/admin/',
  steps: [click('Pages'), waitFor('.sidebar-panel a:focus')],
  highlight: '.c-page-explorer__item:first-child',
  inset: true,
},
```

The second entry gets the label `/admin/ → Click Pages` and the filename `dashboard-click-pages.png`. Changing the URL or action names changes the filename. Waits, selectors and framing have no effect on it. If two shots share a URL and actions, add a short `variant` such as `'Mobile'` to distinguish them. The suite checks for duplicate filenames before opening the browser.

Set `user` to `'editor'` or `'moderator'` when the controls depend on the account. The default is `'admin'`. Use a distinct variant if two accounts visit the same URL with the same steps.

### Frame the image

| `frame`               | Result                                                        |
| --------------------- | ------------------------------------------------------------- |
| Omitted               | Default 1280 × 800 viewport                                   |
| `'main'`              | Crop to the main element at the default size                  |
| `[1280, 500]`         | Capture a 1280 × 500 viewport                                 |
| `[1280, 500, 'main']` | Set the viewport to 1280 × 500, then crop to the main element |

Use `highlight` for a red outline, `inset: true` for an outline inside a clipped edge, and `hide` for an array of CSS selectors to remove from the layout during capture. Set `highlight` to a CSS selector or an array of selectors to outline several controls.

### Add interactions

List actions in order in `steps`. The [helpers](scenario.ts) use the visible action names in the catalogue and report.

- `click('Pages')` and `hover('Actions')` find a button by its exact accessible name. Pass a selector as the second argument to target another element, for example `click('Anadama', '[data-object-id="34"]')`.
- `waitFor('.sidebar-panel a:focus')` waits for a visible element without adding a label.
- `step('Select body text', async (page) => { … })` names a custom Playwright action. See [the editor scenarios](scenarios/editor.ts) for an example.
