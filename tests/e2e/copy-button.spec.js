import { expect, test } from '@playwright/test';

const newTabLinks = [
  'View page Markdown (opens in new tab)',
  'View llms.txt (opens in new tab)',
  'View llms-full.txt (opens in new tab)',
];

const expectNewTabLinks = async (widget) => {
  await widget.getByRole('button', { name: 'Toggle options' }).click();

  await Promise.all(
    newTabLinks.map(async (name) => {
      const link = widget.getByRole('link', { name, exact: true });
      await expect(link).toBeVisible();
      await expect(link).toHaveAttribute('target', '_blank');
    }),
  );
};

test('copy menu links announce new tabs in desktop and mobile widgets', async ({
  page,
}) => {
  // Anonymous fixtures have no userbar, which main.js expects to register metrics.
  await page.addInitScript(() => {
    window.wagtail = { userbar: { registerMetric: () => {} } };
  });
  await page.goto('/en/');

  await expectNewTabLinks(page.locator('.page-tools [data-copy-widget]'));

  await page.setViewportSize({ width: 393, height: 851 });
  await page.getByRole('button', { name: 'Mobile menu toggle' }).click();
  await expectNewTabLinks(
    page.locator('.primary-nav__tools [data-copy-widget]'),
  );
});
