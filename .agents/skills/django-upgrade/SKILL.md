---
name: django-upgrade
description: Upgrading Django (or Wagtail-adjacent Django dependencies) in the wagtail/guide project. Use this skill whenever the user asks to upgrade Django, bump Django version, migrate settings deprecated in a new Django release (for example CSP, SECURE_*, STORAGES), or verify the project still works after a Django upgrade — even if they just say "upgrade our Django".
---

# Upgrading Django in wagtail/guide

This project is a Wagtail site built on Django, managed with `uv` (Python) and `npm` (frontend), orchestrated by `just`. Prior art: PR #444 upgraded the project from Django 5.2 to 6.0 and migrated `django-csp` to Django's built-in CSP support. Read the current `pyproject.toml` first to see which version range you are upgrading from and to.

## Method

1. **Read the release notes and deprecations list** for the target Django version (docs.djangoproject.com release notes, especially the "Features removed" and "Miscellaneous" sections). Build a checklist of anything the project might use — settings, `Model.save()` signatures, `URLField` defaults, `DEFAULT_AUTO_FIELD`.
2. **Bump the dependency** in `pyproject.toml` as a single new constraint range (for example `"django==6.1.*"` — this project pins a minor line, not `>=`). Bump related packages that must move together (for example `wagtail-localize` needed `>=1.13` for Django 6.0). Then `just backend` so `uv` resolves and installs.
3. **Migrate settings to the built-in replacements.** For Django 6.0, replace `django-csp` with Django's built-in CSP support: remove `django-csp` from `pyproject.toml` and `INSTALLED_APPS`, replace its middleware with `django.middleware.csp.ContentSecurityPolicyMiddleware`, and move the policies into the `SECURE_CSP` setting (dict form) in `apps/guide/settings/base.py`, with production-only overrides in `apps/guide/settings/production.py`. Audit the settings files for stale settings as well: `SECURE_BROWSER_XSS_FILTER` was removed in Django 4.0 and can remain silently ignored, so explicitly search for and delete obsolete settings rather than relying on system checks to detect them.
4. **Run the QA matrix** (below) before considering the upgrade done. System checks do not replace the stale-setting audit or CSP response-header check.

## QA matrix

Run all of these; every row must pass before you finish.

| Check                             | Command                                                                                                    | What it catches                                                                              |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Lint                              | `just lint`                                                                                                | Backend and frontend breakage                                                                |
| Tests                             | `just test`                                                                                                | Backend (Django) + frontend (Vitest) regressions                                             |
| System checks                     | `DJANGO_SETTINGS_MODULE=apps.guide.settings.test uv run python manage.py check`                            | Missing apps, invalid config                                                                 |
| CSP response (when migrating CSP) | Run `just run`, then inspect a page response with `curl -I http://127.0.0.1:8000/` or browser devtools     | `Content-Security-Policy` is present and contains the intended directives                    |
| Migrations drift                  | `DJANGO_SETTINGS_MODULE=apps.guide.settings.test uv run python manage.py makemigrations --check --dry-run` | Model/field behaviour changes (for example `URLField` scheme default)                        |
| Deprecation warnings              | `DJANGO_SETTINGS_MODULE=apps.guide.settings.test uv run python -Wa manage.py test`                         | Uses of APIs deprecated in the new version — clean these up now so the next upgrade is cheap |
| Frontend build                    | `just frontend`                                                                                            | Template/asset pipeline unaffected                                                           |
| Smoke run                         | `just run` plus clicking through a page and the Wagtail admin                                              | Runtime-only breakage that checks miss                                                       |

## Known gotchas in this project

- **PostgreSQL full-text search**: Wagtail's search backend needs `django.contrib.postgres` in `INSTALLED_APPS` for `SearchVectorField` support. In the 5.2 → 6.0 upgrade this only surfaced as a system check error after the bump — add it if missing rather than debugging search failures at runtime.
- **`Model.save()` positional arguments**: Django now discourages positional `save()`. Audit call sites (`grep -rn "\.save("` on models/factories); all ours use keyword args or none.
- **Fixtures and factories**: behaviour changes can break fixture factories (`apps/core/factories.py`) in ways tests only reveal at build time — run `just buildfixtures` if factories are touched.
- **Treat the repo as a site, not a reusable app**: bump the Django constraint in one place (`pyproject.toml`); no need to keep a broad compatibility range.

## Documentation

When the upgrade lands, record in the PR description: the before → after version, each migration of a deprecated setting to its replacement (table of setting/file), the QA matrix results, and links to the release notes and the official upgrade guide. Note any post-upgrade fixes discovered during QA (like the postgres-search one above) — these are the details the next upgrade will need.
