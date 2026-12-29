# Personal Website: Triet Cao

Static site, one page. **Open `index.html`** to see it.

## Editing: `content.docx` is the source of truth

All the writing on the site lives in **`content.docx`**. Open it in Word, edit, save, then run:

```bash
python tools/build.py
```

That regenerates `index.html`. Do not edit the HTML by hand, because the next build
overwrites it. The script needs `python-docx` (`pip install python-docx`).

The first page of `content.docx` explains its own format: `[BLOCK]` opens a part of the
site, `## Heading` sets the small label above an entry, `KEY: value` sets a field, and lines
starting with `#` are notes to yourself. Order in the document is the order on the page.

## Structure

```
index.html            the page (generated)
content.docx          all the writing (open in Word)
Triet_Cao_CV.pdf      the CV that the page links to
assets/
  css/site.css        layout, colors and fonts
  js/figure.js        opens a project figure larger
  images/             portrait.jpg, research/, projects/, photos/
papers/               papers the page links to
pages/                small pages that send old links to index.html (generated)
tools/build.py        content.docx -> HTML
```

`projects/` on my computer holds the analysis work. Each folder in it is its own git repo,
so `.gitignore` keeps it out of this one, along with any top folder that starts with `_`.

## Common changes

| I want to... | Do this |
|---|---|
| Add or reword a project | Edit `[PROJECTS]` in `content.docx`, then build |
| Reorder projects | Move the whole entry, from its `##` line, up or down |
| Add a photo | Drop the file in `assets/images/photos/`, add a `PHOTO:` line |
| Swap the CV | Replace the PDF next to `index.html`; if the filename changes, update `CV:` in `[SITE]` |
| Change colors, fonts or spacing | Edit `assets/css/site.css` |
