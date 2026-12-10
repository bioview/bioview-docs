/* Figures remain readable without JavaScript; this adds an optional larger view. */
(() => {
  function enhanceFigures() {
    if (typeof HTMLDialogElement === "undefined") return;
    document.querySelectorAll(".bv-figure").forEach((figure) => {
      if (figure.querySelector(".bv-expand")) return;
      const trigger = document.createElement("button");
      trigger.type = "button";
      trigger.className = "bv-expand";
      trigger.textContent = "Open larger";
      trigger.setAttribute("aria-label", `Open larger: ${figure.getAttribute("aria-label")}`);
      trigger.addEventListener("click", () => {
        const dialog = document.createElement("dialog");
        dialog.className = "bv-dialog md-typeset";
        dialog.setAttribute("aria-label", figure.getAttribute("aria-label"));
        const close = document.createElement("button");
        close.type = "button";
        close.className = "bv-dialog-close";
        close.textContent = "Close diagram";
        const copy = figure.cloneNode(true);
        copy.querySelector(".bv-expand").remove();
        close.addEventListener("click", () => dialog.close());
        dialog.addEventListener("close", () => {
          dialog.remove();
          trigger.focus();
        }, { once: true });
        dialog.append(close, copy);
        document.body.append(dialog);
        dialog.showModal();
      });
      figure.querySelector("figcaption").append(trigger);
    });
  }
  enhanceFigures();
  if (typeof document$ !== "undefined") document$.subscribe(enhanceFigures);
})();
