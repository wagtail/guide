export function initDropdowns() {
  const toggles = document.querySelectorAll('.dropdown-toggle[popovertarget]');

  for (const toggle of toggles) {
    const dropdown = toggle.popoverTargetElement;
    const items = [...dropdown.querySelectorAll('a[href], button')];

    const navigate = (event) => {
      if (!['ArrowDown', 'ArrowUp'].includes(event.key) || !items.length)
        return;

      event.preventDefault();
      if (!dropdown.matches(':popover-open')) toggle.click();

      const index = items.indexOf(event.target);
      const next =
        event.key === 'ArrowDown'
          ? Math.min(index + 1, items.length - 1)
          : index === -1
            ? items.length - 1
            : Math.max(index - 1, 0);

      items[next].focus();
    };

    const dismissOnBlur = ({ relatedTarget }) => {
      if (
        relatedTarget &&
        relatedTarget !== toggle &&
        !dropdown.contains(relatedTarget)
      ) {
        dropdown.hidePopover();
      }
    };

    toggle.addEventListener('keydown', navigate);
    dropdown.addEventListener('keydown', navigate);
    toggle.addEventListener('focusout', dismissOnBlur);
    dropdown.addEventListener('focusout', dismissOnBlur);

    dropdown.addEventListener('click', (event) => {
      if (event.target.closest('.dropdown-item')) {
        toggle.focus();
        dropdown.hidePopover();
      }
    });
  }

  window.addEventListener('resize', () => {
    for (const toggle of toggles) {
      if (!toggle.getClientRects().length)
        toggle.popoverTargetElement.hidePopover();
    }
  });
}
