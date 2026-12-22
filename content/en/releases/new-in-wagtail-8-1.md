---
title: 'New in Wagtail 8.1'
description: 'Discover Wagtail 8.1: SEO metadata directly in content checks, better sitemaps for multilingual sites, and API v3 improvements'
last_modified: '2026-11-23'
---

Page URL: https://guide.wagtail.org/en/releases/new-in-wagtail-8-1/

# New in Wagtail 8.1

Here are highlights from Wagtail 8.1. For full technical details, view the complete [v8.1 release notes](https://docs.wagtail.org/en/stable/releases/8.1.html).

## Wagtail Space 2026

![Wagtail Space 2026, 18-20 November, A free virtual event for people who are improving the world through code and content. With rocket visual above and a space background](https://guide-media.wagtail.org/images/wagtail.org_wagtail-space-2026_.width-900.png)

Our flagship [Wagtail Space](https://wagtail.org/wagtail-space-2026/) conference returns! Coming up 18-20 November, a free virtual event for people who are improving the world through code and content. 22 presentations over two days of talks and one day of community events. [Register to join us](https://wagtail.org/releases-register) 🚀

## SEO power tools: page metadata

The [Checks](https://guide.wagtail.org/en/reference/content-checks/) panel and the userbar's Checks dialog now show each page's meta title and meta description, with their length measured against how search engines typically display them. You can also expand **View more meta tags** to inspect every tag that search engines and social media link previews will see.

![Checks userbar dialog with metadata viewer opened to view all OpenGraph meta tags](https://guide-media.wagtail.org/images/Checks_userbar_dialog_with_metadata_viewer_ope.width-900.png)

This makes it much easier to spot titles and descriptions that search engines will truncate, providing feedback on drafts without a need for separate tools that only work on published pages.

Thank you to [Freedom of the Press Foundation](https://freedom.press/) for their sponsorship of this feature!

## Varying page responses

When [configured by a developer](https://docs.wagtail.org/en/latest/advanced_topics/varying_page_responses.html#varying-page-responses), Wagtail can now serve more than one version of the content of a page at the same URL. This general-purpose capability can be used for content negotiation: for example to serve structured data with APIs, or Markdown for AI agents as a form of agent readiness. Here is an example rendering a page as Markdown:

![Screenshot of a Markdown version of a demo page](https://guide-media.wagtail.org/images/mardown_rendering_of_pages.width-900.png)

## API v3 for structured content

The [v3 API](https://guide.wagtail.org/en/releases/new-in-wagtail-8-0/#manage-content-with-the-new-v3-api) preview gained a large batch of improvements since Wagtail 8.0, most notably:

- **Table blocks and nested inline relations** can now be created and updated through the API, rather than needing to be edited in the Admin interface.
- **More complete schemas**: the API now self-documents more of your content model.
- **More reliable Markdown**: rich text is converted to Markdown more consistently, particularly styled text inside links, line breaks, multi-paragraph quotes, and nested lists. This makes the Markdown output of pages far closer to what you see on the site.

Here is an example of the structured schema, with the fields of a specific body block clearly visible:

![ContentPageSchema with a body with two item types. AlertItem is expanded to reveal its alert type can be &#x27;Warning&#x27; or &#x27;Note&#x27;](https://guide-media.wagtail.org/images/ContentPageSchema_with_two_block_types_in_body.width-900.png)

As in Wagtail 8.0, all of this needs a developer to enable the API. For developer documentation, see the [v3 API guide](https://docs.wagtail.org/en/latest/advanced_topics/api/v3/index.html).

## API v3 workflow operations

![Screenshot of the API docs viewer with v3 workflow operations. 5 state changes as POST, two GET for workflow status and history](https://guide-media.wagtail.org/images/Wagtail_v3_preview_api_workflow_operations.width-900.png)

The API now supports [workflow operations](https://guide.wagtail.org/en/how-to-guides/configure-workflows-for-moderation/) on pages and and compatible snippets, so integrations can submit content to a workflow without visiting the Admin interface.

## Faster, better sitemaps for multilingual sites

![Screenshot of a multilingual sitemap subset, with two entries with hreflang alternate links](https://guide-media.wagtail.org/images/multilingual_sitemap.width-900.png)

Sitemaps now include alternate links for translated pages, and list every locale of the site rather than only the default one. If you run a multilingual site, more of your translated content can be discovered by search engines.

## Prototype command line interface (CLI)

As part of the new [v3 API](https://docs.wagtail.org/en/latest/advanced_topics/api/v3/index.html#api-v3) preview, we are introducing a [prototype Wagtail CLI](https://wagtail.org/blog/prototyping-a-cli-for-wagtail/) to speed up and automate common operations on Wagtail projects. When the API is set up by a developer, CMS users can then use the command line interface to make content changes.

## Official agent skills

We now provide official [agent skills for developers](https://wagtail.org/ai/agent-skills-for-developers/), that work together with the CLI and the API. They are primarily intended for developers but also make AI agents work more effectively on all Wagtail-related tasks.

Here is an example that combines the CLI, the skills, and the API to make [content changes with DeepSeek Harness and Mistral Large 4](https://wagtail.org/blog/wagtail-api-in-action-content-ops-with-deepseek-harness/).

## Other UI improvements

This release also includes a range of smaller enhancements that improve day-to-day editing:

- When you move or rename a page, Wagtail no longer creates a redirect if the page isn't live, and no longer creates one if its URL doesn't actually change.
- The document upload form now lists the file types it accepts, so you know what's supported before choosing a file.
- Moving or renaming a page now clears the relevant pages from your site's front-end cache, so visitors see the updated address sooner.
- Uploaded avatars respect the orientation stored in the photo, so portrait photos no longer appear sideways in the Admin interface.
- Workflow action buttons are protected against double clicks, which could previously cause an error or overwrite another person's decision.
- Workflow actions are rejected if the task was updated by someone else while you were filling it in, rather than overwriting their change.
- In the slim Sidebar, nested submenu labels no longer become invisible.
- Copying a page with a long revision history no longer uses excessive memory.
- Audit log entries for copying pages, copying for translation, and creating aliases now reference the page you copied rather than its parent page.
- Rich text content is more reliable in the v3 API's Markdown output, particularly around links, line breaks, quotes, and nested lists.

Many behind-the-scenes fixes and performance improvements are also included.

## Let us know what you think

We thrive with feedback from our community.

---

To learn about future enhancements ahead of time 👉️ check out the [Wagtail roadmap](https://wagtail.org/roadmap/) and subscribe to the [Wagtail newsletter](https://wagtail.org/newsletter/).
