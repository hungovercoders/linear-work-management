#!/usr/bin/env python3
"""Check that the guide and the skills agree with docs/model.yml.

The model file is the one source of the operating model's facts. This fails when prose
states a label the model doesn't have, or when a page that should carry a model value
(a state, a label, a deadline, a threshold) no longer does.

    task model:check      # or: python scripts/check_model.py
"""
import datetime
import json
import re
import sys

import yaml

import model

ROOT = model.ROOT
NUMBER = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}
LABEL_TOKEN = re.compile(r"\b(type|bau|spend)/([a-z][a-z-]*)")


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def workspace_links(m: dict) -> list[str]:
    """Pages that name the workspace outright, or use a placeholder the build can't fill."""
    out, address = [], m["linear"]["url"].split("://", 1)[-1]
    for path in sorted((ROOT / "docs").rglob("*.md")):
        rel = path.relative_to(ROOT)
        if rel.parts[1] == "slides" or path.name.startswith("llms"):
            continue
        page = path.read_text(encoding="utf-8")
        if address in page:
            out.append(f"{rel}: writes {address} outright; use {{{{ linear }}}} so it follows docs/model.yml")
        try:
            model.expand(page, m)
        except ValueError as err:
            out.append(f"{rel}: {err}")
    names = {v["name"] for v in m["workspace"]["views"]}
    for name in m["linear"].get("views") or {}:
        if name not in names:
            out.append(f"docs/model.yml: linear.views names {name!r}, which is not one of workspace.views")
    return out


def main() -> int:
    m = model.load()
    problems: list[str] = []

    problems += workspace_links(m)
    problems += __import__("adopt").stale(m)                # mkdocs.yml, the plugin files and the skills

    def need(rel: str, needle: str, what: str) -> None:
        if needle not in model.expand(text(rel), m).replace("`", "") if rel.startswith("docs/") and rel.endswith(".md") else needle not in text(rel).replace("`", ""):
            problems.append(f"{rel}: missing {what} ({needle!r})")

    # 1. No prose names a label the model doesn't have.
    labels = model.expected_labels(m)
    prose = [p for p in (ROOT / "docs").rglob("*.md")] + [p for p in (ROOT / "skills").rglob("*.md")]
    prose.append(ROOT / "README.md")
    for path in prose:
        for group, value in LABEL_TOKEN.findall(path.read_text(encoding="utf-8")):
            if labels[group] is not None and value not in labels[group]:
                problems.append(f"{path.relative_to(ROOT)}: `{group}/{value}` is not in the model")

    # 2. Every label value is listed where the guide defines it.
    for group in ("type", "bau", "spend"):
        for value in sorted(labels[group]):
            need("docs/teams.md", value, f"{group}/ value")
    for value in sorted(labels["bau"]):
        need("docs/issues/triage.md", value, "bau/ value")
    for value in sorted(labels["type"]):
        need("docs/issues/project-work.md", value, "type/ value")

    # 3. Every state is on the states page.
    for kind, states in m["states"].items():
        for state in states:
            need("docs/teams.md", state, f"{kind} state")

    # 4. The five rules head the rules page.
    for number, rule in m["rules"].items():
        need("docs/hard-rules.md", f"## {number}. {rule.rstrip('.')}".replace("bau/*", "bau/*"), f"rule {number}")

    # 5. Thresholds and deadlines.
    for state, days in m["doctor"]["languishing_days"].items():
        need("docs/flow.md", f"| {state} | {days} days |", "languishing threshold")
    stale = m["doctor"]["stale_update_days"]
    need("docs/communications.md", f"{stale['project']} days", "stale project threshold")
    need("docs/communications.md", f"none for {stale['initiative']}", "stale initiative threshold")
    for priority, days in m["bau"]["vulnerability"]["sla_days_by_priority"].items():
        need("docs/issues/triage.md", str(days), f"vulnerability SLA ({priority})")
        need("docs/team-setup.md", f"{priority} | {days} days", f"vulnerability SLA rule ({priority})")
    for kind in m["sla_required"]:
        need("docs/team-setup.md", f"bau/{kind}", f"SLA rule for {kind}")

    # 6. The template team, the shape of issues, and what's fixed.
    for field in m["team"]["settings"]:
        if field not in __import__("linear_team").SETTING_CHECK:
            problems.append(f"docs/model.yml: team.settings.{field} has no check in scripts/linear_team.py")
    for kind, bau in m["bau"].items():
        name = bau.get("template", {}).get("description", "template-action")
        if not (ROOT / "skills" / "linear-issue" / f"{name}.md").exists():
            problems.append(f"docs/model.yml: bau.{kind}.template.description names {name}, "
                            f"and skills/linear-issue/{name}.md doesn't exist")
    # The lists people and agents read name every skill and every task.
    listed = (ROOT / "skills" / "README.md").read_text(encoding="utf-8")
    for skill in sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")):
        if f"`{skill}`" not in listed:
            problems.append(f"skills/README.md: the table doesn't list {skill}")
    claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    for task in yaml.safe_load((ROOT / "Taskfile.yml").read_text(encoding="utf-8"))["tasks"]:
        if not re.search(rf"^task {re.escape(task)}\s", claude, re.M):
            problems.append(f"CLAUDE.md: the task list doesn't name `task {task}`")
    key = m["team"]["template"]["key"]
    need("docs/team-setup.md", f"({key})", "the template team's key")
    need("docs/team-setup.md", "task team:new", "the command that creates a team")
    size = m["team"]["size"]
    squad = f"{NUMBER[size['min']]} to {NUMBER[size['max']]}"
    need("docs/team-rhythm.md", squad.capitalize() + " people", "the squad size")
    need("docs/whats-fixed.md", squad.capitalize() + " people", "the squad size")
    need("docs/glossary.md", f"A team of {squad}", "the squad size")
    need("skills/linear-team-setup/SKILL.md", f"A team of {squad}", "the squad size")
    need("docs/issues/index.md", "closes by itself when its last sub-issue is done", "the parent-closes default")
    need("docs/agents.md", f"no more than {NUMBER[m['agents']['delegated_at_once']]} sub-issues out", "the delegation limit")
    for kind, items in m["standing"].items():
        for item in items:
            need("docs/whats-fixed.md", item[0].upper() + item[1:], f"{kind} item")

    # 6b. Every shared view is named on the page that explains it.
    for view in m["workspace"]["views"]:
        page = "docs/flow.md" if view["name"].startswith("Waiting in") else "docs/dashboards.md"
        need(page, view["name"], "shared view")
    need("docs/setup.md", "task workspace:setup", "the command that sets the workspace up")
    try:
        __import__("linear_workspace").check_spec(m)
    except Exception as err:                                  # the script's own check of the section
        problems.append(str(err))

    # 7. The dated Linear page carries the date and the owner's recheck period.
    checked, recheck = m["guide"]["linear_checked"], m["guide"]["recheck_after_days"]
    need("docs/linear-now.md", f"{checked.day} {checked:%B %Y}", "the date Linear was last checked")
    for rel in ("docs/linear-now.md", "docs/whats-fixed.md"):
        need(rel, f"more than {recheck} days old", "the recheck period")
    age = (datetime.date.today() - checked).days
    if age > recheck:
        print(f"Warning: Linear's features were last checked {age} days ago "
              f"(docs/linear-now.md). Recheck, then move guide.linear_checked.\n")
    need("docs/raise.md", f"more than {m['guide']['review_after_days']} days old", "the review period")
    need("docs/raise.md", f"({key})", "the template team's key")
    need("skills/linear-guide-feedback/SKILL.md", f"({key})", "the template team's key")
    version = json.loads(text(".claude-plugin/plugin.json"))["version"]
    need("docs/changelog.md", f"## {version},", "an entry for the current version")
    age = (datetime.date.today() - m["guide"]["practices_reviewed"]).days
    if age > m["guide"]["review_after_days"]:
        print(f"Warning: the practices were last reviewed {age} days ago. "
              f"Review them, then move guide.practices_reviewed.\n")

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
