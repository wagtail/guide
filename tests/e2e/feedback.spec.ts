import { expect, test } from '@playwright/test';

import type { Feedback } from '../../apps/frontend/static_src/js/api-types';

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

test('feedback popover stays open during hover and focus transitions', async ({
  page,
}) => {
  await page.goto(contentPage);

  const happy = page.getByRole('button', { name: 'Happy', exact: true });
  const tooltip = page.getByRole('tooltip', {
    name: 'This page was helpful',
  });
  await happy.scrollIntoViewIfNeeded();
  await happy.hover();
  await expect(tooltip).toBeVisible();

  await tooltip.hover();
  await page.waitForTimeout(250);
  await expect(tooltip).toBeVisible();

  await happy.focus();
  await page.mouse.move(0, 0);
  await page.waitForTimeout(250);
  await expect(tooltip).toBeVisible();
  await happy.evaluate((element) => element.blur());
  await expect(tooltip).toBeHidden();

  await happy.hover();
  await happy.focus();
  await happy.evaluate((element) => element.blur());
  await page.waitForTimeout(250);
  await expect(tooltip).toBeVisible();
  await page.mouse.move(0, 0);
  await expect(tooltip).toBeHidden();
});

test('feedback popover flips above its trigger at the bottom viewport edge', async ({
  page,
}) => {
  await page.setViewportSize({ width: 1000, height: 500 });
  await page.goto(contentPage);

  const happy = page.getByRole('button', { name: 'Happy', exact: true });
  const tooltip = page.getByRole('tooltip', {
    name: 'This page was helpful',
  });
  await happy.evaluate((element) => {
    element.scrollIntoView({ block: 'end' });
  });
  await happy.hover();
  await expect(tooltip).toBeVisible();

  await expect
    .poll(async () => {
      const buttonBox = await happy.boundingBox();
      const tooltipBox = await tooltip.boundingBox();
      return (
        !!buttonBox &&
        !!tooltipBox &&
        tooltipBox.y + tooltipBox.height <= buttonBox.y
      );
    })
    .toBe(true);

  const buttonBox = await happy.boundingBox();
  const tooltipBox = await tooltip.boundingBox();
  if (!buttonBox || !tooltipBox)
    throw new Error('Feedback controls have no bounding box');
  expect(tooltipBox.y).toBeGreaterThanOrEqual(0);
  expect(tooltipBox.y + tooltipBox.height).toBeLessThanOrEqual(500);
  expect(tooltipBox.y + tooltipBox.height).toBeLessThanOrEqual(buttonBox.y);
});

test('feedback popover follows its trigger when the viewport resizes', async ({
  page,
}) => {
  await page.setViewportSize({ width: 800, height: 700 });
  await page.goto(contentPage);

  const happy = page.getByRole('button', { name: 'Happy', exact: true });
  const tooltip = page.getByRole('tooltip', {
    name: 'This page was helpful',
  });
  await happy.evaluate((element) => {
    element.scrollIntoView({ block: 'center' });
  });
  await happy.hover();
  await expect(tooltip).toBeVisible();
  const initialButtonBox = await happy.boundingBox();

  await page.setViewportSize({ width: 1100, height: 700 });
  await expect
    .poll(async () => {
      const buttonBox = await happy.boundingBox();
      const tooltipBox = await tooltip.boundingBox();
      if (!buttonBox || !tooltipBox) return Infinity;
      return Math.abs(
        tooltipBox.x +
          tooltipBox.width / 2 -
          (buttonBox.x + buttonBox.width / 2),
      );
    })
    .toBeLessThanOrEqual(1);

  const resizedButtonBox = await happy.boundingBox();
  if (!initialButtonBox || !resizedButtonBox)
    throw new Error('Feedback button has no bounding box');
  expect(resizedButtonBox.x).toBeGreaterThan(initialButtonBox.x + 100);
});

test('feedback popover is centered below its trigger on an RTL page', async ({
  page,
}) => {
  await page.goto(contentPage);
  await page.locator('html').evaluate((element) => {
    element.setAttribute('dir', 'rtl');
  });

  const happy = page.getByRole('button', { name: 'Happy', exact: true });
  const tooltip = page.getByRole('tooltip', {
    name: 'This page was helpful',
  });
  await happy.evaluate((element) => {
    element.scrollIntoView({ block: 'center' });
  });
  await happy.hover();
  await expect(tooltip).toBeVisible();

  const buttonBox = await happy.boundingBox();
  const tooltipBox = await tooltip.boundingBox();
  if (!buttonBox || !tooltipBox)
    throw new Error('Feedback controls have no bounding box');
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
    const feedbackRequests: (
      | { feedback: Feedback }
      | { pk: number; feedback_text: string }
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
