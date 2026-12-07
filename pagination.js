(() => {
  window.createProductPagination = (nav, onChange) => {
    const pageSize = 12;
    const requested = Number(new URLSearchParams(location.search).get('page'));
    let page = Number.isSafeInteger(requested) && requested > 0 ? requested : 1;
    let pages = 1;
    nav.addEventListener('click', event => {
      const button = event.target.closest('button[data-page]');
      if (!button || button.disabled) return;
      page = Number(button.dataset.page);
      onChange();
      nav.querySelector('[aria-current="page"]')?.focus({preventScroll:true});
      nav.closest('.catalog').scrollIntoView({block:'start', behavior:'instant'});
    });
    return {
      reset() { page = 1; },
      render(items) {
        pages = Math.max(1, Math.ceil(items.length / pageSize));
        page = Math.min(page, pages);
        const url = new URL(location.href);
        if (page > 1) url.searchParams.set('page', page);
        else url.searchParams.delete('page');
        history.replaceState(null, '', url);
        nav.hidden = items.length <= pageSize;
        const button = (label, target, disabled = false) => `<button type="button" data-page="${target}" ${disabled ? 'disabled' : ''} ${label === String(page) ? 'aria-current="page"' : ''} aria-label="${/^\d+$/.test(label) ? 'Page ' + label : label + ' page'}">${label}</button>`;
        nav.innerHTML = button('Previous', page - 1, page === 1) + Array.from({length:pages}, (_, i) => button(String(i + 1), i + 1)).join('') + button('Next', page + 1, page === pages);
        const start = (page - 1) * pageSize;
        return {items:items.slice(start, start + pageSize), start:items.length ? start + 1 : 0, end:Math.min(start + pageSize, items.length)};
      }
    };
  };
})();
