# Measuring guide quality

Use these measures to decide where readers need help and whether a change helped them. Report counts alongside percentages, the release, language, date and sample definition. Keep observations of readers separate from editorial assessments.

## Measures for each release

| Question                            | Measure                                                                                                  | How to use it                                                                                                                                                   |
| ----------------------------------- | -------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Have we looked everywhere?          | Areas reviewed against the CMS and source / areas identified                                             | List configurations still to test and new areas discovered.                                                                                                     |
| What can readers do with the guide? | Distinct [verified tasks](coverage.md) / distinct in-scope tasks                                         | Include stale and unassessed tasks. Show counts by audience and area. Withhold a site-wide percentage while scope is unresolved.                                |
| Does it address actual needs?       | Questions with a usable, verified answer / questions in a fixed sample of reader needs                   | Sample anonymized feedback and support requests before writing. Keep one example per distinct need and audience. Record the relevant heading or missing answer. |
| Can readers find the answer?        | Attempts reaching the right section unaided / attempts starting from Home or search                      | Give the same plain-language prompts before and after a change. Record time to reach the answer and where readers went first.                                   |
| Can readers finish the task?        | Unassisted completions / attempts, including abandoned attempts                                          | Observe the end state with the intended permissions. Record risky mistakes separately, even if the reader eventually succeeded.                                 |
| Is the writing suitable?            | Median fully assessed rubric score, with the number of incomplete reviews and blockers                   | Compare the same topics and jobs. Report individual dimensions so an improvement in style cannot hide a factual regression.                                     |
| Do readers find it helpful?         | Positive votes / all votes on the same pages between two recorded snapshots                              | Use changes in cumulative vote counts. Self-selected votes give a signal for investigation. They cannot establish task success.                                 |
| Are changes keeping up?             | User-facing changes with current verified guidance on release day / user-facing changes needing guidance | Include refinements to labels, permissions and defaults. Track days from release to verification for late updates.                                              |

For the first pass, freeze the question set before assessing the drafts. Include at least one job for each [audience](audiences.md), including a failed attempt or recovery. Record who tested, whether anyone offered help and the success condition. Use anonymous participant IDs. Keep a second set of new questions to spot needs the fixed sample misses. Small samples are useful for finding problems. Show the raw counts and avoid extrapolating to all readers.

Break down verified coverage by [frequency](coverage.md#how-often-do-people-use-a-feature). For each of Daily, Monthly, Yearly and unknown, report verified tasks out of all in-scope tasks in that group. Count distinct task IDs and show unknowns separately. Use the same inventory and group assignments when comparing two drafts. Keep each task equally weighted in the overall coverage measure.

Include both a repeat visit and a return after a long gap in reader tests. Can a regular editor locate the preview steps quickly? Can an administrator who has forgotten the setup identify which workflows use a task before disabling it? Record the reader's actual experience of the task alongside the result.

## Search and agent checks

Alongside the [100-point writing rubric](#rubric-v1), report three scores out of two for each job. Use recent Search Console queries, guide searches and reader feedback to choose test questions in each language. Treat [older keyword research](https://github.com/wagtail/guide/issues/215) as a source of ideas. For example, can someone searching for “video upload” tell how to handle a file or a hosted video?

| Check               | First point                                                                                                 | Second point                                                                                                                      |
| ------------------- | ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| SEO                 | A heading or opening sentence naturally matches a relevant query or reader question with a recorded source. | The page title and search description together distinguish the intended job from nearby topics and the page delivers that answer. |
| Agent discovery     | The localized guide index or a guide search result identifies a suitable page for the question.             | Following that result returns a passage with a usable source URL, the answer and its material conditions in the right language.   |
| Agent understanding | The section alone identifies the actor, target, starting state and precise action or decision.              | It distinguishes the expected outcome from a likely mistake and explains the relevant limit, warning or recovery.                 |

For each point record pass, fail or unknown with evidence. Show a range for missing evidence, such as 1–2/2 for one pass and one unknown. Mark the action check **not applicable** when there is no action or decision. Label simulated results. Unsafe instructions still block publication.

Measure actual outcomes separately using the same sample before and after changes.

- **Search.** Count queries answered in the first three guide results out of all queries tried. Compare web impressions and clicks for the intended queries and landing pages over equivalent periods.
- **Agents answering.** Start with the question alone. Use the [agent readiness evaluations](../../content/evals/agent-readiness/README.md) to count retrievals of the right passage and correct answers with supporting guide citations, each out of all attempts. Investigate misses in the [localized index, Markdown and MCP](../development/architecture.md#agent-facing-features).
- **Agents acting.** Give the agent the section and a specific request on a [disposable site](../../screenshots/README.md). Check the CMS before and after. Count correct outcomes per role, safe stops for blocked cases and any unintended changes. For example, resubmission should return the revised content to review, leave the live page unchanged and stop if already under review.

## Fast checks with Vale

Install [Vale](https://docs.vale.sh/) for local writing checks, for example with `brew install vale`. We tested with Vale 3.27.0. The [configuration](../../.vale.ini) uses [local rules](../../.vale/styles/Guide/) and the built-in repetition check. No style downloads, AI account or credentials are required.

From the repository root, pass the Markdown files you want to review. With no arguments, `just vale` checks the English snapshot. To review a draft outside the checkout, pass an absolute path.

```sh
just vale content/en/how-to-guides/manage-pages.md
just vale --output=JSON content/en/how-to-guides/manage-pages.md > /tmp/guide-vale.json
just vale-test
```

Correct product name errors. Review warnings about repeated words, vague link text, heading style and interface terminology in context. An exact label can be a valid exception. Keep examples of both accepted and flagged text with each rule. Run `just vale-test` after changing a rule.

Following [Vale’s AI review guidance](https://docs.vale.sh/guides/ai-review), give the JSON output to the reviewer so they can concentrate on meaning, accuracy and reader needs. Keep alert counts separate from the suitability score. A page can pass Vale and omit the action a reader came to find.

## Rubric v1

Rate one piece of content for a specific job. For a how-to, test completing the action. For a concept, test explaining or predicting the outcome. For reference, test finding and applying a fact. For release notes, test identifying a change and finding the maintained guidance. Judge an excerpt only on the job it promises or the specific question under investigation.

Each row has two checks worth one point each. Award 0, 1 or 2 according to how many pass. If evidence is unavailable for a check, report the row as unknown and explain the missing evidence. An omission visible in the supplied material is assessable.

| ID  | Dimension     | First point                                      | Second point                                                                |
| --- | ------------- | ------------------------------------------------ | --------------------------------------------------------------------------- |
| R1  | Relevance     | Addresses the intended reader                    | Addresses their specific goal                                               |
| R2  | Context       | Makes the starting situation clear               | Explains material prerequisites or differences between sites                |
| C1  | Coverage      | Identifies the starting control or key concept   | Gives the essential action or answer                                        |
| C2  | Outcome       | Explains how to recognize success                | Covers the main failure, exception or next handoff                          |
| A1  | Accuracy      | Terms and controls agree with the target release | Stated behavior agrees with independent evidence                            |
| A2  | Consequences  | Distinguishes materially different outcomes      | Explains important risks before the decision                                |
| U1  | Usability     | Uses plain language and defines unfamiliar terms | Orders information so it can be used without backtracking                   |
| U2  | Accessibility | Essential meaning is available in text           | Instructions work without relying solely on sight, hover, dragging or color |
| F1  | Findability   | Heading or title signals the question            | Reader vocabulary or relevant UI labels make the answer identifiable        |
| F2  | Connections   | Gives a usable route from the immediate context  | Points to the next relevant action or explains when the job is complete     |

Award a point for an inapplicable risk or variation only when the reviewer can explain why it cannot arise for this job. Do not reward missing guidance for an action the reader needs to take.

For example, a section that tells editors where to find comments but omits how to resubmit earns the reader point in R1 and misses the goal point. A heading of “Workflow” alone does not identify the resubmission task in F1. Record which facts were confirmed even if another fact leaves A1 unknown.

Multiply the sum by five for a score out of 100. For unknown rows give a range, with zero for each unknown at the low end and ten at the high end. Report the number of scored rows. For example, 14 points with two unknown rows gives 70–90 with 8/10 rows assessed.

**Block publication** if following the instructions would fail the core job, cause unintended publication, disclose restricted content, lose data or leave an essential step inaccessible. Record the reason independently of the score. An unresolved material fact needs verification. A score alone cannot mark a task verified.

## Repeat the assessment

Use the [score-guide-content skill](../../.agents/skills/score-guide-content/SKILL.md) or apply the same checks by hand. Record the content revision, rubric version, style guide revision, evidence, evaluator and test setup. For each deduction, explain what would improve the result.

Keep previous results. When changing the criteria, assign a new version and score a fixed sample of unchanged pages with both versions. Then compare the old and revised content under the same new standard. This separates the effect of the standard from the effect of editing. When changing models, repeat this calibration with a human reviewer. Track agreement as the number of matching row scores divided by the number both scored. Investigate disagreements on accuracy and blockers first.
