import { click, waitFor, type Scenario } from '../scenario';

const images = '/admin/images/';
const olivia = '/admin/images/52/';
const collection = '/admin/collections/4/';
const privacy = '[data-a11y-dialog-show="set-privacy"]';
const documents = '/admin/documents/';

export default [
  { url: documents, frame: [1280, 500, 'main'] },
  {
    url: documents,
    steps: [
      click('Skillet Cornbread', '[data-object-id="2"]'),
      waitFor('text=1 document selected'),
    ],
    frame: 'main',
  },
  { url: '/admin/documents/edit/2/', frame: 'main' },
  { url: images, frame: 'main' },
  {
    url: images,
    frame: 'main',
    steps: [
      ...[53, 52, 49, 48, 46].map((id) =>
        click(`Image ${id}`, `[data-object-id="${id}"]`),
      ),
      waitFor('text=5 images selected'),
    ],
  },
  { url: images + '?layout=list', frame: 'main' },
  { url: olivia, frame: 'main' },
  {
    url: olivia,
    frame: 'main',
    variant: 'Collection',
    highlight: '.w-field--collection_choice_field',
  },
  {
    url: '/admin/images/multiple/add/',
    frame: [1280, 500, 'main'],
    highlight: '#id_addimage_collection',
  },
  { url: '/admin/collections/', frame: [1280, 500, 'main'] },
  { url: '/admin/collections/add/', frame: [1280, 500, 'main'] },
  { url: collection, frame: [1280, 500, 'main'], highlight: privacy },
  {
    url: collection,
    steps: [
      click('Privacy', privacy),
      waitFor('#set-privacy input[type=radio]:checked'),
    ],
    frame: '#set-privacy .w-dialog__box',
  },
] satisfies Scenario[];
