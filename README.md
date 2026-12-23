# Wagtail user guide

The [Wagtail user guide](https://guide.wagtail.org/) is a website to help content editors, moderators, administrators, and other users learn how to use the [Wagtail](https://wagtail.org/) content management system (CMS). It’s a comprehensive documentation resource for CMS users, featuring hands-on learning material as well as reference content. It follows the [Diátaxis](https://diataxis.fr/) framework. For the Wagtail developer documentation, visit [docs.wagtail.org](https://docs.wagtail.org/en/stable/).

The site is built with Wagtail, and this repository contains its code. The guide’s pages are written and translated in the site’s CMS.

## Get involved

- To report a problem with the guide’s content or the website, or suggest an improvement, use the [issue tracker](https://github.com/wagtail/guide/issues).
- To ask a question or discuss an idea, use [GitHub Discussions](https://github.com/wagtail/guide/discussions) or the #editor-guide channel of the [Wagtail Slack workspace](https://github.com/wagtail/wagtail/wiki/Slack).
- To write or translate content, or work on the website’s code, read our [contributing guidelines](CONTRIBUTING.md).
- To report a security issue, follow our [security policy](SECURITY.md).

## Quick start

You will need Git, Python (see `.python-version`), [uv](https://docs.astral.sh/uv/), [just](https://github.com/casey/just), Node (see `.node-version`), and [pnpm](https://pnpm.io/installation) (see `package.json`).

```sh
git clone https://github.com/wagtail/guide.git
cd guide
just backend
just frontend
just buildfixtures
just run
```

If everything worked, [http://127.0.0.1:8000](http://127.0.0.1:8000) shows the guide with sample content. You can access the CMS at [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin), and log in with the credentials you created during the backend setup.

See [Development setup](docs/development/setup.md) for more details, and for a Docker setup.

## Documentation

The [contributor documentation](docs/README.md) starts with the site’s [design goals](docs/design-goals.md), then is organized by role:

- For content authors and translators: the [documentation style guide](docs/content/style-guide.md), [translations](docs/content/translations.md), and [Wagtail release updates](docs/content/wagtail-releases.md).
- For developers: [setup](docs/development/setup.md), [architecture](docs/development/architecture.md), [testing and QA](docs/development/testing.md), and the [hosting environment](docs/development/hosting-environment.md).

## Credits

The guide exists thanks to its [contributors](CONTRIBUTORS.md). It started as a [Google Summer of Code 2022](https://wagtail.org/blog/google-summer-of-code-wagtail-editor-guide/) project.
