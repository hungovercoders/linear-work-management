#!/usr/bin/env python3
"""Build the one-hour slide decks (docs/slides/*.html) from the guide.

Each docs/slides*.yml is the running order of one talk, and its `file` names the page it
builds: slides.yml is "How we use Linear" (deck.html) and slides-101.yml is "Linear 101"
(linear-101.html), the talk to give first. A slide can put a question to the room,
show a diagram, show numbers from docs/model.yml, run a sorting exercise, or take blocks
from a section of a guide page. The facts come from the guide and the model at build time,
so the deck changes when they do. The build fails if anything a slide names no longer
exists, or if the talk runs past its talk_minutes: that failure keeps the deck in step.

The decks are build outputs (git-ignored), published under /slides/, beside the Slides page
that introduces them.

    task slides      # or: python scripts/gen_slides.py
"""
import html
import pathlib
import re
import sys

import markdown
import yaml

import model
from gen_llms import absolute_links

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "slides"
HOUR = 60
COMPONENTS = ("levels", "rules", "cards", "flow", "need", "node")
MODEL = model.load()
EXTENSIONS = ["admonition", "attr_list", "def_list", "md_in_html", "tables"]


class DeckError(Exception):
    pass


def section_of(page: str, heading: str) -> str:
    """The source of one section of a guide page ("intro" = above the first heading)."""
    path = DOCS / page
    if not path.exists():
        raise DeckError(f"{page}: page not found")
    text = re.sub(r"\A---\n.*?\n---\n", "", model.expand(path.read_text(encoding="utf-8"), MODEL), flags=re.DOTALL)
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
        if line.startswith("```"):                             # a fenced command or snippet
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            add("code", ["<pre><code>" + html.escape("\n".join(lines[i + 1:j])) + "</code></pre>"])
            i = j + 1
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


def from_model(path: str):
    """A value from docs/model.yml, by a dotted path such as doctor.languishing_days.Todo."""
    node = MODEL
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            raise DeckError(f"docs/model.yml has no value at {path!r}")
        node = node[part]
    return node


def body_of(s: dict) -> str:
    """One slide's content. Its parts are optional and always appear in this order."""
    name, out = s["title"], []
    if "ask" in s:
        out.append(f"<p class='ask-then'>{html.escape(s['ask'])}</p>")
    if "stats" in s:
        tiles = "".join(
            f"<div class='stat step'><b>{html.escape(str(from_model(t['value'])))}"
            f"<i>{html.escape(t.get('unit', ''))}</i></b><span>{html.escape(t['label'])}</span></div>"
            for t in s["stats"])
        out.append(f"<div class='stats'>{tiles}</div>")
    if "diagram" in s:
        if not (DOCS / "diagrams" / f"{s['diagram']}.svg").exists():
            raise DeckError(f"{name}: no diagram called {s['diagram']!r} in docs/diagrams")
        out.append(f"<img class='diagram' src='../diagrams/{s['diagram']}.svg' alt='{html.escape(s.get('alt', name))}'>")
    if "sort" in s:
        kinds, types, items = MODEL["labels"]["bau"]["values"], MODEL["labels"]["type"]["values"], []
        for item in s["sort"]:
            answer = item["answer"]
            if answer.startswith("type/"):                    # a type of project issue
                if answer[5:] not in types:
                    raise DeckError(f"{name}: {answer!r} is not a type in docs/model.yml")
                chip = f"<span class='answer step is-planned'>{html.escape(answer)}</span>"
            elif answer == "project":
                chip = "<span class='answer step is-planned'>into a project</span>"
            elif answer in kinds:
                chip = f"<span class='answer step is-bau'>bau/{answer}</span>"
            else:
                raise DeckError(f"{name}: {answer!r} is not a kind of BAU in docs/model.yml")
            items.append(f"<div class='sort-item'><q>{html.escape(item['text'])}</q>{chip}</div>")
        out.append(f"<div class='sort'>{''.join(items)}</div>")
    if "from" in s:
        out.append(render(s["from"], s["section"], s["show"]))
    if "takeaway" in s:
        out.append(f"<p class='takeaway'>{html.escape(s['takeaway'])}</p>")
    if not out:
        raise DeckError(f"{name}: the slide has nothing to show")
    return "".join(out)


def build(source: pathlib.Path) -> tuple[str, str, int, int, int]:
    deck = yaml.safe_load(source.read_text(encoding="utf-8"))
    budget = int(deck.get("talk_minutes", HOUR))
    core, extra, total, problems = [], [], 0, []
    for section in deck["sections"]:
        for s in section["slides"]:
            try:
                body = body_of(s)
            except DeckError as err:
                problems.append(str(err))
                continue
            cls = ("ask " if "ask" in s else "") + ("build" if s.get("build", True) else "")
            slide = (cls, section["name"], f"<h2>{html.escape(s['title'])}</h2>{body}", s.get("say", ""))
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
    for _, name, _, _, minutes in core:
        parts_of[name] = parts_of.get(name, 0) + minutes
    agenda = "".join(f"<li><b>{html.escape(n)}</b>{m} minutes</li>" for n, m in parts_of.items())
    agenda += f"<li class='is-gate'><b>Questions</b>{HOUR - total} minutes</li>"
    title = (f"<h1>{html.escape(deck['title'])}</h1><p class='sub'>{html.escape(deck['subtitle'])}</p>"
             f"<ol class='lwm-flow agenda'>{agenda}</ol>")
    slides = [("title", "", title, deck.get("say", "Say what the hour covers, and that every slide is a page on the site."), 0)]
    slides += core
    slides.append(("title", "", f"<h1>Questions</h1><p class='sub'>{HOUR - total} minutes. "
                   "The slides after this one are spares, for a question that needs them.</p>",
                   "Stop here. Take questions, and use a spare slide only if a question calls for it.", 0))
    slides += [(s[0], "If there's time · " + s[1], *s[2:]) for s in extra]

    parts, elapsed = [], 0
    for cls, section, body, say, minutes in slides:
        elapsed += minutes
        parts.append(
            f'<section class="slide {cls}" data-section="{html.escape(section)}" data-by="{elapsed}">'
            f'<div class="md-typeset">{body}</div>'
            f'<aside class="say">{html.escape(say)}</aside></section>')
    page = (ROOT / "scripts" / "slides_template.html").read_text(encoding="utf-8")
    page = page.replace("{{title}}", html.escape(deck["title"])).replace("{{slides}}", "\n".join(parts))
    return deck["file"], page, len(core), len(extra), total


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    failed = False
    for source in sorted(DOCS.glob("slides*.yml")):
        try:
            name, page, count, spare, total = build(source)
        except DeckError as err:
            failed = True
            print(f"Slides: {source.name} no longer matches the guide.\n")
            for line in str(err).split("\n"):
                print(f"  ✗ {line}")
            print(f"\nUpdate docs/{source.name} to match the page, or restore the section.")
            continue
        (OUT / f"{name}.html").write_text(page, encoding="utf-8")
        print(f"Wrote docs/slides/{name}.html ({count} slides in {total} minutes, {spare} spare).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
