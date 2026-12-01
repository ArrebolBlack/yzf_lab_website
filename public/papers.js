(() => {
  const dialog = document.getElementById('paper-figure');
  if (dialog && typeof dialog.showModal === 'function') {
    const image = dialog.querySelector('img');
    const closeButton = dialog.querySelector('[data-close-figure]');
    const caption = dialog.querySelector('[data-dialog-caption]');
    let trigger;

    document.addEventListener('click', (event) => {
      const link = event.target.closest('a[data-paper-figure]');
      if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      trigger = link;
      image.alt = link.querySelector('img').alt;
      image.src = link.href;
      const figure = link.closest('figure') || link.closest('article');
      caption.textContent = figure?.querySelector('[data-paper-caption]')?.textContent || '';
      caption.hidden = !caption.textContent;
      dialog.showModal();
      document.documentElement.classList.add('paper-figure-open');
      closeButton.focus();
    });
    closeButton.addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', (event) => {
      if (event.target !== dialog) return;
      const box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right ||
          event.clientY < box.top || event.clientY > box.bottom) dialog.close();
    });
    dialog.addEventListener('close', () => {
      document.documentElement.classList.remove('paper-figure-open');
      image.removeAttribute('src');
      if (trigger?.isConnected) trigger.focus({ preventScroll: true });
    });
  }

  const form = document.getElementById('paper-search');
  const results = document.getElementById('paper-results');
  if (!form || !results || !window.fetch || !window.AbortController) return;
  const keyword = form.elements.namedItem('q');
  const defaultSubmit = form.querySelector('[data-apply-papers]');
  const yearButtons = form.querySelectorAll('[data-paper-year]');
  const clearLink = form.querySelector('[data-clear-papers]');
  const searchStatus = document.getElementById('paper-search-status');
  let timer;
  let pending;
  let editingKeyword = false;

  function cancelPending() {
    window.clearTimeout(timer);
    pending?.abort();
    results.removeAttribute('aria-busy');
  }

  async function applyFilters(typing) {
    cancelPending();
    const url = new URL(form.action);
    for (const [name, value] of new FormData(form)) {
      if (value.trim()) url.searchParams.set(name, value.trim());
      else url.searchParams.delete(name);
    }
    // FormData omits submit buttons. An ordinary search keeps the chosen year.
    if (defaultSubmit.value) url.searchParams.set('year', defaultSubmit.value);
    if (url.href === location.href) return;

    const controller = new AbortController();
    pending = controller;
    results.setAttribute('aria-busy', 'true');
    searchStatus.textContent = '';
    try {
      const response = await fetch(url, { signal: controller.signal });
      if (!response.ok) throw new Error('Filter request failed');
      const page = new DOMParser().parseFromString(await response.text(), 'text/html');
      const updated = page.getElementById('paper-results');
      if (controller.signal.aborted) return;
      if (!updated) throw new Error('Missing paper results');
      results.replaceChildren(...updated.childNodes);
      clearLink.hidden = page.querySelector('[data-clear-papers]').hidden;
      searchStatus.textContent = results.querySelector('.empty')?.textContent || searchStatus.dataset.updated;
      for (const button of yearButtons) {
        button.setAttribute('aria-pressed', String(button.value === defaultSubmit.value));
      }
      for (const languageLink of document.querySelectorAll('a[hreflang]')) {
        const translated = page.querySelector(`a[hreflang="${CSS.escape(languageLink.hreflang)}"]`);
        if (translated) languageLink.setAttribute('href', translated.getAttribute('href'));
      }
      if (typing && editingKeyword) history.replaceState(null, '', url);
      else history.pushState(null, '', url);
      editingKeyword = typing;
    } catch (error) {
      if (!controller.signal.aborted) location.assign(url);
    } finally {
      if (pending === controller) results.removeAttribute('aria-busy');
    }
  }

  function scheduleSearch() {
    cancelPending();
    timer = window.setTimeout(() => applyFilters(true), 300);
  }

  keyword.addEventListener('compositionstart', cancelPending);
  keyword.addEventListener('compositionend', scheduleSearch);
  keyword.addEventListener('input', (event) => {
    if (!event.isComposing) scheduleSearch();
  });
  keyword.addEventListener('blur', () => { editingKeyword = false; });
  form.addEventListener('change', (event) => {
    if (event.target.matches('select')) applyFilters(false);
  });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    if (event.submitter?.hasAttribute('data-paper-year')) {
      defaultSubmit.value = event.submitter.value;
    }
    applyFilters(false);
  });
  // Rebuild the form, results, and pagination from the bookmarked filters.
  window.addEventListener('popstate', () => {
    cancelPending();
    location.reload();
  });
})();
