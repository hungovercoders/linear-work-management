#!/usr/bin/env python3
"""Exercise the workspace script against an in-memory workspace, with no Linear account.

    task workspace:test      # or: python scripts/test_workspace.py
"""
import contextlib
import io
import itertools
import re
import sys

import yaml

import linear_team as lt
import linear_workspace as lw
import model

M = model.load()
VIEWS = [v["name"] for v in M["workspace"]["views"]]


class FakeLinear(lw.Api):
    def __init__(self):
        self.ids = itertools.count(1)
        self.issue, self.project, self.statuses, self.view_list, self.calls = [], [], [], [], []
        self.refuse = {}                    # mutation -> the names Linear won't create
        self.fail = None                    # (mutation, name, kind): an error that isn't a refusal

    def labels(self):
        return self.issue

    def project_labels(self):
        return self.project

    def project_statuses(self):
        return self.statuses

    def views(self):
        return self.view_list

    def mutate(self, name, v):
        i = v["input"]
        if name.endswith("Update"):
            store = {"issueLabelUpdate": self.issue, "projectLabelUpdate": self.project, "customViewUpdate": self.view_list}[name]
            assert len(i) == 1, f"an update should change one thing: {i}"
            thing = next(t for t in store if t["id"] == v["id"])
            if "name" not in i:
                assert name == "customViewUpdate" and set(i) <= set(lw.FILTER_FIELD.values()), i
                thing.update(i)
                self.calls.append((name, thing["name"]))
                return {"success": True}
            if i["name"] in self.refuse.get(name, ()):
                raise lt.LinearError(f"{i['name']} isn't allowed")
            for child in store:                                  # a label names its group
                if name != "customViewUpdate" and child.get("parent") and child["parent"]["name"] == thing["name"]:
                    child["parent"] = {"name": i["name"]}
            thing["name"] = i["name"]
            self.calls.append((name, i["name"]))
            return {"success": True}
        self.calls.append((name, i["name"]))
        if self.fail and self.fail[:2] == (name, i["name"]):
            raise lt.LinearError("slow down", self.fail[2])
        if i["name"] in self.refuse.get(name, ()):
            raise lt.LinearError(f"{i['name']} isn't allowed")
        new_id = f"id-{next(self.ids)}"
        if name in ("issueLabelCreate", "projectLabelCreate"):
            store = self.issue if name == "issueLabelCreate" else self.project
            parent = next((l for l in store if l["id"] == i.get("parentId")), None)
            store.append({"id": new_id, "name": i["name"], "isGroup": bool(i.get("isGroup")),
                          "parent": {"name": parent["name"]} if parent else None, "team": None})
        elif name == "projectStatusCreate":
            self.statuses.append({"id": new_id, "name": i["name"], "type": i["type"], "position": i["position"]})
        elif name == "customViewCreate":
            assert i["shared"] is True and len([k for k in i if k.endswith("ilterData")]) == 1, i
            self.view_list.append({"id": new_id, "name": i["name"], "shared": True, "team": None, "input": i,
                                   **{k: x for k, x in i.items() if k.endswith("ilterData")}})
        else:
            raise AssertionError(name)
        return {"success": True}


def run(api, *argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = lw.main(list(argv), api)
    return code, out.getvalue()


def t_dry_run_writes_nothing():
    api = FakeLinear()
    code, out = run(api, "setup")
    assert code == 1 and not api.calls and "Nothing was changed" in out, out


def t_setup_creates_everything_once():
    api = FakeLinear()
    code, out = run(api, "setup", "--apply")
    assert code == 0 and "every shared label" in out, out
    assert sorted(v["name"] for v in api.view_list) == sorted(VIEWS)
    assert [s["name"] for s in api.statuses] == M["states"]["project"]
    ids = lt.label_ids(api.issue)
    assert all(f"bau/{k}" in ids for k in M["bau"]) and "product/" in ids and "spend/capex" in ids
    assert set(lt.label_ids(api.project)) == {"spend/", "spend/capex", "spend/opex", "product/"}
    before = len(api.calls)
    assert run(api, "setup", "--apply")[0] == 0 and len(api.calls) == before
    assert run(api, "check")[0] == 0


def t_each_view_filters_the_right_kind_of_thing():
    api = FakeLinear()
    run(api, "setup", "--apply")
    sent = {v["name"]: v["input"] for v in api.view_list}
    assert "projectFilterData" in sent["Ownerless projects"] and "initiativeFilterData" in sent["Ownerless initiatives"]
    assert sent["Unclassified issues"]["filterData"]["project"] == {"null": True}
    assert sent["Waiting in Review"]["filterData"] == {"state": {"name": {"eq": "In Review"}}}


def t_an_existing_view_is_left_alone():
    api = FakeLinear()
    api.view_list.append({"id": "mine", "name": "sla health", "shared": True, "team": None})
    run(api, "setup", "--apply")
    assert [v["id"] for v in api.view_list if v["name"].lower() == "sla health"] == ["mine"]


def t_a_view_with_an_old_name_is_renamed():
    api = FakeLinear()
    run(api, "setup", "--apply")
    known = M["linear"]["views"]
    for v in api.view_list:
        if v["name"] in known:                                  # the ids the model holds, under names it has dropped
            v["id"], v["name"] = known[v["name"]], f"Drift — {v['name']}"
    code, out = run(api, "check")
    assert code == 1 and out.count("is still called 'Drift — ") == len(known), out
    api.calls.clear()
    assert run(api, "setup", "--apply")[0] == 0
    assert {n for n, _ in api.calls} == {"customViewUpdate"} and len(api.view_list) == len(VIEWS)
    assert sorted(v["name"] for v in api.view_list) == sorted(VIEWS)


def t_a_label_group_with_an_old_name_is_renamed():
    api = FakeLinear()
    run(api, "setup", "--apply")
    was = M["labels"]["bau"]["was"]
    for label in api.issue:
        if label["name"] == "bau":
            label["name"] = was
        elif label["parent"] and label["parent"]["name"] == "bau":
            label["parent"] = {"name": was}
    ids = {l["name"]: l["id"] for l in api.issue}
    code, out = run(api, "check")
    assert code == 1 and "bau/ still has its old name, flow/" in out and "bau/toil" not in out, out
    api.calls.clear()
    assert run(api, "setup", "--apply")[0] == 0 and api.calls == [("issueLabelUpdate", "bau")]
    assert ids["toil"] == lt.label_ids(api.issue)["bau/toil"]


def under_the_old_group_name():
    """A workspace set up before the group was renamed, with one view the model doesn't list."""
    api = FakeLinear()
    run(api, "setup", "--apply")
    was = M["labels"]["bau"]["was"]
    for label in api.issue:
        if label["name"] == "bau":
            label["name"] = was
        elif label["parent"] and label["parent"]["name"] == "bau":
            label["parent"] = {"name": was}
    for v in api.view_list:
        if "filterData" in v:
            v["filterData"] = lw.rename_in_filter(v["filterData"], "bau", was)
    api.calls.clear()
    return api, was


def filter_of(api, name):
    return next(v for v in api.view_list if v["name"] == name)["filterData"]


def t_renaming_a_group_carries_into_the_filters():
    api, was = under_the_old_group_name()
    mine = filter_of(api, "Unclassified issues")
    mine["assignee"] = {"null": True}                            # somebody's own adjustment
    mine["state"]["name"] = {"neq": was}                         # a state that shares the old name
    code, out = run(api, "check")
    assert code == 1 and out.count("looks for flow/ and not bau/") == 2, out
    assert run(api, "setup", "--apply")[0] == 0
    assert api.calls == [("issueLabelUpdate", "bau"), ("customViewUpdate", "Unclassified issues"),
                         ("customViewUpdate", "Project and BAU at once")], api.calls
    now = filter_of(api, "Unclassified issues")
    assert now["labels"] == {"every": {"parent": {"name": {"neq": "bau"}}}}
    assert now["assignee"] == {"null": True} and now["state"]["name"] == {"neq": was}


def t_a_filter_left_behind_by_an_earlier_rename_is_corrected():
    api, was = under_the_old_group_name()
    next(l for l in api.issue if l["name"] == was)["name"] = "bau"
    for label in api.issue:
        if label["parent"] and label["parent"]["name"] == was:
            label["parent"] = {"name": "bau"}
    assert run(api, "setup", "--apply")[0] == 0
    assert [n for n, _ in api.calls] == ["customViewUpdate"] * 2, api.calls


def t_a_refused_rename_leaves_the_filters_alone():
    api, was = under_the_old_group_name()
    api.refuse = {"issueLabelUpdate": {"bau"}}
    code, out = run(api, "setup", "--apply")
    assert code == 1 and "Linear refused" in out and not api.calls, out
    assert filter_of(api, "Unclassified issues")["labels"] == {"every": {"parent": {"name": {"neq": was}}}}


def t_somebody_elses_view_is_reported_and_not_changed():
    api, was = under_the_old_group_name()
    theirs = {"and": [{"labels": {"some": {"parent": {"name": {"in": [was, "type"]}}}}}]}
    api.view_list += [{"id": "a", "name": "Our BAU", "shared": True, "team": {"id": "x"}, "filterData": theirs},
                      {"id": "b", "name": "Private", "shared": False, "team": None, "filterData": theirs}]
    code, out = run(api, "setup", "--apply")
    assert code == 1 and "Our BAU looks for flow/ and not bau/; edit it in Linear" in out and "Private" not in out, out
    assert ("customViewUpdate", "Our BAU") not in api.calls


def t_a_private_or_team_view_with_the_name_is_by_hand():
    api = FakeLinear()
    api.view_list.append({"id": "p", "name": "SLA health", "shared": False, "team": None})
    api.view_list.append({"id": "t", "name": "Delivery ranking", "shared": True, "team": {"id": "x"}})
    code, out = run(api, "setup", "--apply")
    assert code == 1 and out.count("isn't shared with the whole workspace") == 2, out
    assert len([v for v in api.view_list if v["name"] in ("SLA health", "Delivery ranking")]) == 2


def t_a_refusal_does_not_stop_the_rest():
    api = FakeLinear()
    api.refuse = {"projectStatusCreate": {"Paused"}}
    code, out = run(api, "setup", "--apply")
    assert code == 1 and "Linear refused: the project status Paused is missing (Paused isn't allowed)" in out, out
    assert len(api.view_list) == len(VIEWS) and len(api.statuses) == len(M["states"]["project"]) - 1
    assert api.calls.count(("projectStatusCreate", "Paused")) == 1


def t_missing_things_are_reported():
    api = FakeLinear()
    run(api, "setup", "--apply")
    api.view_list = [v for v in api.view_list if v["name"] != "Violated dependencies"]
    api.statuses = [s for s in api.statuses if s["name"] != "Launching"]
    api.issue = [l for l in api.issue if l["name"] != "toil"]
    code, out = run(api, "check")
    assert code == 1 and "Violated dependencies" in out and "Launching" in out and "bau/toil" in out, out
    assert out.count("  - ") == 3, out


def t_a_label_in_the_way_is_by_hand():
    api = FakeLinear()
    api.project.append({"id": "x", "name": "Spend", "isGroup": False, "parent": None})
    code, out = run(api, "setup", "--apply")
    assert code == 1 and "isn't a group" in out and ("projectLabelCreate", "spend") not in api.calls, out


def t_a_rate_limit_stops_the_run_and_a_rerun_finishes():
    for kind in ("ratelimited", "unreachable"):
        api = FakeLinear()
        api.fail = ("projectLabelCreate", "spend", kind)
        code, out = run(api, "setup", "--apply")
        assert code == 2 and "run it again" in out and "refused" not in out and "by hand" not in out, out
        assert not api.view_list                       # it stopped; it didn't plough on
        api.fail = None
        assert run(api, "setup", "--apply")[0] == 0
        assert {"spend/capex", "spend/opex"} <= set(lt.label_ids(api.project))


def positions(api):
    return [s["name"] for s in sorted(api.statuses, key=lambda s: s["position"])]


def t_missing_statuses_go_where_the_model_has_them():
    api = FakeLinear()                                  # Linear's defaults, more or less
    for n, (name, kind) in enumerate([("Planned", "planned"), ("In Progress", "started"),
                                      ("Completed", "completed"), ("Canceled", "canceled")]):
        api.statuses.append({"id": name, "name": name, "type": kind, "position": float(n)})
    run(api, "setup", "--apply")
    assert positions(api) == M["states"]["project"], positions(api)
    api = FakeLinear()                                  # Launching added by hand, In Progress missing
    for name, kind, pos in [("Planned", "planned", 1.0), ("Launching", "started", 2.0), ("Completed", "completed", 3.0)]:
        api.statuses.append({"id": name, "name": name, "type": kind, "position": pos})
    run(api, "setup", "--apply")
    assert positions(api) == M["states"]["project"], positions(api)
    api = FakeLinear()                                  # a status of the team's own stays put
    api.statuses.append({"id": "x", "name": "On ice", "type": "paused", "position": 5.0})
    run(api, "setup", "--apply")
    assert [n for n in positions(api) if n != "On ice"] == M["states"]["project"]


def t_a_status_of_the_wrong_type_is_by_hand():
    api = FakeLinear()
    run(api, "setup", "--apply")
    next(s for s in api.statuses if s["name"] == "Paused")["type"] = "started"
    before = len(api.calls)
    code, out = run(api, "setup", "--apply")
    assert code == 1 and "Paused has Linear's type started and should be paused" in out, out
    assert len(api.calls) == before


def t_a_model_out_of_step_is_a_plain_message():
    for change, expect in [
        (lambda m: m["states"].__setitem__("project", M["states"]["project"] + ["On Hold"]), "a Linear type for On Hold"),
        (lambda m: m["workspace"].__setitem__("project_labels", ["spend", "colour"]), "names colour"),
        (lambda m: m["workspace"]["views"][0].__setitem__("lists", "cycles"), "lists 'cycles'"),
        (lambda m: m["workspace"]["views"][0].pop("filter"), "has no filter"),
    ]:
        m = model.load()
        change(m)
        try:
            lw.workspace_gaps([], [], [], [], m)
            raise AssertionError(f"no error for {expect}")
        except lt.LinearError as err:
            assert expect in str(err), err
    lw.check_spec(M)


def t_label_names_match_whatever_their_case():
    m = model.load()
    m["labels"]["product"]["values"] = ["Payments", "Lending"]
    api = FakeLinear()
    with contextlib.redirect_stdout(io.StringIO()):
        left, refused = lw.setup(api, m)
    assert not left and not refused, [g.message for g in left]
    assert [c for c in api.calls if c[1] == "Payments"] == [("issueLabelCreate", "Payments"), ("projectLabelCreate", "Payments")]


def with_own(**own):
    m = model.load()
    m["own_labels"] = own
    return model.with_own_labels(m)


def t_your_own_label_groups_are_created():
    m = with_own(region={"goes_on": "projects and their issues", "applies_to": ["issues", "projects"], "values": ["emea", "apac"]},
                 funding={"goes_on": "projects", "applies_to": ["projects"], "values": "open"},
                 channel={"goes_on": "BAU issues", "values": ["email"]})
    api = FakeLinear()
    with contextlib.redirect_stdout(io.StringIO()):
        left, refused = lw.setup(api, m)
    assert not left and not refused, [g.message for g in left]
    issue, project = set(lt.label_ids(api.issue)), set(lt.label_ids(api.project))
    assert {"region/emea", "region/apac", "channel/email"} <= issue and "funding/" not in issue
    assert {"region/emea", "region/apac", "funding/"} <= project and "channel/" not in project
    assert "| `region/*` | `emea` · `apac` | projects and their issues |" in model.expand("{{ own_labels }}", m)


def t_a_bad_label_group_of_your_own_is_a_plain_message():
    for own, expect in [({"BAU": {"goes_on": "x", "values": ["a"]}}, "has the name of a group"),
                        ({"region": {"goes_on": "x", "values": []}}, "needs values"),
                        ({"region": {"values": ["a"]}}, "needs goes_on"),
                        ({"region": {"goes_on": "x", "values": ["a"], "applies_to": ["cycles"]}}, "can only list")]:
        try:
            with_own(**own)
        except ValueError as err:
            assert expect in str(err), err
            continue
        raise AssertionError(f"no error for {own}")


def t_the_example_in_the_model_file_works():
    text = model.MODEL_FILE.read_text(encoding="utf-8")
    example = re.search(r"^#   own_labels:\n(?:#    .+\n)+", text, re.MULTILINE).group(0)
    own = yaml.safe_load(re.sub(r"^#   ", "", example, flags=re.MULTILINE))["own_labels"]
    m = with_own(**own)
    assert "| `region/*` | `emea` · `apac` | Projects and their issues |" in model.expand("{{ own_labels }}", m)
    assert "region" in m["workspace"]["project_labels"]


def t_a_refusal_with_brackets_in_its_name_is_listed_once():
    m = model.load()
    m["workspace"]["views"][0]["name"] = "Unclassified (open) issues"
    api = FakeLinear()
    api.refuse = {"customViewCreate": {"Unclassified (open) issues"}}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        left, refused = lw.setup(api, m)
        lw.report(left, refused, note=False)
    listed = [line for line in out.getvalue().split("\n") if line.startswith("  - ") and "Unclassified (open)" in line]
    assert len(listed) == 1 and "Linear refused" in listed[0], out.getvalue()


def t_every_view_names_a_known_kind():
    for view in M["workspace"]["views"]:
        assert view["lists"] in lw.FILTER_FIELD and view["filter"] and view["about"], view["name"]
    assert len(set(v.lower() for v in VIEWS)) == len(VIEWS)
    assert set(M["workspace"]["project_status_types"]) == set(M["states"]["project"])


def main() -> int:
    tests = [(n[2:].replace("_", " "), f) for n, f in globals().items() if n.startswith("t_")]
    failed = 0
    for name, test in tests:
        try:
            test()
            print(f"  ✓ {name}")
        except AssertionError as err:
            failed += 1
            print(f"  ✗ {name}: {err}")
    print(f"\n{len(tests) - failed}/{len(tests)} workspace checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
