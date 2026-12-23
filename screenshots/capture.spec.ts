import { join } from 'node:path';
import { test, expect, type Cookie, type Page } from '@playwright/test';
import { describeScenario, type Scenario } from './scenario';
import pages from './scenarios/pages';
import blocks from './scenarios/blocks';
import panels from './scenarios/panels';
import explorer from './scenarios/explorer';
import editor from './scenarios/editor';
import dashboard from './scenarios/dashboard';
import settings from './scenarios/settings';
import library from './scenarios/library';
import moderation from './scenarios/moderation';

const scenarios: Scenario[] = [
  ...pages,
  ...blocks,
  ...panels,
  ...dashboard,
  ...explorer,
  ...editor,
  ...library,
  ...settings,
  ...moderation,
];

// Keep dashboard notices and avatars independent of external services.
async function useLocalAssets(page: Page) {
  await page.route('https://releases.wagtail.org/**', (route) => route.abort());
  await page.route('**/www.gravatar.com/avatar/**', async (route) => {
    const response = await page.request.get(
      '/static/wagtailadmin/images/default-user-avatar.png',
    );
    await route.fulfill({ response });
  });
}

// Reuse each demo account's login across otherwise independent contexts.
const logins = new Map<string, Cookie[]>();

async function prepare(page: Page, shot: Scenario) {
  await useLocalAssets(page);
  const user = shot.user ?? 'admin';
  const cookies = logins.get(user);
  if (cookies) {
    await page.context().addCookies(cookies);
  } else {
    await page.goto('/admin/login/');
    await page.locator('[name=username]').fill(user);
    await page.locator('[name=password]').fill('changeme');
    await page.locator('[type=submit]').click();
    await expect(page).toHaveURL('/admin/');
    logins.set(user, await page.context().cookies());
  }
  if (Array.isArray(shot.frame)) {
    const [width, height] = shot.frame;
    await page.setViewportSize({ width, height });
  }
  const response = await page.goto(shot.url);
  expect(response?.ok(), page.url()).toBe(true);
  await expect(page).toHaveURL(shot.url);
  // A missing demo file, for example, still returns a successful edit page.
  expect(await page.locator('.messages li.error').allTextContents()).toEqual(
    [],
  );
  // Prevent intermediate frames while menus and dialogs open.
  await page.addStyleTag({ content: '* { transition: none !important; }' });
  for (const step of shot.steps ?? []) {
    // Each action depends on the state left by the previous one.
    // oxlint-disable-next-line no-await-in-loop
    await step.run(page);
  }
  if (shot.highlight) {
    await Promise.all(
      [shot.highlight]
        .flat()
        .map((selector) => page.locator(selector).waitFor()),
    );
  }
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all(
      Array.from(document.images, (image) => {
        if (!image.getClientRects().length) return;
        image.loading = 'eager';
        return image.decode();
      }),
    );
  });
}

const ids = new Set<string>();
for (const shot of scenarios) {
  const { id, label } = describeScenario(shot);
  if (!id || ids.has(id)) {
    throw new Error(
      `Invalid or duplicate screenshot "${id}" for ${label}. Set a unique variant.`,
    );
  }
  ids.add(id);

  test(`${id} — ${label}`, async ({ page }, testInfo) => {
    await prepare(page, shot);
    const filename = `${id}.png`;
    const options = {
      path: join(import.meta.dirname, 'output', filename),
      animations: 'disabled',
      caret: 'hide',
      style: [
        ...(shot.hide ?? []).map(
          (selector) => `${selector} { display: none !important; }`,
        ),
        shot.highlight
          ? `${shot.highlight} { outline: 5px solid red !important; outline-offset: ${shot.inset ? -5 : 2}px !important; }`
          : '',
      ].join('\n'),
    } as const;
    const crop = Array.isArray(shot.frame) ? shot.frame[2] : shot.frame;
    const image = crop
      ? await page.locator(crop).screenshot(options)
      : await page.screenshot(options);
    await testInfo.attach(filename, { path: options.path });
    if (process.env.COMPARE_SCREENSHOTS === '1') {
      expect(image).toMatchSnapshot(filename);
    }
  });
}
