import { expect, test } from '@playwright/test';

test('search dialog focuses the input, shows results and restores focus', async ({
  page,
}) => {
  await page.goto('/en/');
  const toggle = page.getByRole('button', { name: 'Toggle the search form' });
  const dialog = page.getByRole('dialog', { name: 'Search' });
  const input = dialog.getByRole('textbox', { name: 'Search' });

  await toggle.press('Enter');
  await expect(dialog).toBeVisible();
  await expect(input).toBeFocused();
  await input.fill('page');
  await expect(
    dialog.getByRole('heading', { name: /^Search results \([1-9]\d*\)$/ }),
  ).toBeVisible();

  await page.keyboard.press('Tab');
  await expect(dialog.getByRole('link').first()).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();
  await expect(toggle).toBeFocused();

  await toggle.press('Enter');
  await expect(input).toHaveValue('');
  await page.mouse.click(1, 1);
  await expect(dialog).toBeHidden();
  await expect(toggle).toBeFocused();

  await toggle.press('Enter');
  await input.fill('page');
  await input.press('Enter');
  await expect(page).toHaveURL(/\/en\/search\/\?query=page$/);
});

for (const path of ['/fr/search/', '/fr/test404/some-english-only-page/']) {
  test(`search uses the request language on ${path}`, async ({ page }) => {
    await page.goto(path);
    await expect(page.locator('html')).toHaveAttribute('lang', 'fr');
    await page.locator('[data-search-icon-button]').press('Enter');

    const searchResponse = page.waitForResponse(
      (response) => new URL(response.url()).pathname === '/fr/search_json/',
    );
    await page.getByRole('dialog').getByRole('textbox').fill('page');
    expect((await searchResponse).ok()).toBe(true);
  });
}

test('copy options support arrow keys and Escape', async ({ page }) => {
  await page.goto('/en/');
  const toggle = page.getByRole('button', { name: 'Toggle options' });
  const copyLink = page.getByRole('button', { name: 'Copy Markdown link' });
  const viewMarkdown = page.getByRole('link', { name: 'View page Markdown' });

  await toggle.press('ArrowDown');
  await expect(copyLink).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await expect(viewMarkdown).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(copyLink).toBeHidden();
  await expect(toggle).toBeFocused();

  await toggle.press('Enter');
  await page.keyboard.press('Tab');
  await expect(copyLink).toBeFocused();
  await page.getByRole('heading', { level: 1 }).click();
  await expect(copyLink).toBeHidden();
});

test.describe('mobile page controls', () => {
  test.use({ viewport: { width: 320, height: 640 }, hasTouch: true });

  test('copy options stay in view and link to the current page', async ({
    page,
  }) => {
    await page.goto('/en/');
    await page.goto('/en/how-to-guides/manage-users-and-roles/');
    const menuToggle = page.getByRole('button', { name: 'Mobile menu toggle' });

    await menuToggle.tap();
    await page.getByRole('button', { name: 'Toggle options' }).tap();
    const menu = page.locator('#copy-options-mobile');
    await expect(menu).toBeVisible();
    const bounds = await menu.boundingBox();
    if (!bounds) throw new Error('Copy menu has no bounding box');
    expect(bounds.x).toBeGreaterThanOrEqual(0);
    expect(bounds.x + bounds.width).toBeLessThanOrEqual(320);
    await expect(
      menu.getByRole('link', { name: 'View page Markdown' }),
    ).toHaveAttribute(
      'href',
      '/en/how-to-guides/manage-users-and-roles/markdown/',
    );

    await menuToggle.tap();
    await expect(menu).toBeHidden();
  });

  test('language options open above the navigation and switch languages', async ({
    page,
  }) => {
    await page.goto('/en/');
    await page.getByRole('button', { name: 'Mobile menu toggle' }).tap();
    await page.getByRole('button', { name: 'English' }).tap();
    await page.locator('#language-options-mobile a[hreflang="fr"]').tap();
    await expect(page).toHaveURL(/\/fr\/$/);
  });
});
