class MobileMenu {
  static selector() {
    return '[data-mobile-menu-toggle]';
  }

  private mobileMenu = document.querySelector('[data-mobile-menu]');
  state = { open: false };

  constructor(private node: HTMLElement) {
    this.bindEventListeners();
  }

  bindEventListeners() {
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

    this.state.open = true;
  }

  close() {
    this.node.classList.remove('is-open');
    this.node.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('no-scroll');
    this.mobileMenu?.classList.remove('is-visible');

    this.state.open = false;
  }
}

export default MobileMenu;
