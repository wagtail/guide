# Auditing coverage of the Wagtail CMS

Use this audit to find missing instructions, check them against the CMS and keep the user guide current when a feature changes.

## What counts as covered?

For each feature a CMS user can operate or encounter, someone with the relevant access should be able to find a published explanation on the guide website, use it and recognize the outcome. Include optional features shipped with Wagtail, public-site editing tools, keyboard controls, messages, notifications and recovery paths. Explain when a feature depends on site configuration. Track third-party packages separately.

This is the publishing goal of [guide issue #398](https://github.com/wagtail/guide/issues/398). [ATAG 2.0 A.4.2.2](https://www.w3.org/TR/ATAG20/#sc_a422) also allows explanations in the interface and other alternatives. Record in-product help as evidence. It still needs a guide topic for this audit.

Use two levels of detail.

- An **interface** is somewhere a person encounters a feature, such as an editor, a chooser, an email or a confirmation dialog. Check different states of the same screen.
- A **capability** is something the reader can do or understand there. Give it its own entry when the steps, access requirements or consequences differ. A single guide section can cover several entries.

## Interface inventory

Use this table to plan a walkthrough. The [task inventory](coverage.csv) records individual candidates and where to start looking for guidance. Both lists can grow as reviewers discover features.

| Area in the inventory | Places and states to inspect                                                             | Example question to answer                                      |
| --------------------- | ---------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Access                | Sign-in, forgotten password, recovery email, session expiry, 403 and 404                 | What can I do if I lose access while editing?                   |
| Navigation            | Dashboard panels, header, Sidebar, breadcrumbs, help, search, command palette, messages  | What can I reach with the keyboard?                             |
| Preferences           | Account, language, time zone, theme, density, notification choices                       | Which settings affect other devices?                            |
| Explorer              | Page tree, root, parent and child listings, search, ordering, bulk action bar            | How do I reorder siblings or select several pages?              |
| Editor                | Add and edit forms, tabs, rich text, blocks, inline items, mini-map, validation, preview | Where is the field preventing submission?                       |
| Choosers              | Page, link, embed, image, document and snippet dialogs, inline creation                  | Can I add something without losing my draft?                    |
| Checks and userbar    | Editor checks, public-site shortcuts, accessibility findings, metadata                   | Where do I fix a problem that appears in the rendered page?     |
| Collaboration         | Comments, replies, subscriptions, presence, lock notices, save conflicts                 | Can I keep my changes if someone else has saved?                |
| Page actions          | Actions menus, copy, aliases, move, privacy, delete confirmations                        | What happens to children and links when I move a page?          |
| Publishing            | Draft, live with changes, scheduling, expiry, unpublish and confirmation                 | Which version can visitors see now?                             |
| History               | Revision list, comparisons, preview and restore actions                                  | How do I recover an earlier draft?                              |
| Moderation            | Action menu, review queue, emails, status, change requests, history                      | How do I send changes back for review?                          |
| Workflow setup        | Workflow list, assignments, usage, disabling and enabling                                | Which pages inherit this workflow?                              |
| Task setup            | Task list, task type, group selection, chooser, disable confirmation                     | What happens to reviews already in progress?                    |
| Images                | Grid and list, single and multiple upload, edit, focal area, formats, usage              | How do I replace an image used on many pages?                   |
| Documents             | Listing, upload, edit, links, replacement, access restrictions                           | Do existing links work after replacement?                       |
| Collections           | Tree, membership, permissions, privacy, removal                                          | Who can choose a file and who can download it?                  |
| Snippets              | Type list, menu shortcuts, editing, preview, revision and workflow options               | Why can I save one type as a draft but not another?             |
| Usage                 | Used-by counts, reference lists, deletion warnings                                       | What other content would this change affect?                    |
| Forms                 | Builder, recipient and success settings, submissions, export, deletion                   | Where can I check that a submission arrived?                    |
| Reports               | Locks, workflows, tasks, site history, aging pages, page types, search terms, exports    | How do I find items that need my attention?                     |
| Users                 | Profiles, account creation, password, roles, bulk actions                                | How do I remove access while preserving history?                |
| Groups                | Membership, page and collection permissions, other permissions                           | How do I limit an editor to one section?                        |
| Sites                 | Hostname, port, root page, default site, copy and removal                                | What can I safely change on a multi-site installation?          |
| Site settings         | Site selector, configured settings forms, preview                                        | Which site am I updating?                                       |
| Languages             | Locales, language switcher, filters, copy for translation, related content               | How do I create a translation without editing the original?     |
| Redirects             | Listing, import, conflict handling, export, automatic redirects                          | What happens to the old address after a move?                   |
| Promoted search       | Search terms, picks, ordering, editing and removal                                       | Why might a selected result be missing?                         |
| Integrations          | API token list, creation, permissions, revocation, activity history                      | Whose access does an integration use?                           |
| Developer tools       | Bundled styleguide and diagnostic screens                                                | Is there a task for a CMS user here? Record the scope decision. |

## How often do people use a feature?

The **5.1 frequency** column in the [task inventory](coverage.csv) contains historical estimates from a Wagtail 5.1 interface audit. Treat **Daily**, **Monthly** and **Yearly** as starting assumptions to check with readers. A blank means **unknown**. How often people use a feature can differ from how often they need help.

For example, someone who regularly signs in (G142, Daily) may need help only when they forget their password (G143, Monthly). Put a short recovery link beside the sign-in steps. Give the recovery instructions their own heading so someone locked out can find them directly.

When planning work, pair frequent tasks that have gaps with infrequent tasks where a mistake matters. Include tasks with unknown frequency, especially when a reader has reported a problem. For example, review adding an image (G049), disabling a workflow task (G097) and resubmitting a page (W05). Use [frequency to choose the level of detail](style-guide.md#how-often-the-reader-does-the-task). Every in-scope task still needs verified guidance.

Prefer current evidence for the specific task and audience. For example, visiting the Dashboard regularly tells us little about how often someone requests changes. Record newer findings under **Next check** with the audience, site context, date and source.

## How to audit an area

1. **Identify the job.** Pick an [audience](audiences.md), starting state and observable outcome. Record a likely search phrase, its source and the intended answer under **Next check**. Distinguish questions from requests to act.
2. **Walk the interface.** Use a disposable site with the target release. Record the account's permissions, configuration, entry points, exact controls and result. Check keyboard operation, failure states and what the next person sees. Use [Bakerydemo and the screenshot scenarios](../../screenshots/README.md) as starting points.
3. **Look for omissions.** Compare the walkthrough with release notes, registered menu items, views, action menus, panels, dialogs, shortcuts and notification templates. Exercise optional features on a configured site. Track any configuration you could not test.
4. **Find the published answer.** Search the [live guide](https://guide.wagtail.org/en/) by goal and interface label. The [English snapshot](../../content/README.md) helps search across pages. Check the actual heading and steps. A screenshot, mention in release notes or link to developer documentation alone leaves a gap.
5. **Fill the gap.** Improve the existing section or add one for a distinct task. Link from the places a reader might start. Draft in the [guide CMS](../../CONTRIBUTING.md#content-contributions), following the [style guide](style-guide.md). Keep a warning before any irreversible step.
6. **Verify.** Ask another person to find the answer and follow it with the intended permissions. Check the published heading link, record the release, setup, reviewer and date, and [sync translations](translations.md). Mark the task verified only after it passes.

For each writing batch, [test search and agent access](quality.md#search-and-agent-checks). Record the evidence against the task ID. Flag whether the gap is in search, the returned passage or the instructions for acting. An agent run alone cannot mark a task verified.

An AI assistant can enumerate controls, compare sources, draft changes and replay scenarios. Keep evidence for each proposed change. Have a reviewer resolve discrepancies, check the outcome and approve publication.

### Example from Bakerydemo

In a Wagtail 8.1 demo, submitting a blog page with an incomplete author entry exposed **Go to the first error** and a person chooser. After the editor fixed the error and submitted the page, a reviewer requested changes from **Awaiting your review**. The editor found the feedback in **Status > View details**. **Save draft** left the request open. **More actions > Resubmit to Moderators approval** returned the revision to the reviewer. The action includes the site's task name.

This walkthrough covers parts of W01–W05. It also reveals separate jobs in validation and choosers. The field and workflow names belong to this example. Repeat the test on a multi-step workflow before describing what happens to earlier approvals.

## Maintaining the task inventory

The initial G entries come from the Wagtail 6.3 checklist in #398. W entries expand moderation and X entries capture additional candidates. Preserve IDs when labels change. Give new rows a unique ID. Use the example actor as a starting assumption and record actual access when testing.

The suggested page and section are search leads. Record findings, evidence links and outstanding questions under **Next check**. Use the final three columns for a verified link and test record.

| Assessment            | Meaning                                                     |
| --------------------- | ----------------------------------------------------------- |
| Unassessed            | Still needs investigation.                                  |
| Scope decision        | Decide whether a CMS user encounters the feature.           |
| Missing               | No usable instructions found.                               |
| Release only          | Add lasting guidance to a topic.                            |
| Partial               | Identify the missing step, result, variation or route in.   |
| Review                | Instructions exist and need testing.                        |
| Verified              | A reviewer completed the task using the published guidance. |
| Stale                 | A change or reader report calls for another check.          |
| Duplicate or excluded | Record the surviving ID or reason for exclusion.            |

When a feature changes, update the affected rows alongside the guide change. For a new capability, record the reader's job, where to find it and how to test it. For a removed one, retain the reason and release. Include small changes to wording, defaults and permissions in the [release review](wagtail-releases.md).

Report areas reviewed, untested configurations and outstanding scope decisions separately from the number of verified tasks. Count all distinct in-scope tasks, including unassessed and stale ones, in the denominator. Report by release and language. A percentage for the whole CMS needs a completed inventory review first.
