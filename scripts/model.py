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


def decision_days(model: dict) -> dict[str, int]:
    """Kind of BAU -> the working days it may wait in Triage, 0 for "immediately"."""
    out = {}
    for kind, spec in model["bau"].items():
        within = spec["decide_within"]
        days = re.fullmatch(r"(\d+) working days?", within)
        if within != "immediately" and not days:
            raise ValueError(f"docs/model.yml: bau.{kind}.decide_within is {within!r}; "
                             "write `immediately` or a number of working days")
        out[kind] = int(days.group(1)) if days else 0
    return out


PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*(?::\s*([^}]+?))?\s*\}\}")


def expand(text: str, model: dict | None = None) -> str:
    """Fill in a page's placeholders from docs/model.yml.

    {{ linear }}, {{ workspace }}, {{ team }} and {{ view: Name }} come from `linear`, and
    {{ site }}, {{ repo }}, {{ org }}, {{ plugin }} and {{ marketplace }} from `guide`. So the workspace a page links
    to, and where the guide itself lives, are each set in one place. An unknown placeholder
    is an error, which catches a typo.
    """
    model = model or load()
    linear, guide = model["linear"], model["guide"]
    url = linear["url"].rstrip("/")

    def fill(m: re.Match) -> str:
        name, arg = m.group(1), m.group(2)
        if name == "linear" and not arg:
            return url
        if name in ("workspace", "team") and not arg:
            return str(linear[name])
        if name in ("site", "repo") and not arg:
            return guide[name].rstrip("/")
        if name in ("org", "plugin") and not arg:               # the owner, and the repo's own name
            return guide["repo"].rstrip("/").split("/")[-2 if name == "org" else -1]
        if name == "marketplace" and not arg:                  # owner/repo, as `/plugin marketplace add` takes it
            return "/".join(guide["repo"].rstrip("/").split("/")[-2:])
        if name == "view" and arg:
            if arg not in {v["name"] for v in model["workspace"]["views"]}:
                raise ValueError(f"{m.group(0)!r} names a view that isn't in workspace.views")
            view = (linear.get("views") or {}).get(arg)
            return f"{url}/view/{view}" if view else f"{url}/views/issues"
        raise ValueError(f"unknown placeholder {m.group(0)!r}")

    return PLACEHOLDER.sub(fill, text)
