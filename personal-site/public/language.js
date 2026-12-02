const sectionLinks = document.querySelectorAll('[data-language], [data-main-page]');
function preserveSection() {
  for (const link of sectionLinks) {
    link.hash = window.location.hash;
  }
}
preserveSection();
window.addEventListener('hashchange', preserveSection);
