// Wagtail AI 3.1.1 calls totalFormsInput.val(count) when clearing suggestions.
// Wagtail 8.1 exposes a native input. Keep the adapter local to this formset.
document.addEventListener('w-formset:ready', (event) => {
  if (event.detail.formsetPrefix !== 'id_related_pages') return;
  const input = document.getElementById('id_related_pages-TOTAL_FORMS');
  input.val = (count) => {
    input.value = count;
  };
});
