const languageLink = document.querySelector('[data-language]');
function preserveSection() {
  languageLink.hash = window.location.hash;
}
preserveSection();
window.addEventListener('hashchange', preserveSection);
