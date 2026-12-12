#!/usr/bin/env python3
"""Exercise the team script against an in-memory workspace, with no Linear account.

    task team:test      # or: python scripts/test_team.py
"""
import contextlib
import io
import itertools
import sys

import linear_team as lt
import model

M = model.load()
TPL = M["team"]["template"]["key"]


class FakeLinear(lt.Api):
    """Just enough of Linear to create a team and bring it into line."""

    def __init__(self, sla_readable=True):
        self.ids = itertools.count(1)
        self.team_list, self.label_list, self.rules, self.calls = [], [], [], []
        self.sla_readable = sla_readable

    def _id(self):
        return f"id-{next(self.ids)}"

    def new_team(self, key, name="T", **settings):
        team = {"id": self._id(), "key": key, "name": name, "triageEnabled": False,
                "requirePriorityToLeaveTriage": False, "cyclesEnabled": False, "cycleDuration": 2,
                "autoCloseParentIssues": False, "triageResponsibility": None,
                "states": {"nodes": []}, "templates": {"nodes": []}, "members": {"nodes": [{"id": "me"}]}}
        for i, (name_, kind) in enumerate([("Backlog", "backlog"), ("Todo", "unstarted"), ("In Progress", "started"),
                                           ("Done", "completed"), ("Canceled", "canceled"), ("Duplicate", "canceled")]):
            team["states"]["nodes"].append({"id": self._id(), "name": name_, "type": kind, "position": float(i)})
        self.team_list.append(team)
        self._set(team, settings)
        return team

    def _set(self, team, settings):
        team.update(settings)
        names = [s["name"] for s in team["states"]["nodes"]]
        if team["triageEnabled"] and "Triage" not in names:      # Linear adds the state itself
            team["states"]["nodes"].append({"id": self._id(), "name": "Triage", "type": "triage", "position": 0.0})

    def teams(self):
        return self.team_list

    def labels(self):
        return self.label_list

    def sla_rules(self, team_id):
        return self.rules if self.sla_readable else None

    def user_id(self, email):
        return "user-1" if email == "known@example.com" else None

    def mutate(self, name, v):
        self.calls.append(name)
        i = v.get("input", {})
        if name == "teamCreate":
            unknown = set(i) - {"name", "key", "cycleDuration", "cycleStartDay", "cycleCooldownTime"} - lt.CREATE_FIELDS
            assert not unknown, f"teamCreate was sent {unknown}"
            team = self.new_team(i["key"], i["name"], **{k: i[k] for k in i if k not in ("name", "key")})
            source = next((t for t in self.team_list if t["id"] == v.get("copy")), None)
            if source:                                            # copied settings win, as Linear documents
                self._set(team, {k: source[k] for k in lt.SETTING_CHECK})
        elif name == "teamUpdate":
            self._set(next(t for t in self.team_list if t["id"] == v["id"]), i)
        elif name == "workflowStateCreate":
            team = next(t for t in self.team_list if t["id"] == i["teamId"])
            team["states"]["nodes"].append({"id": self._id(), "name": i["name"], "type": i["type"],
                                            "position": i.get("position", 99.0)})
        elif name == "issueLabelCreate":
            parent = next((l for l in self.label_list if l["id"] == i.get("parentId")), None)
            self.label_list.append({"id": self._id(), "name": i["name"], "isGroup": bool(i.get("isGroup")),
                                    "parent": {"name": parent["name"]} if parent else None, "team": None})
        elif name == "templateCreate":
            team = next(t for t in self.team_list if t["id"] == i["teamId"])
            team["templates"]["nodes"].append({"id": self._id(), "name": i["name"], "type": i["type"],
                                               "templateData": i["templateData"]})
        elif name == "triageResponsibilityCreate":
            next(t for t in self.team_list if t["id"] == i["teamId"])["triageResponsibility"] = {"id": self._id()}
        else:
            raise AssertionError(f"unexpected mutation {name}")
        return {"success": True}


def run(api, *argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = lt.main(list(argv), api)
    return code, out.getvalue()


def checks(api, key):
    return sorted({g.check for g in lt.check_all(api, M, [key])[key]})


def t_dry_run_writes_nothing():
    api = FakeLinear()
    code, out = run(api, "new", "--name", "Payments", "--key", "PAY")
    assert code == 0 and not api.calls and not api.team_list, out
    assert "Nothing was changed" in out


def t_new_team_matches_all_but_the_manual_parts():
    api = FakeLinear()
    code, out = run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    assert checks(api, "PAY") == ["duty", "sla"], (checks(api, "PAY"), out)
    assert code == 1                                  # the by-hand items are still open
    team = api.team_list[0]
    names = [s["name"] for s in team["states"]["nodes"]]
    assert all(s in names for s in M["states"]["issue"]), names
    assert len(team["templates"]["nodes"]) == len(M["bau"])
    planning = next(s for s in team["states"]["nodes"] if s["name"] == "Planning")
    assert planning["type"] == "backlog" and planning["position"] == 0.5


def t_templates_set_label_and_priority():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    ids = lt.label_ids(api.label_list)
    by_name = {t["name"]: t["templateData"] for t in api.team_list[0]["templates"]["nodes"]}
    assert by_name["Incident"]["labelIds"] == [ids["bau/incident"]] and by_name["Incident"]["priority"] == 1
    assert "priority" not in by_name["Vulnerability"]
    assert by_name["Defect"]["description"].startswith("## What's broken?")
    assert "<!--" not in by_name["Incident"]["description"].split("## Plan")[0]


def t_second_run_changes_nothing():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    before = len(api.calls)
    run(api, "align", "PAY", "--apply")
    assert len(api.calls) == before, api.calls[before:]


def t_duty_and_sla_close_the_last_gaps():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply", "--duty", "known@example.com")
    assert checks(api, "PAY") == ["sla"]
    ids = lt.label_ids(api.label_list)
    api.rules = [{"name": "Incident", "removesSla": False, "conditions": {}},
                 {"name": "Critical vuln", "removesSla": False, "conditions": {"labels": [ids["bau/vulnerability"]]}},
                 {"name": "Support", "removesSla": True, "conditions": {}}]
    assert [g.message for g in lt.check_all(api, M, ["PAY"])["PAY"]][0].startswith("no SLA rule covers bau/support")
    api.rules[2]["removesSla"] = False
    assert run(api, "check", "PAY")[0] == 0


def t_unknown_duty_email_stops_before_writing():
    api = FakeLinear()
    code, out = run(api, "new", "--name", "Payments", "--key", "PAY", "--apply", "--duty", "nobody@example.com")
    assert code == 2 and not api.calls, out


def t_template_team_is_copied_and_exempt():
    api = FakeLinear()
    run(api, "template", "--apply")
    assert checks(api, TPL) == ["sla"], checks(api, TPL)      # duty and members are accepted differences
    api.team_list[0]["members"]["nodes"] = []
    assert checks(api, TPL) == ["sla"]
    _, out = run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    assert "copying its settings from" in out, out


def t_drift_is_reported_and_repaired():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    team = api.team_list[0]
    team["cyclesEnabled"] = team["autoCloseParentIssues"] = False
    team["states"]["nodes"] = [s for s in team["states"]["nodes"] if s["name"] != "In Review"]
    assert checks(api, "PAY") == ["cycles", "duty", "parents", "sla", "states"]
    code, out = run(api, "align", "PAY")
    assert "Nothing was changed" in out and not team["cyclesEnabled"]
    run(api, "align", "PAY", "--apply")
    assert checks(api, "PAY") == ["duty", "sla"]


def t_accepted_difference_is_not_reported():
    api = FakeLinear()
    api.new_team("KAN")
    m = {**M, "team": {**M["team"], "differences": {"KAN": {"cycles": "a kanban team"}}}}
    found = {g.check for g in lt.check_all(api, m, ["KAN"])["KAN"]}
    assert "cycles" not in found and "triage" in found


def t_unreadable_sla_rules_are_a_finding():
    api = FakeLinear(sla_readable=False)
    api.new_team("PAY")
    assert any("couldn't be read" in g.message for g in lt.check_all(api, M, ["PAY"])["PAY"])


def t_unknown_team_is_an_error():
    assert run(FakeLinear(), "check", "NOPE")[0] == 2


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
    print(f"\n{len(tests) - failed}/{len(tests)} team checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
