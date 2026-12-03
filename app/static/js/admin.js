// Administrator dashboard interactions

document.addEventListener("DOMContentLoaded", () => {
  // Confirm destructive deletions without inline onclick handlers
  document.querySelectorAll("[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const message = form.getAttribute("data-confirm") || "Are you sure?";
      if (!window.confirm(message)) {
        event.preventDefault();
      }
    });
  });

  // Loading feedback on submit buttons to prevent accidental double submission
  document.querySelectorAll("form.js-submit-guard").forEach((form) => {
    form.addEventListener("submit", () => {
      const btn = form.querySelector('button[type="submit"]');
      if (btn && !btn.disabled) {
        btn.dataset.originalText = btn.textContent;
        btn.disabled = true;
        btn.textContent = "Saving...";
      }
    });
  });
});
