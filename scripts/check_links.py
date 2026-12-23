#!/usr/bin/env python3
"""Check that the links out of the guide still work.

The site build checks links between pages. This checks the rest: every http(s) address in the
guide, the skills and the top-level files. It isn't part of `task ci`, because another site
being down shouldn't stop a change here. The `links` workflow runs it each month.

A link counts as broken when its page is gone (404 or 410) or its host doesn't exist. A site that
refuses robots, or is slow or failing today, is listed as unsure and doesn't fail the run.
The Linear workspace is left out, because its pages need someone signed in.

    task links      # or: python scripts/check_links.py
"""
import re
import socket
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import model

ROOT = model.ROOT
OK, BROKEN, UNSURE = "ok", "broken", "unsure"
ADDRESS = re.compile(r"https?://[^\s<>\"'`\]|\\]+")
EXAMPLES = re.compile(r"[<>{}*]|example\.com|localhost|127\.0\.0\.1|/acme\b|your-org")


def addresses(text: str) -> set[str]:
    """The addresses in a page, without trailing punctuation or an unmatched bracket."""
    out = set()
    for url in ADDRESS.findall(text):
        url = url.rstrip(".,;:!?*")
        while url.endswith(")") and url.count("(") < url.count(")"):
            url = url[:-1].rstrip(".,;:!?*")
        out.add(url.partition("#")[0])
    return out


def collect(m: dict) -> dict[str, list[str]]:
    """Address -> the files that use it."""
    files = [p for p in (ROOT / "docs").rglob("*.md") if p.relative_to(ROOT).parts[1] != "slides"]
    files += [*(ROOT / "skills").rglob("*.md"), *ROOT.glob("*.md"), *(ROOT / ".github").rglob("*.yml")]
    skip = (m["linear"]["url"], "https://api.linear.app", "https://mcp.linear.app")
    out: dict[str, list[str]] = {}
    for path in sorted(files):
        rel = str(path.relative_to(ROOT))
        text = path.read_text(encoding="utf-8")
        if rel.startswith("docs/"):
            text = model.expand(text, m)
        for url in addresses(text):
            if not url.startswith(skip) and not EXAMPLES.search(url):
                out.setdefault(url, []).append(rel)
    return out


def verdict(error: Exception | None) -> tuple[str, str]:
    if error is None:
        return OK, ""
    if isinstance(error, urllib.error.HTTPError):
        return (BROKEN if error.code in (404, 410) else UNSURE), str(error.code)
    reason = getattr(error, "reason", error)
    if isinstance(reason, socket.gaierror) and reason.errno == socket.EAI_NONAME:
        return BROKEN, "no such host"
    return UNSURE, str(reason)


def visit(url: str) -> tuple[str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; link-check)"})
    try:
        with urllib.request.urlopen(request, timeout=15):
            return verdict(None)
    except (OSError, ValueError) as err:                  # HTTPError and URLError are both OSErrors
        return verdict(err)


def main() -> int:
    links = collect(model.load())
    with ThreadPoolExecutor(12) as pool:
        results = dict(zip(links, pool.map(visit, links)))
    for state, heading in ((BROKEN, "Broken"), (UNSURE, "Couldn't tell")):
        found = [(url, why) for url, (s, why) in results.items() if s == state]
        if found:
            print(f"{heading} ({len(found)}):")
            for url, why in sorted(found):
                print(f"  - {url} ({why}) in {', '.join(links[url])}")
            print()
    broken = sum(s == BROKEN for s, _ in results.values())
    unsure = sum(s == UNSURE for s, _ in results.values())
    print(f"{len(links)} link(s): {len(links) - broken - unsure} work, {broken} broken, {unsure} couldn't be told.")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
