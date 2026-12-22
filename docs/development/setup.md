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
- `just buildfixtures` creates sample content: a homepage in English, French, Portuguese (Brazil) and Arabic, and four sections of English pages. It also creates an `admin` user with the password `changeme`, if there isn’t one.

`just buildfixtures` deletes all existing pages, images, documents and collections first. Don’t run it on a database you want to keep.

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

### Moving local data from PostgreSQL 17 to 18

Docker Compose starts PostgreSQL 18 with a new `pgdata18` volume. If you only need sample data, follow the setup steps above. The old `pgdata` volume stays intact.

To keep your local data, run these commands **with the PostgreSQL 17 Compose file** before updating your checkout. If you’ve already updated, switch back to the previous revision for this step.

```sh
docker compose stop web
docker compose up -d --wait db
mkdir -p database_dumps
docker compose exec -T db pg_dump -Fc guide > database_dumps/guide-17.dump
docker compose down
```

After updating your checkout, restore into the empty PostgreSQL 18 database before running migrations or building fixtures. Use the same Compose project name throughout.

```sh
docker compose up -d --wait db
docker compose exec -T db pg_restore --exit-on-error -d guide < database_dumps/guide-17.dump
docker compose run --rm web uv run python manage.py migrate
```

Start the site with `docker compose up` and check your content. Skip `just buildfixtures`, which would replace the restored pages.

## Production data

To work with a copy of the production database, see [Database management](hosting-environment.md#database).
