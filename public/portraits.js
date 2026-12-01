(() => {
  function replaceFailedPortrait(image) {
    if (!(image instanceof HTMLImageElement) || !image.dataset.portraitFallback) return;
    const fallback = image.dataset.portraitFallback;
    delete image.dataset.portraitFallback;
    image.classList.add('university-seal');
    image.alt = image.dataset.fallbackAlt;
    image.src = fallback;
  }

  document.addEventListener('error', event => replaceFailedPortrait(event.target), true);
  document.querySelectorAll('img[data-portrait-fallback]').forEach(image => {
    if (image.complete && !image.naturalWidth) replaceFailedPortrait(image);
  });
})();
