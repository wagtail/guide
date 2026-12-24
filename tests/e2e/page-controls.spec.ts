import { expect, test } from '@playwright/test';

test('search dialog focuses the input, shows results and restores focus', async ({
  page,
}) => {
  await page.goto('/en/');
  const toggle = page.getByRole('button', { name: 'Search', exact: true });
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
  await expect(
    dialog.getByRole('button', { name: 'Close search' }),
  ).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(dialog.getByRole('link').first()).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();
  await expect(toggle).toBeFocused();

  await page.keyboard.press('Control+k');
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

test('filtering reveals results without overwriting collapsed sections', async ({
  page,
}) => {
  await page.goto('/en/');
  const toggle = page.getByRole('button', {
    name: 'How-to guides',
    exact: true,
  });
  const child = page
    .locator('.primary-nav')
    .getByRole('link', { name: 'Manage users and roles' });
  await toggle.click();
  await page.reload();
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  await expect(child).toBeHidden();
  const filter = page.getByRole('searchbox', { name: 'Filter pages' });
  await filter.fill('USER');
  await expect(child).toBeVisible();
  await filter.fill('nonexistent');
  await expect(page.getByText('No matching pages')).toBeVisible();
  await filter.clear();
  await expect(child).toBeHidden();
  await toggle.click();
  await expect(child).toBeVisible();
});

test('GitHub actions reflect the available content snapshot', async ({
  page,
}) => {
  await page.goto('/en/reference/');
  const edit = page.getByRole('link', { name: 'Edit this page' });
  await expect(edit).toHaveAttribute(
    'href',
    'https://github.com/wagtail/guide/edit/main/content/en/reference.md',
  );
  await page.goto('/en/how-to-guides/manage-users-and-roles/');
  await expect(edit).toHaveAttribute(
    'href',
    'https://github.com/wagtail/guide/edit/main/content/en/how-to-guides/manage-users-and-roles.md',
  );
  const report = await page
    .getByRole('link', { name: 'Report an issue' })
    .getAttribute('href');
  const reportUrl = new URL(report ?? '');
  expect(reportUrl.searchParams.get('template')).toBe('guide.yml');
  expect(reportUrl.searchParams.get('page')).toContain(
    '/en/how-to-guides/manage-users-and-roles/',
  );
});

test('keyboard filtering highlights matches and moves focus to the first result', async ({
  page,
}) => {
  await page.goto('/en/');
  await page.keyboard.press('Control+/');
  const filter = page.getByRole('searchbox', { name: 'Filter pages' });
  await expect(filter).toBeFocused();
  await filter.fill('uSer');
  const result = page
    .locator('.primary-nav')
    .getByRole('link', { name: 'Manage users and roles' });
  await expect(result.locator('mark')).toHaveText('user');
  await filter.press('ArrowDown');
  await expect(result).toBeFocused();
  await page.keyboard.press('Control+/');
  await filter.press('Escape');
  await expect(filter).toHaveValue('');
  await expect(result.locator('mark')).toHaveCount(0);
});

test('body-only search queries return indexed pages in the dialog', async ({
  page,
}) => {
  await page.goto('/en/');
  await page.keyboard.press('Control+k');
  const dialog = page.getByRole('dialog', { name: 'Search' });
  await dialog.getByRole('textbox').fill('autosave');
  await expect(
    dialog.getByRole('link', { name: /Manage pages/ }),
  ).toBeVisible();
});

test('language menu distinguishes translated sections from homepage links', async ({
  page,
}) => {
  await page.goto('/en/getting-started/');
  const language = page.getByRole('button', { name: /Language.*English/ });
  await language.press('ArrowDown');
  await expect(
    page.locator('#language-options [aria-current="true"]'),
  ).toHaveText('English');
  const french = page.locator('#language-options a[hreflang="fr"]');
  await expect(french).toHaveAttribute('href', '/fr/getting-started/');
  await french.click();
  await expect(
    page.getByRole('heading', { name: 'Premiers pas' }),
  ).toBeVisible();
  await expect(
    page.getByRole('button', { name: 'Rechercher', exact: true }),
  ).toBeVisible();
  await page.goto('/en/how-to-guides/manage-pages/');
  await language.click();
  await expect(french).toHaveAttribute('href', '/fr/');
  await expect(french).toContainText('Home');
});

test('theme announces its state and search has a keyboard close button', async ({
  page,
}) => {
  await page.goto('/en/');
  const theme = page.getByRole('button', { name: 'Dark mode' });
  const before = await theme.getAttribute('aria-pressed');
  await theme.press('Enter');
  await expect(theme).toHaveAttribute(
    'aria-pressed',
    String(before !== 'true'),
  );
  await page.keyboard.press('Control+k');
  await page.getByRole('button', { name: 'Close search' }).press('Enter');
  await expect(theme).toBeFocused();
});

test('outline marks a short final section when the article ends', async ({
  page,
}) => {
  // Leave room to scroll even with the image-free test fixtures.
  await page.setViewportSize({ width: 1366, height: 850 });
  await page.goto('/en/getting-started/overview/');
  const links = page.locator('.outline a');
  await expect(links.first()).toHaveAttribute('aria-current', 'location');
  await page.locator('.article__body .streamfield').evaluate((article) => {
    article.scrollIntoView({ block: 'end' });
  });
  await expect(links.last()).toHaveAttribute('aria-current', 'location');
  await page.evaluate(() => window.scrollTo(0, 0));
  await expect(links.first()).toHaveAttribute('aria-current', 'location');
});

test('header tab order follows the links and search stays on screen', async ({
  page,
}) => {
  await page.goto('/en/');
  await expect(
    page.getByRole('navigation', { name: 'Main menu', exact: true }),
  ).toBeVisible();
  const header = page.getByRole('banner');
  const site = header.getByRole('link', { name: 'wagtail.org' });
  const docs = header.getByRole('link', { name: 'dev docs' });
  const search = header.getByRole('button', { name: 'Search', exact: true });
  const theme = header.getByRole('button', { name: 'Dark mode' });

  await site.press('Tab');
  await expect(docs).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(search).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('dialog')).toBeInViewport({ ratio: 1 });
  await page.keyboard.press('Escape');
  await page.keyboard.press('Tab');
  await expect(theme).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(header.getByRole('button', { name: /Language/ })).toBeFocused();
});

test('article sidebar follows breadcrumbs before the title controls on desktop', async ({
  page,
}) => {
  await page.setViewportSize({ width: 1600, height: 900 });
  await page.goto('/en/');
  const title = page.getByRole('heading', { level: 1 });
  const home = await title.boundingBox();
  await page.goto('/en/how-to-guides/manage-pages/');
  const article = await title.boundingBox();
  expect(article?.x).toBe(home?.x);
  expect(article?.y).toBe(home?.y);

  const breadcrumb = page.getByRole('navigation', { name: 'Breadcrumb' });
  const summary = page.locator('.outline summary');
  const copy = page
    .getByRole('main')
    .getByRole('button', { name: 'Copy page' });
  await breadcrumb.getByRole('link').last().press('Tab');
  await expect(summary).toBeFocused();
  await summary.press('Tab');
  await expect(page.locator('.outline a').first()).toBeFocused();
  await page.getByRole('link', { name: 'Report an issue' }).press('Tab');
  await expect(copy).toBeFocused();

  await page.setViewportSize({ width: 375, height: 740 });
  await expect(page.locator('.outline details')).toHaveJSProperty(
    'open',
    false,
  );
  await breadcrumb.getByRole('link').last().press('Tab');
  await expect(copy).toBeFocused();
  await page.getByRole('button', { name: 'Toggle options' }).press('Tab');
  await expect(summary).toBeFocused();
  await summary.press('Tab');
  await expect(page.locator('.article__body :focus')).toHaveCount(1);
});

test('skip link dismisses the mobile menu before focusing main', async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 650 });
  await page.goto('/en/getting-started/overview/');
  const menu = page.getByRole('button', { name: 'Mobile menu toggle' });
  await menu.press('Enter');
  await expect(menu).toHaveAttribute('aria-expanded', 'true');
  await page.getByRole('link', { name: 'Skip to main content' }).press('Enter');
  await expect(menu).toHaveAttribute('aria-expanded', 'false');
  await expect(page.getByRole('main')).toBeFocused();
});

test('article controls retain focus when the layout changes', async ({
  page,
}) => {
  await page.goto('/en/how-to-guides/manage-pages/');
  const yes = page.getByRole('button', { name: 'Yes', exact: true });
  await yes.focus();
  await page.setViewportSize({ width: 900, height: 700 });
  await expect(page.locator('.outline details')).toHaveJSProperty(
    'open',
    false,
  );
  await expect(yes).toBeFocused();
  await page.setViewportSize({ width: 1280, height: 700 });
  await expect(page.locator('.outline details')).toHaveJSProperty('open', true);
  await expect(yes).toBeFocused();
  await page.locator('.outline a').first().focus();
  await page.setViewportSize({ width: 900, height: 700 });
  await expect(page.locator('.outline summary')).toBeFocused();
});

test('failed suggestions replace stale results and allow full search', async ({
  page,
}) => {
  await page.goto('/en/');
  await page.keyboard.press('Control+k');
  const dialog = page.getByRole('dialog');
  const input = dialog.getByRole('textbox');
  await input.fill('page');
  await expect(dialog.getByRole('link').first()).toBeVisible();
  await page.route('**/search_json/**', (route) =>
    route.fulfill({ status: 503 }),
  );
  await input.fill('other');
  await expect(dialog.locator('[aria-live]')).toHaveText(
    'Suggestions unavailable. Press Enter to search.',
  );
  await expect(dialog.getByRole('link')).toHaveCount(0);
  await expect(input).toBeFocused();
  await input.press('Enter');
  await expect(page).toHaveURL(/search\/\?query=other$/);
});

test('the 404 illustration fits at the desktop breakpoint', async ({
  page,
}) => {
  await page.setViewportSize({ width: 1024, height: 768 });
  await page.goto('/en/test404/');
  await expect(page.locator('.error-page__icon')).toBeVisible();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(1024);
});
