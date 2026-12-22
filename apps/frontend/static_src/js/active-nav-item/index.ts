export const initActiveNavItem = () => {
  const links =
    document.querySelectorAll<HTMLAnchorElement>('.navigation__link');
  links.forEach((link) => {
    if (new URL(link.href).pathname === window.location.pathname) {
      link.classList.add('active');
      link.setAttribute('aria-current', 'page');
    }
  });
};
