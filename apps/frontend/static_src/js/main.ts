import type { SearchResult } from './api-types';
import { debounce } from './debounce';
import '../scss/main.scss';
import './theme-detect';
import { initSectionLink } from './section-link';
import { initActiveNavItem } from './active-nav-item';
import { handleFeedback } from './feedback';
import { initWebMcp } from './webmcp';
import { initContentMetrics } from './content-metrics';
import MobileMenu from './mobile-menu';
import CopyButton from './copy-button';
import { initDropdowns } from './dropdown';
import { initNavigation, initOutline } from './navigation';

if (/Mac|iPhone|iPad/.test(navigator.platform)) {
  document.querySelectorAll('.header kbd, .primary-nav kbd').forEach((key) => {
    key.textContent = key.textContent.replace('Ctrl', '⌘');
  });
}

initSectionLink();
initActiveNavItem();
initNavigation();
initOutline();
handleFeedback();
initContentMetrics();

const removeExistingChildren = (parent: Element) => {
  parent.innerHTML = '';
};

function initSearch(searchModal: HTMLDialogElement, searchJsonUrl: string) {
  const searchInput = document.querySelector<HTMLInputElement>(
    '[data-search-input]',
  );
  const searchToggle = document.querySelector<HTMLButtonElement>(
    '[data-search-icon-button]',
  );
  const searchContainer = searchInput?.closest('.search__container');
  const resultsDiv = document.querySelector('[data-results]');
  const resultsCountContainer = document.querySelector(
    '[data-results-count-container]',
  );
  const resultsCountLabel = document.querySelector<HTMLTemplateElement>(
    '[data-results-count-label]',
  )?.content.textContent;

  if (
    !searchInput ||
    !searchToggle ||
    !searchContainer ||
    !resultsDiv ||
    !resultsCountContainer ||
    !resultsCountLabel
  )
    return;

  searchModal
    .querySelector('.search__close')
    ?.addEventListener('click', () => searchModal.close());

  let searchRequest: AbortController | undefined;

  const injectResultsInHTML = (results: SearchResult[]) => {
    removeExistingChildren(resultsDiv);
    removeExistingChildren(resultsCountContainer);

    const resultsCountHeading = document.createElement('h2');
    resultsCountHeading.dir = 'auto';
    resultsCountHeading.textContent = resultsCountLabel.replace(
      '__count__',
      String(results.length),
    );
    resultsCountHeading.classList.add('autocomplete__count');
    resultsCountContainer.appendChild(resultsCountHeading);

    results.forEach((result) => {
      const resultDiv = document.createElement('a');
      resultDiv.dir = 'auto';
      const resultHeading = document.createElement('h3');
      resultHeading.dir = 'auto';
      const resultDescription = document.createElement('div');
      resultDescription.dir = 'auto';
      const resultParentSection = document.createElement('div');
      resultParentSection.dir = 'auto';
      resultHeading.innerText = result.title;
      resultDescription.innerText = result.search_description;
      resultParentSection.innerText = result.parent_section;
      resultDiv.href = result.full_url;
      resultDiv.appendChild(resultParentSection);
      resultDiv.appendChild(resultHeading);
      resultDiv.appendChild(resultDescription);
      resultParentSection.classList.add('autocomplete__meta');
      resultDescription.classList.add('autocomplete__description');
      resultDiv.classList.add('autocomplete__row');
      resultHeading.classList.add('autocomplete__heading');
      resultsDiv.appendChild(resultDiv);
    });
  };

  const updateSearch = debounce(async () => {
    if (!searchModal.open) return;

    const query = searchInput.value.trim();

    if (!query) {
      removeExistingChildren(resultsDiv);
      removeExistingChildren(resultsCountContainer);
      return;
    }

    searchRequest = new AbortController();
    const { signal } = searchRequest;
    searchContainer.classList.add('is-loading');

    const minDelay = new Promise((resolve) => {
      setTimeout(resolve, 200);
    });

    try {
      const res = await fetch(
        `${searchJsonUrl}?${new URLSearchParams({ query })}`,
        { signal },
      );
      if (!res.ok) throw new Error(`Search failed (${res.status})`);
      const data: SearchResult[] = await res.json();
      if (!signal.aborted && searchModal.open) injectResultsInHTML(data);
    } catch (err) {
      if (signal.aborted) return;
      console.log(err);
      removeExistingChildren(resultsDiv);
      const message = document.createElement('p');
      message.className = 'autocomplete__error';
      message.textContent = searchModal.dataset.searchError ?? '';
      resultsCountContainer.replaceChildren(message);
    } finally {
      await minDelay;
      if (!signal.aborted) searchContainer.classList.remove('is-loading');
    }
  }, 150);

  searchInput.addEventListener('input', () => {
    searchRequest?.abort();
    searchContainer.classList.remove('is-loading');
    updateSearch();
  });

  document.addEventListener('keydown', (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      if (!searchModal.open) searchModal.showModal();
    }
  });

  searchToggle.addEventListener('click', () => {
    // Keep the invoker as the dialog's focus return target on pointer activation.
    searchToggle.focus();
    searchModal.showModal();
  });

  // Safari versions without closedby need a backdrop click handler.
  if (!('closedBy' in HTMLDialogElement.prototype)) {
    const isBackdrop = ({ target, clientX, clientY }: MouseEvent) => {
      if (target !== searchModal) return false;
      const { left, right, top, bottom } = searchModal.getBoundingClientRect();
      return (
        clientX < left || clientX > right || clientY < top || clientY > bottom
      );
    };

    let pressedBackdrop = false;
    searchModal.addEventListener('pointerdown', (event) => {
      pressedBackdrop = isBackdrop(event);
    });
    searchModal.addEventListener('click', (event) => {
      if (pressedBackdrop && isBackdrop(event)) searchModal.close();
      pressedBackdrop = false;
    });
  }

  searchModal.addEventListener('close', () => {
    searchRequest?.abort();
    searchContainer.classList.remove('is-loading');
    searchInput.value = '';
    removeExistingChildren(resultsDiv);
    removeExistingChildren(resultsCountContainer);
  });
}

const searchModal = document.querySelector<HTMLDialogElement>('#search-modal');
const searchJsonUrl = searchModal?.dataset.searchJsonUrl;
if (searchModal && searchJsonUrl) {
  initSearch(searchModal, searchJsonUrl);
  initWebMcp(searchJsonUrl);
}

function initComponent(ComponentClass: {
  new (element: HTMLElement): object;
  selector(): string;
}) {
  const items = document.querySelectorAll<HTMLElement>(
    ComponentClass.selector(),
  );
  items.forEach((item) => new ComponentClass(item));
}

document.addEventListener('DOMContentLoaded', () => {
  // Remove no-js class if JS is enabled
  document.documentElement.classList.remove('no-js');
  initComponent(MobileMenu);
  initComponent(CopyButton);
  initDropdowns();
});
