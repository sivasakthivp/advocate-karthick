// Public site JavaScript - minimal, accessible, no inline scripts

document.addEventListener("DOMContentLoaded", () => {
  const banner = document.getElementById("bciDisclaimerBanner");
  const ackButton = document.getElementById("acknowledgeDisclaimerBtn");

  if (banner && ackButton) {
    try {
      if (window.sessionStorage.getItem("bci_notice_ack") === "1") {
        banner.classList.add("d-none");
      }
      ackButton.addEventListener("click", () => {
        window.sessionStorage.setItem("bci_notice_ack", "1");
        banner.classList.add("d-none");
      });
    } catch (_err) {
      // Ignore storage restrictions in private browsing modes
    }
  }
});
