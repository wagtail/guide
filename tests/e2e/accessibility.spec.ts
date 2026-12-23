import { test } from '@playwright/test';
import { checkAccessibility } from './a11y-baseline';

const paths = [
  '/en/',
  '/en/getting-started/',
  '/en/getting-started/overview/',
  '/en/how-to-guides/',
  '/en/how-to-guides/manage-users-and-roles/',
  '/en/concepts/',
  '/en/concepts/pages/',
  '/en/reference/',
  '/en/reference/account-settings/',
  '/en/search/?query=page',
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
