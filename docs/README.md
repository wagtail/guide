# Contributor documentation

Documentation for people who work on the [Wagtail user guide](https://guide.wagtail.org/): its content, its translations, and the website’s code. To get started, read the [contributing guidelines](../CONTRIBUTING.md), and the [design goals](design-goals.md) the site aims for.

## For content authors and translators

The guide’s pages are written and translated in the site’s CMS, not in this repository.

| Document                                               | Read it to                                                           |
| ------------------------------------------------------ | -------------------------------------------------------------------- |
| [Guide audiences](content/audiences.md)                | Choose whose task to explain and what access to test.                |
| [CMS feature coverage](content/coverage.md)            | Audit the interfaces, record gaps and verify published instructions. |
| [Measuring guide quality](content/quality.md)          | Assess task success, relevance and writing quality over time.        |
| [Documentation style guide](content/style-guide.md)    | Write or review guide pages and release notes.                       |
| [Translations](content/translations.md)                | Join a translation team, or keep English content translatable.       |
| [Wagtail release updates](content/wagtail-releases.md) | Update the guide’s content and screenshots for a new release.        |
| [Demo access](demo-access.md)                          | Log in to the shared demo of Wagtail AI and Wagtail Localize.        |
| [Website contents](../content/README.md)               | Work with the versioned copy of the published content and evals.     |

## For developers

| Document                                                  | Read it to                                                      |
| --------------------------------------------------------- | --------------------------------------------------------------- |
| [Development setup](development/setup.md)                 | Run the site locally, with or without Docker.                   |
| [Architecture](development/architecture.md)               | Find your way around the code and understand how the parts fit. |
| [Testing and QA](development/testing.md)                  | Run the automated checks, and test changes manually.            |
| [Hosting environment](development/hosting-environment.md) | Understand deployment, retrieve production data and logs.       |
| [Analytics](analytics.md)                                 | Investigate traffic, broken links, and server issues.           |
| [MCP server](development/mcp.md)                          | Connect to, develop, or operate the `/mcp` endpoint.            |

AI coding agents also get [AGENTS.md](../AGENTS.md) and the skills in [`.agents/skills`](../.agents/skills).

## For maintainers

- [Data Protection Impact Assessment](dpia.md) covers the Guide’s personal data, safeguards and related decisions.

## Adding documentation

- Give each topic its own file, in the folder of its main audience: `content/` for people working in the CMS, `development/` for people working on the code and infrastructure. Keep documents for everyone at the top level.
- Start each file with a sentence on what it covers.
- Link new files from this page.
- Document a single directory in a `README.md` next to its code, like [`content/`](../content/README.md) and the evals.
- Keep `AGENTS.md` to what agents need for every task, and link to these documents for the rest.
- Update the documentation in the same pull request as the change it describes. Changes to setup or `just` recipes go in [Development setup](development/setup.md), to the code’s structure in [Architecture](development/architecture.md), to testable behavior in [Testing and QA](development/testing.md), and to production in [Hosting environment](development/hosting-environment.md).
