#!/usr/bin/env python3
"""Load the operating model (docs/model.yml), the one source of its facts."""
import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL_FILE = ROOT / "docs" / "model.yml"


def load() -> dict:
    try:
        return with_own_labels(yaml.safe_load(MODEL_FILE.read_text(encoding="utf-8")))
    except ValueError as err:
        raise SystemExit(str(err)) from err


def with_own_labels(model: dict) -> dict:
    """The model with an organisation's own label groups added to the shared ones."""
    for group, spec in (model.get("own_labels") or {}).items():
        where = f"docs/model.yml: own_labels.{group}"
        if group.lower() in {g.lower() for g in model["labels"]}:
            raise ValueError(f"{where} has the name of a group under labels; choose another name")
        values, kinds = spec.get("values"), spec.get("applies_to", ["issues"])
        if not (values == "open" or (isinstance(values, list) and values)):
            raise ValueError(f"{where} needs values: a list, or `open`")
        if not spec.get("goes_on"):                       # not `on`, which YAML reads as true
            raise ValueError(f"{where} needs goes_on, which says what the label is for")
        if not isinstance(kinds, list) or not kinds or set(kinds) - {"issues", "projects"}:
            raise ValueError(f"{where}.applies_to can only list issues and projects")
        model["labels"][group] = {**spec, "applies_to": kinds}
        if "projects" in kinds:
            model["workspace"]["project_labels"].append(group)
    return model


def on_issues(spec: dict) -> bool:
    """Whether a label group exists as issue labels. Every shared one does."""
    return "issues" in spec.get("applies_to", ["issues"])


def expected_labels(model: dict) -> dict:
    """Group of issue labels -> set of values, or None for an open group."""
    out = {}
    for group, spec in model["labels"].items():
        if not on_issues(spec):
            continue
        values = spec["values"]
        out[group] = None if values == "open" else set(values)
    return out


def products(model: dict) -> list[str]:
    """The products the guide names: the whole list if it's closed, or the examples if it's open."""
    spec = model["labels"]["product"]
    return [str(p) for p in ((spec.get("examples") or []) if spec["values"] == "open" else spec["values"])]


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


def listed(spec: dict) -> str:
    """A label group's values as the States and labels table shows them."""
    return "one value for each, added as needed" if spec["values"] == "open" else " · ".join(f"`{v}`" for v in spec["values"])


PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*(?::\s*([^}]+?))?\s*\}\}")


def expand(text: str, model: dict | None = None) -> str:
    """Fill in a page's placeholders from docs/model.yml.

    {{ linear }}, {{ workspace }}, {{ team }} and {{ view: Name }} come from `linear`, and
    {{ site }}, {{ repo }}, {{ org }}, {{ plugin }} and {{ marketplace }} from `guide`.
    {{ products }} is the list of product labels, and {{ own_labels }} the table rows for an
    organisation's own label groups. So the workspace a page links to, and where
    the guide itself lives, are each set in one place. An unknown placeholder is an error,
    which catches a typo.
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
        if name == "products" and not arg:
            names, more = [f"`{p}`" for p in products(model)], model["labels"]["product"]["values"] == "open"
            return " · ".join(names + ["…"] * more) if names else "one for each product"
        if name == "own_labels" and not arg:
            return "\n".join(f"| `{group}/*` | {listed(spec)} | {spec['goes_on']} |" for group, spec in
                             ((g, model["labels"][g]) for g in model.get("own_labels") or {}))
        if name == "view" and arg:
            if arg not in {v["name"] for v in model["workspace"]["views"]}:
                raise ValueError(f"{m.group(0)!r} names a view that isn't in workspace.views")
            view = (linear.get("views") or {}).get(arg)
            return f"{url}/view/{view}" if view else f"{url}/views/issues"
        raise ValueError(f"unknown placeholder {m.group(0)!r}")

    return PLACEHOLDER.sub(fill, text)
