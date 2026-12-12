#!/usr/bin/env python3
"""Build the one-hour slide deck (docs/slides/deck.html) from the guide.

docs/slides.yml names each slide and the section of a guide page it takes its content
from. The content is read from the page at build time and rendered with the same
components the site uses, so the deck changes when the guide does. The build fails if a
page, section or block named in slides.yml no longer exists, or if the talk runs past its
talk_minutes: that failure is what keeps the deck in step.

The deck is a build output (git-ignored), published at /slides/deck.html, beside the
Slides page that introduces it.

    task slides      # or: python scripts/gen_slides.py
"""
import html
import pathlib
import re
import sys

import markdown
import yaml

from gen_llms import absolute_links

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "slides" / "deck.html"
HOUR = 60
COMPONENTS = ("levels", "rules", "cards", "flow", "need", "node")
EXTENSIONS = ["admonition", "attr_list", "def_list", "md_in_html", "tables"]


class DeckError(Exception):
    pass


def section_of(page: str, heading: str) -> str:
    """The source of one section of a guide page ("intro" = above the first heading)."""
    path = DOCS / page
    if not path.exists():
        raise DeckError(f"{page}: page not found")
    text = re.sub(r"\A---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    lines = text.split("\n")
    if heading == "intro":
        out = []
        for line in lines:
            if line.startswith("## "):
                break
            if not line.startswith("# "):
                out.append(line)
        return "\n".join(out)
    start = None
    for i, line in enumerate(lines):
        m = re.match(r"^(#{2,3}) (.+?)(?:\s*\{[^}]*\})?\s*$", line)
        if m and m.group(2).replace("`", "") == heading.replace("`", ""):
            start, depth = i + 1, len(m.group(1))
            break
    if start is None:
        raise DeckError(f"{page}: no section called {heading!r}")
    end = len(lines)
    for j in range(start, len(lines)):
        m = re.match(r"^(#{2,3}) ", lines[j])
        if m and len(m.group(1)) <= depth:
            end = j
            break
    return "\n".join(lines[start:end])


def blocks_of(source: str) -> list[tuple[str, str]]:
    """Split a section into (kind, markdown) blocks, in page order."""
    lines, out, i = source.split("\n"), [], 0

    def add(kind: str, chunk: list[str]) -> None:
        text = "\n".join(chunk).strip("\n")
        if not text.strip():
            return
        if kind == "dl" and out and out[-1][0] == "dl":      # one list, split by blank lines
            out[-1] = ("dl", out[-1][1] + "\n\n" + text)
        else:
            out.append((kind, text))

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        tag = re.match(r'^\s*<(div|ol) class="lwm-(\w+)', line)
        if tag:                                               # a site component
            name, kind, depth, j = tag.group(1), tag.group(2), 0, i
            while j < len(lines):
                depth += len(re.findall(rf"<{name}\b", lines[j])) - len(re.findall(rf"</{name}>", lines[j]))
                j += 1
                if depth <= 0:
                    break
            if kind in ("hero", "lead"):                       # a wrapper: use what's inside
                for inner in blocks_of("\n".join(lines[i + 1:j - 1])):
                    add(inner[0], inner[1].split("\n"))
            elif kind == "arrow" and out and out[-1][0] == "node":
                out[-1] = ("node", out[-1][1] + "\n" + "\n".join(lines[i:j]))
            else:
                add(kind if kind in COMPONENTS else "html", lines[i:j])
            i = j
            continue
        if re.match(r"^(!!!|\?\?\?\+?|===) ", line):          # callout, collapsed note or tab
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].startswith("    ")):
                j += 1
            add("note", lines[i:j])
            i = j
            continue
        j = i
        while j < len(lines) and lines[j].strip():
            j += 1
        chunk = lines[i:j]
        if chunk[0].lstrip().startswith("|"):
            add("table", chunk)
        elif re.match(r"^\s*([-*]|\d+\.) ", chunk[0]):
            add("list", chunk)
        elif any(c.startswith(":   ") for c in chunk):
            add("dl", chunk)
        elif (re.match(r"^\[[^\]]+\]\([^)]+\)\{[^}]*\.md-button", chunk[0]) or chunk[0].startswith("![")
              or chunk[0].startswith(("# ", '<span class="lwm-for">'))):
            pass                                              # buttons and images stay on the page
        else:
            add("p", chunk)
        i = j
    return out


def limit(kind: str, text: str, n: int) -> str:
    """Keep the first n entries of a definition list."""
    if kind != "dl":
        return text
    return "\n\n".join(re.split(r"\n\s*\n", text)[:n])


def render(page: str, heading: str, show: list[str]) -> str:
    blocks = blocks_of(section_of(page, heading))
    wanted: dict[str, int | None] = {}
    for item in show:
        kind, _, n = str(item).partition(":")
        wanted[kind] = int(n) if n else None
    taken, counts = [], {}
    for kind, text in blocks:
        if kind not in wanted:
            continue
        counts[kind] = counts.get(kind, 0) + 1
        cap = wanted[kind]
        if kind == "dl":
            taken.append(limit(kind, text, cap) if cap else text)
        elif cap is None or counts[kind] <= cap:
            taken.append(text)
    for kind in wanted:
        if kind not in counts:
            raise DeckError(f"{page} › {heading}: no {kind!r} block to show")
    source = absolute_links("\n\n".join(taken), page)
    source = re.sub(r":(?:material|octicons)-[a-z0-9-]+:\s*", "", source)
    return markdown.markdown(source, extensions=EXTENSIONS)


def build() -> tuple[str, int, int, int]:
    deck = yaml.safe_load((DOCS / "slides.yml").read_text(encoding="utf-8"))
    budget = int(deck.get("talk_minutes", HOUR))
    core, extra, total, problems = [], [], 0, []
    for section in deck["sections"]:
        for s in section["slides"]:
            try:
                body = render(s["from"], s["section"], s["show"])
            except DeckError as err:
                problems.append(str(err))
                continue
            slide = (section["name"], f"<h2>{html.escape(s['title'])}</h2>{body}", s.get("say", ""))
            if s.get("optional"):
                extra.append(slide + (0,))
            else:
                total += s["minutes"]
                core.append(slide + (s["minutes"],))
    if total > budget:
        problems.append(f"the talk adds up to {total} minutes; talk_minutes is {budget}")
    if budget > HOUR:
        problems.append(f"talk_minutes is {budget}; the slot is {HOUR}")
    if problems:
        raise DeckError("\n".join(problems))

    parts_of = {}
    for name, _, _, minutes in core:
        parts_of[name] = parts_of.get(name, 0) + minutes
    agenda = "".join(f"<li><b>{html.escape(n)}</b>{m} minutes</li>" for n, m in parts_of.items())
    agenda += f"<li class='is-gate'><b>Questions</b>{HOUR - total} minutes</li>"
    title = (f"<h1>{html.escape(deck['title'])}</h1><p class='sub'>{html.escape(deck['subtitle'])}</p>"
             f"<ol class='lwm-flow agenda'>{agenda}</ol>")
    slides = [("title", "", title, "Say what the hour covers, and that every slide is a page on the site.", 0)]
    slides += [("", *s) for s in core]
    slides.append(("title", "", f"<h1>Questions</h1><p class='sub'>{HOUR - total} minutes. "
                   "The slides after this one are spares, for a question that needs them.</p>",
                   "Stop here. Take questions, and use a spare slide only if a question calls for it.", 0))
    slides += [("", "If there's time · " + s[0], *s[1:]) for s in extra]

    parts, elapsed = [], 0
    for cls, section, body, say, minutes in slides:
        elapsed += minutes
        parts.append(
            f'<section class="slide {cls}" data-section="{html.escape(section)}" data-by="{elapsed}">'
            f'<div class="md-typeset">{body}</div>'
            f'<aside class="say">{html.escape(say)}</aside></section>')
    page = (ROOT / "scripts" / "slides_template.html").read_text(encoding="utf-8")
    page = page.replace("{{title}}", html.escape(deck["title"])).replace("{{slides}}", "\n".join(parts))
    return page, len(core), len(extra), total


def main() -> int:
    try:
        page, count, spare, total = build()
    except DeckError as err:
        print("Slides: the deck no longer matches the guide.\n")
        for line in str(err).split("\n"):
            print(f"  ✗ {line}")
        print("\nUpdate docs/slides.yml to match the page, or restore the section.")
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"Wrote docs/slides/deck.html ({count} slides in {total} minutes, {spare} spare).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
