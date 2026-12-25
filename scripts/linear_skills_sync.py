#!/usr/bin/env python3
"""Sync repo skills → Linear Agent Skills (repo is the single source of truth).

The `skills/*/SKILL.md` files are the canonical, git-reviewed definition of how to work
in Linear. This publishes the opted-in ones as team-shared Linear Agent Skills so the
Linear Agent (chat, Slack, loops) runs the same instructions Claude Code does — mirroring
how gen_skill_index.py derives the site catalogue from the same source.

A skill opts in with `linear_skill: true` in its SKILL.md frontmatter. Because a Linear
Agent skill is self-contained markdown that can't reach repo files, any companion
`template*.md` is inlined into the published body.

A published skill is found by the id saved in skills/.linear-skills.json, then by its title in
the team that owns the skills (`linear.skills_team` in docs/model.yml). One that has been moved
to another team is updated where it is, and the script says so.

Requires LINEAR_API_KEY in the environment. Team-shared skills need the API key's user to
hold the team's "Agent skills management" permission.

  python scripts/linear_skills_sync.py            # upsert opted-in skills into Linear
  python scripts/linear_skills_sync.py --dry-run  # print the generated bodies, no calls
  python scripts/linear_skills_sync.py --check     # diff against live Linear, exit 1 on drift
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys

import linear_api
import model
from linear_api import LinearError

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
MAP_FILE = SKILLS_DIR / ".linear-skills.json"
MODEL = model.load()
GUIDE_BASE = MODEL["guide"]["site"].rstrip("/")
# The team the skills belong to in Linear, set by `linear.skills_team` in docs/model.yml.
TEAM_KEY = os.environ.get("LINEAR_TEAM") or MODEL["linear"].get("skills_team") or MODEL["linear"]["team"]

FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
DOC_MARKER = re.compile(r"^<!--\s*doc:\s*(?P<doc>\S+)\s*-->\s*$\n?", re.MULTILINE)
LEADING_H1 = re.compile(r"\A\s*#\s+\S.*\n")
# Links to repo files Linear can't reach: a companion template, or another skill.
TEMPLATE_LINK = re.compile(r"\[([^\]]+)\]\((?:template[^)]*\.md|\.\./[^)]*)\)")


def field(block: str, key: str) -> str:
    m = re.search(rf"^{key}:\s*(.+?)\s*$", block, re.MULTILINE)
    return m.group(1).strip().strip('"').strip("'") if m else ""


def guide_link(doc: str) -> str:
    """Map a `doc: initiatives.md` / `issues/index.md` marker to its published URL."""
    if not doc:
        return ""
    path = doc[:-len("index.md")] if doc.endswith("index.md") else doc[:-len(".md")] + "/"
    return f"{GUIDE_BASE}/{path.lstrip('/')}"


def parse_skill(skill_md: pathlib.Path) -> dict:
    text = skill_md.read_text(encoding="utf-8")
    fm = FRONTMATTER.search(text)
    block = fm.group(1) if fm else ""
    doc = DOC_MARKER.search(text)
    return {
        "name": field(block, "name") or skill_md.parent.name,
        "description": field(block, "description"),
        "opt_in": field(block, "linear_skill").lower() == "true",
        "doc": doc.group("doc") if doc else "",
        "dir": skill_md.parent,
        "text": text,
    }


def build_body(skill: dict) -> str:
    """Render the Linear Agent skill body from a repo SKILL.md."""
    body = FRONTMATTER.sub("", skill["text"], count=1)
    body = DOC_MARKER.sub("", body)
    body = LEADING_H1.sub("", body, count=1)          # title is a native Linear field
    body = TEMPLATE_LINK.sub(r"\1", body)             # drop links to files Linear can't see
    body = body.strip()

    summary = skill["description"].replace("*", r"\*")   # or Linear reads two labels like bau/* as italics
    parts = [f"_{summary}_", "", body]

    templates = sorted(skill["dir"].glob("template*.md"))
    for tpl in templates:
        parts += [
            "",
            "---",
            "",
            f"## Template ({tpl.name})",
            "",
            "Copy this into the Linear description body; set every native field on the "
            "artefact itself, not in the text.",
            "",
            "```markdown",
            tpl.read_text(encoding="utf-8").strip(),
            "```",
        ]

    url = guide_link(skill["doc"])
    if url:
        parts += ["", "---", "", f"Reference: [{skill['name']} guide]({url})"]

    return "\n".join(parts).strip() + "\n"


# --- Linear API ---------------------------------------------------------------

Q_TEAM = "query($k: String!) { teams(filter: { key: { eq: $k } }) { nodes { id key name } } }"
Q_SKILLS = """query($after: String) { agentSkills(first: 100, after: $after) {
  nodes { id title body teamId slugId shared } pageInfo { hasNextPage endCursor } } }"""
CREATE = """mutation($input: AgentSkillCreateInput!) {
  agentSkillCreate(input: $input) { success agentSkill { id slugId title } } }"""
UPDATE = """mutation($id: String!, $input: AgentSkillUpdateInput!) {
  agentSkillUpdate(id: $id, input: $input) { success agentSkill { id slugId title } } }"""


def team_id(api: linear_api.Client, key: str) -> str:
    nodes = api.gql(Q_TEAM, {"k": key})["teams"]["nodes"]
    if not nodes:
        raise LinearError(f"there is no team with the key {key} (linear.skills_team in docs/model.yml)")
    return nodes[0]["id"]


def match(names: list[str], published: list[dict], saved: dict, tid: str) -> dict[str, dict]:
    """Skill name -> its copy in Linear: by the saved id first, then by title within the team."""
    by_id = {n["id"]: n for n in published}
    by_title = {n["title"]: n for n in published if n["teamId"] == tid}
    out = {}
    for name in names:
        found = by_id.get((saved.get(name) or {}).get("id")) or by_title.get(name)
        if found:
            out[name] = found
    return out


def change(api: linear_api.Client, name: str, q: str, variables: dict) -> dict:
    result = api.gql(q, variables)[name]
    if not result.get("success"):
        raise LinearError(f"Linear did not carry out {name}")
    return result["agentSkill"]


def main(argv: list[str] | None = None, api: linear_api.Client | None = None, map_file: pathlib.Path = MAP_FILE) -> int:
    argv = sys.argv[1:] if argv is None else argv
    skills = [parse_skill(p) for p in sorted(SKILLS_DIR.glob("*/SKILL.md"))]
    opted = [s for s in skills if s["opt_in"]]
    if not opted:
        print("No skills opted in (add `linear_skill: true` to a SKILL.md frontmatter).")
        return 0
    print(f"{len(opted)} skill(s) opted in: {', '.join(s['name'] for s in opted)}")

    if "--dry-run" in argv:
        for s in opted:
            print(f"\n{'='*72}\n# {s['name']}\n{'='*72}\n{build_body(s)}")
        return 0

    api = api or linear_api.Client()
    saved = json.loads(map_file.read_text(encoding="utf-8")) if map_file.exists() else {}
    try:
        tid = team_id(api, TEAM_KEY)
        live = match([s["name"] for s in opted], api.pages(Q_SKILLS, "agentSkills"), saved, tid)
        elsewhere = [name for name, n in live.items() if n["teamId"] != tid]
        for name in elsewhere:
            print(f"  ! {name} isn't in the team {TEAM_KEY}. It stays where it is; move it in Linear, "
                  "or change linear.skills_team in docs/model.yml.")
        if "--check" in argv:
            return check(opted, live)
        for s in opted:
            name, body = s["name"], build_body(s)
            if name in live:
                got = change(api, "agentSkillUpdate", UPDATE, {"id": live[name]["id"], "input": {"title": name, "body": body}})
                print(f"  ↻ updated {name} ({got['slugId']})")
            else:
                got = change(api, "agentSkillCreate", CREATE, {"input": {"title": name, "body": body, "teamId": tid}})
                print(f"  ✦ created {name} ({got['slugId']})")
            saved[name] = {"id": got["id"], "slugId": got["slugId"]}
            # Saved after each one, so a run that stops half-way doesn't lose what it published.
            map_file.write_text(json.dumps(saved, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except LinearError as err:
        print(f"Linear: {err}", file=sys.stderr)
        return 2
    print(f"Wrote {map_file.name} ({len(saved)} skill(s)).")
    return 0


def plain(body: str) -> str:
    """A body without the Markdown that Linear rewrites when it stores one.

    Linear swaps bullet and italic marks, escapes characters, re-spaces tables and wraps links in
    angle brackets. The `*` in a label such as `bau/*` stays, because losing one changes the text.
    """
    text = body.replace("\\", "")
    text = re.sub(r"^\s*\|[\s|:-]+\|\s*$", "", text, flags=re.M)      # the rule under a table's heading
    text = re.sub(r"\]\(<([^>]*)>\)", r"](\1)", text)
    text = re.sub(r"(?<!/)\*|_", "", text)
    text = re.sub(r"^\s*- ", "", text, flags=re.M)
    return " ".join(text.split())


def check(opted: list[dict], live: dict[str, dict]) -> int:
    drift = []
    for s in opted:
        if s["name"] not in live:
            drift.append(f"  ✗ {s['name']}: not published to Linear yet")
        elif plain(build_body(s)) != plain(live[s["name"]].get("body") or ""):
            drift.append(f"  ✗ {s['name']}: Linear body differs from repo (run `task linear:skills`)")
    if drift:
        print("Drift:")
        print("\n".join(drift))
        return 1
    print(f"In sync: {len(opted)} skill(s) match Linear.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
