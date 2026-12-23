export const initSectionLink = () => {
  const main = document.querySelector<HTMLElement>('main');
  if (!main) return;
  const headings = main.querySelectorAll('h1, h2, h3, h4, h5, h6');
  headings.forEach((heading) => {
    if (heading.id) {
      const sectionLink = document.createElement('a');
      const link = document.createTextNode('¶');
      sectionLink.appendChild(link);
      sectionLink.setAttribute('href', '#' + heading.id);
      sectionLink.setAttribute('class', 'section-link');
      sectionLink.setAttribute(
        'aria-label',
        [main.dataset.sectionLink, heading.textContent.trim()].join(' – '),
      );
      heading.appendChild(sectionLink);
    }
  });
};
