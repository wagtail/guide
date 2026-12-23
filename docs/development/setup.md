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
- `just buildfixtures` builds the English page tree from the [synced Markdown](../../content/README.md) in `content/en/`, in the order listed in `llms.txt`. It adds sample homepages in French, Portuguese (Brazil) and Arabic. It also creates an `admin` user with the password `changeme`, if there isn’t one.

`just buildfixtures` deletes all existing pages, images, documents and collections first. Don’t run it on a database you want to keep.

The command downloads images from `guide-media.wagtail.org` and imports them into Wagtail. It reuses downloads from `media/fixture-downloads/` on subsequent runs. Delete that directory to refresh the images. Unavailable images appear as alt text. For an offline build, use `just buildfixtures --skip-images`, as the browser tests do.

## Run the site

```sh
just run
```

The site is at [http://127.0.0.1:8000](http://127.0.0.1:8000), and the CMS at [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin).

To rebuild the static files as you change them, run `pnpm start` in another terminal.

`uv` manages the project’s virtual environment, so there’s no need to activate it. To run a command in the environment, prefix it with `uv run`, for example `uv run python manage.py shell`.

## Everyday commands

Run `just` to list all recipes. The ones you will use most:

| Command             | Purpose                                                   |
| ------------------- | --------------------------------------------------------- |
| `just run`          | Run the development server.                               |
| `just test`         | Run the backend (Django) and frontend (Vitest) tests.     |
| `just lint`         | Lint the project with Ruff, Oxlint, Oxfmt and Stylelint.  |
| `just e2e`          | Run the end-to-end and accessibility tests.               |
| `just format`       | Format the project files, including Markdown.             |
| `just translations` | Generate and compile the interface’s translation strings. |

See [Testing and QA](testing.md) for more on tests.

## Configuration

- The project uses the `apps.guide.settings.dev` settings by default. Tests use `apps.guide.settings.test`, and production `apps.guide.settings.production`.
- To override environment variables, copy [`.env.example`](../../.env.example) to `.env` at the root of the project. `just` loads `.env` automatically.
- The database is SQLite by default. Set `DATABASE_URL` to use PostgreSQL, like production and CI do.
- For settings specific to your machine, create `apps/guide/settings/local.py`. The `local.py.example` file next to it configures Wagtail AI with a local LLM.

## Related pages

You can choose and reorder up to five related pages on any homepage or content page, including with SQLite. Suggestions also need PostgreSQL with pgvector and an embedding model.

Run `just related-pages test` with Docker running to test indexing and the CMS suggestion endpoint. This uses real pgvector and fixed test vectors, so you don’t need an API key or a model.

To try the editor workflow with local embeddings:

1. Run `just frontend` once. Start the LM Studio server at `http://127.0.0.1:1234/v1` with `text-embedding-nomic-embed-text-v1.5` available.
2. Run `just related-pages`. It starts a disposable PostgreSQL 18 container, builds sample pages without images, embeds them locally and starts the site. Stopping the command removes the database.
3. Sign in at [the local CMS](http://127.0.0.1:8000/admin/) as `admin` with password `changeme`. Edit **Manage images** and click **Suggest** under **Related pages**. Check the links, reorder or remove any you don’t want, then publish.
4. Check the list on [Manage images](http://127.0.0.1:8000/en/how-to-guides/manage-images/) and its [Markdown version](http://127.0.0.1:8000/en/how-to-guides/manage-images/markdown/).

For an existing PostgreSQL development database, use the [embedding settings and rebuild command](hosting-environment.md#related-page-suggestions).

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
