import { expect, test } from '@playwright/test';

const copyMenuLinks = [
  'View page Markdown',
  'View llms.txt',
  'View llms-full.txt',
];

const expectSameTabLinks = async (widget) => {
  await widget.getByRole('button', { name: 'Toggle options' }).click();

  await Promise.all(
    copyMenuLinks.map(async (name) => {
      const link = widget.getByRole('link', { name, exact: true });
      await expect(link).toBeVisible();
      await expect(link).not.toHaveAttribute('target', /.*/);
    }),
  );
};

test('copy menu links use the current tab in desktop and mobile widgets', async ({
  page,
}) => {
  // Anonymous fixtures have no userbar, which main.js expects to register metrics.
  await page.addInitScript(() => {
    window.wagtail = { userbar: { registerMetric: () => {} } };
  });
  await page.goto('/en/');

  await expectSameTabLinks(page.locator('.page-tools [data-copy-widget]'));

  await page.setViewportSize({ width: 393, height: 851 });
  await page.getByRole('button', { name: 'Mobile menu toggle' }).click();
  const mobileWidget = page.locator('.primary-nav__tools [data-copy-widget]');
  await expectSameTabLinks(mobileWidget);

  await mobileWidget.getByRole('link', { name: 'View page Markdown' }).click();
  await expect(page).toHaveURL('/en/markdown/');
});
