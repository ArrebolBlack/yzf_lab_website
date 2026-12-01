(() => {
  const scheme = window.matchMedia('(prefers-color-scheme: dark)');
  const themeKey = 'labsite-theme';
  let preference;
  try {
    preference = localStorage.getItem(themeKey);
  } catch { /* The theme still works when storage is unavailable. */ }

  function applyTheme() {
    const dark = preference === 'dark' || (preference !== 'light' && scheme.matches);
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
    document.querySelector('meta[name="theme-color"]').content = dark ? '#14161b' : '#ffffff';
    const toggle = document.querySelector('[data-theme-toggle]');
    if (toggle) toggle.setAttribute('aria-pressed', String(dark));
  }
  applyTheme();
  scheme.addEventListener('change', applyTheme);
  window.addEventListener('storage', event => {
    if (event.key === themeKey || event.key === null) {
      preference = event.newValue;
      applyTheme();
    }
  });

  function initHeader(header) {
    const themeToggle = header.querySelector('[data-theme-toggle]');
    themeToggle.hidden = false;
    applyTheme();
    themeToggle.addEventListener('click', () => {
      preference = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      try {
        localStorage.setItem(themeKey, preference);
      } catch { /* Apply the choice for this page. */ }
      applyTheme();
    });

    const toggle = header.querySelector('.site-menu-toggle');
    const nav = header.querySelector('.site-nav');
    const isOpen = () => toggle.getAttribute('aria-expanded') === 'true';
    function closeMenu(restoreFocus = false) {
      toggle.setAttribute('aria-expanded', 'false');
      if (restoreFocus) toggle.focus();
    }
    toggle.addEventListener('click', () => toggle.setAttribute('aria-expanded', String(!isOpen())));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && isOpen()) {
        event.preventDefault();
        closeMenu(true);
      }
    });
    document.addEventListener('click', event => {
      if (isOpen() && !header.contains(event.target)) closeMenu();
    });
    header.addEventListener('focusout', event => {
      if (event.relatedTarget && !header.contains(event.relatedTarget)) closeMenu();
    });
    nav.addEventListener('click', event => {
      if (event.target.closest('a')) closeMenu();
    });
    window.matchMedia('(max-width: 760px)').addEventListener('change', () => closeMenu());
    const languageLink = header.querySelector('.language-switch');
    function keepFragment() { languageLink.hash = location.hash; }
    keepFragment();
    languageLink.addEventListener('click', keepFragment);
    window.addEventListener('hashchange', keepFragment);
    header.classList.add('is-enhanced');
  }

  function initGallery(gallery) {
    const track = gallery.querySelector('.research-cards');
    const slides = Array.from(track.children);
    const controls = gallery.querySelector('.gallery-controls');
    const dots = Array.from(controls.querySelectorAll('[data-slide-index]'));
    const play = controls.querySelector('[data-play]');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const compact = window.matchMedia('(max-width: 760px)');
    const showTogether = () => gallery.hasAttribute('data-mobile-overview') && !compact.matches;
    let playing = !reducedMotion.matches;
    let index = 0;
    let timer;
    function show(target) {
      index = (target + slides.length) % slides.length;
      slides.forEach((slide, i) => { slide.hidden = !showTogether() && i !== index; });
      dots.forEach((dot, i) => dot.setAttribute('aria-pressed', String(i === index)));
    }
    function schedule() {
      clearTimeout(timer);
      if (playing && !showTogether() && !document.hidden && !gallery.matches(':hover, :focus-within')) {
        timer = setTimeout(() => { show(index + 1); schedule(); }, 8000);
      }
    }
    function setPlaying(value) {
      playing = value;
      play.textContent = value ? play.dataset.pauseLabel : play.dataset.playLabel;
      schedule();
    }
    controls.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      if (button === play) return setPlaying(!playing);
      show(button.hasAttribute('data-step') ? index + Number(button.dataset.step) : Number(button.dataset.slideIndex));
      setPlaying(false);
    });
    controls.addEventListener('keydown', event => {
      const targets = {ArrowLeft: index - 1, ArrowRight: index + 1, Home: 0, End: slides.length - 1};
      if (!Object.hasOwn(targets, event.key)) return;
      event.preventDefault();
      show(targets[event.key]);
      setPlaying(false);
      dots[index].focus();
    });
    let start;
    track.addEventListener('touchstart', event => { start = event.touches[0]; }, {passive: true});
    track.addEventListener('touchend', event => {
      if (!start) return;
      const point = event.changedTouches[0];
      const dx = point.clientX - start.clientX;
      const dy = point.clientY - start.clientY;
      start = null;
      if (Math.abs(dx) >= 50 && Math.abs(dx) > Math.abs(dy) * 1.5) {
        show(index + (dx < 0 ? 1 : -1));
        setPlaying(false);
      }
    }, {passive: true});
    gallery.addEventListener('mouseenter', () => clearTimeout(timer));
    gallery.addEventListener('mouseleave', schedule);
    gallery.addEventListener('focusin', () => clearTimeout(timer));
    gallery.addEventListener('focusout', () => requestAnimationFrame(schedule));
    document.addEventListener('visibilitychange', schedule);
    reducedMotion.addEventListener('change', () => setPlaying(!reducedMotion.matches));
    function syncLayout() {
      controls.hidden = showTogether();
      gallery.classList.toggle('has-slides', !showTogether());
      show(index);
      schedule();
    }
    compact.addEventListener('change', syncLayout);
    syncLayout();
    setPlaying(playing);
    if (gallery.hasAttribute('data-mobile-overview')) {
      function showLinkedArea() {
        const linked = slides.findIndex(slide => '#' + slide.id === location.hash);
        if (linked === -1) return;
        show(linked);
        setPlaying(false);
        slides[linked].scrollIntoView();
      }
      showLinkedArea();
      window.addEventListener('hashchange', showLinkedArea);
      gallery.addEventListener('toggle', event => {
        if (event.target.matches('details[open]')) setPlaying(false);
      }, true);
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    const current = new URL(location.href);
    if (current.pathname.endsWith('/') && current.searchParams.getAll('from').includes('research')) {
      const legacyArea = document.getElementById('area-' + current.hash.slice(1));
      current.hash = legacyArea?.id || 'research-areas';
      current.searchParams.delete('from', 'research');
      history.replaceState(history.state, '', current);
      document.getElementById(current.hash.slice(1))?.scrollIntoView();
    }
    const header = document.querySelector('[data-site-header]');
    if (header) initHeader(header);
    document.querySelectorAll('[data-carousel]').forEach(initGallery);
    function revealNotes() {
      const notes = document.querySelector('#recent-work > details');
      if (notes && location.hash === '#recent-work') notes.open = true;
    }
    revealNotes();
    window.addEventListener('hashchange', revealNotes);
  });
})();
