/* sidebar.js — Inject shared sidebar into every page.
   Highlights the link matching the current pathname.

   The lists below are rewritten by tools/build.py from content.txt, so edit
   content.txt rather than this file.

   Paths are written relative to the SITE ROOT (where index.html lives). The
   script works out its own prefix from its <script src>, so the same list is
   correct both for index.html and for the files inside pages/. */

(function () {
  const navItems = [
    { href: "index.html",          label: "Home" },
    { href: "pages/projects.html", label: "Projects" },
    { href: "pages/research.html", label: "Research" },
    { href: "pages/blog.html",     label: "Blog &amp; Travel" }
  ];

  const documents = [
    { href: "Triet_Resume.pdf", label: "Download Resume", icon: "↓" }
  ];

  const externalLinks = [
    { href: "https://github.com/TrietCao", label: "GitHub", icon: "↗" },
    { href: "https://www.linkedin.com/in/triet-cao-aa380336b/", label: "LinkedIn", icon: "↗" }
  ];

  // Site root, derived from this script's own URL (".../assets/js/sidebar.js").
  const root = document.currentScript
    .getAttribute("src")
    .replace(/assets\/js\/sidebar\.js.*$/, "");

  // Detect current page filename. Treat empty / trailing slash as index.html.
  const path = window.location.pathname;
  const currentFile = (path.split("/").pop() || "index.html").toLowerCase() || "index.html";

  const navHTML = navItems
    .map(item => {
      const file = item.href.split("/").pop().toLowerCase();
      const active = file === currentFile ? " is-active" : "";
      return `<li><a class="${active.trim()}" href="${root}${item.href}"><span class="marker">■</span><span>${item.label}</span></a></li>`;
    })
    .join("");

  const docHTML = documents
    .map(d => `<a href="${root}${d.href}" download><span class="marker">${d.icon}</span> ${d.label}</a>`)
    .join("");

  const extHTML = externalLinks
    .map(item => `<a href="${item.href}" target="_blank" rel="noopener"><span class="marker">${item.icon}</span> ${item.label}</a>`)
    .join("");

  const html = `
    <div class="sidebar__brand">
      <h1 class="sidebar__name">Triet Cao</h1>
      <p class="sidebar__role">Math &amp; Stats · Purdue</p>
      <hr class="sidebar__divider">
    </div>
    <ul class="sidebar__nav">
      ${navHTML}
    </ul>
    <div class="sidebar__footer">
      ${docHTML ? `<p class="label">Document</p>${docHTML}` : ""}
      ${extHTML ? `<p class="label">Elsewhere</p>${extHTML}` : ""}
    </div>
  `;

  const mount = document.getElementById("sidebar");
  if (mount) {
    mount.innerHTML = html;
  }
})();
