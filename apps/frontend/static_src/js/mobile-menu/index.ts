class MobileMenu {
  static selector() {
    return '[data-mobile-menu-toggle]';
  }

  private mobileMenu = document.querySelector('[data-mobile-menu]');
  state = { open: false };

  constructor(private node: HTMLElement) {
    this.bindEventListeners();
    window
      .matchMedia?.('(min-width: 1023px)')
      .addEventListener('change', () => this.close());
    document.addEventListener('keydown', (event) => {
      if (
        event.key === 'Escape' &&
        this.state.open &&
        !document.querySelector(':popover-open, dialog[open]')
      ) {
        this.close();
        this.node.focus();
      }
    });
  }

  bindEventListeners() {
    document.querySelector('.skip-link')?.addEventListener('click', () => {
      // Make main focusable before the browser follows the fragment.
      if (this.state.open) this.close();
    });
    this.node.addEventListener('click', () => {
      this.toggle();
    });
  }

  toggle() {
    if (this.state.open) {
      this.close();
    } else {
      this.open();
    }
  }

  open() {
    // Fire a custom event which is useful if we need any other items such as
    // a search box to close when the mobile menu opens
    // Can be listened to with
    // document.addEventListener('onMenuOpen', () => {
    //     // do stuff here...;
    // });
    const menuOpenEvent = new Event('onMenuOpen');
    document.dispatchEvent(menuOpenEvent);
    this.node.classList.add('is-open');
    this.node.setAttribute('aria-expanded', 'true');
    document.body.classList.add('no-scroll');
    this.mobileMenu?.classList.add('is-visible');
    document
      .querySelectorAll('.app__content, .app__footer')
      .forEach((element) => element.setAttribute('inert', ''));

    this.state.open = true;
  }

  close() {
    this.node.classList.remove('is-open');
    this.node.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('no-scroll');
    this.mobileMenu?.classList.remove('is-visible');
    document
      .querySelectorAll('.app__content, .app__footer')
      .forEach((element) => element.removeAttribute('inert'));

    this.state.open = false;
  }
}

export default MobileMenu;
