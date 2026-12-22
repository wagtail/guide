# AGENTS instructions

Important context for AI coding agents working on this project.

## Development commands

> **Note:** Run commands via `just`, which invokes `uv` to manage the virtual environment automatically.

- `just lint`: Lint the project.
- `just typecheck`: Run strict TypeScript checks.
- `just format`: Format project files.
- `just test`: Run backend (Django) and frontend (Vitest) tests.
- `just e2e`: Run end-to-end tests with Playwright (requires `just e2e-install` first; stop any dev server on :8000 before running). Includes axe-core accessibility scans that fail on violations not in the `tests/e2e/axe-baseline.json` baseline.
- `just a11y-baseline`: Regenerate the axe-core baseline of known accessibility violations (same requirements as `just e2e`).
- `just translations`: Generate and compile translation strings.

## Setup & run commands

- `just backend`:Build the backend.
- `just frontend`:Build the frontend.
- `just buildfixtures`:Build the test fixtures.
- `just run`: Run the development server.

## Docker setup

Create a `.env` file in the project root with:

```
ALLOWED_HOSTS=localhost
PORT=8000
SECRET_KEY=some-random-secret
DJANGO_SETTINGS_MODULE=apps.guide.settings.dev
```

### Docker commands

- `docker compose up --remove-orphans`: Build (if needed) and run the container.
- `docker compose exec web bash`: Open a shell in the container. The container bundles Python, Node and pnpm, so the same `just` commands (e.g. `just backend`, `just frontend`) work from there.
- `docker compose build`: Rebuild the image after a dependency change.

## Documentation

Contributor documentation is in `docs/`, listed by role in `docs/README.md`:

- `docs/development/architecture.md`: how the site is built. Read it before working in an unfamiliar part of the code.
- `docs/design-goals.md`: browser, language and accessibility support, and other goals to weigh changes against.
- `docs/development/testing.md`: automated checks and manual QA scenarios.
- `docs/content/style-guide.md`: writing style for the guide’s content.

Update the docs in the same pull request as the change they describe.

## Coding style & naming conventions

Defined in `ruff.toml`, `vite.config.ts` (Oxlint and Oxfmt), `stylelint.config.mjs`:

- **Python**: 4 spaces indent, `ruff format` (line-length 88, target py312)
- **TypeScript**: `oxlint` via Vite+ (`vp lint`), with `correctness`, `suspicious` and `perf` rules as errors
- **Formatting**: `oxfmt` via Vite+ (`vp fmt`) for TypeScript, SCSS, JSON, YAML and Markdown (`singleQuote`, `trailingComma: all`)
- **SCSS/CSS**: `stylelint` with `@wagtail/stylelint-config-wagtail` (strict color values)
- **Tests**: Python modules named `test_*.py`, classes named `Test*`, methods named `test_*`. TypeScript tests use Vitest (`vp test`), in `*.test.ts` files next to the code

Keep migrations focused. Preserve existing call sites and formatting where possible, and avoid mechanical edits that the migration does not require.

## Accessibility

Target WCAG 2.2 AA (see `ACCESSIBILITY.md`). When changing templates, SCSS or JS:

- **Structure**: use semantic headings in order (one `h1` per page, no skipped levels) and landmark elements (`header`, `nav`, `main`, `footer`) rather than styled `div`s.
- **Accessible names**: every interactive control needs a programmatic name — visible text, `aria-label`, or `aria-labelledby`. Icons/buttons with no text must not rely on `placeholder` or `title`.
- **Keyboard & focus**: everything reachable by mouse must be reachable by keyboard, in DOM order; keep a visible `:focus-visible` style in SCSS; use `<button>`/`<a href>` (not click handlers on `div`s). Modal dialogs trap focus and support `Esc` to close; menus and disclosures move focus appropriately and support `Esc` without trapping focus unless they are modal.
- **Live updates**: use persistent live regions (`aria-live="polite"` / `role="status"`, created once and reused) only for meaningful, concise status results — e.g. search completion, form success/error. For expanding controls, set state attributes such as `aria-expanded` instead of announcing every DOM change. Preserve focused controls; move focus explicitly only when an update removes the focused element.
- **RTL**: the site renders `dir="rtl"` for Arabic (`LANGUAGE_BIDI` in `apps/core/templates/base.html`). Use logical CSS properties (`margin-inline-start`, not `margin-left`). Mirror directional icons/controls (arrows, chevrons, progress) only when semantically appropriate; keep non-directional logos and imagery fixed. Test with `/ar/`.
- **axe baseline**: `just e2e` runs axe-core on key pages (desktop + mobile viewports) and fails on violations not in `tests/e2e/axe-baseline.json`. New violations fail CI — fix them. Regenerate the baseline via `just a11y-baseline` after fixes, to prune the fixed entries (stale entries can hide recurrences), or when accepting intentional / pre-existing tracked violations — explain which in the PR.

See `tests/e2e/accessibility.spec.js` for the scanned pages and `a11y-baseline.js` for how violations are compared.

## Commit & pull request guidelines

- Be concise and to the point. Explain rationales that aren’t obvious.
- Commit messages must be a single line, short, sentence case, imperative summary. Do not add a description body unless explicitly asked.
- Always add a disclaimer to the PR description mentioning how AI agents are involved with the contribution.
- Do not add commits unrelated to the PR — check commit history against upstream main before pushing.
