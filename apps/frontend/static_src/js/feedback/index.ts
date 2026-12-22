import type { Feedback, FeedbackResponse } from '../api-types';
import { getCsrfToken } from '../csrf-token';

export const handleFeedback = () => {
  const tooltipTriggers = document.querySelectorAll(
    '[data-feedback-tooltip-target]',
  );

  tooltipTriggers.forEach((trigger) => {
    const targetId = trigger.getAttribute('popovertarget');
    const tooltip = targetId && document.getElementById(targetId);
    if (!tooltip) return;

    let triggerHovered = false;
    let tooltipHovered = false;
    let triggerFocused = false;
    let hideTimeout: number | undefined;
    const tooltipOffset =
      parseFloat(window.getComputedStyle(tooltip).marginTop) || 0;

    const positionTooltip = () => {
      const buttonRect = trigger.getBoundingClientRect();
      const tooltipHeight = tooltip.getBoundingClientRect().height;
      const placement =
        buttonRect.bottom + tooltipOffset + tooltipHeight > window.innerHeight
          ? 'top'
          : 'bottom';

      tooltip.dataset.placement = placement;
      tooltip.style.left = `${
        buttonRect.left + buttonRect.width / 2 + window.scrollX
      }px`;
      tooltip.style.top = `${
        (placement === 'top' ? buttonRect.top : buttonRect.bottom) +
        window.scrollY
      }px`;
    };

    const cancelHide = () => window.clearTimeout(hideTimeout);
    const scheduleHide = () => {
      cancelHide();
      hideTimeout = window.setTimeout(() => {
        if (!triggerHovered && !tooltipHovered && !triggerFocused) {
          tooltip.hidePopover();
        }
      }, 200);
    };
    const showTooltip = () => {
      cancelHide();
      tooltip.showPopover();
    };

    tooltip.addEventListener('beforetoggle', (event) => {
      if (event.newState !== 'open') return;

      positionTooltip();
      // Popover dimensions are only available once it has been displayed.
      window.requestAnimationFrame(positionTooltip);
    });
    window.addEventListener('resize', positionTooltip);
    trigger.addEventListener('mouseenter', () => {
      triggerHovered = true;
      showTooltip();
    });
    trigger.addEventListener('mouseleave', () => {
      triggerHovered = false;
      scheduleHide();
    });
    tooltip.addEventListener('mouseenter', () => {
      tooltipHovered = true;
      showTooltip();
    });
    tooltip.addEventListener('mouseleave', () => {
      tooltipHovered = false;
      scheduleHide();
    });
    trigger.addEventListener('focus', () => {
      triggerFocused = true;
      showTooltip();
    });
    trigger.addEventListener('blur', () => {
      triggerFocused = false;
      scheduleHide();
    });
  });

  const happyButton = document.querySelector('[data-happy-button]');
  const unhappyButton = document.querySelector('[data-unhappy-button]');
  const feedbackContainer = document.querySelector('[data-feedback-container]');
  const feedbackStatus = document.querySelector<HTMLElement>(
    '[data-feedback-status]',
  );
  const feedbackConfirmation = feedbackStatus?.dataset.feedbackConfirmation;
  const additionalFeedbackContainer = document.querySelector(
    '[data-additional-feedback-container]',
  );
  const submitButton = document.querySelector('[data-submit-button]');
  const feedbackText = document.querySelector<HTMLTextAreaElement>(
    '[data-feedback-text]',
  );

  if (
    !feedbackContainer ||
    !feedbackStatus ||
    !feedbackConfirmation ||
    !additionalFeedbackContainer ||
    !feedbackText
  )
    return;

  let feedbackToken: string | undefined;

  const postFeedback = async (feedback: Feedback) => {
    try {
      const res = await fetch(window.location.pathname, {
        method: 'POST',
        body: JSON.stringify({
          feedback,
        }),
        headers: {
          'X-CSRFToken': String(getCsrfToken()),
          'Content-type': 'application/json; charset=UTF-8',
        },
      });
      if (!res.ok) throw new Error(`Feedback vote failed (${res.status})`);
      const data: FeedbackResponse = await res.json();
      if (!data.token) throw new Error('Feedback response is missing a token');
      // Update the existing live region before removing the feedback controls.
      feedbackStatus.textContent = feedbackConfirmation;
      if (feedbackContainer.contains(document.activeElement)) {
        feedbackStatus.focus();
      }
      feedbackContainer.remove();
      feedbackToken = data.token;
      additionalFeedbackContainer.classList.add('active');
    } catch (err) {
      console.log(err);
    }
  };

  const updateFeedback = async () => {
    if (!feedbackToken) return;
    try {
      const res = await fetch(window.location.pathname, {
        method: 'POST',
        body: JSON.stringify({
          token: feedbackToken,
          feedback_text: feedbackText.value,
        }),
        headers: {
          'X-CSRFToken': String(getCsrfToken()),
          'Content-type': 'application/json; charset=UTF-8',
        },
      });
      if (!res.ok) throw new Error(`Feedback comment failed (${res.status})`);
      if (additionalFeedbackContainer.contains(document.activeElement)) {
        feedbackStatus.focus();
      }
      additionalFeedbackContainer.innerHTML = '';
    } catch (err) {
      console.log(err);
    }
  };
  if (happyButton) {
    happyButton.addEventListener('click', () => postFeedback('happy'));
  }
  if (unhappyButton) {
    unhappyButton.addEventListener('click', () => postFeedback('unhappy'));
  }
  if (submitButton) {
    submitButton.addEventListener('click', updateFeedback);
  }
};
