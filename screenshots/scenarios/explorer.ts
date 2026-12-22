import { click, hover, waitFor, type Scenario } from '../scenario';

const breads = '/admin/pages/3/';

export default [
  {
    url: breads,
    frame: [1280, 500],
    steps: [
      hover('Actions'),
      click('Actions'),
      waitFor('header button[aria-label="Actions"][aria-expanded="true"]'),
    ],
    highlight: 'header a[href="/admin/pages/3/add_subpage/"]',
  },
  {
    url: breads,
    frame: [1280, 500, 'main'],
    steps: [
      click('Anadama', '[data-object-id="34"]'),
      click('Bolani', '[data-object-id="59"]'),
      waitFor('text=2 pages selected'),
    ],
  },
] satisfies Scenario[];
