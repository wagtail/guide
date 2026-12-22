import {
  afterEach,
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from 'vite-plus/test';
import { handleFeedback } from '.';

describe('handleFeedback', () => {
  const fetchMock = vi.fn(async (_url: string, _options: { body: string }) => ({
    json: async () => ({ pk: 1 }),
  }));

  beforeEach(() => {
    fetchMock.mockClear();
    vi.stubGlobal('fetch', fetchMock);

    document.body.innerHTML = `
      <div class="feedback">
        <input type="hidden" name="csrfmiddlewaretoken" value="test-csrf-token">
        <div data-feedback-container>
          <h2>Was this page helpful?</h2>
          <button data-feedback-tooltip-target popovertarget="feedback-happy-tooltip" popovertargetaction="show" aria-describedby="feedback-happy-tooltip" data-happy-button aria-label="Happy"></button>
          <div id="feedback-happy-tooltip" popover="auto" role="tooltip">This page was helpful</div>
          <button data-feedback-tooltip-target popovertarget="feedback-unhappy-tooltip" popovertargetaction="show" aria-describedby="feedback-unhappy-tooltip" data-unhappy-button aria-label="Unhappy"></button>
          <div id="feedback-unhappy-tooltip" popover="auto" role="tooltip">This page could be improved</div>
        </div>
        <div role="status" tabindex="-1" data-feedback-status data-feedback-confirmation="Thanks for your feedback!"></div>
        <div data-additional-feedback-container>
          <label for="feedback">Your feedback</label>
          <textarea data-feedback-text id="feedback"></textarea>
          <button data-submit-button>Submit</button>
        </div>
      </div>
    `;
    for (const popover of document.querySelectorAll<HTMLElement>('[popover]')) {
      popover.showPopover = vi.fn();
      popover.hidePopover = vi.fn();
    }

    handleFeedback();
  });

  afterEach(() => {
    document.body.innerHTML = '';
    vi.unstubAllGlobals();
  });

  it.each(['happy', 'unhappy'])(
    'announces %s feedback in the existing status region and moves focus to it',
    async (feedback) => {
      const status = document.querySelector('[role="status"]')!;
      const button = document.querySelector<HTMLButtonElement>(
        `[data-${feedback}-button]`,
      )!;
      button.focus();
      button.click();

      await vi.waitFor(() => {
        expect(status.textContent).toBe('Thanks for your feedback!');
      });
      // The same element that was on the page before the update, so screen
      // readers already track it as a live region.
      expect(status.isConnected).toBe(true);
      expect(document.activeElement).toBe(status);
      expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({
        feedback,
      });
    },
  );

  it('keeps focus on the confirmation after submitting a comment', async () => {
    const status = document.querySelector('[role="status"]')!;
    const vote = document.querySelector<HTMLButtonElement>(
      '[data-unhappy-button]',
    )!;
    vote.focus();
    vote.click();
    await vi.waitFor(() => {
      expect(document.activeElement).toBe(status);
    });

    document.querySelector<HTMLTextAreaElement>('[data-feedback-text]')!.value =
      'Add a screenshot';
    const submit = document.querySelector<HTMLButtonElement>(
      '[data-submit-button]',
    )!;
    submit.focus();
    submit.click();

    await vi.waitFor(() => {
      expect(submit.isConnected).toBe(false);
    });
    expect(document.activeElement).toBe(status);
    expect(status.isConnected).toBe(true);
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual({
      pk: 1,
      feedback_text: 'Add a screenshot',
    });
  });
});
