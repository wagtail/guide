export function initNavigation() {
  const nav = document.querySelector('.primary-nav');
  const filter = nav?.querySelector<HTMLInputElement>('[data-filter]');
  const status = nav?.querySelector<HTMLElement>('[data-filter-status]');
  if (!nav || !filter || !status) return;

  const motion = window.matchMedia('(prefers-reduced-motion: no-preference)');
  const items = Array.from(
    nav.querySelectorAll<HTMLElement>('.navigation__item'),
  );
  const branches = items.flatMap((item) => {
    const list = item.querySelector<HTMLElement>(':scope > ul');
    const link = item.querySelector<HTMLAnchorElement>(':scope > a');
    if (!list || !link) return [];

    list.id = 'guide-section-' + items.indexOf(item);
    const key = 'guide-nav:' + link.pathname;
    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.setAttribute('aria-label', link.textContent.trim());
    toggle.setAttribute('aria-controls', list.id);
    link.after(toggle);
    let expanded = true;
    try {
      expanded = localStorage.getItem(key) !== 'false';
    } catch {
      // Storage may be disabled.
    }
    let animation: Animation | undefined;
    const render = (open: boolean, animate = false) => {
      const start = animate ? list.getBoundingClientRect().height : 0;
      animation?.cancel();
      toggle.setAttribute('aria-expanded', String(open));
      list.inert = !open;
      if (!animate || !motion.matches) {
        list.hidden = !open;
        return;
      }
      list.hidden = false;
      const end = open ? list.scrollHeight : 0;
      animation = list.animate(
        { height: [`${start}px`, `${end}px`], overflow: ['clip', 'clip'] },
        { duration: 180, easing: 'ease-out' },
      );
      animation.onfinish = () => {
        list.hidden = !open;
      };
    };
    render(expanded);
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      render(open, true);
      if (filter.value.trim()) return;
      expanded = open;
      try {
        localStorage.setItem(key, String(expanded));
      } catch {
        // Keep the in-memory preference for this page.
      }
    });
    return [(searching: boolean) => render(searching || expanded)];
  });

  const tree = nav.querySelector('.navigation');
  const current = nav.querySelector('[aria-current="page"]');
  if (
    tree &&
    current &&
    current.getBoundingClientRect().bottom > tree.getBoundingClientRect().bottom
  ) {
    tree.scrollTop +=
      current.getBoundingClientRect().top -
      tree.getBoundingClientRect().top -
      tree.clientHeight / 2;
  }

  document.addEventListener('keydown', (event) => {
    if (
      event.key !== '/' ||
      !(event.ctrlKey || event.metaKey) ||
      !filter.getClientRects().length ||
      document.querySelector('dialog[open]')
    )
      return;
    event.preventDefault();
    filter.focus();
    filter.select();
  });

  filter.addEventListener('keydown', (event) => {
    if (event.isComposing) return;
    if (event.key === 'Escape' && filter.value) {
      event.preventDefault();
      event.stopPropagation();
      filter.value = '';
      filter.dispatchEvent(new Event('input'));
    } else if (event.key === 'ArrowDown') {
      event.preventDefault();
      const links = nav.querySelectorAll<HTMLAnchorElement>(
        filter.value.trim() ? 'a:has(mark)' : '.navigation__link',
      );
      Array.from(links)
        .find((link) => link.getClientRects().length)
        ?.focus();
    }
  });

  // Process descendants first so a match keeps all its ancestors visible.
  const pages = items.toReversed().map((item) => {
    const link = item.querySelector('a')!;
    return { item, link, title: link.textContent };
  });
  let savedScroll: number | undefined;
  filter.addEventListener('input', () => {
    const query = filter.value.trim();
    if (query && savedScroll === undefined) savedScroll = tree?.scrollTop;
    const pattern = query
      ? new RegExp(query.replace(/[.*+?^$(){}|[\]\\]/g, '\\$&'), 'iu')
      : null;
    for (const { item, link, title } of pages) {
      const match = pattern?.exec(title);
      link.textContent = title;
      if (match) {
        const mark = document.createElement('mark');
        mark.textContent = match[0];
        link.replaceChildren(
          title.slice(0, match.index),
          mark,
          title.slice(match.index + match[0].length),
        );
      }
      item.hidden = Boolean(
        query && !match && !item.querySelector('li:not([hidden])'),
      );
    }
    branches.forEach((update) => update(Boolean(query)));
    const count = nav.querySelectorAll('a:has(mark)').length;
    status.classList.toggle('u-sr-only', count > 0);
    status.textContent = query
      ? count
        ? filter.placeholder + ' · ' + count
        : (status.dataset.empty ?? '')
      : '';
    if (tree) tree.scrollTop = query ? 0 : (savedScroll ?? 0);
    if (!query) savedScroll = undefined;
  });
}

export function initOutline() {
  const layout = document.querySelector('.article');
  const sidebar = layout?.querySelector<HTMLElement>('.article__sidebar');
  const tools = layout?.querySelector('.page-tools');
  const contribute = sidebar?.querySelector('.contribute');
  if (!layout || !sidebar || !tools || !contribute) return;

  const outline = sidebar.querySelector<HTMLDetailsElement>('.outline details');
  const wide = window.matchMedia('(min-width: 1150px)');
  // Keep tab order in sync with the single-column layout. Move the existing
  // controls so feedback and copy state survive a change in viewport width.
  const syncLayout = () => {
    const focused = document.activeElement;
    const movingFocus =
      focused instanceof HTMLElement &&
      (sidebar.contains(focused) || contribute.contains(focused));
    if (wide.matches) {
      if (contribute.parentElement !== sidebar) {
        sidebar.append(contribute);
        tools.before(sidebar);
      }
    } else {
      layout.append(contribute);
      tools.after(sidebar);
    }
    if (outline) outline.open = wide.matches;

    // Reparenting a focused control drops focus back to the document.
    if (movingFocus) {
      if (outline && !outline.open && outline.contains(focused)) {
        outline.querySelector('summary')?.focus();
      } else {
        focused.focus();
      }
    }
  };
  syncLayout();
  wide.addEventListener('change', syncLayout);
  if (!outline) return;

  const links = document.querySelectorAll<HTMLAnchorElement>('.outline a');
  const sections = Array.from(links).flatMap((link) => {
    const heading = document.getElementById(
      link.getAttribute('href')?.slice(1) ?? '',
    );
    return heading ? [{ link, heading }] : [];
  });
  if (!sections.length) return;
  const container = outline.querySelector<HTMLElement>('.outline__links')!;
  const track = container.querySelector('path')!;
  const marker = container.querySelector<SVGPathElement>('.outline__marker')!;
  const positions = new Map<
    HTMLAnchorElement,
    { start: number; length: number }
  >();
  let current: HTMLAnchorElement | undefined;
  const moveMarker = () => {
    const position = current && positions.get(current);
    if (!position) return;
    marker.style.strokeDasharray = `${position.length} ${track.getTotalLength() + 1}`;
    marker.style.strokeDashoffset = String(-position.start);
  };

  // Follow the indentation of nested sections, including wrapped titles.
  const drawRail = () => {
    if (!outline.open) return;
    const bounds = container.getBoundingClientRect();
    const rtl = getComputedStyle(container).direction === 'rtl';
    let path = '';
    let distance = 0;
    let previousX = 0;
    for (const link of links) {
      const rect = link.getBoundingClientRect();
      const x = (rtl ? rect.right - 2 : rect.left + 2) - bounds.left;
      const top = rect.top - bounds.top;
      if (path) {
        path += ` H ${x}`;
        distance += Math.abs(x - previousX);
      } else {
        path = `M ${x} ${top}`;
      }
      path += ` V ${top + rect.height}`;
      positions.set(link, { start: distance + 2, length: rect.height - 4 });
      distance += rect.height;
      previousX = x;
    }
    track.setAttribute('d', path);
    marker.setAttribute('d', path);
    moveMarker();
  };
  new ResizeObserver(drawRail).observe(container);

  const article = document.querySelector('.article__body .streamfield');
  const update = () => {
    // A short last section may never reach the usual activation line.
    const atEnd =
      window.scrollY > 0 &&
      (article?.getBoundingClientRect().bottom ?? Infinity) <=
        window.innerHeight + 1;
    const active = atEnd
      ? sections.at(-1)?.link
      : (sections.findLast(
          ({ heading }) => heading.getBoundingClientRect().top <= 120,
        )?.link ?? sections[0]?.link);
    if (active === current) return;
    current?.removeAttribute('aria-current');
    active?.setAttribute('aria-current', 'location');
    current = active;
    moveMarker();

    // Keep the marker visible in long outlines without scrolling the page.
    if (active && wide.matches && outline.open) {
      const bounds = sidebar.getBoundingClientRect();
      const rect = active.getBoundingClientRect();
      if (rect.bottom > bounds.bottom) {
        sidebar.scrollTop += rect.bottom - bounds.bottom + 8;
      } else if (rect.top < bounds.top) {
        sidebar.scrollTop -= bounds.top - rect.top + 8;
      }
    }
  };
  update();
  window.addEventListener('resize', update);
  window.addEventListener('scroll', update, { passive: true });
}
