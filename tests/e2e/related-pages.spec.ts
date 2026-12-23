import { expect, test } from '@playwright/test';

test('clearing and refreshing suggestions preserves manual links', async ({
  page,
  request,
}) => {
  const response = await request.get(
    '/api/v2/pages/?type=core.ContentPage&limit=2',
  );
  const [parent, suggested] = (await response.json()).items;
  const endpoint = '**/admin/ai/suggested_content/';
  await page.route(endpoint, (route) =>
    route.fulfill({
      json: {
        data: [
          {
            id: String(suggested.id),
            title: suggested.title,
            editUrl: `/admin/pages/${suggested.id}/edit/`,
          },
        ],
      },
    }),
  );

  await page.goto(`/admin/pages/add/core/contentpage/${parent.id}/`);
  await page.getByLabel('Username').fill('admin');
  await page.getByLabel('Password').fill('changeme');
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.locator('#id_title').fill('Related pages test');

  const panel = page.getByRole('region', { name: 'Related pages' });
  const suggest = panel.getByRole('button', { name: 'Suggest', exact: true });
  const suggestion = panel
    .getByText(suggested.title, { exact: true })
    .filter({ visible: true });
  await suggest.click();
  await expect(suggestion).toBeVisible();
  await panel.getByRole('button', { name: 'Add page' }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByRole('checkbox', { name: 'Wagtail user guide' }).check();
  await dialog.getByRole('button', { name: 'Confirm selection' }).click();
  const manual = panel.getByText('Wagtail user guide', { exact: true });
  await expect(manual).toBeVisible();

  await panel.getByRole('button', { name: 'Clear suggestions' }).click();
  await expect(suggestion).toBeHidden();
  const nextRequest = page.waitForRequest(endpoint);
  await suggest.click();
  const { exclude_pks } = (await nextRequest).postDataJSON().arguments;
  expect(exclude_pks).toEqual([
    expect.stringMatching(/^new:\d+$/),
    expect.stringMatching(/^\d+$/),
  ]);
  await expect(suggestion).toBeVisible();
  await expect(manual).toBeVisible();
});
