"""Render cv/cv.yaml as the CV web page body (cv/_generated-cv.md).

The PDF comes from the same file through RenderCV, so the two always match.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER = re.compile(r"\[(Tatiana adds:[^\]]*|to confirm[^\]]*)\]")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def inline(text: str) -> str:
    """Escape, then apply the small Markdown subset used in cv.yaml."""
    t = html.escape(str(text), quote=False)
    t = PLACEHOLDER.sub(lambda m: f'<span class="ph">[{m.group(1)}]</span>', t)
    t = LINK.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return t


def entry(e) -> str:
    if isinstance(e, str):
        return f'<div class="cv-entry"><div class="cv-date"></div><div>{inline(e)}</div></div>'
    date = inline(e.get("date", "")) if e.get("date") is not None else ""
    parts = []
    if "title" in e:  # publication
        parts.append(f'<div class="what">{inline(e["title"])}</div>')
        authors = ", ".join(e.get("authors") or [])
        if authors:
            parts.append(f"<div>{inline(authors)}</div>")
        venue = []
        if e.get("journal"):
            venue.append(f"<em>{inline(e['journal'])}</em>")
        if e.get("doi"):
            venue.append(f'<a href="https://doi.org/{e["doi"]}">doi:{html.escape(e["doi"])}</a>')
        if venue:
            parts.append(f'<div class="where">{", ".join(venue)}</div>')
    else:
        head = e.get("name") or e.get("company") or e.get("institution") or ""
        sub = e.get("position") or e.get("area") or ""
        parts.append(f'<div class="what">{inline(head)}</div>')
        if sub:
            parts.append(f'<div class="where">{inline(sub)}</div>')
        if e.get("summary"):
            parts.append(f"<div>{inline(e['summary'])}</div>")
    if e.get("highlights"):
        items = "".join(f"<li>{inline(h)}</li>" for h in e["highlights"])
        parts.append(f"<ul>{items}</ul>")
    return f'<div class="cv-entry"><div class="cv-date">{date}</div><div>{"".join(parts)}</div></div>'


def main() -> int:
    cv = yaml.safe_load((ROOT / "cv" / "cv.yaml").read_text())["cv"]
    out = [
        f'<p class="cv-download">{inline(cv.get("headline", ""))}, {inline(cv.get("location", ""))}. '
        '<a href="Tatiana_Gonzalez_Grandon_CV.pdf">Download the CV as PDF</a>.</p>'
    ]
    for title, entries in cv["sections"].items():
        out.append(f'<section class="cv-section">\n<h2>{html.escape(title)}</h2>')
        out.extend(entry(e) for e in entries)
        out.append("</section>")
    (ROOT / "cv" / "_generated-cv.md").write_text("\n".join(out) + "\n")
    print("cv page written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
