#!/usr/bin/env python3
"""Writes the text from content.json into index.html. Run it after editing content.json."""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
c = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
links = c["links"]


def a(href, text, **attrs):
    extra = "".join(f' {k.rstrip("_").replace("_", "-")}="{escape(v)}"' for k, v in attrs.items())
    return f'<a href="{escape(href)}"{extra}>{escape(text)}</a>'


def role(r):
    points = "\n".join(f"<li>{escape(p)}</li>" for p in r["points"])
    return f'<div class="role">\n<h4>{escape(r["title"])}</h4>\n<p class="period">{escape(r["period"])}</p>\n<ul>\n{points}\n</ul>\n</div>'


def job(j):
    roles = "\n".join(map(role, j["roles"]))
    return (f'<article class="job">\n<div class="job-head">\n<h3>{escape(j["company"])}</h3>\n<p>{escape(j["place"])}</p>\n</div>\n'
            f"<div>\n{roles}\n</div>\n</article>")


def project(p):
    buttons = [a(p["live"], "Open the app", aria_label=f'Open {p["name"]}')]
    if p.get("code"):
        buttons.append(a(p["code"], "View the code", aria_label=f'{p["name"]} code on GitHub'))
    return (f'<article>\n<img src="{escape(p["image"])}" alt="{escape(p["alt"])}" width="960" height="600" loading="lazy" />\n'
            f'<h3>{escape(p["name"])}</h3>\n<p>{escape(p["summary"])}</p>\n<p class="stack">{escape(p["stack"])}</p>\n'
            f'<p class="actions">\n' + "\n".join(buttons) + "\n</p>\n</article>")


# U+2060 stops a line break after the hyphen in "full-stack"
headline = escape(c["headline"]).replace("-", "-&#8288;")
intro = "\n".join(f'<p{"" if i else " class=" + chr(34) + "lead" + chr(34)}>{escape(t)}</p>' for i, t in enumerate(c["intro"]))
parts = {
    "intro": f"<h1>{headline}</h1>\n{intro}",
    "links": "\n".join([
        a(links["resume"], "Resume (PDF)", class_="button"),
        a("mailto:" + links["email"], "Email"),
        a(links["linkedin"], "LinkedIn"),
        a(links["github"], "GitHub"),
    ]),
    "experience": "\n".join(map(job, c["experience"])),
    "projects": f'<p class="intro">{escape(c["projectsIntro"])}</p>\n<div class="products">\n' + "\n".join(map(project, c["projects"])) + "\n</div>",
    "skills": "\n".join(f'<div>\n<dt>{escape(s["name"])}</dt>\n<dd>{escape(s["items"])}</dd>\n</div>' for s in c["skills"]),
    "contact": a("mailto:" + links["email"], links["email"]),
}

page = ROOT / "index.html"
html = page.read_text(encoding="utf-8")
for name, text in parts.items():
    pattern = rf"(<!-- {name} -->).*?(<!-- /{name} -->)"
    html, count = re.subn(pattern, lambda m: f"{m[1]}\n{text}\n{m[2]}", html, flags=re.S)
    if count != 1:
        raise SystemExit(f"index.html needs exactly one <!-- {name} --> ... <!-- /{name} --> pair, found {count}")
page.write_text(html, encoding="utf-8")
print("index.html updated")
