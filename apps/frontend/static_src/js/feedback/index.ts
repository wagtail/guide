import type { Feedback, FeedbackResponse } from '../api-types';
import { getCsrfToken } from '../csrf-token';

export const handleFeedback = () => {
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

  const showFeedbackError = (error: unknown) => {
    feedbackStatus.textContent = feedbackStatus.dataset.feedbackError ?? '';
    console.log(error);
  };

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
      showFeedbackError(err);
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
      feedbackStatus.textContent = feedbackConfirmation;
      if (additionalFeedbackContainer.contains(document.activeElement)) {
        feedbackStatus.focus();
      }
      additionalFeedbackContainer.innerHTML = '';
    } catch (err) {
      showFeedbackError(err);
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
