import { click, step, waitFor, type Scenario } from '../scenario';

const url = '/admin/';
const help = click('Help', 'button:has(.menuitem-label:text-is("Help"))');
const pages = click('Pages');

export default [
  { url, frame: [1280, 1100] },
  { url, steps: [help, waitFor('#wagtail-sidebar-submenu-help-title')] },
  {
    url,
    steps: [
      help,
      click(
        'Keyboard shortcuts',
        '[data-a11y-dialog-show="keyboard-shortcuts-dialog"]',
      ),
    ],
    frame: '#keyboard-shortcuts-dialog .w-dialog__box',
  },
  {
    url,
    frame: [1280, 500],
    steps: [
      step('Focus skip link', (page) => page.locator('.skiplink').focus()),
    ],
  },
  {
    url,
    frame: [800, 500, '.sidebar'],
    highlight: '.sidebar [aria-label="Toggle sidebar"]',
    inset: true,
    variant: 'Sidebar',
  },
  {
    url,
    frame: [800, 500, '.sidebar'],
    steps: [click('Admin')],
    highlight: '.sidebar a[href="/admin/account/"]',
    inset: true,
  },
  {
    url,
    steps: [
      click('Bakery Misc'),
      waitFor('a[href="/admin/snippets/base/person/"]'),
    ],
  },
  {
    url,
    steps: [pages, waitFor('.sidebar-panel a:focus')],
    highlight: '.c-page-explorer__item:first-child',
    inset: true,
  },
  {
    url,
    steps: [
      pages,
      click(
        'View child pages',
        '.c-page-explorer__item__action[href="/admin/pages/60/"]',
      ),
      waitFor('.c-page-explorer__item__link[href="/admin/pages/3/"]'),
    ],
    frame: [1280, 500, '.sidebar-panel:has(.c-page-explorer)'],
  },
  {
    url: '/admin/account/#tab-notifications',
    frame: [800, 940, 'main'],
    steps: [waitFor('#notifications-section')],
  },
  {
    url: '/admin/account/',
    variant: 'Locale and theme',
    frame: [800, 1040, 'main'],
    hide: ['.w-tabs__wrapper', '.w-panel:not(#locale-section, #theme-section)'],
  },
] satisfies Scenario[];
