import { click, minimapReady, step, waitFor, type Scenario } from '../scenario';

const home = '/admin/pages/60/';
const breads = '/admin/pages/3/';
const copy = '/admin/pages/34/copy/';
const rename = step('Rename copy', async (page) => {
  await page.locator('#id_new_title').fill('New Anadama');
  await page.locator('#id_new_slug').fill('new-anadama');
});
const chooseParent = click('Actions');
const alias = click('Alias', '#id_alias');

export default [
  { url: '/admin/pages/search/?q=bread', frame: 'main' },
  { url: home, frame: 'main' },
  {
    url: home,
    frame: 'main',
    variant: 'Explore Blog',
    inset: true,
    highlight: 'a[href="/admin/pages/61/"]',
  },
  { url: breads, frame: 'header', steps: [click('Toggle breadcrumbs')] },
  { url: breads + '?ordering=ord', frame: [1280, 500, 'main'] },
  { url: home + 'add_subpage/', frame: 'main' },
  { url: '/admin/pages/68/history/', frame: 'main' },
  {
    url: '/admin/pages/68/revisions/108/revert/',
    steps: [minimapReady],
    frame: [1280, 500, 'main'],
  },
  {
    url: breads,
    frame: 'main',
    steps: [click("More options for 'Anadama'")],
    highlight: 'a[href^="/admin/pages/34/copy/"]',
  },
  { url: copy, frame: 'main', steps: [rename] },
  {
    url: copy,
    frame: 'main',
    steps: [rename, chooseParent],
    highlight: '.chosen [data-chooser-action-choose]',
  },
  { url: copy, frame: 'main', steps: [alias], highlight: '#id_alias' },
  {
    url: copy,
    steps: [
      alias,
      chooseParent,
      click('Choose another page'),
      waitFor('.modal-content a[href^="/admin/choose-page/1/"]'),
    ],
  },
  {
    url: home,
    frame: [1280, 500, 'main'],
    steps: [
      click(
        'Edit About alias',
        'tr:has(a[href="/about-alias/"]) [data-listing-page-title] a',
      ),
      waitFor('a[href*="/convert_alias/"]'),
    ],
  },
] satisfies Scenario[];
