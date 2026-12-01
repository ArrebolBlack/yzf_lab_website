(() => {
  function openBookmarkedGuide() {
    const link = document.getElementById(location.hash.slice(1));
    if (link?.matches('a[data-join-bookmark]')) location.replace(link.href);
  }

  openBookmarkedGuide();
  window.addEventListener('hashchange', openBookmarkedGuide);
})();
