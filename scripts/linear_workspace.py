#!/usr/bin/env python3
"""Set up what the whole Linear workspace shares, or check it.

docs/model.yml lists the label groups, the project statuses and the shared views. This
script creates whichever are missing, renames what has an old name, and reports what it can't do. `task doctor` runs the
same check.

    task workspace:check              # what is missing; exits 1 if anything is
    task workspace:setup              # say what would be created
    task workspace:setup -- --apply   # create it

Nothing is written without --apply. Requires LINEAR_API_KEY, and for --apply a key whose
user may manage workspace labels and project statuses.

A view is matched by its id if `linear.views` has one, and by its name if not. One that already
exists keeps its filter, so views people have adjusted and links to them keep working. Only a
name that has fallen behind the model is changed. A label group whose old name the model
records (`was`) is renamed too, which keeps its labels on their issues. Linear's filters find a
group by its name, so the new name is then put into the filters of the model's views, and any
other shared view that still uses the old one is reported. A new view belongs to the key's user
and is shared with everyone. Its grouping and ordering are set by hand.
"""
from __future__ import annotations

import argparse
import sys

import linear_team as lt
import model
from linear_api import TRY_AGAIN, LinearError
from linear_team import Gap

Q_PROJECT_LABELS = """query($after: String) { projectLabels(first: 100, after: $after) {
  nodes { id name isGroup parent { name } } pageInfo { hasNextPage endCursor } } }"""
Q_STATUSES = "query($after: String) { projectStatuses(first: 50, after: $after) { nodes { id name type position } pageInfo { hasNextPage endCursor } } }"
Q_VIEWS = """query($after: String) { customViews(first: 100, after: $after) {
  nodes { id name shared team { id } filterData projectFilterData initiativeFilterData }
  pageInfo { hasNextPage endCursor } } }"""

MUTATIONS = {
    "issueLabelCreate": lt.MUTATIONS["issueLabelCreate"],
    "issueLabelUpdate": lt.MUTATIONS["issueLabelUpdate"],
    "projectLabelUpdate": "mutation($id: String!, $input: ProjectLabelUpdateInput!) { projectLabelUpdate(id: $id, input: $input) { success } }",
    "customViewUpdate": "mutation($id: String!, $input: CustomViewUpdateInput!) { customViewUpdate(id: $id, input: $input) { success } }",
    "projectLabelCreate": "mutation($input: ProjectLabelCreateInput!) { projectLabelCreate(input: $input) { success } }",
    "projectStatusCreate": "mutation($input: ProjectStatusCreateInput!) { projectStatusCreate(input: $input) { success } }",
    "customViewCreate": "mutation($input: CustomViewCreateInput!) { customViewCreate(input: $input) { success } }",
}
# The field of a view that holds its filter, by what the view lists.
FILTER_FIELD = {"issues": "filterData", "projects": "projectFilterData", "initiatives": "initiativeFilterData"}
STATUS_COLOUR = {"backlog": "#bec2c8", "planned": "#e2e2e2", "started": "#f2c94c", "paused": "#95a2b3",
                 "completed": "#5e6ad2", "canceled": "#95a2b3"}


class Api(lt.Api):
    def project_labels(self) -> list[dict]:
        return self.pages(Q_PROJECT_LABELS, "projectLabels")

    def project_statuses(self) -> list[dict]:
        return self.pages(Q_STATUSES, "projectStatuses")

    def views(self) -> list[dict]:
        return self.pages(Q_VIEWS, "customViews")

    def mutate(self, name: str, variables: dict) -> dict:
        return self.gql(MUTATIONS[name], variables)[name]


def label_gaps(existing: list[dict], groups: dict, m: dict, kind: str, what: str) -> list[Gap]:
    """Missing groups and values among one kind of label (issueLabel or projectLabel).

    `groups` maps a group to its values.
    """
    ids, gaps = lt.label_ids(existing), []          # its keys are lower case
    for group, values in groups.items():
        group_id = ids.get(group.lower() + "/")
        if not group_id:
            gaps.append(lt.group_gap(existing, group, m["labels"][group].get("was"), "labels", what, kind))
            continue
        for value in values:
            if f"{group}/{value}".lower() not in ids:
                blocked = lt.label_in_the_way(existing, value, group)
                gaps.append(Gap("labels", f"the {what} {group}/{value} is missing" + (f": {blocked}" if blocked else ""),
                                None if blocked else (f"{kind}Create", {"input": {"name": value, "parentId": group_id}})))
    return gaps


def rename_in_filter(part, was: str, now: str, in_parent: bool = False):
    """A filter with a label group's old name swapped for its new one, and the rest untouched.

    Only a name under `parent` is the group's. A state or a label may share the old name.
    """
    if isinstance(part, dict):
        return {k: rename_in_filter(v, was, now, k == "parent" or (in_parent and k != "labels"))
                for k, v in part.items()}
    if isinstance(part, list):
        return [rename_in_filter(v, was, now, in_parent) for v in part]
    return now if in_parent and isinstance(part, str) and part.lower() == was.lower() else part


def filter_gaps(view: dict, m: dict, ours: bool) -> list[Gap]:
    """What to do about a view whose filter looks for a label group by a name it no longer has."""
    changed, old = {}, []
    for field in FILTER_FIELD.values():
        before = after = view.get(field)
        for group, spec in m["labels"].items():
            if before and spec.get("was"):
                swapped = rename_in_filter(after, spec["was"], group)
                if swapped != after:
                    old.append(f"{spec['was']}/ and not {group}/")
                after = swapped
        if after != before:
            changed[field] = after
    if not changed:
        return []
    message = f"the filter of the shared view {view['name']} looks for {', '.join(sorted(set(old)))}"
    return [Gap("filters", message if ours else f"{message}; edit it in Linear",
                ("customViewUpdate", {"id": view["id"], "input": changed}) if ours else None)]


def check_spec(m: dict) -> None:
    """Stop with a plain message if the model's workspace section is out of step with itself."""
    spec, wrong = m["workspace"], []
    for name in m["states"]["project"]:
        kind = spec["project_status_types"].get(name)
        if kind not in STATUS_COLOUR:
            wrong.append(f"workspace.project_status_types needs a Linear type for {name} "
                         f"(one of {', '.join(sorted(STATUS_COLOUR))})")
    for group in spec["project_labels"]:
        if group not in m["labels"]:
            wrong.append(f"workspace.project_labels names {group}, which isn't a group under labels")
    for view in spec["views"]:
        missing = [k for k in ("name", "lists", "about", "filter") if not view.get(k)]
        if missing:
            wrong.append(f"the view {view.get('name', '(unnamed)')} has no {', '.join(missing)}")
        elif view["lists"] not in FILTER_FIELD:
            wrong.append(f"the view {view['name']} lists {view['lists']!r}; use one of {', '.join(FILTER_FIELD)}")
    if wrong:
        raise LinearError("docs/model.yml: " + "; ".join(wrong))


def workspace_gaps(issue_labels: list[dict], project_labels: list[dict], statuses: list[dict],
                   views: list[dict], m: dict) -> list[Gap]:
    """Everything the workspace is missing, in the order to create it. Pure, for the tests."""
    check_spec(m)
    spec = m["workspace"]
    values = {g: ([] if s["values"] == "open" else list(s["values"])) for g, s in m["labels"].items()}
    gaps = label_gaps(issue_labels, {g: v for g, v in values.items() if model.on_issues(m["labels"][g])}, m, "issueLabel", "label")
    gaps += label_gaps(project_labels, {g: values[g] for g in spec["project_labels"]}, m, "projectLabel", "project label")

    have = {s["name"].lower(): s for s in statuses}
    order, before = m["states"]["project"], None        # `before` is the position of the status ahead
    for i, name in enumerate(order):
        kind, found = spec["project_status_types"][name], have.get(name.lower())
        if found:
            before = found["position"]
            if found["type"] != kind:
                gaps.append(Gap("statuses", f"the project status {name} has Linear's type {found['type']} and should "
                                            f"be {kind}; change it in Settings → Projects"))
            continue
        # Put it where the model has it: between the status ahead and the next one that exists.
        after = next((have[n.lower()]["position"] for n in order[i + 1:] if n.lower() in have), None)
        if before is not None and after is not None and after > before:
            position = (before + after) / 2
        elif before is not None:
            position = before + 1
        elif after is not None:
            position = after - 1
        else:
            position = 0.0
        before = position
        gaps.append(Gap("statuses", f"the project status {name} is missing",
                        ("projectStatusCreate", {"input": {"name": name, "type": kind, "color": STATUS_COLOUR[kind],
                                                           "position": position}})))

    by_id, by_name = {v["id"]: v for v in views}, {}
    known, filters, seen = m["linear"].get("views") or {}, [], set()
    for v in views:
        by_name.setdefault(v["name"].lower(), []).append(v)
    for view in spec["views"]:
        ours = by_id.get(known.get(view["name"]))           # the model knows this one, whatever it is called
        found = [ours] if ours else by_name.get(view["name"].lower(), [])
        if any(v["shared"] and not v.get("team") for v in found):
            if ours and ours["name"].lower() != view["name"].lower():
                gaps.append(Gap("views", f"the shared view {view['name']} is still called {ours['name']!r}",
                                ("customViewUpdate", {"id": ours["id"], "input": {"name": view["name"]}})))
            for v in found:
                if v["shared"] and not v.get("team"):
                    seen.add(v["id"])
                    filters += filter_gaps(v, m, ours=True)
            continue
        if found:
            gaps.append(Gap("views", f"the view {view['name']} exists but isn't shared with the whole workspace; "
                                     "share it, or rename it so the shared one can be created"))
            continue
        gaps.append(Gap("views", f"the shared view {view['name']} is missing", ("customViewCreate", {"input": {
            "name": view["name"], "description": view["about"], "shared": True,
            FILTER_FIELD[view["lists"]]: view["filter"]}})))
    for v in views:                                 # one the model doesn't list is its owner's to edit
        if v["shared"] and v["id"] not in seen:
            filters += filter_gaps(v, m, ours=False)
    return gaps + filters


def current(api: Api, m: dict) -> list[Gap]:
    return workspace_gaps(api.labels(), api.project_labels(), api.project_statuses(), api.views(), m)


def setup(api: Api, m: dict) -> tuple[list[Gap], dict[str, str]]:
    """Create what is missing. Returns what is still missing, and what Linear refused and why.

    A refusal doesn't stop the run, because one thing Linear won't create (a status of a
    type the API doesn't accept, say) shouldn't hold up the views. A rate limit or a lost
    connection does stop it: nothing was refused, and running it again picks up where it left.
    """
    refused: dict[str, str] = {}
    for _ in range(4):                       # a label group has to exist before its values
        gaps = current(api, m)
        # A filter gets a group's new name only once the group has it. If Linear refuses the
        # rename, the old filter is still the right one.
        renaming = any(g.action and g.action[0].endswith("LabelUpdate") for g in gaps)
        todo = [g for g in gaps if g.action and g.message not in refused and not (renaming and g.check == "filters")]
        if not todo:
            break
        for gap in todo:
            try:
                lt.change(api, *gap.action)
                print(f"  + created: {gap.message.replace(' is missing', '')}" if gap.action[0].endswith("Create")
                      else f"  + {'corrected' if gap.check == 'filters' else 'renamed'}: {gap.message}")
            except LinearError as err:
                if any(word in err.kind for word in TRY_AGAIN):
                    raise LinearError(f"{err}. Stopped part-way; run it again to carry on", err.kind) from err
                refused[gap.message] = str(err)
    return current(api, m), refused


def report(gaps: list[Gap], refused: dict[str, str] | None = None, note: bool = True) -> None:
    refused = refused or {}
    if not gaps:
        print("The workspace has every shared label, project status and view.")
        return
    print(f"The workspace has {len(gaps)} thing(s) to put right.")
    for g in gaps:
        if g.message in refused:
            continue
        how = "this script can fix it" if g.action else "by hand"
        print(f"  - {g.message}" + (f"  [{how}]" if note else ""))
    for message, why in refused.items():
        print(f"  - Linear refused: {message} ({why})  [by hand]")


def main(argv: list[str] | None = None, api: Api | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="report what the workspace is missing")
    do = sub.add_parser("setup", help="create what the workspace is missing")
    do.add_argument("--apply", action="store_true", help="write to Linear; without it, only report")
    args = parser.parse_args(argv)
    api, m = api or Api(), model.load()
    try:
        if args.command == "setup" and args.apply:
            gaps, refused = setup(api, m)
            report(gaps, refused, note=False)
        else:
            gaps = current(api, m)
            report(gaps)
            if args.command == "setup" and any(g.action for g in gaps):
                print("Nothing was changed. Add --apply to do what this script can.")
        return 1 if gaps else 0
    except LinearError as err:
        print(f"Linear: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
