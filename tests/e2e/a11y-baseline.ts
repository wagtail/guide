import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import type { Page } from '@playwright/test';
import { AxeBuilder } from '@axe-core/playwright';

const baselinePath = fileURLToPath(
  new URL('./axe-baseline.json', import.meta.url),
);
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];
const baselineComment =
  'Pre-existing axe-core violations. Only new ones fail CI. ' +
  'Regenerate with `pnpm run e2e:a11y:update` after intentional fixes.';

interface Violation {
  rule: string;
  target: string;
  impact: string | null;
  help: string;
  helpUrl: string;
}

interface Baseline {
  comment: string;
  pages: Record<string, Violation[]>;
}

const readBaseline = (): Baseline => {
  try {
    return JSON.parse(readFileSync(baselinePath, 'utf8'));
  } catch {
    return { comment: baselineComment, pages: {} };
  }
};

const byRuleAndTarget = (a: Violation, b: Violation) =>
  a.rule.localeCompare(b.rule) || a.target.localeCompare(b.target);

const formatViolation = (violation: Violation) =>
  `  ${violation.rule} (${violation.impact ?? 'unknown'}): ${violation.help}\n` +
  `    target: ${violation.target}\n` +
  `    ${violation.helpUrl}`;

export const checkAccessibility = async (page: Page, path: string) => {
  const results = await new AxeBuilder({ page }).withTags(tags).analyze();
  const found = results.violations
    .flatMap((rule) =>
      rule.nodes.map((node) => ({
        rule: rule.id,
        target: node.target.join(' >> '),
        impact: rule.impact ?? null,
        help: rule.help,
        helpUrl: rule.helpUrl,
      })),
    )
    .toSorted(byRuleAndTarget);

  if (results.incomplete.length > 0) {
    console.log(
      `axe: ${results.incomplete.length} rule(s) need manual review on ${path}`,
    );
  }

  const baseline = readBaseline();
  if (!baseline.comment) baseline.comment = baselineComment;
  if (!baseline.pages) baseline.pages = {};

  if (process.env.A11Y_UPDATE_BASELINE) {
    baseline.pages[path] = found;
    writeFileSync(baselinePath, `${JSON.stringify(baseline, null, 2)}\n`);
    console.log(
      `axe: recorded ${found.length} violation(s) on ${path} into the baseline`,
    );
    return;
  }

  const known = baseline.pages[path] ?? [];
  const knownKeys = new Set(known.map((v) => `${v.rule} | ${v.target}`));
  const foundKeys = new Set(found.map((v) => `${v.rule} | ${v.target}`));
  const newViolations = found.filter(
    (v) => !knownKeys.has(`${v.rule} | ${v.target}`),
  );
  const fixed = known.filter((v) => !foundKeys.has(`${v.rule} | ${v.target}`));

  if (newViolations.length > 0) {
    throw new Error(
      `${newViolations.length} new accessibility violation(s) on ${path} ` +
        `(not in the baseline):\n` +
        `${newViolations.map(formatViolation).join('\n')}\n` +
        `Fix them, or run \`pnpm run e2e:a11y:update\` and commit the baseline ` +
        `change if they are pre-existing.`,
    );
  }

  console.log(
    `axe: ${known.length - fixed.length} known violation(s) on ${path} (in the baseline)`,
  );
  if (fixed.length > 0) {
    console.log(
      `axe: ${fixed.length} baseline entrie(s) no longer detected on ${path} ` +
        `- run \`pnpm run e2e:a11y:update\` to prune them`,
    );
  }
};
