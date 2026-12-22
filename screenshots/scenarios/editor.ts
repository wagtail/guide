import { click, minimapReady, step, waitFor, type Scenario } from '../scenario';

const editor = '/admin/pages/add/base/standardpage/60/';
const body = '#panel-child-content-body-section';

export default [
  {
    url: editor,
    variant: 'Image field',
    frame: '#panel-child-content-image-section',
  },
  {
    url: editor,
    hide: ['.w-minimap'],
    steps: [
      click('Choose an image'),
      waitFor('.modal-content img:visible >> nth=0'),
    ],
  },
  {
    url: `${editor}#tab-promote`,
    frame: 'main',
    steps: [waitFor('#tab-promote:visible'), minimapReady],
    hide: ['footer'],
  },
  {
    url: '/admin/pages/69/edit/',
    frame: body,
    steps: [
      step('Select body text', (page) =>
        page.locator(`${body} [role="textbox"]`).selectText(),
      ),
    ],
    highlight: '[name="DOCUMENT"]',
  },
] satisfies Scenario[];
