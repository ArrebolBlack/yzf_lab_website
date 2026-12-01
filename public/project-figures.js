for (const disclosure of document.querySelectorAll("[data-project-figure]")) {
  const figure = disclosure.querySelector("figure");
  const template = figure.querySelector("template");
  const status = figure.querySelector("[role=status]");

  function updatePreview() {
    const image = figure.querySelector("img");
    if (disclosure.open && !image) {
      const preview = template.content.firstElementChild.cloneNode();
      status.textContent = status.dataset.loading;
      preview.addEventListener("load", () => {
        if (preview.isConnected) status.textContent = "";
      }, { once: true });
      preview.addEventListener("error", () => {
        if (preview.isConnected) status.textContent = status.dataset.error;
      }, { once: true });
      figure.prepend(preview);
    } else if (!disclosure.open && image) {
      image.removeAttribute("src");
      image.remove();
      status.textContent = "";
    }
  }

  disclosure.addEventListener("toggle", updatePreview);
  if (disclosure.open) updatePreview();
}
