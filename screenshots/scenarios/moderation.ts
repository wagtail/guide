import { click, minimapReady, step, waitFor, type Scenario } from '../scenario';

const changesRequested = '/admin/pages/62/edit/';
const moreActions = click('More actions');

export default [
  {
    url: '/admin/pages/68/edit/',
    user: 'editor',
    variant: 'Submit for moderation',
    steps: [
      minimapReady,
      moreActions,
      waitFor('footer button[value^="Submit to"]'),
    ],
    frame: [1280, 540, 'main'],
  },
  {
    url: '/admin/',
    user: 'moderator',
    steps: [
      step('Review Southern Cornbread', async (page) => {
        const row = page
          .getByRole('row')
          .filter({ hasText: 'Southern Cornbread' });
        await row.getByRole('button', { name: 'Actions' }).click();
      }),
      waitFor('button:text-is("Request changes"):visible'),
    ],
    frame: 'main',
  },
  {
    url: changesRequested,
    user: 'editor',
    steps: [click('Toggle status'), click('View details')],
    frame: '#workflow-status-dialog .w-dialog__box',
  },
  {
    url: changesRequested,
    user: 'editor',
    variant: 'Resubmit',
    steps: [
      minimapReady,
      click('Toggle status'),
      moreActions,
      waitFor('footer button[value^="Resubmit to"]'),
    ],
    frame: [1280, 600, 'main'],
  },
] satisfies Scenario[];
