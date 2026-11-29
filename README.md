# Personal Website — Triet Cao

Static site, no build tooling required to view it. **Open `index.html`.**

## Editing: `content.docx` is the source of truth

All the writing on the site lives in **`content.docx`** — open it in Word, edit, save, then run:

```bash
python tools/build.py
```

That regenerates `index.html` and the three pages in `pages/`. Do not edit the HTML
by hand — the next build overwrites it.

The first page of `content.docx` explains its own format: `[BLOCK]` opens a part of the
site, `## Heading` opens a subsection, `--- NEW ENTRY ---` separates two projects,
`KEY: value` sets a field, and lines starting with `#` are notes to yourself. Order in the
document is the order on the page, so moving a project to the top of `[PROJECTS]` puts it
first on the page.

Two Word habits to avoid: never type a line of only dashes (Word turns it into a border and
the separator vanishes — copy an existing `--- NEW ENTRY ---` line instead), and leave the
`[BLOCK]`, `##`, `KEY:` and `---` marker lines alone. A plain `content.txt` still works if
you ever prefer it; the builder uses the Word file when both are present.

## Structure

```
index.html            ← the only page at this level
content.docx          ← all the writing (open in Word)
Triet_CV.pdf          ← CV and resume live here, next to index.html
Triet_Resume.pdf         (the sidebar links the CV; see CV:/RESUME: in [SITE])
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
tools/build.py        content.docx → HTML
projects/             the actual analysis work (not part of the website)
```

`projects/` holds the notebooks, data, and slide decks. Each folder is its own git repo,
named after its GitHub repo, so `projects/mall-customer-segmentation` pushes to
`github.com/TrietCao/mall-customer-segmentation`. The root `.gitignore` keeps it out of
the website repo.

## Common changes

| I want to… | Do this |
|---|---|
| Add or reword a project | Edit `[PROJECTS]` in `content.docx`, then build |
| Reorder projects | Move the `---` block up or down |
| Add a blog photo | Drop the file in `assets/images/blog/`, add a `PHOTO:` line |
| Swap the CV | Replace the PDF next to `index.html`; if the filename changes, update `CV:` in `[SITE]`. Listing `CV:` and `RESUME:` gives two download links |
| Change colors or fonts | Edit `assets/css/theme-midcentury.css` |
| Change spacing or layout | Edit `assets/css/base.css` |

New project thumbnails go in `assets/images/projects/`; reference them by filename only
(`IMAGE: my-chart.png`).

## Notes

- `assets/images/projects/hyperspectral.png` and `orca-chemistry.png` are no longer used
  (the Computational section was removed) — safe to delete.
