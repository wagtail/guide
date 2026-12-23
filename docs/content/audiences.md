# Audiences for the user guide

Use these three audiences to decide whose question a page answers and how to test the answer. An audience describes the work someone is doing. Sites decide which permissions to grant, and the same person may do all three jobs.

## Author or editor

**When I have a change to make, I want to check the result and get it to the right person so visitors see the intended content.**

- A new author may start with a link to a live page. Explain how to reach the editor, where to work and how to check a draft without publishing.
- A returning editor may need to find an unfinished page, update shared content, fix a validation error or respond to feedback. Explain who else a change affects and how to confirm the next step.
- Test with an account that can edit the page and cannot publish it. Include what to do when a field, action or page is unavailable.

## Reviewer or moderator

**When someone asks me to review a change, I want to see what will change and decide what happens next so the right version goes live at the right time.**

- Start from a notification or the Dashboard. Explain how to compare versions, preview the result, check accessibility and give actionable feedback.
- Distinguish sending a page back, approving one task and completing a workflow. Explain the effect on the current live version and any scheduled publication.
- Test as a member of the group responsible for the current task. Check what the editor sees after the decision. Check who has permission to publish before promising publication.

## Administrator

**When a team needs to manage its own content, I want to give it the right access and review process so people can work independently within their remit.**

- Start with the people and content affected. Identify whether access depends on a group, a branch of the page tree, a collection or a site setting.
- Explain the scope of a change before the reader commits it. Cover inherited settings, existing work and how to reverse a decision where possible.
- Test with the affected account as well as the administrator. For example, check both the section a new editor should be able to edit and a neighboring section they should leave alone.

## When an AI agent uses the guide

Keep the job and audience of the person asking for help. Record whether they want an answer or have delegated a specific action. The same question can lead to very different tests.

- **Finding information.** An editor asks, “I saved my changes. Why hasn’t the reviewer seen them?” An agent needs to discover the relevant Wagtail guide section, explain the difference between saving and resubmitting, and give the editor a link to check. The editor stays in control of the page.
- **Acting in the CMS.** An editor asks the agent to return a particular revised page to the reviewer. The agent needs to recognize the page, revision and workflow state, distinguish resubmitting from restarting and confirm the result. A request to review a page does not by itself authorize approval. An administrator asking which workflows use a task has requested an inspection only.

Write one set of instructions people can use directly or through an agent. [Test both routes](quality.md#search-and-agent-checks) with the relevant permissions. A tool may expose more actions than the person asked for.

## Who checks accessibility?

The [W3C Accessibility Roles and Responsibilities Mapping (ARRM) author role group](https://www.w3.org/WAI/planning/arrm/roles/#author-role-group) distinguishes creating material from preparing it for publication. Use that distinction when writing instructions. A person preparing supplied content in Wagtail can do that work even if someone else has permission to publish.

For example, consider a page with a photograph and a downloadable report.

- The author explains what the photograph communicates and supplies an accessible report.
- The editor putting the content into Wagtail checks the image description in context, chooses meaningful link text and uses the appropriate heading levels.
- The reviewer checks the preview, follows the link and requests a specific change if needed. Automated checks can miss a description that conveys the wrong information.
- The administrator can arrange for a review step. If a template drops the image description, the site developer needs a reproducible example.

When several people share a task, identify who makes the decision, who helps and whom to consult. These are suggested responsibilities for this example. [ARRM](https://www.w3.org/WAI/planning/arrm/) allows teams to adapt them. Wagtail permissions determine which actions a person can take.

## Choosing the reader for a task

Write one sentence before drafting. “When …, I want to …, so …” works well. Name the starting situation, the action and an outcome someone can observe. Check the assumption against reader feedback, a support question or an observed session. The examples above are working hypotheses.

For example, [a reader asked how to resubmit after changes](https://github.com/wagtail/guide/issues/578). The editor needs the action that returns a draft to the review queue. The reviewer needs to find the revised draft. The administrator needs to know how to assign the workflow. Give each task a clear heading and link the handoffs.

Keep shared tasks such as signing in, choosing a language or using a keyboard in one place. Mention any differences where readers encounter them. Someone translating a page can follow the editor guidance, while someone enabling a locale needs administrator guidance.

Use the [feature inventory](coverage.md) to check the relevant interfaces. Follow the [style guide](style-guide.md) for terminology. Keep code, installation and site implementation in the developer documentation.

## Who uses each page?

Use this map to choose a home for new material. The main reader comes first. Keep the current title, path and existing heading links when adding a task. Link from another page if a different reader needs to pick up the work. “All” includes all three audiences. A reader still needs the relevant permissions.

| Section         | Existing page                                                                                                        | Audience                                 | Job                                             |
| --------------- | -------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- | ----------------------------------------------- |
| Getting started | [Overview](https://guide.wagtail.org/en/getting-started/overview/)                                                   | All                                      | Sign in and try the demo                        |
| How-to guides   | [Find your way around](https://guide.wagtail.org/en/how-to-guides/find-your-way-around/)                             | All                                      | Navigate the site and find work awaiting review |
| How-to guides   | [Manage pages](https://guide.wagtail.org/en/how-to-guides/manage-pages/)                                             | Editor, reviewer                         | Create, revise and submit pages                 |
| How-to guides   | [Manage documents](https://guide.wagtail.org/en/how-to-guides/manage-documents/)                                     | Editor                                   | Upload and replace files                        |
| How-to guides   | [Manage images](https://guide.wagtail.org/en/how-to-guides/manage-images/)                                           | Editor, reviewer                         | Prepare images and check descriptions           |
| How-to guides   | [Manage snippets](https://guide.wagtail.org/en/how-to-guides/manage-snippets/)                                       | Editor, reviewer                         | Reuse content across pages                      |
| How-to guides   | [Manage forms](https://guide.wagtail.org/en/how-to-guides/manage-forms/)                                             | Editor, administrator                    | Collect and manage submissions                  |
| How-to guides   | [Manage collections](https://guide.wagtail.org/en/how-to-guides/manage-collections/)                                 | Administrator, editor                    | Organize media and control access               |
| How-to guides   | [Manage redirects](https://guide.wagtail.org/en/how-to-guides/manage-redirects/)                                     | Administrator, editor                    | Keep old addresses working                      |
| How-to guides   | [Manage users and roles](https://guide.wagtail.org/en/how-to-guides/manage-users-and-roles/)                         | Administrator, all users checking access | Manage accounts and understand who can act      |
| How-to guides   | [Manage sites](https://guide.wagtail.org/en/how-to-guides/manage-sites/)                                             | Administrator                            | Manage hostnames and root pages                 |
| How-to guides   | [Configure workflows for moderation](https://guide.wagtail.org/en/how-to-guides/configure-workflows-for-moderation/) | Administrator                            | Assign review tasks and decide who reviews what |
| How-to guides   | [Promote search results](https://guide.wagtail.org/en/how-to-guides/promote-search-results/)                         | Editor, administrator                    | Choose featured results                         |
| How-to guides   | [Manage API tokens](https://guide.wagtail.org/en/how-to-guides/manage-api-tokens/)                                   | Administrator                            | Manage access for integrations                  |
| Concepts        | [Wagtail interfaces](https://guide.wagtail.org/en/concepts/wagtail-interfaces/)                                      | All                                      | Recognize screens and find tasks                |
| Concepts        | [Pages](https://guide.wagtail.org/en/concepts/pages/)                                                                | Editor, reviewer                         | Understand the page tree                        |
| Concepts        | [Reports](https://guide.wagtail.org/en/concepts/reports/)                                                            | Reviewer, administrator                  | Find activity and items needing attention       |
| Concepts        | [Users status](https://guide.wagtail.org/en/concepts/users-status/)                                                  | Administrator                            | Understand active and inactive accounts         |
| Concepts        | [Page status](https://guide.wagtail.org/en/concepts/page-status/)                                                    | Editor, reviewer                         | Tell what visitors can see                      |
| Concepts        | [Accessibility features](https://guide.wagtail.org/en/concepts/accessibility-features/)                              | All                                      | Use keyboard and display features               |
| Concepts        | [Scheduled publishing](https://guide.wagtail.org/en/concepts/scheduled-publishing/)                                  | Editor, reviewer                         | Understand when changes take effect             |
| Concepts        | [Wagtail API](https://guide.wagtail.org/en/concepts/wagtail-api/)                                                    | Administrator, editor                    | Understand what connected tools can do          |
| Reference       | [Browser compatibility](https://guide.wagtail.org/en/reference/browser-compatibility/)                               | All                                      | Check browser support                           |
| Reference       | [Content checks](https://guide.wagtail.org/en/reference/content-checks/)                                             | Editor, reviewer                         | Interpret checks and decide what to fix         |
| Reference       | [Page metadata](https://guide.wagtail.org/en/reference/content-checks/page-metadata/)                                | Editor, reviewer                         | Check titles and sharing information            |
| Reference       | [Account settings](https://guide.wagtail.org/en/reference/account-settings/)                                         | All                                      | Look up personal preferences and notifications  |
| Reference       | [Multi-site](https://guide.wagtail.org/en/reference/multi-site/)                                                     | Administrator, editor                    | Work across several sites                       |

The section indexes serve everyone. **Releases** helps all three audiences see what changed. Each entry should link to guidance for the people affected. **About** explains the guide, its formats and its policies to all readers.
