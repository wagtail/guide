import { click, waitFor, preview, type Scenario } from '../scenario';

const users = '/admin/users/';
const promotion = '/admin/searchpicks/4/';
const listing: Scenario['frame'] = [1280, 500, 'main'];

export default [
  { url: '/admin/country/', frame: listing },
  { url: '/admin/country/?ordering=sort_order', frame: listing },
  {
    url: '/admin/snippets/base/person/edit/2/',
    steps: [click('Toggle status')],
    frame: listing,
    highlight: 'a[href="/admin/snippets/base/person/usage/2/"]',
  },
  { url: users, frame: listing },
  {
    url: users,
    frame: listing,
    steps: [
      click('Editor', '[data-object-id="4"]'),
      waitFor('text=1 user selected'),
    ],
  },
  {
    url: '/admin/settings/base/genericsettings/1/',
    steps: [preview],
    frame: 'main',
  },
  { url: '/admin/searchpicks/', frame: listing },
  { url: promotion, frame: 'main' },
  {
    url: promotion,
    steps: [click('Choose from popular search terms')],
    frame: '.modal-content',
  },
  { url: '/admin/redirects/', frame: listing },
  { url: '/admin/redirects/1/', frame: 'main' },
  { url: '/admin/workflows/edit/1/', frame: 'main' },
  { url: '/admin/workflows/list/', frame: listing },
  { url: '/admin/workflows/tasks/index/', frame: listing },
  {
    url: '/admin/workflows/tasks/add/wagtailcore/groupapprovaltask/',
    frame: listing,
  },
  // Exclude the changing relative timestamps from creating the demo alias.
  { url: '/admin/reports/site-history/?action=wagtail.edit' },
  { url: '/admin/reports/aging-pages/' },
  ...['locked', 'workflow', 'workflow_tasks'].map((report) => ({
    url: `/admin/reports/${report}/`,
    frame: '.content',
  })),
  { url: '/admin/searchpicks/reports/search-terms/', frame: '.content' },
] satisfies Scenario[];
