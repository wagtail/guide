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

For changes to templates, styles or scripts, follow the [manual QA scenarios](docs/development/testing.md#manual-qa) for the components you touch.

Update the docs in the same pull request as the change they describe.

## Coding style & naming conventions

Defined in `ruff.toml`, `vite.config.ts` (Oxlint and Oxfmt), `stylelint.config.mjs`:

- **Python**: 4 spaces indent, `ruff format` (line-length 88, target py312)
- **TypeScript**: `oxlint` via Vite+ (`vp lint`), with `correctness`, `suspicious` and `perf` rules as errors
- **Formatting**: `oxfmt` via Vite+ (`vp fmt`) for TypeScript, SCSS, JSON, YAML and Markdown (`singleQuote`, `trailingComma: all`)
- **SCSS/CSS**: `stylelint` with `@wagtail/stylelint-config-wagtail` (strict color values)
- **Tests**: Python modules named `test_*.py`, classes named `Test*`, methods named `test_*`. TypeScript tests use Vitest (`vp test`), in `*.test.ts` files next to the code

Keep migrations focused. Preserve existing call sites and formatting where possible, and avoid mechanical edits that the migration does not require.

## Commit & pull request guidelines

- Be concise and to the point. Explain rationales that aren’t obvious.
- Commit messages must be a single line, short, sentence case, imperative summary. Do not add a description body unless explicitly asked.
- Always add a disclaimer to the PR description mentioning how AI agents are involved with the contribution.
- Do not add commits unrelated to the PR — check commit history against upstream main before pushing.
