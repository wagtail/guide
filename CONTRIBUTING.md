# Contributing

We welcome all support for this User Guide, whether on bug reports, code, design, reviews, tests, documentation, translations or just feature requests.

We use [GitHub Discussions](https://github.com/wagtail/guide/discussions) to coordinate content improvements, with feature requests and bug reports for the site in the [issue tracker](https://github.com/wagtail/guide/issues). You can also reach us on the #editor-guide channel of the [Wagtail Slack workspace](https://github.com/wagtail/wagtail/wiki/Slack). Everyone taking part is expected to follow Wagtail’s [code of conduct](https://github.com/wagtail/.github/blob/main/CODE_OF_CONDUCT.md).

## Where to start

| To                                         | Start with                                                  |
| ------------------------------------------ | ----------------------------------------------------------- |
| Report a problem or suggest an improvement | [Reporting issues](#reporting-issues)                       |
| Write or edit the guide’s pages            | [Content contributions](#content-contributions)             |
| Translate the guide                        | [Translations](docs/content/translations.md)                |
| Update the guide for a Wagtail release     | [Wagtail release updates](docs/content/wagtail-releases.md) |
| Work on the website’s code                 | [Code contributions](#code-contributions)                   |
| Review a pull request                      | [Reviewing pull requests](#reviewing-pull-requests)         |
| Improve this documentation                 | [Documentation contributions](#documentation-contributions) |

All of our contributor documentation is listed in the [documentation index](docs/README.md).

## Reporting issues

Use **Report an issue** on a guide page to open the [issue form](https://github.com/wagtail/guide/issues/new?template=guide.yml) with the page URL filled in. Describe what you tried and what went wrong.

All new issues receive the **needs triage** label. If you’d like to work on an issue, wait for a maintainer to update the triage comment before opening a pull request.

New pull requests also receive the label and comment unless the author is a member of the Wagtail GitHub organization or a bot.

## Content contributions

We maintain the User Guide pages in Wagtail, on the guide website itself.

If an English page has an **Edit this page** link, you can use it to suggest a change in a GitHub pull request. The link opens a [Markdown copy of the page](content/README.md). Maintainers apply accepted changes in Wagtail. The next sync replaces the copy in this repository with the published version.

To write or edit pages directly in Wagtail, reach out to us in [GitHub Discussions](https://github.com/wagtail/guide/discussions) or on the #editor-guide channel of the [Wagtail Slack workspace](https://github.com/wagtail/wagtail/wiki/Slack). We will then create an account for you in Wagtail, making sure you have access to the right parts of the content.

Before writing or reviewing a page, read our [documentation style guide](docs/content/style-guide.md). It includes [examples of what readers appreciate](docs/content/style-guide.md#what-readers-appreciate). The style guide is also linked from the CMS dashboard and “Help” menu.

Translations work the same way, with a team for each language. See [Translations](docs/content/translations.md).

## Code contributions

The website is a Wagtail project. If you’re a Python or Django developer, fork the repository and join us:

1. Set up the project with the [development setup](docs/development/setup.md) instructions.
2. Get to know the code with the [architecture](docs/development/architecture.md) overview, and what we aim for with the [design goals](docs/design-goals.md).
3. Test your changes, and run `just format`, `just lint` and `just test`. See [Testing and QA](docs/development/testing.md).
4. Update the [documentation](#documentation-contributions) that describes what you changed.
5. Open a pull request on a single topic, with a title that says what it fixes or adds. In the description, explain why the change is needed, what you tested, and how AI tools were involved, if they were.

Write commit messages as a single line: a short, sentence case, imperative summary, like “Fix language selector links on the 404 page”.

You’ll find answers to many common new contributor questions in Wagtail’s [contributing guidelines](https://docs.wagtail.org/en/stable/contributing/index.html).

### Interface translations

Make all visitor-facing interface text translatable, including accessible names.

- Use `{% trans %}` or `{% blocktrans %}` in Django templates and Django’s `gettext` or `gettext_lazy` in Python.
- When JavaScript or TypeScript needs an interface string, prefer rendering the translation in a Django template and reading it from the page.
- Run `just translations` after adding or changing interface text. Review the changes in `locale/` and revert unrelated changes such as timestamp-only updates. Commit the updated `.po` catalogs with their compiled `.mo` files.
- [Yesglot](https://yesglot.com/) can draft translations. Add the target language’s `django.po` to `yesglot.toml` and review the generated translations before merging.
- Verify the result in at least one enabled language that has a translation for the string.

## Reviewing pull requests

Try the change on its review app, or locally for pull requests from forks, and run the [QA scenarios](docs/development/testing.md#what-to-test) for the parts of the site it touches. While reading the code, check that:

- New behavior is covered by tests.
- It works with a keyboard, in both themes, and in right-to-left languages.
- New interface text is translatable and defined in Django templates where possible. See [Language support](docs/design-goals.md#language-support).
- Model changes come with migrations that are safe on production data.
- Changes to the header, language selector or the `llms.txt` index have a [cache invalidation](docs/development/architecture.md#caching) signal.
- The documentation is up to date.

Merging to `main` deploys to production, so check the change on [guide.wagtail.org](https://guide.wagtail.org/) afterwards. See [Hosting environment](docs/development/hosting-environment.md#deployment) for deployments and rollbacks.

## Documentation contributions

Contributor documentation is in the [`docs`](docs/README.md) folder, organized by role. Update it in the same pull request as the change it describes. To add a document, see [Adding documentation](docs/README.md#adding-documentation).

## Security

Please don’t report security issues in public. See our [security policy](SECURITY.md).
