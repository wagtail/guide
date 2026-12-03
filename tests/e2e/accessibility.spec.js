import { test } from '@playwright/test';
import { checkAccessibility } from './a11y-baseline.js';

const paths = [
  '/en/',
  '/en/tutorial/',
  '/en/tutorial/getting-started/',
  '/en/how-to/',
  '/en/how-to/add-a-user/',
  '/en/explanation/',
  '/en/explanation/rich-text-vs-streamfield-blocks/',
  '/en/reference/',
  '/en/reference/glossary/',
  '/en/search/?q=page',
  '/en/test404/some-english-only-page/',
  '/fr/',
  '/ar/',
];

for (const path of paths) {
  test(`axe: ${path}`, async ({ page, browserName }) => {
    test.skip(browserName !== 'chromium', 'Axe scans run in Chromium only');
    await page.goto(path);
    await checkAccessibility(page, path);
    await page.setViewportSize({ width: 393, height: 851 });
    await checkAccessibility(page, `${path} [mobile]`);
  });
}
