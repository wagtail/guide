export function initDropdowns() {
  const toggles = document.querySelectorAll<HTMLButtonElement>(
    '.dropdown-toggle[popovertarget]',
  );

  for (const toggle of toggles) {
    const dropdown = toggle.popoverTargetElement;
    if (!(dropdown instanceof HTMLElement)) continue;

    const items = [
      ...dropdown.querySelectorAll<HTMLElement>('a[href], button'),
    ];

    const navigate = (event: KeyboardEvent) => {
      if (!['ArrowDown', 'ArrowUp'].includes(event.key) || !items.length)
        return;

      event.preventDefault();
      if (!dropdown.matches(':popover-open')) toggle.click();

      const index = items.findIndex((item) => item === event.target);
      const next =
        event.key === 'ArrowDown'
          ? Math.min(index + 1, items.length - 1)
          : index === -1
            ? items.length - 1
            : Math.max(index - 1, 0);

      items[next].focus();
    };

    const dismissOnBlur = ({ relatedTarget }: FocusEvent) => {
      if (
        relatedTarget instanceof Node &&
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
      if (
        event.target instanceof Element &&
        event.target.closest('.dropdown-item')
      ) {
        toggle.focus();
        dropdown.hidePopover();
      }
    });
  }

  window.addEventListener('resize', () => {
    for (const toggle of toggles) {
      const dropdown = toggle.popoverTargetElement;
      if (!toggle.getClientRects().length && dropdown instanceof HTMLElement) {
        dropdown.hidePopover();
      }
    }
  });
}
