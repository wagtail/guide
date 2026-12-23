// Wire up light/dark mode buttons (there may be more than one, e.g. one in
// the header tools on desktop and one in the burger menu on mobile).
document.querySelectorAll('.js-theme-toggle').forEach((button) => {
  const syncTheme = () =>
    button.setAttribute(
      'aria-pressed',
      String(document.body.classList.contains('theme-dark')),
    );
  syncTheme();
  document.addEventListener('theme:toggle-theme-mode', syncTheme);
  button.addEventListener('click', (event) => {
    document.dispatchEvent(new CustomEvent('theme:toggle-theme-mode', event));
  });
});
