#!/usr/bin/env python3
"""Static checks for an interactive lesson page. Usage: check_page.py page.html [more.html]
FIX = must change. LOOK = judge it yourself. Exit code 1 if anything needs fixing."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

PRIVATE = re.compile(r"answer key|password|class code is|classlist|roster|/Users/|\bTODO\b", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.text, self._skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self._skip += tag in ("script", "style")

    def handle_endtag(self, tag):
        self._skip -= tag in ("script", "style")

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)


def check(path):
    src = path.read_text(encoding="utf-8")
    page = Page()
    page.feed(src)
    fix, look = [], []
    found = lambda name: [a for t, a in page.tags if t == name]
    ids = [a["id"] for _, a in page.tags if a.get("id")]
    text = " ".join(page.text)

    if not src.lower().startswith("<!doctype html>"):
        fix.append("missing <!doctype html>")
    if not any(a.get("lang") for a in found("html")):
        fix.append("<html> has no lang")
    metas = {a.get("name"): a.get("content", "") for a in found("meta")}
    if "viewport" not in metas:
        fix.append("no viewport tag, so phones will shrink the page")
    if "noindex" not in metas.get("robots", ""):
        fix.append('no <meta name="robots" content="noindex">')
    if len(found("h1")) != 1:
        fix.append(f"needs exactly one h1, has {len(found('h1'))}")
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        fix.append(f"id used twice: {dup}")

    for tag, a in page.tags:
        link = a.get("src") or (a.get("href") if tag in ("link", "a") else None)
        if not link:
            continue
        if re.match(r"(https?:)?//", link):
            (look if tag == "a" else fix).append(f"outside {'link' if tag == 'a' else 'resource'}: {link}")
        elif link.startswith("#"):
            if link[1:] not in ids:
                fix.append(f"link to a missing section: {link}")
        elif not re.match(r"(data|mailto):", link) and not (path.parent / re.split(r"[?#]", link)[0]).exists():
            fix.append(f"missing file: {link}")

    if not any(a.get("src", "").endswith("kit/kit.js") for a in found("script")):
        fix.append("does not load kit/kit.js")
    labels = {a.get("for") for a in found("label")}
    for a in found("input") + found("select") + found("textarea"):
        if a.get("id") not in labels and not a.get("aria-label"):
            fix.append(f"control has no label: {a.get('id', '(no id)')}")
    for a in found("img"):
        if "alt" not in a:
            fix.append(f"image has no alt text: {a.get('src')}")
    for _, a in page.tags:
        target = a.get("data-unlocks") or a.get("data-lock-for")
        if target and target not in ids:
            fix.append(f"points to a missing id: {target}")
    if not found("noscript"):
        fix.append("no <noscript> message")
    if not any("data-predict" in a for _, a in page.tags):
        look.append("students never commit to a prediction")
    if re.search(r"fetch\(|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|document\.cookie|<form", src):
        fix.append("saves or sends data; lesson pages must not")
    for m in PRIVATE.finditer(src):
        fix.append(f"private or unfinished wording: '{m.group(0)}'")
    if re.search(r"Michigan", src):
        fix.append("MSU is Montana State")
    if re.search(r"textbook|dataset|data", text, re.I) and not re.search(r"illustrative|simulated|source:", text, re.I):
        look.append("say where the numbers come from (Source, Illustrative or Simulated)")
    index = path.parent.parent / "index.html"
    if index.exists() and path.name not in index.read_text(encoding="utf-8"):
        fix.append("not linked from index.html")
    return fix, look


def main():
    total = 0
    for name in sys.argv[1:] or sys.exit(__doc__):
        fix, look = check(Path(name).resolve())
        total += len(fix)
        print(f"{name}: {len(fix)} to fix, {len(look)} to look at")
        for line in fix:
            print("  FIX ", line)
        for line in look:
            print("  LOOK", line)
    sys.exit(1 if total else 0)


main()
