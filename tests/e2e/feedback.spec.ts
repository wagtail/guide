import { expect, test, type Locator } from '@playwright/test';

import type {
  Feedback,
  FeedbackResponse,
} from '../../apps/frontend/static_src/js/api-types';

const contentPage = '/en/getting-started/overview/';

test('feedback choices are labelled by the question', async ({ page }) => {
  await page.goto(contentPage);
  const group = page.getByRole('group', { name: 'Was this page helpful?' });
  await expect(group.getByRole('button')).toHaveText(['Yes', 'No']);
  await group.getByRole('button', { name: 'Yes' }).focus();
  await page.keyboard.press('Tab');
  await expect(group.getByRole('button', { name: 'No' })).toBeFocused();
  await expect(page.getByRole('tooltip')).toHaveCount(0);
});

for (const action of ['vote', 'comment'] as const) {
  for (const moveFocus of [true, false]) {
    const outcome = moveFocus
      ? 'keeps focus on the next link'
      : 'focuses the status';

    test(`delayed ${action} success ${outcome}`, async ({ page }) => {
      const { promise: responseGate, resolve: releaseResponse } =
        Promise.withResolvers<void>();

      await page.route(`**${contentPage}`, async (route) => {
        const request = route.request();
        if (request.method() === 'POST') {
          const body = request.postDataJSON();
          if (action === 'vote' || 'feedback_text' in body) {
            await responseGate;
          }
        }
        await route.continue();
      });
      await page.goto(contentPage);

      // The sample content has no footer links. Give Tab a destination after
      // the feedback controls, as it has on pages with a populated footer.
      await page.locator('.feedback').evaluate((feedback) => {
        const link = document.createElement('a');
        link.href = '/en/';
        link.textContent = 'Guide home';
        feedback.after(link);
      });
      const nextLink = page.getByRole('link', { name: 'Guide home' });
      const status = page.getByRole('status', { name: 'Your feedback' });
      const vote = page.getByRole('button', {
        name: 'No',
        exact: true,
      });
      const comment = page.getByRole('textbox', { name: 'Your feedback' });
      const submit = page.getByRole('button', { name: 'Submit', exact: true });
      await expect(status).toBeEmpty();
      await status.evaluate((element) => {
        element.setAttribute('data-original-status', '');
      });

      await vote.focus();
      if (action === 'comment') {
        await page.keyboard.press('Enter');
        await expect(status).toBeFocused();
        await page.keyboard.press('Tab');
        await expect(comment).toBeFocused();
        await page.keyboard.type('Add an example');
        await page.keyboard.press('Tab');
        await expect(submit).toBeFocused();
      }

      const control = action === 'vote' ? vote : submit;
      const requestStarted = page.waitForRequest(
        (request) =>
          request.method() === 'POST' &&
          new URL(request.url()).pathname === contentPage,
      );
      await page.keyboard.press('Enter');
      await requestStarted;
      await expect(control).toBeFocused();
      if (moveFocus) {
        await page.keyboard.press('Tab');
        await expect(nextLink).toBeFocused();
      }

      releaseResponse();
      await expect(control).toHaveCount(0);
      await expect(status).toHaveText('Thanks for your feedback!');
      await expect(status).toHaveAttribute('data-original-status', '');
      await expect(moveFocus ? nextLink : status).toBeFocused();
    });
  }
}

test.describe('touch', () => {
  test.use({ hasTouch: true, viewport: { width: 393, height: 851 } });

  test('tap submits feedback and a follow-up comment', async ({ page }) => {
    const feedbackRequests: (
      | { feedback: Feedback }
      | { token: string; feedback_text: string }
    )[] = [];
    const { promise: feedbackGate, resolve: releaseFeedback } =
      Promise.withResolvers<void>();

    await page.route(`**${contentPage}`, async (route) => {
      if (route.request().method() === 'POST') {
        feedbackRequests.push(route.request().postDataJSON());
        await feedbackGate;
      }
      await route.continue();
    });
    await page.goto(contentPage);

    const voteResponse = page.waitForResponse(
      (response) =>
        response.request().method() === 'POST' &&
        new URL(response.url()).pathname === contentPage,
    );
    const happy = page.getByRole('button', {
      name: 'Yes',
      exact: true,
    });
    await happy.scrollIntoViewIfNeeded();
    await happy.tap();

    releaseFeedback();
    const vote = await voteResponse;
    expect(vote.ok()).toBe(true);
    const { token }: FeedbackResponse = await vote.json();
    expect(token).toEqual(expect.any(String));
    await expect(
      page.getByText('Thanks for your feedback!', { exact: true }),
    ).toBeVisible();
    await expect(happy).toHaveCount(0);

    await page.locator('[data-feedback-text]').fill('Needs clearer examples');
    const submit = page.getByRole('button', { name: 'Submit', exact: true });
    await submit.click();
    await expect(submit).toHaveCount(0);

    expect(feedbackRequests[0]).toEqual({ feedback: 'happy' });
    expect(feedbackRequests[1]).toEqual({
      token,
      feedback_text: 'Needs clearer examples',
    });
  });
});

test('failed votes and comments can be retried without losing input', async ({
  page,
}) => {
  await page.goto(contentPage);
  const status = page.getByRole('status', { name: 'Your feedback' });
  const vote = page.getByRole('button', { name: 'Yes', exact: true });
  const comment = page.getByRole('textbox', { name: 'Your feedback' });
  const submit = page.getByRole('button', { name: 'Submit', exact: true });

  const failSubmission = async (button: Locator) => {
    await page.route(
      `**${contentPage}`,
      (route) => route.fulfill({ status: 503 }),
      { times: 1 },
    );
    await button.press('Enter');
    await expect(status).toHaveText(
      'Could not send feedback. Please try again.',
    );
    await expect(button).toBeFocused();
  };

  const retry = async (button: Locator) => {
    await button.press('Enter');
    await expect(status).toHaveText('Thanks for your feedback!');
    await expect(status).toBeFocused();
  };

  await failSubmission(vote);
  await retry(vote);
  await comment.fill('More examples');
  await failSubmission(submit);
  await expect(comment).toHaveValue('More examples');
  await retry(submit);
});
