#!/usr/bin/env python3
"""Stakeholder deck — generate Marp slides from live Linear state.

Emits a Marp-flavoured markdown deck to stdout: a portfolio slide, one slide per
initiative (KRs, health from its latest update, owner, target date), and a drill-down
slide per initiative listing its projects (status, lead, dates, latest health).

Requires LINEAR_API_KEY. Render with Marp (or read as plain markdown):
    task deck > deck.md && npx @marp-team/marp-cli deck.md -o deck.html
"""
import sys

import linear_api
from linear_api import LinearError

HEALTH = {"onTrack": "🟢 on track", "atRisk": "🟡 at risk", "offTrack": "🔴 off track"}


# Two passes: the nested initiative→project fan-out trips Linear's complexity cap.
Q_INITIATIVES = """query($after: String) { initiatives(first: 50, after: $after) {
  nodes { id name status targetDate description content url owner { displayName }
          updates: initiativeUpdates(first: 1) { nodes { health createdAt } } }
  pageInfo { hasNextPage endCursor } } }"""
Q_PROJECTS = """query($id: String!, $after: String) { initiative(id: $id) { projects(first: 50, after: $after) {
  nodes { name url startDate targetDate status { name } lead { displayName }
          updates: projectUpdates(first: 1) { nodes { health createdAt } } }
  pageInfo { hasNextPage endCursor } } } }"""


def latest_health(update_nodes: list[dict]) -> str:
    if not update_nodes:
        return "⚪ no update posted"
    upd = update_nodes[0]
    when = upd["createdAt"][:10]
    return f"{HEALTH.get(upd['health'], upd['health'])} ({when})"


def main(api: linear_api.Client | None = None) -> int:
    api = api or linear_api.Client()
    try:
        data = api.pages(Q_INITIATIVES, "initiatives")
        for ini in data:
            ini["projects"] = api.pages(Q_PROJECTS, "initiative.projects", {"id": ini["id"]})
    except LinearError as err:
        print(f"Linear: {err}", file=sys.stderr)
        return 2

    print("---\nmarp: true\npaginate: true\n---\n")
    print("# Portfolio review\n")
    if not data:
        print("_No initiatives in the workspace yet._")
        return 0

    print("| Initiative | Status | Health | Owner | Target |")
    print("|---|---|---|---|---|")
    for ini in data:
        print(f"| {ini['name']} | {ini['status']} | {latest_health(ini['updates']['nodes'])} "
              f"| {ini['owner']['displayName'] if ini['owner'] else '—'} "
              f"| {ini['targetDate'] or '—'} |")

    for ini in data:
        print(f"\n---\n\n## {ini['name']}\n")
        print(f"**{ini['status']}** · {latest_health(ini['updates']['nodes'])} · "
              f"owner {ini['owner']['displayName'] if ini['owner'] else '—'} · "
              f"target {ini['targetDate'] or '—'}\n")
        desc = (ini["content"] or ini["description"] or "")
        in_kr = False
        for line in desc.splitlines():  # lift the KR tables straight from the description
            if line.lower().startswith("## key results"):
                in_kr = True
                continue
            if in_kr and line.startswith("## "):
                break
            if in_kr and line.strip():
                print(line)

        projects = ini["projects"]
        if projects:
            print(f"\n---\n\n### {ini['name']} — projects\n")
            print("| Project | Status | Health | Lead | Dates |")
            print("|---|---|---|---|---|")
            for p in projects:
                dates = f"{p['startDate'] or '…'} → {p['targetDate'] or '…'}"
                print(f"| {p['name']} | {p['status']['name']} "
                      f"| {latest_health(p['updates']['nodes'])} "
                      f"| {p['lead']['displayName'] if p['lead'] else '—'} | {dates} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
