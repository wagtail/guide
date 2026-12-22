import {
  click,
  minimapReady,
  hover,
  waitFor,
  type Scenario,
} from '../scenario';

const contact = '/admin/pages/69/edit/';
const editor = '/admin/pages/add/base/standardpage/60/';
const authors = '#inline_child_blog_person_relationship-0-panel-section';
const insert = '.c-sf-add-button >> nth=1';

export default [
  { url: editor, steps: [minimapReady] },
  {
    url: contact,
    steps: [click('Insert a block', insert), waitFor('[role=listbox]')],
    frame: [1280, 950, 'main'],
    hide: ['footer', '.w-minimap'],
  },
  {
    url: contact,
    frame: '[data-streamfield-stream-container]',
    variant: 'Paragraph',
  },
  {
    url: editor,
    frame: [1280, 850, 'main'],
    steps: [click('Insert a block'), waitFor('[role=listbox]')],
    hide: ['footer', '.w-minimap'],
  },
  {
    url: '/admin/pages/77/edit/',
    frame: '.Draftail-Editor:has(.MediaBlock__img)',
    variant: 'Embedded video',
    hide: ['footer', '.w-minimap'],
  },
  {
    url: '/admin/pages/73/edit/',
    frame: '.tab-content',
    hide: [
      'footer',
      '.w-minimap',
      '.w-form-width > .w-panel:not(#panel-child-content-authors-section)',
    ],
    steps: [hover('Author controls', `${authors} [data-panel-toggle]`)],
    highlight: `${authors} [data-panel-controls]`,
  },
  {
    url: '/admin/pages/81/edit/',
    frame: [
      800,
      800,
      '[data-streamfield-child]:has(input[value="table_block"])',
    ],
    variant: 'Table',
    hide: ['footer', '.w-minimap__collapse-all'],
  },
  {
    url: '/admin/pages/74/edit/',
    frame: [
      800,
      800,
      '[data-streamfield-child]:has(#block_group-body-1-value-settings-section)',
    ],
    hide: ['footer', '.w-minimap__collapse-all'],
    steps: [
      hover(
        'Settings',
        '[aria-controls="block_group-body-1-value-settings-content"]',
      ),
    ],
  },
] satisfies Scenario[];
