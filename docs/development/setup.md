# Development setup

How to run the site on your machine, directly or with Docker.

We assume basic knowledge of Node, Vite, Python, Django and Wagtail.

## Requirements

- Git
- Python (see `.python-version`)
- [uv](https://docs.astral.sh/uv/)
- [just](https://github.com/casey/just)
- Node (see `.node-version`). We recommend [fnm](https://github.com/Schniz/fnm) to switch to the right version.
- [pnpm](https://pnpm.io/installation) (the version is pinned in `package.json`).

## Set up the project

```sh
git clone https://github.com/wagtail/guide.git
cd guide
just backend
just frontend
just buildfixtures
```

- `just backend` installs the Python dependencies, creates the database and the cache table, and prompts you to create a superuser.
- `just frontend` installs the Node dependencies and builds the static files.
- `just buildfixtures` builds the English page tree from the [synced Markdown](../../content/README.md) in `content/en/`, in the order listed in `llms.txt`. It adds sample homepages and Getting started pages in Arabic, French, German, Icelandic and Brazilian Portuguese. It also creates an `admin` user with the password `changeme`, if there isn’t one.

`just buildfixtures` deletes all existing pages, images, documents and collections first. Don’t run it on a database you want to keep.

The command downloads images from `guide-media.wagtail.org` and imports them into Wagtail. It reuses downloads from `media/fixture-downloads/` on subsequent runs. Delete that directory to refresh the images. Unavailable images appear as alt text. For an offline build, use `just buildfixtures --skip-images`, as the browser tests do.

## Run the site

```sh
just run
```

The site is at [http://127.0.0.1:8000](http://127.0.0.1:8000), and the CMS at [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin).

To rebuild the static files as you change them, run `pnpm start` in another terminal.

`uv` manages the project’s virtual environment, so there’s no need to activate it. To run a command in the environment, prefix it with `uv run`, for example `uv run python manage.py shell`.

## Isolated demo with indexed content

Run `just demo-build` once, then `just demo` to serve the [local guide](http://127.0.0.1:8016/en/). The demo uses the same fixture builder and admin account described above. Its SQLite database, image downloads and media live in `.cache/guide-demo/`. Stop the demo before running `just demo-build` again. Rebuilding replaces demo content and rebuilds the search index. Restarting with `just demo` preserves edits.

Try [Manage pages](http://127.0.0.1:8016/en/how-to-guides/manage-pages/) for a nested outline and screenshots. Search for “autosave” to test body text, then compare the [Markdown page](http://127.0.0.1:8016/en/how-to-guides/manage-pages/markdown/) and [index](http://127.0.0.1:8016/llms.txt). The snapshot provides modification dates but omits original publication dates. The demo imports the Markdown as rich text, so annotated blocks and alerts can look different from production. Static discovery catalogs in `public/` still refer to the production domain.

## Everyday commands

Run `just` to list all recipes. The ones you will use most:

| Command             | Purpose                                                                                      |
| ------------------- | -------------------------------------------------------------------------------------------- |
| `just run`          | Run the development server.                                                                  |
| `just test`         | Run the backend (Django) and frontend (Vitest) tests.                                        |
| `just vale`         | Run optional [Vale checks](../content/quality.md#fast-checks-with-vale) on English Markdown. |
| `just vale-test`    | Run the examples for the guide’s Vale rules.                                                 |
| `just lint`         | Lint the project with Ruff, Oxlint, Oxfmt and Stylelint.                                     |
| `just e2e`          | Run the end-to-end and accessibility tests.                                                  |
| `just format`       | Format the project files, including Markdown.                                                |
| `just translations` | Generate and compile the interface’s translation strings.                                    |

See [Testing and QA](testing.md) for more on tests.

## Configuration

- The project uses the `apps.guide.settings.dev` settings by default. Tests use `apps.guide.settings.test`, and production `apps.guide.settings.production`.
- To override environment variables, copy [`.env.example`](../../.env.example) to `.env` at the root of the project. `just` loads `.env` automatically.
- The database is SQLite by default. Set `DATABASE_URL` to use PostgreSQL, like production and CI do.
- For settings specific to your machine, create `apps/guide/settings/local.py`. The `local.py.example` file next to it configures Wagtail AI with a local LLM.

## Git hooks

`prek.toml` defines git hooks that run the formatters and linters on commit. To use them, install [prek](https://prek.j178.dev) and run `prek install`.

## Wagtail CLI

The [Wagtail CLI](https://wagtail.github.io/wagtail-cli/) (`wt`, from the `wagtail-cli` package) reads and writes content from the terminal, including via the Wagtail API.

To start, copy the example configuration and fill in the API base URL and a token. Keep the token private.

```sh
cp .wagtail-cli.example.toml .wagtail-cli.toml
# Generate a token.
uv run wt api_tokens create --user=<username> --name=<token name>
```

## Docker

1. For local overrides, copy [`.env.example`](../../.env.example) to `.env` and adjust the settings you need.
2. Build and start the development container with `docker compose up --remove-orphans`. This starts the server in the foreground. To run it in the background, add `-d`.
3. In another terminal, open a shell in the container with `docker compose exec web bash`.
4. From that shell, run `just backend` to set up the database, and `just frontend` to build the static files. The container bundles Python, Node and pnpm, so every other `just` recipe works as it does on the host.
5. Open the site at `http://localhost:8000`.
6. To stop the container, run `docker compose down`.

Code changes are picked up automatically. Only rebuild the image when dependencies change, with `docker compose build`.

## Production data

To work with a copy of the production database, see [Database management](hosting-environment.md#database).
