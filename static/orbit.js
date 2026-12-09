document.querySelectorAll("[data-copy]").forEach(button => {
  button.addEventListener("click", async () => {
    const result = document.getElementById(button.dataset.copy);
    const status = document.getElementById("copy-status");
    if (!result || !status) return;
    try {
      await navigator.clipboard.writeText(result.textContent);
      status.textContent = " Draft copied.";
    } catch {
      status.textContent = " Clipboard unavailable. Select the draft text to copy it.";
    }
  });
});
