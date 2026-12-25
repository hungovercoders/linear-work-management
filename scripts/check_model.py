#!/usr/bin/env python3
"""Check that the guide and the skills agree with docs/model.yml.

The model file is the one source of the operating model's facts. This fails when prose
states a label the model doesn't have, or when a page that should carry a model value
(a state, a label, a deadline, a threshold) no longer does.

Each check is a small function that takes the model and returns its problems. To add one,
write it and put it in CHECKS. scripts/test_build.py breaks a page and expects a problem.

    task model:check      # or: python scripts/check_model.py
"""
import contextlib
import datetime
import json
import re
import sys

import yaml

import adopt
import linear_team
import linear_workspace
import model

ROOT = model.ROOT
NUMBER = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}
LABEL_TOKEN = re.compile(r"\b(type|bau|spend)/([a-z][a-z-]*)")
# The names Linear's own MCP server has used for its tools, old and new. They change, so a
# skill says what to do and lets the agent find the tool.
TOOL_NAME = re.compile(r"\b(?:(?:save|list|get|create|update|delete|search|extract|prepare)_[a-z]+(?:_[a-z]+)*"
                       r"|(?:Save|List|Create|Update|Delete|Retrieve|Search|Describe|Bulk)[A-Z][A-Za-z]+)\b")


def page(rel: str, m: dict) -> str:
    """A file as its reader sees it: placeholders filled in and code marks left out."""
    text = (ROOT / rel).read_text(encoding="utf-8")
    if rel.startswith("docs/") and rel.endswith(".md"):
        with contextlib.suppress(ValueError):            # workspace_links reports a bad placeholder
            text = model.expand(text, m)
    return text.replace("`", "")


def missing(m: dict, rel: str, needle: str, what: str) -> list[str]:
    """A problem if the page doesn't say `needle`."""
    return [] if needle in page(rel, m) else [f"{rel}: missing {what} ({needle!r})"]


def guide_pages() -> list:
    """Every hand-written page: not the built slides or the plain-text copies."""
    return [p for p in sorted((ROOT / "docs").rglob("*.md")) if p.relative_to(ROOT).parts[1] != "slides"]


def skill_files() -> list:
    return sorted((ROOT / "skills").rglob("*.md"))


def workspace_links(m: dict) -> list[str]:
    """Pages that name the workspace outright, or use a placeholder the build can't fill."""
    out, address = [], m["linear"]["url"].split("://", 1)[-1]
    for path in guide_pages():
        rel, text = path.relative_to(ROOT), path.read_text(encoding="utf-8")
        if address in text:
            out.append(f"{rel}: writes {address} outright; use {{{{ linear }}}} so it follows docs/model.yml")
        try:
            model.expand(text, m)
        except ValueError as err:
            out.append(f"{rel}: {err}")
    names = {v["name"] for v in m["workspace"]["views"]}
    return out + [f"docs/model.yml: linear.views names {name!r}, which is not one of workspace.views"
                  for name in m["linear"].get("views") or {} if name not in names]


def stamped_files(m: dict) -> list[str]:
    """mkdocs.yml, the plugin files and the skills, which can't read the model."""
    return adopt.stale(m)


def label_names(m: dict) -> list[str]:
    """No prose names a label the model doesn't have."""
    out, labels = [], model.expected_labels(m)
    for path in [*guide_pages(), *skill_files(), ROOT / "README.md"]:
        for group, value in LABEL_TOKEN.findall(path.read_text(encoding="utf-8")):
            if labels[group] is not None and value not in labels[group]:
                out.append(f"{path.relative_to(ROOT)}: `{group}/{value}` is not in the model")
    return out


def labels_and_states_listed(m: dict) -> list[str]:
    """Every label value and state is on the pages that define it."""
    out, labels = [], model.expected_labels(m)
    for group in ("type", "bau", "spend"):
        for value in sorted(labels[group]):
            out += missing(m, "docs/teams.md", value, f"{group}/ value")
    for value in sorted(labels["bau"]):
        out += missing(m, "docs/issues/triage.md", value, "bau/ value")
    for value in sorted(labels["type"]):
        out += missing(m, "docs/issues/project-work.md", value, "type/ value")
    for kind, states in m["states"].items():
        for state in states:
            out += missing(m, "docs/teams.md", state, f"{kind} state")
    return out


def rules_page(m: dict) -> list[str]:
    """The five rules head the rules page."""
    return [p for number, rule in m["rules"].items()
            for p in missing(m, "docs/hard-rules.md", f"## {number}. {rule.rstrip('.')}", f"rule {number}")]


def doctor_thresholds(m: dict) -> list[str]:
    out, stale = [], m["doctor"]["stale_update_days"]
    for state, days in m["doctor"]["languishing_days"].items():
        out += missing(m, "docs/flow.md", f"| {state} | {days} days |", "languishing threshold")
    out += missing(m, "docs/communications.md", f"{stale['project']} days", "stale project threshold")
    out += missing(m, "docs/communications.md", f"none for {stale['initiative']}", "stale initiative threshold")
    hours = m["doctor"]["triage_immediately_hours"]
    return out + missing(m, "docs/issues/triage.md", "after an hour" if hours == 1 else f"after {hours} hours",
                         "how long an incident may wait before the doctor reports it")


def triage_times(m: dict) -> list[str]:
    """Each kind of BAU sits beside its own decision time."""
    try:
        model.decision_days(m)
    except ValueError as err:
        return [str(err)]
    rows = [line.lower() for line in page("docs/issues/triage.md", m).splitlines() if line.startswith("|")]
    rest = next((row for row in rows if "everything else" in row), "")      # the last row covers what isn't named
    return [f"docs/issues/triage.md: bau/{kind} should be decided {spec['decide_within']!r}"
            for kind, spec in m["bau"].items()
            if spec["decide_within"] not in next((row for row in rows if kind in row), rest)]


def fix_deadlines(m: dict) -> list[str]:
    """Each priority sits beside its own deadline, on both pages that give them."""
    out, deadlines = [], m["bau"]["vulnerability"]["sla_days_by_priority"]
    guide, setup = page("docs/issues/triage.md", m), "docs/team-setup.md"
    for priority, days in deadlines.items():
        if not re.search(rf"\b{priority} (?:in |within |\| ){days}\b", guide):
            out.append(f"docs/issues/triage.md: missing the vulnerability deadline for {priority} ({days} days)")
        out += missing(m, setup, f"{priority} | {days} days", f"vulnerability SLA rule ({priority})")
    for kind in m["sla_required"]:
        out += missing(m, setup, f"bau/{kind}", f"SLA rule for {kind}")
    return out


def team_setup(m: dict) -> list[str]:
    """The template team: its settings are checked, its templates exist, its pages name it."""
    out = [f"docs/model.yml: team.settings.{field} has no check in scripts/linear_team.py"
           for field in m["team"]["settings"] if field not in linear_team.SETTING_CHECK]
    for kind, bau in m["bau"].items():
        name = bau.get("template", {}).get("description", "template-action")
        if not (ROOT / "skills" / "linear-issue" / f"{name}.md").exists():
            out.append(f"docs/model.yml: bau.{kind}.template.description names {name}, "
                       f"and skills/linear-issue/{name}.md doesn't exist")
    key = f"({m['team']['template']['key']})"
    for rel in ("docs/team-setup.md", "docs/raise.md", "skills/linear-guide-feedback/SKILL.md"):
        out += missing(m, rel, key, "the template team's key")
    return out + missing(m, "docs/team-setup.md", "task team:new", "the command that creates a team")


def team_shape(m: dict) -> list[str]:
    size = m["team"]["size"]
    squad = f"{NUMBER[size['min']]} to {NUMBER[size['max']]}"
    out = []
    for rel in ("docs/team-rhythm.md", "docs/whats-fixed.md"):
        out += missing(m, rel, squad.capitalize() + " people", "the squad size")
    for rel in ("docs/glossary.md", "skills/linear-team-setup/SKILL.md"):
        out += missing(m, rel, f"A team of {squad}", "the squad size")
    out += missing(m, "docs/issues/index.md", "closes by itself when its last sub-issue is done", "the parent-closes default")
    return out + missing(m, "docs/agents.md", f"no more than {NUMBER[m['agents']['delegated_at_once']]} sub-issues out",
                         "the delegation limit")


def whats_fixed(m: dict) -> list[str]:
    return [p for kind, items in m["standing"].items() for item in items
            for p in missing(m, "docs/whats-fixed.md", item[0].upper() + item[1:], f"{kind} item")]


def lists_are_whole(m: dict) -> list[str]:
    """The lists people and agents read name every skill and every task."""
    listed, claude = (ROOT / "skills/README.md").read_text(encoding="utf-8"), (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    out = [f"skills/README.md: the table doesn't list {p.parent.name}"
           for p in sorted((ROOT / "skills").glob("*/SKILL.md")) if f"| `{p.parent.name}` |" not in listed]
    fit = (ROOT / "docs/skills/how-they-fit.md").read_text(encoding="utf-8")
    out += [f"docs/skills/how-they-fit.md: doesn't explain {p.parent.name}"
            for p in sorted((ROOT / "skills").glob("*/SKILL.md")) if f"\n`{p.parent.name}`\n" not in fit]
    tasks = yaml.safe_load((ROOT / "Taskfile.yml").read_text(encoding="utf-8"))["tasks"]
    return out + [f"CLAUDE.md: the task list doesn't name `task {task}`" for task in tasks
                  if not re.search(rf"^task {re.escape(task)}\s", claude, re.M)]


def shared_views(m: dict) -> list[str]:
    """Every shared view is named on the page that explains it."""
    out = missing(m, "docs/setup.md", "task workspace:setup", "the command that sets the workspace up")
    for view in m["workspace"]["views"]:
        rel = "docs/flow.md" if view["name"].startswith("Waiting in") else "docs/dashboards.md"
        out += missing(m, rel, view["name"], "shared view")
    try:
        linear_workspace.check_spec(m)
    except (linear_team.LinearError, ValueError, KeyError) as err:      # the script's own check of the section
        out.append(f"docs/model.yml: workspace: {err}")
    return out


def dates_and_version(m: dict) -> list[str]:
    """The dated Linear page, the review periods and the changelog."""
    checked, recheck = m["guide"]["linear_checked"], m["guide"]["recheck_after_days"]
    out = missing(m, "docs/linear-now.md", f"{checked.day} {checked:%B %Y}", "the date Linear was last checked")
    for rel in ("docs/linear-now.md", "docs/whats-fixed.md"):
        out += missing(m, rel, f"more than {recheck} days old", "the recheck period")
    out += missing(m, "docs/raise.md", f"more than {m['guide']['review_after_days']} days old", "the review period")
    version = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
    return out + missing(m, "docs/changelog.md", f"## {version},", "an entry for the current version")


def no_tool_names(m: dict) -> list[str]:
    """Skills say what to do in Linear, and don't name its MCP server's tools."""
    return [f"{path.relative_to(ROOT)}: names the tool `{name}`; say what to do instead, because Linear renames its tools"
            for path in skill_files() for name in sorted(set(TOOL_NAME.findall(path.read_text(encoding="utf-8"))))]


CHECKS = [workspace_links, stamped_files, label_names, labels_and_states_listed, rules_page, doctor_thresholds,
          triage_times, fix_deadlines, team_setup, team_shape, whats_fixed, lists_are_whole, shared_views,
          dates_and_version, no_tool_names]


def overdue(m: dict, today: datetime.date) -> list[str]:
    """Reviews that are due. A warning, so that a date passing never fails an unrelated change."""
    guide, out = m["guide"], []
    age = (today - guide["linear_checked"]).days
    if age > guide["recheck_after_days"]:
        out.append(f"Linear's features were last checked {age} days ago (docs/linear-now.md). "
                   "Recheck, then move guide.linear_checked.")
    age = (today - guide["practices_reviewed"]).days
    if age > guide["review_after_days"]:
        out.append(f"the practices were last reviewed {age} days ago. Review them, then move guide.practices_reviewed.")
    return out


def unknown_products(m: dict) -> list[str]:
    """Pages that use a product label the model doesn't list, such as one from the copy this came from.

    A warning, so that a new copy can publish before it has written a worked example of its own.
    """
    known, out = {p.lower() for p in model.products(m)}, []
    for path in guide_pages() + skill_files():
        used = set(re.findall(r"(?<![\w/.-])product/([A-Za-z0-9][\w-]*)", path.read_text(encoding="utf-8")))
        out += [f"{path.relative_to(ROOT)} uses the label product/{p}, which isn't one of your products. Replace the "
                "example with one of yours, or add the product under labels.product in docs/model.yml."
                for p in sorted(used) if p.lower() not in known]
    return out


def main() -> int:
    m = model.load()
    for warning in overdue(m, datetime.date.today()) + unknown_products(m):
        print(f"Warning: {warning}\n")
    problems = [f"{p}  [{check.__name__}]" for check in CHECKS for p in check(m)]
    if problems:
        print("Model check: the guide or skills disagree with docs/model.yml.\n")
        for p in problems:
            print(f"  ✗ {p}")
        print(f"\n{len(problems)} problem(s).")
        return 1
    print("Model check: the guide and skills agree with docs/model.yml.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
