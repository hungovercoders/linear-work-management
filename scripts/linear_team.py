#!/usr/bin/env python3
"""Create a Linear team to the recommended setup, or check one against it.

docs/model.yml describes the template team: Triage on, a priority required to leave it,
cycles on, parent issues that close with their last sub-issue, the shared issue states, and an issue template for each kind of BAU. This
script creates a team like that through Linear's API, brings an existing team into line,
and reports what is still different. `task doctor` runs the same check on every team.

    task team:check                                    # every team; exits 1 on a gap
    task team:check -- PAY                             # one team
    task team:new -- --name Payments --key PAY         # say what would be done
    task team:new -- --name Payments --key PAY --apply # do it
    task team:align -- PAY --apply                     # bring an existing team into line
    task team:template -- --apply                      # create or repair the template team

Nothing is written without --apply. Requires LINEAR_API_KEY, and for --apply a key whose
user may create teams and manage their settings.

Linear's API can't create an SLA rule or connect a Slack asks channel, and it can only
make the key's own user an owner. Those are listed as "by hand".
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass

import linear_api
import model
from linear_api import LinearError

PRIORITY = {"Urgent": 1, "High": 2, "Medium": 3, "Low": 4}
PLAN_PROMPT = "<how it will be done, written when somebody picks the issue up>"
STATE_COLOUR = {"triage": "#FC7840", "backlog": "#bec2c8", "unstarted": "#e2e2e2",
                "started": "#f2c94c", "completed": "#5e6ad2", "canceled": "#95a2b3"}

TEAM_FIELDS = """id key name triageEnabled requirePriorityToLeaveTriage cyclesEnabled cycleDuration
  autoCloseParentIssues inheritWorkflowStatuses
  parent { id key }
  states(first: 50) { nodes { id name type position } }
  templates(first: 50) { nodes { id name type templateData } }
  triageResponsibility { id }
  members(first: 1) { nodes { id } }"""

# Linear scores a query by multiplying each list by its page size and refuses a large one,
# so teams are read a few at a time.
Q_TEAMS = "query($after: String) { teams(first: 10, after: $after) { nodes { %s } pageInfo { hasNextPage endCursor } } }" % TEAM_FIELDS
Q_LABELS = """query($after: String) { issueLabels(first: 100, after: $after) {
  nodes { id name isGroup parent { name } team { id } } pageInfo { hasNextPage endCursor } } }"""
Q_SLA = "query($team: String!) { slaConfigurations(teamId: $team) { id name removesSla conditions } }"
Q_USER = "query($email: String!) { users(filter: { email: { eqIgnoreCase: $email } }) { nodes { id } } }"

MUTATIONS = {
    "teamCreate": "mutation($input: TeamCreateInput!, $copy: String) { teamCreate(input: $input, copySettingsFromTeamId: $copy) { success team { id key } } }",
    "teamUpdate": "mutation($id: String!, $input: TeamUpdateInput!) { teamUpdate(id: $id, input: $input) { success } }",
    "workflowStateCreate": "mutation($input: WorkflowStateCreateInput!) { workflowStateCreate(input: $input) { success } }",
    "issueLabelUpdate": "mutation($id: String!, $input: IssueLabelUpdateInput!) { issueLabelUpdate(id: $id, input: $input) { success } }",
    "issueLabelCreate": "mutation($input: IssueLabelCreateInput!) { issueLabelCreate(input: $input) { success issueLabel { id } } }",
    "templateCreate": "mutation($input: TemplateCreateInput!) { templateCreate(input: $input) { success } }",
    "triageResponsibilityCreate": "mutation($input: TriageResponsibilityCreateInput!) { triageResponsibilityCreate(input: $input) { success } }",
}

# What each check is called in model.yml's `team.differences`, and for a person reading.
SETTING_CHECK = {"triageEnabled": ("triage", "Triage is off"),
                 "requirePriorityToLeaveTriage": ("priority", "an issue can leave Triage without a priority"),
                 "cyclesEnabled": ("cycles", "cycles are off"),
                 "autoCloseParentIssues": ("parents", "a parent issue stays open after its last sub-issue is done")}
# Settings Linear accepts when a team is created. The rest are set straight afterwards.
CREATE_FIELDS = {"triageEnabled", "requirePriorityToLeaveTriage", "cyclesEnabled"}


# Linear's error types that mean "you may not read this", as opposed to "try again".
NOT_ALLOWED = ("forbidden", "feature not accessible", "feature_not_accessible", "authorization")
NEGATION = re.compile(r"^(nin|neq|not|notin|notcontains|none|exclude[a-z]*|except)$", re.IGNORECASE)


@dataclass
class Gap:
    check: str                      # the name used in model.yml's team.differences
    message: str
    action: tuple | None = None     # (mutation, variables), or None when it's done by hand


class Api(linear_api.Client):
    """The few Linear calls this script makes. The tests swap in an in-memory one."""

    def teams(self) -> list[dict]:
        return self.pages(Q_TEAMS, "teams")

    def labels(self) -> list[dict]:
        return self.pages(Q_LABELS, "issueLabels")

    def sla_rules(self, team_id: str) -> list[dict] | None:
        """The SLA rules that could apply to a team, or None if this key may not read them.

        Any other failure (a rate limit, a server error) is raised, so it isn't mistaken
        for a plan without SLAs.
        """
        try:
            return self.gql(Q_SLA, {"team": team_id})["slaConfigurations"]
        except LinearError as err:
            if any(word in err.kind for word in NOT_ALLOWED):
                return None
            raise

    def user_id(self, email: str) -> str | None:
        nodes = self.gql(Q_USER, {"email": email})["users"]["nodes"]
        return nodes[0]["id"] if nodes else None

    def mutate(self, name: str, variables: dict) -> dict:
        return self.gql(MUTATIONS[name], variables)[name]


def change(api: Api, name: str, variables: dict) -> None:
    """Make one change, and stop if Linear says it didn't happen."""
    result = api.mutate(name, variables)
    if not (result or {}).get("success"):
        raise LinearError(f"Linear did not carry out {name}")


def label_ids(labels: list[dict]) -> dict[str, str]:
    """`bau/incident` -> id for workspace labels, and `bau/` -> id for the groups.

    Keys are lower case, because Linear treats `Type` and `type` as the same name.
    """
    out = {}
    for lb in labels:
        if lb.get("team"):
            continue
        if lb["isGroup"]:
            out[lb["name"].lower() + "/"] = lb["id"]
        elif lb["parent"]:
            out[f"{lb['parent']['name']}/{lb['name']}".lower()] = lb["id"]
    return out


def label_in_the_way(labels: list[dict], name: str, group: str | None) -> str | None:
    """Why a label can't simply be created: one with that name already exists elsewhere."""
    for lb in labels:
        if lb["name"].lower() != name.lower():
            continue
        if lb.get("team"):
            return f"a label called {lb['name']} belongs to one team; make it a workspace label"
        if group is None and not lb["isGroup"]:
            return f"a label called {lb['name']} exists but isn't a group; make it a label group"
        if group is not None and (lb["parent"] or {}).get("name", "").lower() != group.lower():
            return f"a label called {lb['name']} exists outside the {group}/ group; move it into the group"
    return None


def group_gap(labels: list[dict], group: str, was: str | None, check: str, what: str, kind: str) -> Gap:
    """What to do about a label group that isn't there.

    A group the model says used to be called something else is renamed, which keeps its labels
    on the issues that carry them. `kind` is issueLabel or projectLabel.
    """
    old = label_ids(labels).get(f"{was.lower()}/") if was else None
    if old:
        return Gap(check, f"the {what} group {group}/ still has its old name, {was}/",
                   (f"{kind}Update", {"id": old, "input": {"name": group}}))
    blocked = label_in_the_way(labels, group, None)
    return Gap(check, f"the {what} group {group}/ is missing" + (f": {blocked}" if blocked else ""),
               None if blocked else (f"{kind}Create", {"input": {"name": group, "isGroup": True}}))


def covers(rule: dict, kind: str, label: str | None) -> bool:
    """Whether an SLA rule applies to one kind of BAU.

    A rule covers a kind if its conditions name the kind's label, other than to exclude it.
    Failing that, its name must contain the kind as a whole word.
    """
    found = []

    def walk(node, negated: bool) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                walk(value, negated or bool(NEGATION.match(str(key))))
        elif isinstance(node, list):
            for value in node:
                walk(value, negated)
        elif label and node == label:
            found.append(negated)

    walk(rule.get("conditions") or {}, False)
    if found:
        return not all(found)
    return re.search(rf"\b{re.escape(kind)}\b", rule["name"], re.IGNORECASE) is not None


def may_catch(rule: dict, kind: str, label: str | None, ids: dict[str, str]) -> bool:
    """Whether a rule could match an issue of this kind: it names the kind, or no kind of BAU at all."""
    text = json.dumps(rule.get("conditions") or {})
    others = [i for name, i in ids.items() if name.startswith("bau/") and name != "bau/"]
    return covers(rule, kind, label) or not any(i in text for i in others)


def template_data(node: dict) -> dict:
    data = node.get("templateData") or {}
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except ValueError:
            return {}
    return data if isinstance(data, dict) else {}


def description_for(name: str) -> str:
    """An issue description template from the linear-issue skill, without its comments to agents.

    A Linear template is read by people, so the comment under Plan becomes a prompt like the others.
    """
    path = model.ROOT / "skills" / "linear-issue" / f"{name}.md"
    if not path.exists():
        raise LinearError(f"docs/model.yml names the description {name}, and skills/linear-issue/{name}.md doesn't exist")
    text = path.read_text(encoding="utf-8")
    start = text.find("-->")
    body = text[start + 3:] if text.lstrip().startswith("<!--") and start >= 0 else text
    return re.sub(r"<!--.*?-->", PLAN_PROMPT, body, flags=re.DOTALL).strip() + "\n"


def ancestors(team: dict, teams: list[dict]) -> list[dict]:
    """The teams above a sub-team, nearest first. One this key can't see ends the list."""
    by_id, out = {t["id"]: t for t in teams}, []
    while (team.get("parent") or {}).get("id") in by_id and len(out) < len(teams):
        team = by_id[team["parent"]["id"]]
        out.append(team)
    return out


def team_gaps(team: dict, labels: list[dict], sla_rules: list[dict] | None, m: dict,
              duty_user: str | None = None, above: list[dict] | None = None) -> list[Gap]:
    """Everything that differs between one team and the template, in the order to fix it.

    Pure: it reads only its arguments, so the tests run it without a workspace. A check
    listed for this team under `team.differences` in the model is left out.

    `above` is the teams over a sub-team, nearest first. Linear hands their issue templates
    down, and their states too if the sub-team inherits them. So what they lack is fixed there:
    made in both places, it would appear twice in the sub-team.
    """
    spec, ids, gaps = m["team"], label_ids(labels), []
    differences = spec.get("differences") or {}
    accepted = set(differences.get(team["key"], {}))
    above = above or []

    def comes_from(check: str) -> str | None:
        """The team to fix first, unless every team above has chosen to differ on this."""
        return next((t["key"] for t in reversed(above) if check not in differences.get(t["key"], {})), None)

    for field, want in spec["settings"].items():
        check, message = SETTING_CHECK[field]
        if team.get(field) != want:
            gaps.append(Gap(check, message, ("teamUpdate", {"id": team["id"], "input": {field: want}})))

    states = {s["name"].lower(): s for s in team["states"]["nodes"]}
    shared = m["states"]["issue"]
    for i, name in enumerate(shared):
        if name.lower() in states:
            continue
        kind = spec["state_types"][name]
        if kind == "triage":            # Linear makes this state itself when Triage is turned on
            if team.get("triageEnabled"):
                gaps.append(Gap("states", "the Triage state is missing; turn Triage off and on again"))
            continue
        if kind == "duplicate":         # Linear's own state too: its API won't create one
            gaps.append(Gap("states", f"the shared state {name} is missing; check the team's issue statuses in Linear"))
            continue
        source = comes_from("states") if team.get("inheritWorkflowStatuses") else None
        if source:
            gaps.append(Gap("states", f"the shared state {name} is missing; this team inherits its states, "
                                      f"so run `task team:align -- {source}` first"))
            continue
        before = next((states[n.lower()] for n in reversed(shared[:i]) if n.lower() in states), None)
        new = {"teamId": team["id"], "name": name, "type": kind, "color": STATE_COLOUR[kind]}
        if before and before["type"] == kind:
            new["position"] = before["position"] + 0.5
        gaps.append(Gap("states", f"the shared state {name} is missing", ("workflowStateCreate", {"input": new})))

    if not team.get("triageResponsibility"):
        action = ("triageResponsibilityCreate", {"input": {
            "teamId": team["id"], "action": "notify", "manualSelection": {"userIds": [duty_user]}}}) if duty_user else None
        gaps.append(Gap("duty", "nobody is on Triage duty (Team settings → Triage → Triage responsibility, "
                                "or pass --duty with their email)", action))
    if not team["members"]["nodes"]:
        gaps.append(Gap("members", "the team has no members; add them, and name an owner"))

    for group in ("type", "bau"):
        if group + "/" not in ids:
            gaps.append(group_gap(labels, group, m["labels"][group].get("was"), "templates", "workspace label", "issueLabel"))
            continue
        for value in m["labels"][group]["values"]:
            if f"{group}/{value}" not in ids:
                blocked = label_in_the_way(labels, value, group)
                gaps.append(Gap("templates", f"the workspace label {group}/{value} is missing" + (f": {blocked}" if blocked else ""),
                                None if blocked else ("issueLabelCreate", {"input": {"name": value, "parentId": ids[group + "/"]}})))

    issue_templates = [template_data(t) for owner in (team, *above)
                       for t in owner["templates"]["nodes"] if t["type"] == "issue"]
    for kind, bau in m["bau"].items():
        label = ids.get(f"bau/{kind}")
        if label and any(label in (t.get("labelIds") or []) for t in issue_templates):
            continue
        message = f"no issue template sets bau/{kind}"
        if not label:
            gaps.append(Gap("templates", message + " (the label has to exist first)"))
            continue
        source = comes_from("templates")
        if source:
            gaps.append(Gap("templates", f"{message}; this team is given {source}'s templates, "
                                         f"so run `task team:align -- {source}` first"))
            continue
        tpl = bau.get("template", {})
        try:
            body = description_for(tpl.get("description", "template-action"))
        except LinearError as err:
            gaps.append(Gap("templates", f"{message}, and it can't be created: {err}"))
            continue
        data = {"title": "", "description": body, "labelIds": [label]}
        if tpl.get("priority") in PRIORITY:
            data["priority"] = PRIORITY[tpl["priority"]]
        gaps.append(Gap("templates", message, ("templateCreate", {"input": {
            "teamId": team["id"], "type": "issue", "name": kind.capitalize(),
            "description": f"A {kind} raised as BAU. Sets the bau/{kind} label.", "templateData": data}})))

    if sla_rules is None:
        gaps.append(Gap("sla", "the SLA rules couldn't be read (SLAs need a Business or Enterprise plan, "
                               "and a key that can see the team's settings)"))
    else:
        for kind in m["sla_required"]:
            label = ids.get(f"bau/{kind}")
            last = max((i for i, r in enumerate(sla_rules) if not r.get("removesSla") and covers(r, kind, label)), default=None)
            if last is None:
                gaps.append(Gap("sla", f"no SLA rule covers bau/{kind} (Settings → SLAs; Linear's API can't create one)"))
                continue
            # Linear applies only the first rule that matches, and lists them in that order.
            above = next((r for r in sla_rules[:last] if r.get("removesSla") and may_catch(r, kind, label, ids)), None)
            if above:
                gaps.append(Gap("sla", f"the rule {above['name']!r} removes SLAs and comes before a rule for bau/{kind}, "
                                       f"so it can take that SLA off; move it below (Settings → SLAs)"))

    return [g for g in gaps if g.check not in accepted]


def apply(api: Api, gaps: list[Gap]) -> int:
    done = 0
    for gap in gaps:
        if gap.action:
            name, variables = gap.action
            change(api, name, variables)
            print(f"  + fixed: {gap.message}")
            done += 1
    return done


def gaps_for(api: Api, team: dict, m: dict, labels: list[dict] | None = None,
             duty_user: str | None = None, above: list[dict] | None = None) -> list[Gap]:
    return team_gaps(team, labels if labels is not None else api.labels(), api.sla_rules(team["id"]), m,
                     duty_user, above)


def align(api: Api, key: str, m: dict, duty_user: str | None = None, write: bool = False) -> list[Gap]:
    """Bring one team into line. Returns what is still different afterwards."""
    def current() -> list[Gap]:
        teams = api.teams()
        team = next((t for t in teams if t["key"] == key), None)
        if team is None:
            raise LinearError(f"there is no team with the key {key}")
        return gaps_for(api, team, m, duty_user=duty_user, above=ancestors(team, teams))

    for _ in range(6):                      # a group, then its labels, then the templates that set them
        gaps = current()
        if not write or not apply(api, gaps):
            return gaps
    return current()                        # what is really left, after the last pass


def create(api: Api, name: str, key: str, m: dict, write: bool) -> bool:
    """Create the team if it doesn't exist. Returns True if it exists afterwards."""
    teams, spec = api.teams(), m["team"]
    if any(t["key"] == key for t in teams):
        print(f"{key} already exists, so it will be brought into line.")
        return True
    template = next((t for t in teams if t["key"] == spec["template"]["key"]), None)
    if template:
        source = f"copying its settings from {template['name']}"
    elif key == spec["template"]["key"]:
        source = "from the model file"
    else:
        source = "from the model file (there is no template team yet: run `task team:template -- --apply`)"
    if not write:
        print(f"Would create the team {name} ({key}), {source}.")
        return False
    settings = {k: v for k, v in spec["settings"].items() if k in CREATE_FIELDS}
    variables = {"input": {"name": name, "key": key, **settings, **spec["defaults"]},
                 "copy": template["id"] if template else None}
    change(api, "teamCreate", variables)
    print(f"  + created the team {name} ({key}), {source}")
    return True


def report(key: str, gaps: list[Gap], fixable_note: bool) -> None:
    if not gaps:
        print(f"{key}: matches the template team.")
        return
    print(f"{key}: {len(gaps)} thing(s) differ from the template team.")
    for g in gaps:
        how = "this script can fix it" if g.action else "by hand"
        print(f"  - {g.message}" + (f"  [{how}]" if fixable_note else ""))


def check_all(api: Api, m: dict, keys: list[str] | None = None) -> dict[str, list[Gap]]:
    """Gaps for every team (or the named ones). Used by `task team:check` and the doctor."""
    labels, teams, out = api.labels(), api.teams(), {}
    for team in sorted(teams, key=lambda t: t["key"]):
        if keys and team["key"] not in keys:
            continue
        out[team["key"]] = gaps_for(api, team, m, labels, above=ancestors(team, teams))
    for key in keys or []:
        if key not in out:
            raise LinearError(f"there is no team with the key {key}")
    return out


def main(argv: list[str] | None = None, api: Api | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="report how each team differs from the template")
    check.add_argument("keys", nargs="*", help="team keys; every team if none")
    new = sub.add_parser("new", help="create a team to the recommended setup")
    new.add_argument("--name", required=True)
    new.add_argument("--key", required=True)
    line = sub.add_parser("align", help="bring an existing team into line")
    line.add_argument("key")
    template = sub.add_parser("template", help="create or repair the template team")
    for p in (new, line, template):
        p.add_argument("--apply", action="store_true", help="write to Linear; without it, only report")
    for p in (new, line, template):
        p.add_argument("--duty", metavar="EMAIL", help="the person to put on Triage duty")
    args = parser.parse_args(argv)
    api, m = api or Api(), model.load()

    try:
        if args.command == "check":
            results = check_all(api, m, [k.upper() for k in args.keys])
            for key, gaps in results.items():
                report(key, gaps, fixable_note=True)
            return 1 if any(results.values()) else 0

        if args.command == "template":
            name, key = m["team"]["template"]["name"], m["team"]["template"]["key"]
        else:
            name, key = getattr(args, "name", None), args.key.upper()
        duty = api.user_id(args.duty) if args.duty else None
        if args.duty and not duty:
            raise LinearError(f"nobody in the workspace has the email {args.duty}")
        if args.command != "align" and not create(api, name, key, m, args.apply):
            print("It would then get the shared states, an issue template for each kind of BAU, "
                  "and the settings in docs/model.yml.\nNothing was changed. Add --apply to do it.")
            return 0
        gaps = align(api, key, m, duty, write=args.apply)
        report(key, gaps, fixable_note=not args.apply)
        if not args.apply and any(g.action for g in gaps):
            print("Nothing was changed. Add --apply to fix what this script can.")
        return 1 if gaps else 0
    except LinearError as err:
        print(f"Linear: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
