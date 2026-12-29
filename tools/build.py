"""Build the website from content.docx (or content.txt).

    python tools/build.py

Reads the content file next to this folder and writes index.html, plus small
pages in pages/ that send the old addresses to the right part of index.html.
Nothing else is touched. Layout and colors live in assets/css/site.css.

content.docx is preferred; content.txt is used if there is no Word file.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Keys recognised as "FIELD: value". Anything else is treated as body text.
FIELDS = ("NAME", "EMAIL", "GITHUB", "LINKEDIN", "NAV", "CV", "DESCRIPTION",
          "KICKER", "TAGLINE", "TITLE", "META", "IMAGE", "ALT", "CAPTION",
          "LINKS", "TEXT", "INTERESTS", "TOOLS", "PHOTO")

KEY = re.compile(r"^([A-Z][A-Z ]*?):\s*(.*)$")


# ---------------------------------------------------------------- parsing

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def docx_lines(path):
    """A .docx -> one line of text per paragraph, in document order.

    Text is read from every <w:t> node, so words sitting inside a hyperlink
    (Word turns typed URLs into hyperlink fields) are not lost. Table rows
    come through as "cell | cell | cell", the shape the pipe-row formats use.
    """
    from docx import Document

    lines = []
    for child in Document(path).element.body.iterchildren():
        if child.tag == W + "p":
            # Word has no hard wrapping, so pressing Enter always means a new
            # paragraph. The blank line appended after it is what the field
            # parser reads as a paragraph break. (Shift+Enter stays on one line.)
            lines.append("".join(t.text or "" for t in child.iter(W + "t")))
            lines.append("")
        elif child.tag == W + "tbl":
            for row in child.findall(W + "tr"):
                cells = ["".join(t.text or "" for t in c.iter(W + "t")).strip()
                         for c in row.findall(W + "tc")]
                lines.append(" | ".join(cells))
    return lines


def source_lines(path):
    """Lines of the content file, whether it is a .docx or a .txt."""
    if path.lower().endswith(".docx"):
        return docx_lines(path)
    with open(path, encoding="utf-8") as fh:
        return fh.read().splitlines()


def read_blocks(path):
    """The content file -> {"HOME": [lines], "PROJECTS": [lines], ...}"""
    blocks, cur = {}, None
    for line in source_lines(path):
        stripped = line.lstrip()
        if stripped.startswith("#") and not stripped.startswith("##"):
            continue  # '#' is a comment, '## x' is a sub-heading
        m = re.match(r"^\[([A-Z]+)\]\s*$", line.strip())
        if m:
            cur = m.group(1)
            blocks[cur] = []
            continue
        if cur is not None:
            blocks[cur].append(line)
    return blocks


def split_subs(lines):
    """-> (lines before the first '## x', [(name, lines), ...])"""
    head, subs = [], []
    for line in lines:
        m = re.match(r"^##\s+(.*)$", line.strip())
        if m:
            subs.append((m.group(1).strip(), []))
        elif subs:
            subs[-1][1].append(line)
        else:
            head.append(line)
    return head, subs


def split_entries(lines):
    """-> (lines before the first '---', [entry lines, ...])"""
    head, ents = [], []
    for line in lines:
        if line.strip().startswith("---"):
            ents.append([])
        elif ents:
            ents[-1].append(line)
        else:
            head.append(line)
    return head, ents


def entries_of(lines):
    """Entries in one section -> (leftover lines, [entry lines, ...]).

    The first entry does not need a separator in front of it: a leading run of
    lines is taken as an entry as soon as it carries a TITLE."""
    pre, ents = split_entries(lines)
    if any(l.strip().startswith("TITLE:") for l in pre):
        ents.insert(0, pre)
        pre = []
    return pre, ents


def fields_of(lines):
    """'KEY: value' lines, with wrapped/blank continuation lines kept."""
    out, last = {}, None
    for line in lines:
        m = KEY.match(line)
        if m and m.group(1) in FIELDS:
            out[m.group(1)] = m.group(2).strip()
            last = m.group(1)
        elif last is not None and (line.strip() or out[last]):
            out[last] += "\n" + line
    return {k: v.strip() for k, v in out.items()}


# ---------------------------------------------------------------- helpers

def esc(text):
    """Escape bare & but keep entities and the <em>/<strong> authors may use."""
    return re.sub(r"&(?!#?\w+;)", "&amp;", (text or "").strip())


def paras(text):
    chunks = [p.strip() for p in re.split(r"\n\s*\n", text or "") if p.strip()]
    return "\n".join(f"<p>{esc(p)}</p>" for p in chunks)


def link(label, url):
    ext = ' target="_blank" rel="noopener"' if not url.startswith("mailto:") else ""
    return f'<a href="{esc(url)}"{ext}>{esc(label)}</a>'


def links_html(spec):
    """"Code -> https://... | Paper -> https://..." -> a row of links"""
    items = []
    for part in (spec or "").replace("\u2192", "->").split("|"):
        if "->" in part:
            label, url = part.split("->", 1)
            items.append(link(label, url.strip()))
    return f'\n<p class="links">{" ".join(items)}</p>' if items else ""


def figure_html(e, folder):
    """A photo, or a chart when the entry has a CAPTION. Charts open larger."""
    if not e.get("IMAGE"):
        return ""
    src = f'assets/images/{folder}/{e["IMAGE"]}'
    if not os.path.exists(os.path.join(ROOT, src.replace("/", os.sep))):
        print(f"  ! image not found: {src}")
    alt = esc(e.get("ALT", ""))
    img = f'<img src="{src}" alt="{alt}" loading="lazy">'
    if not e.get("CAPTION"):
        return f'\n<figure class="photo">{img}</figure>'
    return (f'\n<figure class="plot"><a class="chart" href="{src}" data-full'
            f' aria-label="Enlarge the figure: {alt}">{img}</a>'
            f'<figcaption>{esc(e["CAPTION"])}</figcaption></figure>')


def entry_html(label, e, folder):
    meta = f'\n<p class="meta">{esc(e["META"])}</p>' if e.get("META") else ""
    return f"""<div class="stop"><article class="card">
<div class="words"><p class="label">{esc(label)}</p>
<h3>{esc(e.get("TITLE", ""))}</h3>{meta}
{paras(e.get("TEXT", ""))}{links_html(e.get("LINKS"))}</div>{figure_html(e, folder)}
</article></div>"""


# ---------------------------------------------------------------- sections

def section(name, inner):
    key = name.lower()
    return f"""<section aria-labelledby="{key}"><h2 id="{key}">{name}</h2>
{inner}
</section>"""


def timeline(name, lines):
    out = []
    for label, sub_lines in split_subs(lines)[1]:
        for e in entries_of(sub_lines)[1]:
            out.append(entry_html(label, fields_of(e), name.lower()))
    return section(name, '<div class="timeline">\n' + "\n".join(out) + "\n</div>")


def about(lines):
    f = fields_of(lines)
    inner = paras(f.get("TEXT", ""))
    for key, title in (("INTERESTS", "Research interests"), ("TOOLS", "Tools")):
        if f.get(key):
            inner += f"\n<p><strong>{title}:</strong> {esc(f[key])}</p>"
    return section("About", f'<div class="prose">\n{inner}\n</div>')


def photos(lines):
    figs = []
    for line in lines:
        if line.strip().startswith("PHOTO:"):
            name, _, alt = line.split(":", 1)[1].partition("|")
            figs.append(f'<img src="assets/images/photos/{name.strip()}"'
                        f' alt="{esc(alt)}" loading="lazy">')
    return section("Photos", '<div class="album">\n' + "\n".join(figs) + "\n</div>")


# ---------------------------------------------------------------- pages

def build_index(blocks):
    site, home = fields_of(blocks["SITE"]), fields_of(blocks["HOME"])
    parts = {
        "Research": lambda: timeline("Research", blocks["RESEARCH"]),
        "Projects": lambda: timeline("Projects", blocks["PROJECTS"]),
        "About":    lambda: about(blocks["ABOUT"]),
        "Photos":   lambda: photos(blocks["PHOTOS"]),
    }
    order = [n.strip() for n in site.get("NAV", "").split("|") if n.strip()]
    for n in [n for n in order if n not in parts]:
        print(f"  ! NAV lists an unknown section: {n} (left out)")
        order.remove(n)

    name = esc(site.get("NAME", ""))
    menu = [f'<li><a href="#{n.lower()}">{n}</a></li>' for n in order]
    contact = [link(site["EMAIL"], "mailto:" + site["EMAIL"])]
    if site.get("CV"):
        if os.path.exists(os.path.join(ROOT, site["CV"])):
            menu.append(f'<li><a class="cv" href="{site["CV"]}" target="_blank" rel="noopener">CV</a></li>')
            contact.append(link("CV", site["CV"]))
        else:
            print(f"  ! CV not found next to index.html: {site['CV']} (link left out)")
    contact += [link("GitHub", site["GITHUB"]), link("LinkedIn", site["LINKEDIN"])]

    nl = "\n"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{name}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(site.get("DESCRIPTION", ""))}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caladea:wght@400;700&amp;family=Open+Sans:wght@400;600;700&amp;display=swap">
<link rel="stylesheet" href="assets/css/site.css">
</head>
<body>
<div class="page">
<nav class="menu" aria-label="Main">
<p class="name"><a href="#top">{name}</a></p>
<ul>
{nl.join(menu)}
</ul>
</nav>
<div class="content">
<header class="hero" id="top">
<p class="portrait"><img src="assets/images/portrait.jpg" alt="Portrait of {name}"></p>
<div class="who">
<p class="label">{esc(home.get("KICKER", ""))}</p>
<h1>{name}</h1>
</div>
<div class="intro">
<p class="lede">{esc(home.get("TAGLINE", ""))}</p>
<ul class="contact">
{nl.join(f"<li>{c}</li>" for c in contact)}
</ul>
</div>
</header>
<main>
{nl.join(parts[n]() for n in order)}
</main>
</div>
</div>
<dialog id="full" aria-label="Full figure"><button type="button" id="full-close">Close</button><div class="scroll"><img alt=""></div></dialog>
<script src="assets/js/figure.js"></script>
</body>
</html>
"""


def build_redirect(target):
    """Old addresses such as pages/research.html keep working."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Triet Cao</title>
<meta http-equiv="refresh" content="0; url=../index.html#{target}">
<link rel="canonical" href="https://trietcao.github.io/">
</head>
<body><p>This page moved to <a href="../index.html#{target}">the homepage</a>.</p></body>
</html>
"""


# ---------------------------------------------------------------- main

def main():
    for name in ("content.docx", "content.txt"):
        src = os.path.join(ROOT, name)
        if os.path.exists(src):
            break
    else:
        sys.exit("No content.docx or content.txt found.")
    print(f"  reading {os.path.basename(src)}")

    blocks = read_blocks(src)
    missing = [b for b in ("SITE", "HOME", "RESEARCH", "PROJECTS", "ABOUT", "PHOTOS")
               if b not in blocks]
    if missing:
        sys.exit(f"{name} is missing these blocks: " + ", ".join(missing))

    pages = {
        "index.html":          build_index(blocks),
        "pages/research.html": build_redirect("research"),
        "pages/projects.html": build_redirect("projects"),
        "pages/blog.html":     build_redirect("photos"),
    }
    for rel, html in pages.items():
        path = os.path.join(ROOT, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(html)
        print(f"  wrote {rel}")
    print("Done.")


if __name__ == "__main__":
    main()
