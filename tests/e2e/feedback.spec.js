import { expect, test } from '@playwright/test';

const contentPage = '/en/tutorial/getting-started/';

test('feedback popovers support hover and keyboard focus and dismissal', async ({
  page,
}) => {
  await page.goto(contentPage);

  const happy = page.getByRole('button', { name: 'Happy', exact: true });
  const unhappy = page.getByRole('button', { name: 'Unhappy', exact: true });
  const happyTooltip = page.getByRole('tooltip', {
    name: 'This page was helpful',
  });
  const unhappyTooltip = page.getByRole('tooltip', {
    name: 'This page could be improved',
  });

  await happy.scrollIntoViewIfNeeded();
  await expect(happyTooltip).toBeHidden();
  await happy.hover();
  await expect(happyTooltip).toBeVisible();
  await page.mouse.move(0, 0);
  await expect(happyTooltip).toBeHidden();

  await happy.focus();
  await expect(happyTooltip).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(happyTooltip).toBeHidden();

  await page.keyboard.press('Tab');
  await expect(unhappy).toBeFocused();
  await expect(unhappyTooltip).toBeVisible();
  await page.keyboard.press('Tab');
  await expect(unhappyTooltip).toBeHidden();
});

test('feedback popover is centered below its trigger on an RTL page', async ({
  page,
}) => {
  await page.goto(contentPage);
  await page.locator('html').evaluate((element) => {
    element.dir = 'rtl';
  });

  const happy = page.getByRole('button', { name: 'Happy', exact: true });
  const tooltip = page.getByRole('tooltip', {
    name: 'This page was helpful',
  });
  await happy.scrollIntoViewIfNeeded();
  await happy.hover();
  await expect(tooltip).toBeVisible();

  const buttonBox = await happy.boundingBox();
  const tooltipBox = await tooltip.boundingBox();
  expect(tooltipBox.x + tooltipBox.width / 2).toBeCloseTo(
    buttonBox.x + buttonBox.width / 2,
    0,
  );
  expect(tooltipBox.y).toBeGreaterThanOrEqual(buttonBox.y + buttonBox.height);
});

test.describe('touch', () => {
  test.use({ hasTouch: true, viewport: { width: 393, height: 851 } });

  test('tap shows the popover and feedback submission still works', async ({
    page,
  }) => {
    const feedbackRequests = [];
    let releaseFeedback;
    const feedbackGate = new Promise((resolve) => {
      releaseFeedback = resolve;
    });

    await page.route(`**${contentPage}`, async (route) => {
      if (route.request().method() === 'POST') {
        feedbackRequests.push(route.request().postDataJSON());
        await feedbackGate;
      }
      await route.continue();
    });
    await page.goto(contentPage);

    const happy = page.getByRole('button', { name: 'Happy', exact: true });
    const tooltip = page.getByRole('tooltip', {
      name: 'This page was helpful',
    });
    await happy.scrollIntoViewIfNeeded();
    await happy.tap();
    await expect(tooltip).toBeVisible();

    releaseFeedback();
    await expect(
      page.getByText('Thanks for your feedback!', { exact: true }),
    ).toBeVisible();
    await expect(tooltip).toHaveCount(0);

    await page.locator('[data-feedback-text]').fill('Needs clearer examples');
    const submit = page.getByRole('button', { name: 'Submit', exact: true });
    await submit.click();
    await expect(submit).toHaveCount(0);

    expect(feedbackRequests[0]).toEqual({ feedback: 'happy' });
    expect(feedbackRequests[1]).toEqual({
      pk: expect.any(Number),
      feedback_text: 'Needs clearer examples',
    });
  });
});
