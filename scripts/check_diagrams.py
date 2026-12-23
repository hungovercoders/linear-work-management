#!/usr/bin/env python3
"""Check that every diagram's committed SVG was made from the source beside it.

Diagrams are written in docs/diagrams/*.d2 and rendered to committed SVGs by `task diagrams`,
so the site build needs no d2. That leaves two ways to go wrong: a source with no SVG, and an
SVG that shows an older source. `task diagrams` therefore records a hash of each source, with
the shared classes it imports, in docs/diagrams/.rendered.json. This compares them, and needs
no d2 either.

    task diagrams:check                             # or: python scripts/check_diagrams.py
    python scripts/check_diagrams.py --record       # what `task diagrams` runs after rendering
"""
import hashlib
import json
import sys
from pathlib import Path

DIAGRAMS = Path(__file__).resolve().parent.parent / "docs" / "diagrams"
RECORD = ".rendered.json"


def hashes(folder: Path) -> dict[str, str]:
    """Diagram name -> a hash of its source and everything the sources share."""
    shared = b"".join(p.read_bytes() for p in sorted((folder / "shared").glob("*.d2")))
    return {p.stem: hashlib.sha256(p.read_bytes() + shared).hexdigest()[:16] for p in sorted(folder.glob("*.d2"))}


def problems(folder: Path) -> list[str]:
    now = hashes(folder)
    rendered = {p.stem for p in folder.glob("*.svg")}
    record = folder / RECORD
    then = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    out = [f"{name}.d2 has no {name}.svg; run `task diagrams` and commit both" for name in now if name not in rendered]
    out += [f"{name}.svg shows an older {name}.d2; run `task diagrams` and commit both, with {RECORD}"
            for name in now if name in rendered and then.get(name) != now[name]]
    return out + [f"{name}.svg has no {name}.d2; delete the SVG" for name in sorted(rendered - set(now))]


def main(argv: list[str] | None = None, folder: Path = DIAGRAMS) -> int:
    if "--record" in (sys.argv[1:] if argv is None else argv):
        (folder / RECORD).write_text(json.dumps(hashes(folder), indent=2) + "\n", encoding="utf-8")
    found = problems(folder)
    for problem in found:
        print(f"  ✗ {problem}")
    if found:
        print(f"\n{len(found)} diagram problem(s).")
        return 1
    print(f"Diagrams: {len(hashes(folder))} source(s), each with an SVG made from it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
