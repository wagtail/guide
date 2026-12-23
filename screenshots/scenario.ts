import type { Page } from '@playwright/test';

type Step = {
  label?: string;
  run: (page: Page) => Promise<void>;
};

export interface Scenario {
  url: string;
  user?: 'admin' | 'editor' | 'moderator';
  variant?: string;
  frame?: string | [width: number, height: number, crop?: string];
  steps?: Step[];
  highlight?: string | string[];
  inset?: boolean;
  hide?: string[];
}

export const step = (label: string, run: Step['run']): Step => ({ label, run });

function target(page: Page, name: string, selector?: string) {
  return selector
    ? page.locator(selector)
    : page.getByRole('button', { name, exact: true });
}

export const click = (name: string, selector?: string) =>
  step(`Click ${name}`, (page) => target(page, name, selector).click());

export const hover = (name: string, selector?: string) =>
  step(`Hover ${name}`, (page) => target(page, name, selector).hover());

export const waitFor = (selector: string): Step => ({
  run: (page) => page.locator(selector).waitFor(),
});

export function describeScenario({ url, variant, steps = [] }: Scenario) {
  const route = url.replace(/^\/admin\//, '') || 'dashboard';
  const actions = steps.map((action) => action.label).filter(Boolean);
  const id = [route, ...actions, variant]
    .join(' ')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
  const label = [url, ...actions, variant].filter(Boolean).join(' → ');
  return { id, label };
}

// Wait for the editor to mark the sections in view, even on a cold load.
export const minimapReady = waitFor(
  '.w-minimap-item[aria-current="true"] >> nth=0',
);

// Preview loads in a separate document after the side panel opens.
export const preview = step('Open preview', async (page) => {
  await target(page, 'Toggle preview').click();
  await page
    .frameLocator('#w-preview-iframe')
    .locator('body > *:visible')
    .first()
    .waitFor();
});
