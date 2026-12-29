{
  // Opens the whole figure over the page. Without dialog support the link opens the image itself.
  const box = document.getElementById("full"), img = box.querySelector("img");
  if (typeof box.showModal === "function") {
    document.querySelectorAll("a[data-full]").forEach((a) => a.addEventListener("click", (e) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      img.src = a.getAttribute("href");
      box.setAttribute("aria-label", a.getAttribute("aria-label") || "Full figure");
      box.showModal();
    }));
    document.getElementById("full-close").addEventListener("click", () => box.close());
    box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
  }
}
