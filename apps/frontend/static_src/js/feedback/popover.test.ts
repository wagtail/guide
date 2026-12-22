import {
  afterEach,
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from 'vite-plus/test';
import { handleFeedback } from '.';

describe('feedback popovers', () => {
  const token = 'e81557a0-b126-4f85-9427-0c7472ac209f';
  const fetchMock = vi.fn(async (_url: string, _options: { body: string }) => ({
    ok: true,
    json: async () => ({ token }),
  }));

  beforeEach(() => {
    fetchMock.mockClear();
    vi.stubGlobal('fetch', fetchMock);

    document.body.innerHTML = `
      <div class="feedback">
        <input type="hidden" name="csrfmiddlewaretoken" value="test-csrf-token">
        <div data-feedback-container>
          <button data-feedback-tooltip-target popovertarget="feedback-happy-tooltip" popovertargetaction="show" aria-describedby="feedback-happy-tooltip" data-happy-button aria-label="Happy"></button>
          <div id="feedback-happy-tooltip" popover="auto" role="tooltip">This page was helpful</div>
          <button data-feedback-tooltip-target popovertarget="feedback-unhappy-tooltip" popovertargetaction="show" aria-describedby="feedback-unhappy-tooltip" data-unhappy-button aria-label="Unhappy"></button>
          <div id="feedback-unhappy-tooltip" popover="auto" role="tooltip">This page could be improved</div>
        </div>
        <div role="status" tabindex="-1" data-feedback-status data-feedback-confirmation="Thanks for your feedback!"></div>
        <div data-additional-feedback-container>
          <textarea data-feedback-text></textarea>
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
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it.each(['happy', 'unhappy'])(
    'shows and hides the %s popover on hover',
    (feedback) => {
      vi.useFakeTimers();
      const trigger = document.querySelector(`[data-${feedback}-button]`)!;
      const popover = document.getElementById(`feedback-${feedback}-tooltip`)!;

      trigger.dispatchEvent(new Event('mouseenter'));
      expect(popover.showPopover).toHaveBeenCalledOnce();
      trigger.dispatchEvent(new Event('mouseleave'));
      vi.advanceTimersByTime(200);
      expect(popover.hidePopover).toHaveBeenCalledOnce();
    },
  );

  it('shows the popover on focus and hides it on blur', () => {
    vi.useFakeTimers();
    const trigger = document.querySelector('[data-happy-button]')!;
    const popover = document.getElementById('feedback-happy-tooltip')!;

    trigger.dispatchEvent(new Event('focus'));
    expect(popover.showPopover).toHaveBeenCalledOnce();
    trigger.dispatchEvent(new Event('blur'));
    vi.advanceTimersByTime(200);
    expect(popover.hidePopover).toHaveBeenCalledOnce();
  });

  it('allows the pointer to travel between the trigger and popover', () => {
    vi.useFakeTimers();
    const trigger = document.querySelector('[data-happy-button]')!;
    const popover = document.getElementById('feedback-happy-tooltip')!;

    trigger.dispatchEvent(new Event('mouseenter'));
    trigger.dispatchEvent(new Event('mouseleave'));
    vi.advanceTimersByTime(100);
    popover.dispatchEvent(new Event('mouseenter'));
    vi.advanceTimersByTime(200);
    expect(popover.hidePopover).not.toHaveBeenCalled();

    popover.dispatchEvent(new Event('mouseleave'));
    vi.advanceTimersByTime(200);
    expect(popover.hidePopover).toHaveBeenCalledOnce();
  });

  it('stays open when the pointer leaves a focused trigger', () => {
    vi.useFakeTimers();
    const trigger = document.querySelector('[data-happy-button]')!;
    const popover = document.getElementById('feedback-happy-tooltip')!;

    trigger.dispatchEvent(new Event('focus'));
    trigger.dispatchEvent(new Event('mouseenter'));
    trigger.dispatchEvent(new Event('mouseleave'));
    vi.advanceTimersByTime(200);
    expect(popover.hidePopover).not.toHaveBeenCalled();

    trigger.dispatchEvent(new Event('blur'));
    vi.advanceTimersByTime(200);
    expect(popover.hidePopover).toHaveBeenCalledOnce();
  });

  it('stays open when a hovered trigger loses focus', () => {
    vi.useFakeTimers();
    const trigger = document.querySelector('[data-happy-button]')!;
    const popover = document.getElementById('feedback-happy-tooltip')!;

    trigger.dispatchEvent(new Event('mouseenter'));
    trigger.dispatchEvent(new Event('focus'));
    trigger.dispatchEvent(new Event('blur'));
    vi.advanceTimersByTime(200);
    expect(popover.hidePopover).not.toHaveBeenCalled();

    trigger.dispatchEvent(new Event('mouseleave'));
    vi.advanceTimersByTime(200);
    expect(popover.hidePopover).toHaveBeenCalledOnce();
  });

  it('retains feedback and comment submission', async () => {
    document.querySelector<HTMLButtonElement>('[data-happy-button]')!.click();

    await vi.waitFor(() => {
      expect(document.querySelector('[data-happy-button]')).toBeNull();
    });
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({
      feedback: 'happy',
    });
    expect(document.querySelector('[data-feedback-status]')?.textContent).toBe(
      'Thanks for your feedback!',
    );
    expect(document.getElementById('feedback-happy-tooltip')).toBeNull();

    document.querySelector<HTMLTextAreaElement>('[data-feedback-text]')!.value =
      'Add an example';
    const submit = document.querySelector<HTMLButtonElement>(
      '[data-submit-button]',
    )!;
    submit.click();

    await vi.waitFor(() => {
      expect(submit.isConnected).toBe(false);
    });
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual({
      token,
      feedback_text: 'Add an example',
    });
  });
});
