#!/usr/bin/env python3
"""Load the operating model (docs/model.yml), the one source of its facts."""
import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL_FILE = ROOT / "docs" / "model.yml"


def load() -> dict:
    return yaml.safe_load(MODEL_FILE.read_text(encoding="utf-8"))


def expected_labels(model: dict) -> dict:
    """Label group -> set of values, or None for an open group."""
    out = {}
    for group, spec in model["labels"].items():
        values = spec["values"]
        out[group] = None if values == "open" else set(values)
    return out


PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*(?::\s*([^}]+?))?\s*\}\}")


def expand(text: str, model: dict | None = None) -> str:
    """Fill in a page's {{ linear }}, {{ workspace }}, {{ team }} and {{ view: Name }}.

    The values are under `linear` in docs/model.yml, so the workspace a guide page links
    to is set in one place. An unknown placeholder is an error, which catches a typo.
    """
    linear = (model or load())["linear"]
    url = linear["url"].rstrip("/")

    def fill(m: re.Match) -> str:
        name, arg = m.group(1), m.group(2)
        if name == "linear" and not arg:
            return url
        if name in ("workspace", "team") and not arg:
            return str(linear[name])
        if name == "view" and arg:
            view = (linear.get("views") or {}).get(arg)
            return f"{url}/view/{view}" if view else f"{url}/views/issues"
        raise ValueError(f"unknown placeholder {m.group(0)!r}")

    return PLACEHOLDER.sub(fill, text)
