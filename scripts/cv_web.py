"""Render cv/cv.yaml as the CV web page body (cv/_generated-cv.md).

The PDF comes from the same file through RenderCV, so the two always match.
The page follows the layout of her printed CV: the name in two tones, a short
green bar before each section title, dates in a narrow column on the left,
the role in bold and the institution in italics.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER = re.compile(r"\[(Tatiana adds:[^\]]*|to confirm[^\]]*|[^\]]*to be confirmed[^\]]*)\]")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def inline(text) -> str:
    """Escape, then apply the small Markdown subset used in cv.yaml."""
    if text is None:
        return ""
    t = html.escape(str(text), quote=False)
    t = PLACEHOLDER.sub(lambda m: f'<span class="ph">[{m.group(1)}]</span>', t)
    t = LINK.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return t


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def row(date, main: str) -> str:
    return f'<div class="cv-entry"><div class="cv-date">{inline(date)}</div><div class="cv-main">{main}</div></div>'


def entry(e) -> str:
    if isinstance(e, str):
        return row("", inline(e))
    date = e.get("date", "")
    detail = f'<div class="cv-detail">{inline(e["summary"])}</div>' if e.get("summary") else ""
    if "title" in e:  # publication
        authors = ", ".join(e.get("authors") or [])
        if authors and not authors.rstrip("*").endswith("."):
            authors += "."
        text = f'{inline(authors)} <em>{inline(e["title"])}</em>.'
        if e.get("journal"):
            text += f' {inline(e["journal"])}.'
        if e.get("doi"):
            text += f' <a href="https://doi.org/{html.escape(e["doi"])}">doi:{html.escape(e["doi"])}</a>'
        return row(date, f'<div class="cv-pub">{text}</div>')
    if "position" in e:  # role, institution
        head = f'<span class="cv-role">{inline(e["position"])}</span>'
        if e.get("company"):
            head += f', <span class="cv-org">{inline(e["company"])}</span>'
        return row(date, f"<div>{head}</div>{detail}")
    if "label" in e:  # one line
        return row(inline(e["label"]), f"<div>{inline(e.get('details'))}</div>")
    return row(date, f"<div>{inline(e.get('name'))}</div>{detail}")


def header(cv: dict) -> str:
    first, _, last = cv["name"].partition(" ")
    links = []
    if cv.get("email"):
        links.append(f'<a href="mailto:{html.escape(cv["email"])}">{html.escape(cv["email"])}</a>')
    for n in cv.get("social_networks") or []:
        if n["network"] == "ORCID":
            links.append(f'<a href="https://orcid.org/{n["username"]}">ORCID {n["username"]}</a>')
        elif n["network"] == "GitHub":
            links.append(f'<a href="https://github.com/{n["username"]}">GitHub {n["username"]}</a>')
    links.append('<a href="Tatiana_Gonzalez_Grandon_CV.pdf">PDF</a>')
    return (
        '<header class="cv-head">'
        f'<p class="cv-name"><span class="first">{html.escape(first)}</span> <span class="last">{html.escape(last)}</span></p>'
        f'<p class="cv-headline">{inline(cv.get("headline"))} · {inline(cv.get("location"))}</p>'
        f'<p class="cv-links">{" · ".join(links)}</p>'
        "</header>"
    )


def main() -> int:
    cv = yaml.safe_load((ROOT / "cv" / "cv.yaml").read_text())["cv"]
    out = [header(cv)]
    for title, entries in cv["sections"].items():
        out.append(f'<section class="cv-section" id="{slug(title)}">\n<h2>{html.escape(title)}</h2>')
        out.extend(entry(e) for e in entries)
        out.append("</section>")
    (ROOT / "cv" / "_generated-cv.md").write_text("\n".join(out) + "\n")
    print("cv page written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
