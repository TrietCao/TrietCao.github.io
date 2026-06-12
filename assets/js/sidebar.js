/* sidebar.js — Inject shared sidebar into every page.
   Highlights the link matching the current pathname. */

(function () {
  const navItems = [
    { href: "index.html",    label: "Home" },
    { href: "projects.html", label: "Projects" },
    { href: "research.html", label: "Research" },
    { href: "blog.html",     label: "Blog &amp; Travel" }
  ];

  const externalLinks = [
    { href: "Triet_CV.pdf", label: "Download CV", icon: "↓", download: true },
    { href: "https://github.com/TrietCao", label: "GitHub", icon: "↗" },
    { href: "https://www.linkedin.com/in/triet-cao-aa380336b/", label: "LinkedIn", icon: "↗" }
  ];

  // Detect current page filename. Treat empty / trailing slash as index.html.
  const path = window.location.pathname;
  const current = (path.split("/").pop() || "index.html").toLowerCase() || "index.html";
  const currentFile = current === "" ? "index.html" : current;

  const navHTML = navItems
    .map(item => {
      const active = item.href.toLowerCase() === currentFile ? " is-active" : "";
      return `<li><a class="${active.trim()}" href="${item.href}"><span class="marker">■</span><span>${item.label}</span></a></li>`;
    })
    .join("");

  const cvLink = externalLinks[0];
  const cvHTML = `<a href="${cvLink.href}" download><span class="marker">${cvLink.icon}</span> ${cvLink.label}</a>`;

  const extHTML = externalLinks
    .slice(1)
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
      <p class="label">Document</p>
      ${cvHTML}
      ${extHTML ? `<p class="label">Elsewhere</p>${extHTML}` : ""}
    </div>
  `;

  const mount = document.getElementById("sidebar");
  if (mount) {
    mount.innerHTML = html;
  }
})();
