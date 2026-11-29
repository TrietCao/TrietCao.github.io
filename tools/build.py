"""Build the website from content.docx (or content.txt).

    python tools/build.py

Reads the content file next to this folder and writes index.html,
pages/projects.html, pages/research.html and pages/blog.html, plus the link
lists in assets/js/sidebar.js. Nothing else is touched — layout and colours
live in assets/css/.

content.docx is preferred; content.txt is used if there is no Word file.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Keys recognised as "FIELD: value". Anything else is treated as body text.
FIELDS = ("TITLE", "META", "IMAGE", "ALT", "LINKS", "TEXT", "LEDE", "PHOTO",
          "HEADLINE", "TAGLINE", "HEADING", "KICKER", "KEYWORDS",
          "NAME", "ROLE", "LOCATION", "EMAIL", "NAV",
          "GITHUB", "LINKEDIN", "CV", "RESUME", "DESCRIPTION")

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


def rows_of(lines):
    """'Label | value' lines."""
    return [[c.strip() for c in l.split("|")] for l in lines if "|" in l]


# ---------------------------------------------------------------- helpers

def esc(text):
    """Escape bare & but keep entities and the <em>/<strong> authors may use."""
    return re.sub(r"&(?!#?\w+;)", "&amp;", (text or "").strip())


def paras(text, indent, cls=""):
    c = f' class="{cls}"' if cls else ""
    chunks = [p.strip() for p in re.split(r"\n\s*\n", text or "") if p.strip()]
    return "\n".join(f"{indent}<p{c}>{esc(p)}</p>" for p in chunks)


def linkify_mail(text):
    # The trailing (?:\.[\w-]+)+ stops before a sentence-ending period.
    return re.sub(r"([\w.+-]+@[\w-]+(?:\.[\w-]+)+)", r'<a href="mailto:\1">\1</a>', text)


PAGES = {
    "home":     "index.html",
    "projects": "pages/projects.html",
    "research": "pages/research.html",
    "blog":     "pages/blog.html",
}


def page_href(label):
    """"Blog & Travel" -> "pages/blog.html". Keyed on the first word."""
    return PAGES.get(label.split("&")[0].strip().lower())


def links_html(spec, indent):
    items = []
    for part in (spec or "").replace("→", "->").split("|"):
        if "->" not in part:
            continue
        label, url = part.split("->", 1)
        ext = ' target="_blank" rel="noopener"' if url.strip().startswith("http") else ""
        items.append(f'{indent}  <a href="{url.strip()}"{ext}>{esc(label)}</a>')
    if not items:
        return ""
    return f'\n{indent}<p class="entry__links">\n' + "\n".join(items) + f"\n{indent}</p>"


def entry_html(e, img_dir):
    img = ""
    if e.get("IMAGE"):
        img = (f'\n        <div class="entry__media">'
               f'\n          <img src="{img_dir}/{e["IMAGE"]}" alt="{esc(e.get("ALT", ""))}"'
               f' onerror="this.parentNode.classList.add(\'is-empty\')">'
               f"\n        </div>")
    meta = f'\n          <p class="entry__meta">{esc(e["META"])}</p>' if e.get("META") else ""
    body = paras(e.get("TEXT", ""), "          ", "entry__body")
    return f"""      <article class="entry entry--media">{img}
        <div class="entry__content">
          <h3 class="entry__title">{esc(e.get("TITLE", ""))}</h3>{meta}
{body}{links_html(e.get("LINKS"), "          ")}
        </div>
      </article>"""


def section_html(name, inner):
    """A section with the bar + heading block used across the site."""
    return f"""      <section class="section">
        <div class="section__header">
          <span class="section__bar"></span>
          <h2>{esc(name)}</h2>
        </div>
{inner}
      </section>
"""


def page(title, body, depth, extra_head="", body_class=""):
    up = "../" if depth else ""
    cls = f' class="{body_class}"' if body_class else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>{extra_head}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Lora:ital,wght@0,400;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{up}assets/css/base.css">
  <!-- Theme — swap this one line for any file in assets/css/themes/ -->
  <link rel="stylesheet" href="{up}assets/css/theme-midcentury.css">
</head>
<body{cls}>
  <div class="layout">
    <aside class="sidebar" id="sidebar"></aside>

    <main class="main">
{body}    </main>
  </div>
  <script src="{up}assets/js/sidebar.js"></script>
</body>
</html>
"""


def header_html(f):
    tagline = (f'\n        <p class="tagline">{esc(f["TAGLINE"])}</p>'
               if f.get("TAGLINE") else "")
    return f"""      <header class="page-header">
        <h1>{esc(f.get("HEADING", ""))}</h1>{tagline}
      </header>

"""


# ---------------------------------------------------------------- pages

def build_home(site, lines):
    head, subs = split_subs(lines)
    f = fields_of(head)
    sections = []

    for name, sub_lines in subs:
        key = name.strip().lower()
        if key == "toolkit":
            inner = "\n".join(
                f"""        <div class="skill-row">
          <div class="skill-row__label">{esc(r[0])}</div>
          <div class="skill-row__value">{esc(r[1])}</div>
        </div>""" for r in rows_of(sub_lines) if len(r) > 1)
        elif key == "explore":
            cards = []
            for r in rows_of(sub_lines):
                if len(r) < 4:
                    continue
                kicker, title, desc, cta = r[0], r[1], r[2], r[3]
                target = page_href(title) or "#"
                cards.append(f"""          <a class="card" href="{target}">
            <p class="card__kicker">{esc(kicker)}</p>
            <h3 class="card__title">{esc(title)}</h3>
            <p class="card__desc">{esc(desc)}</p>
            <span class="card__cta">{esc(cta)}</span>
          </a>""")
            inner = '        <div class="card-grid">\n' + "\n".join(cards) + "\n        </div>"
        else:
            inner = paras(fields_of(sub_lines).get("TEXT", ""), "        ")

        sections.append(section_html(name, inner))

    keywords = ""
    if f.get("KEYWORDS"):
        items = "\n".join(f"            <li>{esc(k.strip())}</li>"
                          for k in re.split(r"[·,]", f["KEYWORDS"]) if k.strip())
        keywords = f'\n          <ul class="hero__keywords">\n{items}\n          </ul>'

    kicker = f'\n          <p class="hero__kicker">{esc(f["KICKER"])}</p>' if f.get("KICKER") else ""
    meta = []
    if site.get("LOCATION"):
        meta.append(f"            <p>{esc(site['LOCATION'])}</p>")
    if site.get("EMAIL"):
        meta.append(f'            <p><a href="mailto:{site["EMAIL"]}">{site["EMAIL"]}</a></p>')

    body = f"""      <section class="hero">
        <div>{kicker}
          <h1>{esc(f.get("HEADLINE", ""))}</h1>
          <p class="tagline">{esc(f.get("TAGLINE", ""))}</p>{keywords}
          <div class="hero__meta">
{chr(10).join(meta)}
          </div>
        </div>
        <img src="assets/images/portrait.jpg" alt="Portrait of {esc(site.get("NAME", ""))}" class="hero__portrait">
      </section>

""" + "\n".join(sections)

    head_extra = f'\n  <meta name="description" content="{esc(site.get("DESCRIPTION", ""))}">'
    return page(f'{site.get("NAME", "")} — Statistics & Data Science @ Purdue',
                body, 0, head_extra)


def build_projects(site, lines):
    head, subs = split_subs(lines)
    f = fields_of(split_entries(head)[0])
    out = []
    for name, sub_lines in subs or [(None, head)]:
        ents = entries_of(sub_lines)[1]
        inner = "\n\n".join(entry_html(fields_of(e), "../assets/images/projects") for e in ents)
        out.append(section_html(name, inner) if name
                   else f'      <section class="section">\n{inner}\n      </section>\n')
    return page(f'{f.get("HEADING", "Projects")} — {site.get("NAME", "")}',
                header_html(f) + "\n".join(out), 1, body_class="projects-page")


def build_research(site, lines):
    head, subs = split_subs(lines)
    f = fields_of(head)
    out = []
    for name, sub_lines in subs:
        pre, ents = entries_of(sub_lines)
        if ents:
            inner = "\n\n".join(entry_html(fields_of(e), "../assets/images/research")
                                for e in ents)
        else:
            inner = linkify_mail(paras(fields_of(pre).get("TEXT", ""), "        ", "coming-soon"))
        out.append(section_html(name, inner))
    return page(f'{f.get("HEADING", "Research")} — {site.get("NAME", "")}',
                header_html(f) + "\n".join(out), 1)


def build_blog(site, lines):
    head, subs = split_subs(lines)
    f = fields_of(head)
    out = []
    for name, sub_lines in subs:
        lede = fields_of([l for l in sub_lines if not l.strip().startswith("PHOTO:")]).get("LEDE")
        figs = []
        for line in sub_lines:
            if not line.strip().startswith("PHOTO:"):
                continue
            parts = [p.strip() for p in line.split(":", 1)[1].split("|")]
            cap = parts[1] if len(parts) > 1 else ""
            alt = parts[2] if len(parts) > 2 else cap
            wide = " gallery__item--wide" if len(parts) > 3 and parts[3].lower() == "wide" else ""
            figs.append(f"""          <figure class="gallery__item{wide}">
            <img src="../assets/images/blog/{parts[0]}" alt="{esc(alt)}">
            <figcaption>{esc(cap)}</figcaption>
          </figure>""")
        lede_html = f'        <p class="section__lede">{esc(lede)}</p>\n' if lede else ""
        out.append(section_html(name, lede_html + '        <div class="gallery">\n'
                                + chr(10).join(figs) + "\n        </div>"))
    return page(f'{f.get("HEADING", "Blog")} — {site.get("NAME", "")}',
                header_html(f) + "\n".join(out), 1)


# ---------------------------------------------------------------- sidebar

def build_sidebar(site):
    path = os.path.join(ROOT, "assets", "js", "sidebar.js")
    src = open(path, encoding="utf-8").read()

    nav = []
    for label in [n.strip() for n in site.get("NAV", "").split("|") if n.strip()]:
        href = page_href(label)
        if href:
            nav.append(f'    {{ href: "{href}", label: "{esc(label)}" }}')
        else:
            print(f"  ! NAV lists an unknown page: {label} — left out")
    if nav:
        src = re.sub(r"  const navItems = \[.*?\n  \];",
                     "  const navItems = [\n" + ",\n".join(nav) + "\n  ];",
                     src, flags=re.S)

    docs = []
    for key, label in (("CV", "Download CV"), ("RESUME", "Download Resume")):
        name = site.get(key)
        if not name:
            continue
        if os.path.exists(os.path.join(ROOT, name)):
            docs.append(f'    {{ href: "{name}", label: "{label}", icon: "↓" }}')
        else:
            print(f"  ! {key} not found at the top level: {name} — link left out")

    src = re.sub(r"  const documents = \[.*?\n  \];",
                 "  const documents = [\n" + ",\n".join(docs) + "\n  ];", src, flags=re.S)
    src = re.sub(r'(\{ href: ")https://github\.com/[^"]*(")',
                 r"\g<1>" + site.get("GITHUB", "") + r"\g<2>", src)
    src = re.sub(r'(\{ href: ")https://www\.linkedin\.com/[^"]*(")',
                 r"\g<1>" + site.get("LINKEDIN", "") + r"\g<2>", src)
    src = re.sub(r'(sidebar__name">)[^<]*(<)', r"\g<1>" + site.get("NAME", "") + r"\g<2>", src)
    src = re.sub(r'(sidebar__role">)[^<]*(<)', r"\g<1>" + esc(site.get("ROLE", "")) + r"\g<2>", src)
    open(path, "w", encoding="utf-8", newline="\n").write(src)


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
    missing = [b for b in ("SITE", "HOME", "PROJECTS", "RESEARCH", "BLOG") if b not in blocks]
    if missing:
        sys.exit("content.txt is missing these blocks: " + ", ".join(missing))

    site = fields_of(blocks["SITE"])
    pages = {
        "index.html":          build_home(site, blocks["HOME"]),
        "pages/projects.html": build_projects(site, blocks["PROJECTS"]),
        "pages/research.html": build_research(site, blocks["RESEARCH"]),
        "pages/blog.html":     build_blog(site, blocks["BLOG"]),
    }
    for rel, html in pages.items():
        path = os.path.join(ROOT, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8", newline="\n").write(html)
        print(f"  wrote {rel}")

    build_sidebar(site)
    print("  wrote assets/js/sidebar.js")
    print("Done.")


if __name__ == "__main__":
    main()
