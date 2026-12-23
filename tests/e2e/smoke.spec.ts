import { expect, test } from '@playwright/test';

test('homepage loads with title and sections', async ({ page }) => {
  await page.goto('/en/');
  await expect(page).toHaveURL(/\/en\/$/);
  await expect(
    page.getByRole('heading', { name: /Wagtail User Guide/i }),
  ).toBeVisible();
  const card = page.locator('.section').filter({
    has: page.getByRole('heading', { name: 'Getting started' }),
  });
  const link = card.getByRole('link');
  await expect(link).toHaveAccessibleName('Getting started');
  await expect(card.getByRole('heading').getByRole('link')).toBeVisible();

  // The link overlay should cover the description too.
  const description = card.locator('p');
  await description.scrollIntoViewIfNeeded();
  const bounds = await description.boundingBox();
  if (!bounds) throw new Error('Missing card description');
  await page.mouse.click(bounds.x + bounds.width / 2, bounds.y + 5);
  await expect(page).toHaveURL(/\/en\/getting-started\/$/);
});

test('skip link is a direct body child and bypasses navigation', async ({
  page,
}) => {
  await page.goto('/en/');
  const skipLink = page
    .locator('body > a')
    .and(page.getByRole('link', { name: 'Skip to main content' }));
  await expect(skipLink).toHaveAttribute('href', '#main-content');
  await expect(skipLink).not.toBeInViewport();

  await page.keyboard.press('Tab');
  await expect(skipLink).toBeFocused();
  await expect(skipLink).toBeInViewport();

  await page.keyboard.press('Enter');
  await expect(page).toHaveURL(/#main-content$/);
  const main = page.getByRole('main');
  await expect(main).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(main.getByRole('button', { name: 'Copy page' })).toBeFocused();
});

test('getting started section page loads', async ({ page }) => {
  const response = await page.goto('/en/getting-started/');
  expect(response?.status()).toBe(200);
  await expect(
    page.getByRole('heading', { name: /Getting started/i }).first(),
  ).toBeVisible();
});

test('overview page loads', async ({ page }) => {
  const response = await page.goto('/en/getting-started/overview/');
  expect(response?.status()).toBe(200);
});

test('how-to subpage loads', async ({ page }) => {
  const response = await page.goto('/en/how-to-guides/manage-users-and-roles/');
  expect(response?.status()).toBe(200);
});

test('unknown page returns 404', async ({ request }) => {
  const response = await request.get('/en/does-not-exist/');
  expect(response.status()).toBe(404);
});

test('french locale loads', async ({ page }) => {
  const response = await page.goto('/fr/');
  expect(response?.status()).toBe(200);
});

test('Brazilian Portuguese locale loads', async ({ page }) => {
  const response = await page.goto('/pt-br/');
  expect(response?.status()).toBe(200);
});
