import {
  click,
  minimapReady,
  step,
  waitFor,
  preview,
  type Scenario,
} from '../scenario';

const url = '/admin/pages/68/edit/';
const blog = '/admin/pages/61/edit/';
const status = click('Toggle status');
const privacy = [
  status,
  click('Change privacy'),
  waitFor('#id_restriction_type_0:checked'),
];
const comments = click('Toggle comments');
const minimap = [
  click('Toggle side panel', '#w-minimap-toggle'),
  waitFor('.w-minimap--expanded'),
  minimapReady,
];
const subtitle = '#panel-child-content-subtitle-section';

export default [
  {
    // Southern Cornbread has a revision awaiting moderation.
    url: '/admin/pages/82/edit/',
    frame: 'main',
    steps: [status, minimapReady],
    highlight: '[aria-labelledby="status-sidebar-in-moderation"]',
  },
  {
    url: blog,
    frame: [1280, 500, 'main'],
    inset: true,
    steps: [status, minimapReady],
    highlight: '[data-side-panel-toggle="status"]',
  },
  { url, steps: [minimapReady] },
  {
    url: '/admin/pages/76/edit/',
    frame: [1280, 500],
    steps: [
      minimapReady,
      click('More actions'),
      waitFor('footer [aria-expanded="true"]'),
    ],
  },
  {
    url,
    frame: 'main',
    steps: [
      click('Toggle checks'),
      waitFor('[data-metric-value="word-count"]:text-matches("[0-9]")'),
    ],
  },
  { url, frame: 'main', steps: [preview] },
  { url, frame: 'main', steps: [status] },
  { url, frame: [800, 800], steps: privacy },
  {
    url,
    frame: [800, 800],
    steps: [
      ...privacy,
      click('Shared password', '#id_restriction_type_1'),
      waitFor('#id_password'),
    ],
  },
  {
    url,
    frame: [1280, 500, 'main'],
    hide: [
      'footer',
      '.w-minimap',
      '.w-form-width > .w-panel:not(#panel-child-content-subtitle-section)',
    ],
    steps: [comments, click('Subtitle', '#id_subtitle')],
    highlight: `${subtitle} [data-comment-add]`,
  },
  { url, frame: '.w-tabs__wrapper', steps: [comments] },
  { url, steps: minimap },
  {
    url,
    frame: [1280, 500, 'main'],
    steps: [
      minimapReady,
      step('Focus subtitle anchor', (page) =>
        page.locator(`${subtitle} [data-panel-anchor]`).focus(),
      ),
    ],
    highlight: [
      `${subtitle} [data-panel-anchor]`,
      `${subtitle} [data-panel-toggle]`,
      '.w-minimap__collapse-all',
    ],
  },
  {
    url,
    frame: [1280, 500, 'main'],
    steps: [
      click('Collapse all'),
      waitFor('.w-minimap__collapse-all[aria-expanded=false]'),
      // The minimap updates after the collapsed sections move into view.
      waitFor(
        '.w-minimap-item[href="#panel-child-content-image-section"][aria-current="true"]',
      ),
    ],
    highlight: '.w-minimap__collapse-all',
  },
  {
    url,
    frame: [1280, 500],
    steps: minimap,
    variant: 'Minimap toggle',
    highlight: '#w-minimap-toggle',
  },
] satisfies Scenario[];
