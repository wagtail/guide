// Wagtail AI 3.1.1 assumes visible rows have consecutive form indices.
// Wagtail keeps the original indices after a deletion or a reorder.
document.addEventListener('w-formset:ready', (event) => {
  if (event.detail.formsetPrefix !== 'id_related_pages') return;

  const forms = event.target;
  const chooser = window.wagtail.app.getControllerForElementAndIdentifier(
    forms.closest('[data-controller~="wai-chooser-panel"]'),
    'wai-chooser-panel',
  );
  if (!chooser) return;

  chooser.getFormsetChildIds = () =>
    Array.from(
      forms.querySelectorAll(
        '[data-inline-panel-child]:not(.deleted) input[name$="-related_page"]',
      ),
      (input) => input.value,
    );

  // Let Wagtail mark rows for deletion. Removing them and reducing TOTAL_FORMS
  // can drop manual choices added after the suggestions.
  chooser.clearSuggestions = () => {
    forms
      .querySelectorAll(
        '[data-wai-chooser-panel-suggested]:not(.deleted) button[id$="-DELETE-button"]',
      )
      .forEach((button) => button.click());
  };
});
