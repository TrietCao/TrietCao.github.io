# Personal Website — Triet Cao

Static site, no build tooling required to view it. **Open `index.html`.**

## Editing: `content.txt` is the source of truth

All the writing on the site lives in **`content.txt`**. Edit that file, then run:

```bash
python tools/build.py
```

That regenerates `index.html` and the three pages in `pages/`. Do not edit the HTML
by hand — the next build overwrites it.

`content.txt` explains its own format at the top: `[BLOCK]` opens a part of the site,
`## Heading` opens a subsection, `---` separates two projects, `KEY: value` sets a field,
and lines starting with `#` are comments. Order in the file is the order on the page, so
moving a project to the top of `[PROJECTS]` puts it first on the page.

## Structure

```
index.html            ← the only page at this level
content.txt           ← all the writing
Triet_Resume.pdf      ← the resume lives here, next to index.html
pages/                projects.html · research.html · blog.html   (generated)
assets/
  css/
    base.css              layout and spacing
    theme-midcentury.css  ← colors and fonts (the active theme)
    themes/               other themes
  js/sidebar.js         the sidebar, shared by all pages (generated links)
  images/
    portrait.jpg
    projects/ · research/ · blog/
tools/build.py        content.txt → HTML
projects/             the actual analysis work (not part of the website)
```

`projects/` holds the notebooks, data, and slide decks. Each folder is its own git repo,
named after its GitHub repo, so `projects/mall-customer-segmentation` pushes to
`github.com/TrietCao/mall-customer-segmentation`. The root `.gitignore` keeps it out of
the website repo.

## Common changes

| I want to… | Do this |
|---|---|
| Add or reword a project | Edit `[PROJECTS]` in `content.txt`, then build |
| Reorder projects | Move the `---` block up or down |
| Add a blog photo | Drop the file in `assets/images/blog/`, add a `PHOTO:` line |
| Swap the resume | Replace the PDF next to `index.html`; if the filename changes, update `RESUME:` in `[SITE]` |
| Change colors or fonts | Edit `assets/css/theme-midcentury.css` |
| Change spacing or layout | Edit `assets/css/base.css` |

New project thumbnails go in `assets/images/projects/`; reference them by filename only
(`IMAGE: my-chart.png`).

## Notes

- The school-quality project has no GitHub repo yet. Once pushed, uncomment the `LINKS:`
  line sitting above its `TEXT:` in `content.txt`.
- `assets/images/projects/hyperspectral.png` and `orca-chemistry.png` are no longer used
  (the Computational section was removed) — safe to delete.
