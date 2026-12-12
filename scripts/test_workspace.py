#!/usr/bin/env python3
"""Exercise the workspace script against an in-memory workspace, with no Linear account.

    task workspace:test      # or: python scripts/test_workspace.py
"""
import contextlib
import io
import itertools
import sys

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
        self.calls.append((name, i["name"]))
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
            self.view_list.append({"id": new_id, "name": i["name"], "shared": True, "team": None, "input": i})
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
