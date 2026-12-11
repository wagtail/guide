---
title: 'Documentation formats'
description: 'The user guide is available in different formats, for people and for their agents: web pages, Markdown, llms.txt, an agent skill, a Model Context Protocol server, WebMCP tools, and an API.'
last_modified: '2026-11-06'
---

Page URL: https://guide.wagtail.org/en/about/documentation-formats/

# Documentation formats

The Wagtail user guide content is available in a range of formats for easy reuse. All content is shared with a [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) public domain dedication. Feel free to reuse, modify, distribute it, with or without attribution, for any purpose.

## Historical copies

Historical copies of the site contents are available in our Git repository. You can browse or compare how the documentation has changed over time, in the [content directory in the wagtail/guide repository](https://github.com/wagtail/guide/tree/main/content).

## Agent-friendly documentation

We provide several ways for AI agents to access user guide content on behalf of their users.

### Markdown

Every page of the guide has a Markdown version. Use it when you want the page’s contents as plain text, without the site’s navigation, layout, and styling. There are two ways to get it:

- **Content negotiation:** give the URL of the page to your agent and it will request the Markdown version automatically.
- **Page URL:** add **markdown/** to the end of any page URL. For example [/about/markdown/](https://guide.wagtail.org/en/about/markdown/).

### llms.txt

Our [llms.txt](https://guide.wagtail.org/llms.txt) follows the [llms.txt specification](https://llmstxt.org/), a predictable way to give AI tools an overview of a website. It’s the best place for an agent to start when it doesn’t know what the guide contains.

For agents that need the whole guide at once, [llms-full.txt](https://guide.wagtail.org/llms-full.txt) contains every page in a single file. It’s much larger, so it’s better suited to broad questions that span many topics than to a single task.

### Agent skills

An agent skill is a small set of instructions that tells an AI tool how to help with a specific task, in the [Agent Skills](https://agentskills.io/) format. Our [Wagtail guide support skill](https://guide.wagtail.org/.well-known/agent-skills/wagtail-guide-support/SKILL.md) tells an agent to use the guide as its authoritative documentation for questions about using the Wagtail admin interface, and to refer developer questions to the [developer documentation](https://docs.wagtail.org/).

You can copy-paste the skill into your preferred AI tool, or point the tool at the skill’s URL. The skill is also listed in the site’s [agent skills index](https://guide.wagtail.org/.well-known/agent-skills/index.json), so tools can discover it automatically.

### MCP server

We host a public Model Context Protocol (MCP) server for documentation.

**Server URL (streamable HTTP):** `https://guide.wagtail.org/mcp`

It lets an agent:

- Search the guide and read its pages.
- Pull documentation into the agent’s context as needed.

### WebMCP

We also provide the same capabilities to search and read the site’s contents efficiently over WebMCP, for agents who interact with the site from within a browser.

### API

The guide’s contents are also available through a [Wagtail v3 API](https://guide.wagtail.org/api/v3-preview/docs/), which returns pages as JSON. Use it when you need the guide’s content in a structured format, for example to build a custom guide, or to automate part of your own documentation workflow.

The API is read-only and public. Its [OpenAPI description](https://guide.wagtail.org/api/v3-preview/openapi.json) lists every endpoint, so tools that support OpenAPI can discover them automatically.

### Agentic Resource Discovery

For agents who can automatically discover available formats, the website follows the [Agentic Resource Discovery Specification](https://agenticresourcediscovery.org/).

## Translations

We provide the user guide in a broad range of languages. Our goal is to support all languages that Wagtail itself supports. If you want to get involved, see [our guidance for translators](https://github.com/wagtail/guide/blob/main/CONTRIBUTING.md#translations).
