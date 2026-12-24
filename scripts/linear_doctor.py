#!/usr/bin/env python3
"""Linear doctor — audit the workspace against the Ways of Working.

The headless, whole-workspace sweep: paginates the Linear GraphQL API directly, so it
covers what the interactive `linear-doctor` skill can't (initiatives; full-workspace scale)
and runs the same five hard rules + taxonomy/staleness/languishing/SLA checks. Run it with
`task doctor`; the `doctor` workflow runs it each week. It also checks every team against the
template team (scripts/linear_team.py).

Requires LINEAR_API_KEY in the environment. Exits 1 if violations are found, 0 if clean and 2
if Linear couldn't be read. It reports drift; it does not fix. `--counts` leaves out every
name and link, for a log other people can read.

Each check is a function that takes what Linear returned and gives back (rule, message)
pairs, so scripts/test_doctor.py runs them all without a workspace.
"""
import argparse
import re
import sys
from datetime import datetime, timedelta, timezone

import linear_api
import linear_team
import linear_workspace
import model
from linear_api import LinearError

# Labels, thresholds and BAU kinds come from docs/model.yml, the one source of the model.
MODEL = model.load()
EXPECTED_LABELS = model.expected_labels(MODEL)  # an open group maps to None

PROJECT_DELIVERY_STATUSES = {"planned", "started"}  # status *types* where rules 2 & 5 bite
PROJECT_STALE_DAYS = MODEL["doctor"]["stale_update_days"]["project"]        # weekly + grace
INITIATIVE_STALE_DAYS = MODEL["doctor"]["stale_update_days"]["initiative"]  # monthly + grace

# Languishing issues (see docs/flow.md). Keyed on shared state *names*, not types:
# only the additive-only rule's protection of shared names makes that safe, and it's
# the only way to tell Planning from Backlog (both backlog-type) or Todo from a
# team's local unstarted state. Backlog is deliberately absent — the unmeasured pool.
LANGUISHING_DAYS = MODEL["doctor"]["languishing_days"]

# Kinds of BAU that must carry a Linear SLA. One without is unmeasured.
SLA_REQUIRED = set(MODEL["sla_required"])

# Prose that belongs in a native field, not the description body.
NATIVE_FIELD_PROSE = re.compile(
    r"^\s*\**\s*(owner|lead|status|priority|start date|end date|target date|due)\s*[:—-]",
    re.IGNORECASE | re.MULTILINE,
)


CLOSED_INITIATIVES = {"Completed", "Canceled"}
CLOSED_PROJECTS = {"completed", "canceled"}            # status *types*
IMMEDIATELY_HOURS = MODEL["doctor"]["triage_immediately_hours"]
DECIDE_WITHIN = model.decision_days(MODEL)             # kind of BAU -> working days, 0 for at once

Finding = tuple[str, str]
RULE_3 = "rule 3 — every issue is classified"
RULE_4 = "rule 4 — single named owner"
RULE_5 = "rule 5 — time-bounds"

Q_LABELS = """query($after: String) { issueLabels(first: 100, after: $after) {
  nodes { name isGroup parent { name } } pageInfo { hasNextPage endCursor } } }"""
Q_INITIATIVES = """query($after: String) { initiatives(first: 50, after: $after) {
  nodes { name url status targetDate description content owner { displayName }
          lastUpdate: initiativeUpdates(first: 1) { nodes { createdAt } } }
  pageInfo { hasNextPage endCursor } } }"""
Q_PROJECTS = """query($after: String) { projects(first: 50, after: $after) {
  nodes { name url startDate targetDate description content
          status { name type } lead { displayName }
          lastUpdate: projectUpdates(first: 1) { nodes { createdAt } } }
  pageInfo { hasNextPage endCursor } } }"""
# Linear gives the Duplicate state a type of its own, and it is as closed as a canceled one.
Q_ISSUES = """query($after: String) { issues(first: 100, after: $after,
    filter: { state: { type: { nin: ["completed", "canceled", "duplicate"] } } }) {
  nodes { identifier title url updatedAt createdAt slaBreachesAt startedTriageAt snoozedUntilAt
          state { name type } project { id }
          labels { nodes { name parent { name } } }
          parent { project { id } labels { nodes { name parent { name } } } } }
  pageInfo { hasNextPage endCursor } } }"""


def now() -> datetime:
    return datetime.now(timezone.utc)


def when(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def days_ago(iso: str | None) -> float:
    return (now() - when(iso)).total_seconds() / 86400 if iso else float("inf")


def working_days(start: datetime, end: datetime) -> float:
    """Days between two moments, leaving out Saturdays and Sundays (UTC)."""
    total, at = 0.0, start
    while at < end:
        midnight = (at + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        stop = min(midnight, end)
        if at.weekday() < 5:
            total += (stop - at).total_seconds() / 86400
        at = stop
    return total


# ---- What a description says ---------------------------------------------------------

COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
PLACEHOLDER = re.compile(r"<[^<>\n]+>")
NOT_YET = re.compile(r"^(?:(?:tbd|tbc|n/a)\b.*|todo|none|[-–—?.…\s]*)$", re.IGNORECASE)
KR_HEADING = re.compile(r"^\s*(?:(#{1,6})\s+.*\bkey results?\b.*|\**key results?\b[^.|]*)$", re.IGNORECASE)
# "22% → 30%", "from 4 days to 1", or a promise that is simply kept or not.
CHANGE = re.compile(r"\S\s*(?:→|->)\s*\S|\d\S*(?:\s+\w+)?\s+to\s+\S*\d", re.IGNORECASE)
COMMITTED = re.compile(r"\bcommitted\b|\bdefinition of done\b|\bdone when\b", re.IGNORECASE)


def written(text: str) -> bool:
    """Whether someone has filled this in: not empty, not a <placeholder>, not "TBD"."""
    text = text.strip().strip("*_`").strip()
    return bool(text) and not PLACEHOLDER.search(text) and not NOT_YET.match(text)


def key_result_lines(description: str | None) -> list[tuple[str, str]]:
    """The Key Results a description really states, each with its table's header ("" if none).

    A table row counts when every cell but the evidence is filled in. A template that nobody
    has filled in therefore has none.
    """
    out, level, header, previous = [], None, "", ""
    for line in COMMENT.sub("", description or "").splitlines():
        heading = re.match(r"^\s*(#{1,6})\s", line)
        starts = KR_HEADING.match(line)
        if starts and (level is None or heading):
            level, header, previous = len(starts.group(1) or "") or 6, "", ""
            inline = line.partition(":")[2] if not heading else ""
            if written(inline):
                out.append((inline.strip(), ""))
            continue
        if level is None:
            continue
        if heading:
            if len(heading.group(1)) <= level:
                level = None
            header = ""
            continue
        if line.lstrip().startswith("|"):
            if re.match(r"^\s*\|[\s:|-]+$", line):            # the row above it was the header
                header = previous
                if out and out[-1][0] == previous:
                    out.pop()
                continue
            previous = line.strip()
            cells = [c.strip() for c in previous.strip("|").split("|")]
            names = [c.strip().lower() for c in header.strip("|").split("|")] if header else []
            needed = [c for i, c in enumerate(cells) if not (i < len(names) and names[i] == "evidence")]
            if len(cells) > 1 and all(written(c) for c in needed):
                out.append((previous, header))
            continue
        previous, header = "", header if line.strip() else ""
        item = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line)
        if written(item) and (item != line or re.search(r"\d|→|->", item)):
            out.append((item.strip(), ""))
    return out


def has_key_results(description: str | None) -> bool:
    return bool(key_result_lines(description))


def has_kr_delta(description: str | None) -> bool:
    """Whether a project says which Key Result it moves and by how much.

    By how much is a change (a baseline and a target) or, for a committed Key Result, what
    done means. A project with no Key Results heading may say it in a sentence.
    """
    plain = COMMENT.sub("", description or "").splitlines()
    lines = key_result_lines(description)
    if not any(KR_HEADING.match(line) for line in plain):
        lines = [(line, "") for line in plain if re.search(r"\bkey results?\b|\bKRs?\b", line, re.IGNORECASE)
                 and written(line)]
    for line, header in lines:
        if CHANGE.search(line) or COMMITTED.search(line) or re.search(r"definition of done", header, re.IGNORECASE):
            return True
        if re.search(r"baseline\s*\|\s*target", header, re.IGNORECASE):
            return True
    return False


# ---- The checks ------------------------------------------------------------------------

def taxonomy_findings(labels: list[dict]) -> tuple[list[Finding], bool]:
    """Missing label groups and values, and whether bau/* is there, which rule 3 can't be checked without."""
    groups: dict[str, set[str]] = {}
    for lb in labels:
        if lb["parent"]:
            groups.setdefault(lb["parent"]["name"], set()).add(lb["name"])
        elif lb.get("isGroup"):                         # one with no values yet, such as product/ in a new workspace
            groups.setdefault(lb["name"], set())
    out = []
    for group, expected in EXPECTED_LABELS.items():
        was = MODEL["labels"][group].get("was")
        if group not in groups:
            out.append(("taxonomy", f"label group `{group}/` is missing entirely" + (
                f"; the workspace still calls it `{was}/`" if was in groups else "")))
        else:
            out += [("taxonomy", f"label `{group}/{missing}` is missing")
                    for missing in sorted((expected or set()) - groups[group])]
    return out, bool(groups.get("bau"))


def is_stale(item: dict, limit: int) -> bool:
    updates = item["lastUpdate"]["nodes"]
    return days_ago(updates[0]["createdAt"] if updates else None) > limit


def initiative_findings(ini: dict) -> list[Finding]:
    """Rules 1, 4 and 5, stale updates and fields written as prose, for one initiative."""
    if ini["status"] in CLOSED_INITIATIVES:
        return []
    out, label = [], f"{ini['name']} <{ini['url']}>"
    body = ini["content"] or ini["description"]        # Linear splits the summary from the body
    if not has_key_results(body):
        out.append(("rule 1 — initiatives declare Key Results", label))
    if not ini["owner"]:
        out.append((RULE_4, f"initiative {label}"))
    if ini["status"] in ("Planned", "Active") and not ini["targetDate"]:
        out.append((RULE_5, f"{ini['status']} initiative with no target date: {label}"))
    if ini["status"] == "Active" and is_stale(ini, INITIATIVE_STALE_DAYS):
        out.append(("stale updates", f"initiative (monthly while Active): {label}"))
    if body and NATIVE_FIELD_PROSE.search(body):
        out.append(("native fields in prose", f"initiative {label}"))
    return out


def project_findings(p: dict) -> list[Finding]:
    """Rules 2, 4 and 5, stale updates and fields written as prose, for one project."""
    kind = p["status"]["type"]
    if kind in CLOSED_PROJECTS:
        return []
    out, label, body = [], f"{p['name']} <{p['url']}>", p["content"] or p["description"]
    if kind in PROJECT_DELIVERY_STATUSES:
        if not has_kr_delta(body):
            out.append(("rule 2 — projects name a KR + delta", label))
        if not p["startDate"] or not p["targetDate"]:
            out.append((RULE_5, f"{p['status']['name']} project missing dates: {label}"))
    if not p["lead"]:
        out.append((RULE_4, f"project {label}"))
    if kind == "started" and is_stale(p, PROJECT_STALE_DAYS):
        out.append(("stale updates", f"project (weekly while In Progress/Launching): {label}"))
    if body and NATIVE_FIELD_PROSE.search(body):
        out.append(("native fields in prose", f"project {label}"))
    return out


def wait_findings(issue: dict) -> list[Finding]:
    """An issue that has waited too long in Triage, Planning, Todo or In Review."""
    label = f"{issue['identifier']} {issue['title']} <{issue['url']}>"
    state = issue["state"]
    if state["type"] == "triage":
        since = issue.get("startedTriageAt") or issue["createdAt"]
        snoozed = issue.get("snoozedUntilAt")
        if snoozed and when(snoozed) > now():
            return []
        kind = next((lb["name"] for lb in issue["labels"]["nodes"]
                     if lb["parent"] and lb["parent"]["name"] == "bau" and lb["name"] in DECIDE_WITHIN), None)
        limit = DECIDE_WITHIN[kind] if kind else max(DECIDE_WITHIN.values())
        if limit:
            late, allowed = working_days(when(since), now()) > limit, f"{limit} working day(s)"
        else:
            late, allowed = days_ago(since) * 24 > IMMEDIATELY_HOURS, "at once"
        what = f"bau/{kind}" if kind else "no bau/* label yet"
        return [("undecided in Triage", f"{what}, to be decided {'within ' if limit else ''}{allowed}: {label}")] if late else []
    threshold = LANGUISHING_DAYS.get(state["name"])
    idle = days_ago(issue["updatedAt"])
    if threshold is None or idle <= threshold:
        return []
    return [("languishing issues", f"{state['name']} with no activity for {idle:.0f}d "
                                   f"(threshold {threshold}d): {label}")]


def issue_findings(issue: dict) -> list[Finding]:
    """Rule-3 and SLA findings for one open issue, as (rule, message) pairs.

    Pure, so it can be tested without a workspace (scripts/test_doctor.py). Issues still
    in Triage are skipped: they are waiting for a decision, not misclassified.
    """
    if issue["state"]["type"] == "triage":
        return []
    label = f"{issue['identifier']} {issue['title']} <{issue['url']}>"
    bau = [lb["name"] for lb in issue["labels"]["nodes"]
           if lb["parent"] and lb["parent"]["name"] == "bau"]
    parent = issue.get("parent")
    if parent and not issue["project"] and not bau:
        # A sub-issue is one task inside its parent, so the parent classifies it.
        inherited = [lb["name"] for lb in parent["labels"]["nodes"]
                     if lb["parent"] and lb["parent"]["name"] == "bau"]
        if parent["project"] or inherited:
            return []
    if issue["project"] and bau:
        return [(RULE_3, f"BOTH project and bau/*: {label}")]
    if not issue["project"] and not bau:
        return [(RULE_3, f"unclassified: {label}")]
    out = []
    if len(bau) > 1:
        out.append((RULE_3, f"multiple bau/* labels: {label}"))
    missing = sorted(set(bau) & SLA_REQUIRED) if not issue.get("slaBreachesAt") else []
    if missing:
        out.append(("BAU with no SLA",
                    f"bau/{missing[0]} has no SLA, so it isn't measured "
                    f"(check its label and priority against the SLA rules): {label}"))
    return out


def setup_findings(read_teams, read_workspace) -> list[Finding]:
    """Teams against the template team, and what the whole workspace shares (docs/model.yml)."""
    out, rule = [], "team setup — differs from the template team"
    try:
        out += [(rule, f"{key}: {gap.message}") for key, gaps in read_teams().items() for gap in gaps]
    except LinearError as err:
        out.append((rule, f"not checkable: {err}"))
    rule = "workspace setup — a shared label, status or view needs attention"
    try:                                                # issue labels are already under `taxonomy`
        out += [(rule, gap.message) for gap in read_workspace() if not gap.message.startswith("the label ")]
    except LinearError as err:
        out.append((rule, f"not checkable: {err}"))
    return out


def guide_findings(guide: dict, today) -> list[Finding]:
    """Whether the guide's account of Linear, or its practices, are due another look."""
    out, rule = [], "the guide is due a check"
    age = (today - guide["linear_checked"]).days
    if age > guide["recheck_after_days"]:
        out.append((rule, f"Linear's features were last checked {age} days ago; {guide['owner']} should read "
                          "Linear's changelog, correct docs/linear-now.md and move guide.linear_checked"))
    age = (today - guide["practices_reviewed"]).days
    if age > guide["review_after_days"]:
        out.append((rule, f"the practices were last reviewed {age} days ago; {guide['owner']} should go through "
                          "the open issues about the guide with the team, then move guide.practices_reviewed"))
    return out


def examine(api: linear_api.Client) -> list[Finding]:
    """Every check, over everything Linear returns."""
    out, classified = taxonomy_findings(api.pages(Q_LABELS, "issueLabels"))
    for ini in api.pages(Q_INITIATIVES, "initiatives"):
        out += initiative_findings(ini)
    for project in api.pages(Q_PROJECTS, "projects"):
        out += project_findings(project)
    if not classified:
        out.append((RULE_3, "not checkable: the workspace has no `bau/*` labels (see `taxonomy` findings), "
                            "so no issue outside a project can meet rule 3"))
    for issue in api.pages(Q_ISSUES, "issues"):
        out += wait_findings(issue)                     # runs even before the labels exist
        if classified:
            out += issue_findings(issue)
    out += setup_findings(lambda: linear_team.check_all(linear_team.Api(), MODEL),
                          lambda: linear_workspace.current(linear_workspace.Api(), MODEL))
    return out + guide_findings(MODEL["guide"], now().date())


def report(found: list[Finding], counts: bool = False) -> int:
    """Print the findings by rule. With `counts`, only how many: no names and no links."""
    print("linear-doctor — reports drift; does not fix.\n")
    if not found:
        print("Clean bill of health: no drift found.")
        return 0
    by_rule: dict[str, list[str]] = {}
    for rule, message in found:
        by_rule.setdefault(rule, []).append(message)
    for rule in sorted(by_rule):
        if counts:
            print(f"- {rule}: {len(by_rule[rule])}")
            continue
        print(f"{rule} ({len(by_rule[rule])}):")
        for item in by_rule[rule]:
            print(f"  - {item}")
        print()
    if not counts:
        print("Not checked headlessly: Slack channel connections (verify in Linear settings).")
        print("Languishing checks use last activity as a proxy for time in state (Linear stores "
              "no entered-state timestamp outside per-issue history), so they understate the true "
              "wait — the Flow page's views measure the real durations.")
    print(f"\n{len(found)} finding(s).")
    return 1


def main(argv: list[str] | None = None, api: linear_api.Client | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--counts", action="store_true", help="print how many of each, with no names or links")
    args = parser.parse_args(argv)
    try:
        return report(examine(api or linear_api.Client()), args.counts)
    except LinearError as err:
        print(f"Linear: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
