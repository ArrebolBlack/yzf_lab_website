(() => {
  "use strict";

  function revealControls(container) {
    container.querySelectorAll("[data-js-only]").forEach(control => {
      control.hidden = false;
    });
  }

  function focusEntry(row) {
    row?.querySelector("input:not([type=hidden]):not(:disabled), select:not(:disabled), textarea:not(:disabled)")?.focus();
  }

  function enableRepeater(group) {
    const list = group.querySelector("[data-rows]");
    const template = group.querySelector("template[data-row-template]");
    const add = group.querySelector("[data-add]");
    if (!list || !template || !add) return;

    const rows = () => Array.from(list.children).filter(node => node.matches("[data-row]"));
    const min = Number(group.dataset.min || 0);
    const max = Number(group.dataset.max || Infinity);
    const feedback = group.querySelector("[data-row-status]");

    function update() {
      const entries = rows();
      entries.forEach((row, i) => {
        const position = row.querySelector("[data-position]");
        if (position) position.textContent = String(i + 1);
        const up = row.querySelector("[data-up]");
        const down = row.querySelector("[data-down]");
        const remove = row.querySelector("[data-remove]");
        if (up) up.disabled = i === 0;
        if (down) down.disabled = i === entries.length - 1;
        if (remove) remove.disabled = entries.length <= min;
      });
      add.disabled = entries.length >= max;
    }

    group.addEventListener("click", event => {
      const button = event.target.closest("[data-add],[data-up],[data-down],[data-remove]");
      if (!button || button.disabled || button.closest("[data-repeater]") !== group) return;
      event.preventDefault();
      const entries = rows();
      const row = button.closest("[data-row]");
      const i = entries.indexOf(row);

      if (button === add && entries.length < max) {
        const entry = template.content.querySelector("[data-row]")?.cloneNode(true);
        if (!entry) return;
        revealControls(entry);
        list.append(entry);
        update();
        focusEntry(entry);
        if (feedback) feedback.textContent = "已添加第 " + (entries.length + 1) + " 项。";
      } else if (i >= 0 && button.hasAttribute("data-remove") && entries.length > min) {
        row.remove();
        update();
        const next = entries[i + 1] || entries[i - 1];
        if (next) focusEntry(next);
        else add.focus();
        if (feedback) feedback.textContent = "已移除第 " + (i + 1) + " 项。";
      } else if (i >= 0) {
        if (button.hasAttribute("data-up") && i > 0) {
          list.insertBefore(row, entries[i - 1]);
        } else if (button.hasAttribute("data-down") && i < entries.length - 1) {
          list.insertBefore(entries[i + 1], row);
        } else {
          return;
        }
        update();
        if (button.disabled) focusEntry(row);
        else button.focus();
        if (feedback) feedback.textContent = "已移至第 " + (rows().indexOf(row) + 1) + " 项。";
      }
    });
    update();
  }

  function enableMediaPicker(picker) {
    const select = picker.querySelector("[data-media-select]");
    const refresh = picker.querySelector("[data-media-refresh]");
    const status = picker.querySelector("[data-media-status]");
    if (!select || !refresh) return;

    refresh.addEventListener("click", async () => {
      refresh.disabled = true;
      if (status) status.textContent = "正在读取媒体库…";
      try {
        const response = await fetch(refresh.dataset.url || "/admin/media-options", {
          headers: {Accept: "application/json"},
          credentials: "same-origin",
          cache: "no-store"
        });
        if (!response.ok) throw new Error();
        const {items} = await response.json();
        if (!Array.isArray(items)) throw new Error();
        const selected = select.value;
        const blank = Array.from(select.options).find(option => !option.value);
        const choices = [blank?.cloneNode(true) || new Option("不使用图片", "")];
        for (const item of items) {
          if (!item || typeof item.path !== "string" || !item.path) continue;
          const option = new Option(item.label || item.path, item.path);
          if (item.alt) option.dataset.alt = item.alt;
          choices.push(option);
        }
        // A reference can predate the current media library. Keep the editor's selection.
        if (selected && !choices.some(option => option.value === selected)) {
          choices.push(select.selectedOptions[0].cloneNode(true));
        }
        select.replaceChildren(...choices);
        select.value = selected;
        if (status) status.textContent = "媒体库已更新。可在列表中选取图片。";
      } catch {
        if (status) status.textContent = "媒体库读取失败。请确认仍已登录，然后重试。";
      } finally {
        refresh.disabled = false;
      }
    });
  }

  function enablePreview(preview) {
    const frame = preview.querySelector("[data-preview-frame]");
    const controls = preview.querySelectorAll("[data-preview-width]");
    if (!frame) return;
    function setWidth(width) {
      frame.dataset.viewport = width;
      controls.forEach(control => {
        control.setAttribute("aria-pressed", String(control.dataset.previewWidth === width));
      });
    }
    controls.forEach(control => {
      control.addEventListener("click", () => setWidth(control.dataset.previewWidth));
    });
    setWidth(frame.dataset.viewport || "desktop");
  }

  function initialize() {
    document.querySelectorAll("[data-repeater]").forEach(enableRepeater);
    document.querySelectorAll("[data-media-picker]").forEach(enableMediaPicker);
    document.querySelectorAll("[data-preview]").forEach(enablePreview);
    document.addEventListener("submit", event => {
      const question = event.submitter?.dataset.confirm || event.target.dataset.confirm;
      if (question && !window.confirm(question)) event.preventDefault();
    });
    revealControls(document);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialize, {once: true});
  } else {
    initialize();
  }
})();
