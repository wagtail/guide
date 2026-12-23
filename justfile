# Task runner: https://github.com/casey/just
# Requires: `uv`, `pnpm`, and `just`.

# Load environment variables from a `.env` file, if present.
set dotenv-load
# Pass recipe arguments through as "$@" so quoted arguments survive.
set positional-arguments

# List all the justfile recipes.
help:
    just --list --list-prefix 'just '

# Build the test fixtures.
buildfixtures *args:
    uv run python manage.py buildfixtures "$@"

# Run all tests.
test: test-backend test-frontend

# Run the backend tests with the test settings.
test-backend:
    DJANGO_SETTINGS_MODULE=apps.guide.settings.test uv run python manage.py test

# Run the frontend tests with Vitest.
test-frontend:
    pnpm test

# Run the backend tests with coverage.
test-coverage:
    DJANGO_SETTINGS_MODULE=apps.guide.settings.test uv run coverage run manage.py test
    uv run coverage report

# Install Playwright browsers (Chromium and Firefox).
e2e-install:
    pnpm run e2e:install

# Run end-to-end tests with Playwright. Builds frontend assets first.
e2e:
    pnpm run build
    pnpm run e2e

# Run end-to-end tests interactively with the Playwright UI.
e2e-ui:
    pnpm run build
    pnpm run e2e:ui

# Open the last Playwright HTML report.
e2e-report:
    pnpm run e2e:report

# Capture Guide screenshots from Bakerydemo, optionally filtered by name.
screenshots filter=".*":
    pnpm exec playwright test -c screenshots --grep "$1"

# Capture and compare against the local reference images.
screenshots-compare filter=".*":
    COMPARE_SCREENSHOTS=1 pnpm exec playwright test -c screenshots --grep "$1"

# List screenshot IDs and descriptions without starting a browser.
screenshots-list:
    pnpm exec playwright test -c screenshots --list --reporter=list

# Open the last screenshot report.
screenshots-report:
    pnpm exec playwright show-report screenshots/report

# Regenerate the axe-core baseline of known accessibility violations.
a11y-baseline:
    pnpm run build
    pnpm run e2e:a11y:update

# Format the backend code with Ruff.
format-backend:
    uv run ruff check . --fix
    uv run ruff format .

# Format the frontend code with Oxfmt.
format-frontend:
    pnpm run format

# Run all formatters.
format: format-backend format-frontend

# Lint the backend code with Ruff.
lint-backend:
    uv run ruff check .
    uv run ruff format --check .

# Lint the frontend code with Oxlint, Oxfmt, and Stylelint.
lint-frontend:
    pnpm run lint

# Type-check the frontend and tests.
typecheck:
    pnpm run typecheck

# Run all linters.
lint: lint-backend lint-frontend

# Install frontend dependencies and build the static files.
frontend:
    pnpm install --frozen-lockfile
    pnpm run build

# Install backend dependencies and initialise the database.
backend:
    uv sync
    uv run python manage.py migrate
    uv run python manage.py createcachetable
    uv run python manage.py createsuperuser

# Run the development server.
run:
    uv run python manage.py runserver

# Generate and compile translation strings.
translations: makemessages compilemessages

# Generate translation strings.
makemessages:
    cd apps && uv run python ../manage.py makemessages --all --no-location

# Compile translation strings.
compilemessages:
    cd apps && uv run python ../manage.py compilemessages

# Evaluate translation quality of candidate LLMs with Inspect AI (Scaleway).
eval-translations *ARGS:
    ./content/evals/translations-inspect_ai/translation_task.py "$@"

# Export Wagtail admin UI translations as eval glossaries, per language code.
eval-glossary *LANGS="ar":
    uv run python content/evals/translations-inspect_ai/export_glossary.py {{ LANGS }}

# Run the Promptfoo translation eval across all candidate models (Scaleway).
eval-promptfoo *ARGS:
    pnpm dlx --allow-build=esbuild promptfoo@latest eval -c content/evals/translations/translations.yaml "$@"

# Browse Promptfoo translation eval results.
eval-promptfoo-view:
    pnpm dlx --allow-build=esbuild promptfoo@latest view --yes

# Where the agent readiness eval keeps its empty working directory and proxy log:
# outside the repository, so that no arm can read the guide's content copy.
eval_agents_cache := env("XDG_CACHE_HOME", env("HOME") / ".cache") / "guide-agent-eval"

# Install Promptfoo and the agent SDKs together so it can resolve the providers.
eval-agents-init:
    mkdir -p "{{ eval_agents_cache }}/promptfoo" "{{ eval_agents_cache }}/opencode"
    pnpm --dir "{{ eval_agents_cache }}/promptfoo" add --ignore-workspace --save-exact --allow-build=esbuild promptfoo@0.128.0 @anthropic-ai/claude-agent-sdk@0.3.353 @openai/codex-sdk@0.179.0
    pnpm --dir "{{ eval_agents_cache }}/opencode" add --ignore-workspace --save-exact --allow-build=opencode-ai opencode-ai@1.19.6

# Run the proxy that logs agents' guide requests, forwarding them to the local
# development server (`local`) or to the live site (`prod`). Port 8899 serves
# the site as it is, port 8898 a plain site without agent readiness features.
eval-agents-proxy target="local":
    mkdir -p "{{ eval_agents_cache }}"
    EVAL_PROXY_LOG="{{ eval_agents_cache }}/requests.jsonl" \
    uvx --from mitmproxy==12.2.3 mitmdump --mode regular@8899 --mode regular@8898 \
        --allow-hosts '^guide\.wagtail\.org(:443)?$' \
        {{ if target == "local" { "--map-remote '|https://guide\\.wagtail\\.org/|http://localhost:8000/'" } else { "" } }} \
        -s content/evals/agent-readiness/proxy.py

# Check the agent readiness eval's cases against their checks, without calling a model.
eval-agents-check:
    uv run python content/evals/agent-readiness/graders/check_cases.py

# Run the agent readiness eval on a Claude model (like `just eval-agents claude-haiku-5-5 --repeat 3`).
eval-agents model="claude-sonnet-5-5" *ARGS: eval-agents-check
    @test -d "{{ eval_agents_cache }}/promptfoo"/node_modules/@anthropic-ai/claude-agent-sdk || { echo 'Claude Agent SDK not found - run `just eval-agents-init`'; exit 1; }
    @curl -s -o /dev/null http://127.0.0.1:8899 || { echo 'Proxy not running - start `just eval-agents-proxy` in another terminal'; exit 1; }
    mkdir -p "{{ eval_agents_cache }}/empty"
    # The CA bundle curl uses in the web+curl arm: system certificates and the proxy's.
    cat /etc/ssl/cert.pem "$HOME/.mitmproxy/mitmproxy-ca-cert.pem" > "{{ eval_agents_cache }}/ca-bundle.pem"
    # `shift` drops the model, so "$@" passes the other arguments through quoted.
    shift; \
    HTTPS_PROXY=http://127.0.0.1:8899 \
    NODE_EXTRA_CA_CERTS="$HOME/.mitmproxy/mitmproxy-ca-cert.pem" \
    EVAL_AGENTS_MODEL="{{ model }}" \
    EVAL_AGENTS_FIXTURES="{{ eval_agents_cache }}" \
    PROMPTFOO_PYTHON="$PWD/.venv/bin/python" \
    "{{ eval_agents_cache }}/promptfoo/node_modules/.bin/promptfoo" eval -c content/evals/agent-readiness/agent-readiness.yaml --no-cache "$@"

# Run the agent readiness eval on OpenCode, with a model in OpenCode's
# `provider/model` format (like `just eval-agents-opencode openai/gpt-5.4-mini`).
# OpenCode reads the provider's API key from your environment, like
# OPENAI_API_KEY, or from `.env` in the eval cache's `opencode` directory.
eval-agents-opencode model *ARGS: eval-agents-check
    @test -x "{{ eval_agents_cache }}/opencode/node_modules/.bin/opencode" || { echo 'OpenCode not found - run `just eval-agents-init`'; exit 1; }
    @curl -s -o /dev/null http://127.0.0.1:8899 || { echo 'Proxy not running - start `just eval-agents-proxy` in another terminal'; exit 1; }
    mkdir -p "{{ eval_agents_cache }}/empty"
    shift; \
    if [ -f "{{ eval_agents_cache }}/opencode/.env" ]; then set -a; . "{{ eval_agents_cache }}/opencode/.env"; set +a; fi; \
    HTTPS_PROXY=http://127.0.0.1:8899 \
    NODE_EXTRA_CA_CERTS="$HOME/.mitmproxy/mitmproxy-ca-cert.pem" \
    EVAL_AGENTS_MODEL="{{ model }}" \
    EVAL_AGENTS_FIXTURES="{{ eval_agents_cache }}" \
    EVAL_AGENTS_OPENCODE="{{ eval_agents_cache }}/opencode/node_modules/.bin/opencode" \
    PROMPTFOO_PYTHON="$PWD/.venv/bin/python" \
    "{{ eval_agents_cache }}/promptfoo/node_modules/.bin/promptfoo" eval -c content/evals/agent-readiness/agent-readiness-opencode.yaml --no-cache "$@"

# Take a snapshot of agents answering with the live guide: Claude Code, Codex and
# OpenCode with their native tools, every case five times. Needs a Claude Code
# login, and OPENAI_API_KEY, TENSORX_API_KEY, TENSORX_BASE_URL and EXA_API_KEY.
# Pass promptfoo arguments, like `--filter-providers '^codex/'`.
eval-agents-snapshot *ARGS: eval-agents-check
    @test -d "{{ eval_agents_cache }}/promptfoo"/node_modules/@openai/codex-sdk || { echo 'Codex SDK not found - run `just eval-agents-init`'; exit 1; }
    @test -x "{{ eval_agents_cache }}/opencode/node_modules/.bin/opencode" || { echo 'OpenCode not found - run `just eval-agents-init`'; exit 1; }
    @for key in OPENAI_API_KEY TENSORX_API_KEY TENSORX_BASE_URL EXA_API_KEY; do \
        printenv "$key" > /dev/null || { echo "$key is not set"; exit 1; }; \
    done
    mkdir -p "{{ eval_agents_cache }}/empty" "{{ eval_agents_cache }}/codex-home" "{{ eval_agents_cache }}/home"
    EVAL_AGENTS_FIXTURES="{{ eval_agents_cache }}" \
    EVAL_AGENTS_OPENCODE="{{ eval_agents_cache }}/opencode/node_modules/.bin/opencode" \
    PROMPTFOO_PYTHON="$PWD/.venv/bin/python" \
    "{{ eval_agents_cache }}/promptfoo/node_modules/.bin/promptfoo" eval -c content/evals/agent-readiness/agent-readiness-snapshot.yaml --no-cache --repeat 5 "$@"

# Browse agent readiness eval results.
eval-agents-view:
    "{{ eval_agents_cache }}/promptfoo/node_modules/.bin/promptfoo" view --yes

# Run the cross-harness benchmark in isolated Harbor containers.
eval-agents-harbor *ARGS:
    uv run --project content/evals/agent-readiness-harbor python content/evals/agent-readiness-harbor/scripts/runner.py "$@"

# Offline checks for the Harbor adapter and reporting.
eval-agents-harbor-test:
    PYTHONPATH=content/evals/agent-readiness-harbor/scripts uv run --project content/evals/agent-readiness-harbor python -m unittest discover -s content/evals/agent-readiness-harbor/tests -p 'test_*.py'

# Access Harbor's own viewer, job management and analysis commands.
eval-agents-harbor-cli *ARGS:
    PYTHONPATH=content/evals/agent-readiness-harbor/scripts uv run --project content/evals/agent-readiness-harbor harbor "$@"

# Extract technique evidence from saved benchmark traces without paid calls.
eval-agents-traces *ARGS:
    uv run --project content/evals/agent-readiness-harbor python content/evals/agent-readiness-harbor/scripts/trace_analysis.py "$@"

# Review whitelisted trace evidence using Harbor's native analyzer (paid).
eval-agents-trace-review *ARGS:
    uv run --project content/evals/agent-readiness-harbor python content/evals/agent-readiness-harbor/scripts/trace_review.py "$@"

# Browse translation eval results in the Inspect viewer.
eval-view:
    uvx --from inspect-ai --python 3.12 inspect view --log-dir content/evals/translations-inspect_ai/logs

# Try related pages with a disposable PostgreSQL database and local LM Studio.
related-pages mode="demo":
    #!/usr/bin/env bash
    set -euo pipefail
    if [[ "$1" != test && "$1" != demo ]]; then
        echo "Usage: just related-pages [demo|test]" >&2
        exit 1
    fi
    if [[ ! -f apps/frontend/static/manifest.json ]]; then just frontend; fi
    db=$(docker run --rm -d -p 127.0.0.1::5432 \
        -e POSTGRES_USER=guide -e POSTGRES_HOST_AUTH_METHOD=trust pgvector/pgvector:pg18)
    trap 'docker stop "$db" >/dev/null' EXIT
    address=$(docker port "$db" 5432/tcp)
    export DATABASE_URL="postgres://guide@${address}/guide"
    for i in {1..30}; do
        if docker exec "$db" pg_isready -q -h 127.0.0.1 -U guide; then break; fi
        sleep 1
    done
    if [[ "$1" == test ]]; then
        DJANGO_SETTINGS_MODULE=apps.guide.settings.test uv run python manage.py test \
            apps.core.tests.test_related_pages apps.core.tests.test_vector_indexes
        exit
    fi
    export DJANGO_SETTINGS_MODULE=apps.guide.settings.related_pages
    uv run python manage.py migrate --noinput --verbosity 0
    uv run python manage.py buildfixtures --skip-images
    uv run python manage.py rebuild_indexes PageIndex
    uv run python manage.py runserver --noreload
