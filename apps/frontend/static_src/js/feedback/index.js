/* global gettext */
import { getCsrfToken } from '../csrf-token';

export const handleFeedback = () => {
  const tooltipTriggers = document.querySelectorAll(
    '[data-feedback-tooltip-target]',
  );

  tooltipTriggers.forEach((trigger) => {
    const tooltip = document.getElementById(
      trigger.getAttribute('popovertarget'),
    );

    tooltip.addEventListener('beforetoggle', (event) => {
      if (event.newState !== 'open') return;

      const buttonRect = trigger.getBoundingClientRect();
      tooltip.style.left = `${
        buttonRect.left + buttonRect.width / 2 + window.scrollX
      }px`;
      tooltip.style.top = `${buttonRect.bottom + window.scrollY}px`;
    });
    trigger.addEventListener('mouseenter', () => tooltip.showPopover());
    trigger.addEventListener('mouseleave', () => tooltip.hidePopover());
    trigger.addEventListener('focus', () => tooltip.showPopover());
    trigger.addEventListener('blur', () => tooltip.hidePopover());
  });

  const happyButton = document.querySelector('[data-happy-button]');
  const unhappyButton = document.querySelector('[data-unhappy-button]');
  const feedbackContainer = document.querySelector('[data-feedback-container]');
  const additionalFeedbackContainer = document.querySelector(
    '[data-additional-feedback-container]',
  );
  const submitButton = document.querySelector('[data-submit-button]');
  const feedbackText = document.querySelector('[data-feedback-text]');

  let feedbackPk = null;

  const postFeedback = async (feedback) => {
    try {
      const res = await fetch(window.location.pathname, {
        method: 'POST',
        body: JSON.stringify({
          feedback,
        }),
        headers: {
          'X-CSRFToken': getCsrfToken(),
          'Content-type': 'application/json; charset=UTF-8',
        },
      });
      const data = await res.json();
      feedbackContainer.innerHTML = `<span dir="auto">${gettext(
        'Thanks for your feedback!',
      )}</span>`;
      feedbackPk = data.pk;
      additionalFeedbackContainer.classList.add('active');
    } catch (err) {
      console.log(err);
    }
  };

  const updateFeedback = async (pk) => {
    try {
      await fetch(window.location.pathname, {
        method: 'POST',
        body: JSON.stringify({
          pk,
          feedback_text: feedbackText.value,
        }),
        headers: {
          'X-CSRFToken': getCsrfToken(),
          'Content-type': 'application/json; charset=UTF-8',
        },
      });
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
    submitButton.addEventListener('click', () => updateFeedback(feedbackPk));
  }
};
