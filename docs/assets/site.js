"use strict";

const demo = document.querySelector("[data-demo]");
if (demo) {
  const buttons = [...demo.querySelectorAll("[data-demo-step]")];
  const panels = [...demo.querySelectorAll("[data-demo-panel]")];
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const selected = button.dataset.demoStep;
      for (const item of buttons) {
        item.setAttribute("aria-pressed", String(item.dataset.demoStep === selected));
      }
      for (const panel of panels) {
        panel.hidden = panel.dataset.demoPanel !== selected;
      }
    });
  }
}

const install = document.querySelector("[data-install]");
if (install) {
  const tabs = [...install.querySelectorAll("[data-install-tab]")];
  const panels = [...install.querySelectorAll("[data-install-panel]")];
  const next = [...install.querySelectorAll("[data-next]")];
  const copy = install.querySelector("[data-copy]");
  const status = install.querySelector("[data-copy-status]");
  let selected = "0";

  for (const tab of tabs) {
    tab.addEventListener("click", () => {
      selected = tab.dataset.installTab;
      for (const item of tabs) {
        item.setAttribute("aria-pressed", String(item.dataset.installTab === selected));
      }
      for (const panel of panels) {
        panel.hidden = panel.dataset.installPanel !== selected;
      }
      for (const command of next) {
        command.hidden = command.dataset.next !== selected;
      }
      copy.textContent = install.dataset.copyLabel;
      status.textContent = "";
    });
  }

  copy.addEventListener("click", async () => {
    const panel = panels.find(item => item.dataset.installPanel === selected);
    try {
      await navigator.clipboard.writeText(panel.textContent);
      copy.textContent = install.dataset.copied;
      status.textContent = install.dataset.copied;
    } catch {
      const range = document.createRange();
      range.selectNodeContents(panel);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = install.dataset.copyFail;
    }
  });
}
