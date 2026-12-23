class CopyButton {
  static selector() {
    return '[data-copy-widget]';
  }

  private feedbackTimer?: number;
  private originalLabel: string;
  private markdownURL: string;
  private markdownPath: string;
  private copyPage: HTMLButtonElement;
  private copyLink: HTMLButtonElement;
  private copyPrompt: HTMLButtonElement;

  constructor(private node: HTMLElement) {
    const markdownURL = document.head.querySelector<HTMLLinkElement>(
      '[rel="alternate"][type="text/markdown;charset=utf-8"]',
    )?.href;

    const markdownPath = node.querySelector<HTMLAnchorElement>(
      '[rel="alternate"][type="text/markdown;charset=utf-8"]',
    )?.href;

    const copyPage = node.querySelector<HTMLButtonElement>('[data-copy-page]');
    const copyLink = node.querySelector<HTMLButtonElement>('[data-copy-link]');
    const copyPrompt =
      node.querySelector<HTMLButtonElement>('[data-copy-prompt]');
    if (
      !markdownURL ||
      !markdownPath ||
      !copyPage ||
      !copyLink ||
      !copyPrompt
    ) {
      throw new Error('Missing copy widget markup');
    }

    this.markdownURL = markdownURL;
    this.markdownPath = markdownPath;
    this.originalLabel = copyPage.textContent;
    this.copyPage = copyPage;
    this.copyLink = copyLink;
    this.copyPrompt = copyPrompt;

    this.handleCopyPage = this.handleCopyPage.bind(this);
    this.handleCopyLink = this.handleCopyLink.bind(this);
    this.handleCopyPrompt = this.handleCopyPrompt.bind(this);

    this.copyPage.addEventListener('click', this.handleCopyPage);
    this.copyLink.addEventListener('click', this.handleCopyLink);
    this.copyPrompt.addEventListener('click', this.handleCopyPrompt);
  }

  async handleCopyPage() {
    try {
      const response = await fetch(this.markdownPath);
      if (!response.ok) throw new Error('Failed to fetch markdown');
      const text = await response.text();

      await navigator.clipboard.writeText(text);
      this.showFeedback(this.copyPage);
    } catch (error) {
      console.error('Copy failed', error);
    }
  }

  async handleCopyLink() {
    try {
      await navigator.clipboard.writeText(this.markdownURL);
      this.showFeedback(this.copyPage);
    } catch (error) {
      console.error('Copy failed', error);
    }
  }

  async handleCopyPrompt() {
    try {
      const { copyPrompt } = this.copyPrompt.dataset;
      if (!copyPrompt) throw new Error('Missing copy prompt URL');
      const response = await fetch(copyPrompt);
      if (!response.ok) throw new Error('Failed to fetch markdown');
      const text = await response.text();

      await navigator.clipboard.writeText(text);
      this.showFeedback(this.copyPage);
    } catch (error) {
      console.error('Copy failed', error);
    }
  }

  showFeedback(btn: HTMLButtonElement) {
    window.clearTimeout(this.feedbackTimer);
    const status = this.node.querySelector('[role="status"]');
    btn.textContent = this.node.dataset.successText ?? '';
    if (status) status.textContent = btn.textContent;

    this.feedbackTimer = window.setTimeout(() => {
      btn.textContent = this.originalLabel;
      if (status) status.textContent = '';
    }, 2000);
  }
}

export default CopyButton;
