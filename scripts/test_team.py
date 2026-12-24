#!/usr/bin/env python3
"""Exercise the team script against an in-memory workspace, with no Linear account.

    task team:test      # or: python scripts/test_team.py
"""
import contextlib
import io
import itertools
import sys
import urllib.error
import urllib.request

import linear_team as lt
import model

M = model.load()
TPL = M["team"]["template"]["key"]


class FakeLinear(lt.Api):
    """Just enough of Linear to create a team and bring it into line."""

    refuse = ()            # mutations Linear declines, answering success: false
    sla_error = None       # an error to raise when the SLA rules are read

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
                "inheritWorkflowStatuses": False, "parent": None,
                "states": {"nodes": []}, "templates": {"nodes": []}, "members": {"nodes": [{"id": "me"}]}}
        for i, (name_, kind) in enumerate([("Backlog", "backlog"), ("Todo", "unstarted"), ("In Progress", "started"),
                                           ("Done", "completed"), ("Canceled", "canceled"), ("Duplicate", "duplicate")]):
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
        if self.sla_error:
            raise self.sla_error
        return self.rules if self.sla_readable else None

    def user_id(self, email):
        return "user-1" if email == "known@example.com" else None

    def mutate(self, name, v):
        self.calls.append(name)
        if name in self.refuse:
            return {"success": False}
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
            assert i["type"] not in ("triage", "duplicate"), "Linear's API won't create this kind of state"
            team["states"]["nodes"].append({"id": self._id(), "name": i["name"], "type": i["type"],
                                            "position": i.get("position", 99.0)})
        elif name == "issueLabelUpdate":
            group = next(l for l in self.label_list if l["id"] == v["id"])
            for label in self.label_list:
                if label["parent"] and label["parent"]["name"] == group["name"]:
                    label["parent"] = {"name": i["name"]}
            group["name"] = i["name"]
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


def t_a_missing_duplicate_state_is_left_to_a_person():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    states = api.team_list[0]["states"]["nodes"]
    states[:] = [s for s in states if s["name"] != "Duplicate"]
    api.calls.clear()
    code, out = run(api, "align", "PAY", "--apply")
    assert code == 1 and "the shared state Duplicate is missing" in out and not api.calls, (out, api.calls)


def t_an_old_label_group_is_renamed():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    for label in api.label_list:
        if label["name"] == "bau":
            label["name"] = "flow"
        elif label["parent"] and label["parent"]["name"] == "bau":
            label["parent"] = {"name": "flow"}
    count = len(api.label_list)
    run(api, "align", "PAY", "--apply")
    assert "issueLabelUpdate" in api.calls and len(api.label_list) == count and "bau/toil" in lt.label_ids(api.label_list)


def t_a_removal_rule_above_ours_is_reported():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    ids = lt.label_ids(api.label_list)

    def rule(name, label=None, removes=False):
        return {"name": name, "removesSla": removes, "conditions": {"labels": {"some": {"id": {"eq": ids[label]}}}} if label else {}}
    ours = [rule(k, f"bau/{k}") for k in M["sla_required"]]
    linears = rule("Medium, Low or none", removes=True)
    team, labels = api.team_list[0], api.label_list
    def sla(rules):
        return [g.message for g in lt.team_gaps(team, labels, rules, M) if g.check == "sla"]
    assert sla([*ours, linears]) == []
    assert len(sla([linears, *ours])) == len(ours) and "comes before" in sla([linears, *ours])[0]
    assert sla([rule("tidy queries", "bau/query", removes=True), *ours]) == []      # another kind's rule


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
    assert "<!--" not in by_name["Incident"]["description"]
    assert by_name["Incident"]["description"].endswith(f"## Plan\n{lt.PLAN_PROMPT}\n")


def sub_team(inherits_states=True):
    """A parent that isn't set up yet, and a sub-team under it."""
    api = FakeLinear()
    top = api.new_team("TOP")
    api.new_team("SUB", inheritWorkflowStatuses=inherits_states, parent={"id": top["id"], "key": "TOP"})
    return api, top, api.team_list[1]


def t_a_sub_team_waits_for_its_parent():
    api, top, sub = sub_team()
    _, out = run(api, "align", "SUB", "--apply")
    assert not sub["templates"]["nodes"] and "Planning" not in [s["name"] for s in sub["states"]["nodes"]], out
    assert "task team:align -- TOP" in out, out
    run(api, "align", "TOP", "--apply")
    assert len(top["templates"]["nodes"]) == len(M["bau"])
    assert "templates" not in checks(api, "SUB"), "the parent's templates count for the sub-team"


def t_a_sub_team_with_its_own_states_gets_them():
    api, _, sub = sub_team(inherits_states=False)
    run(api, "align", "SUB", "--apply")
    assert "Planning" in [s["name"] for s in sub["states"]["nodes"]]


def t_a_parent_that_chose_to_differ_does_not_hold_up_its_sub_team():
    api, top, sub = sub_team()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")      # makes the labels
    m = {**M, "team": {**M["team"], "differences": {"TOP": {"templates": "none", "states": "its own"}}}}
    gaps = lt.team_gaps(sub, api.label_list, [], m, above=[top])
    wanted = [g for g in gaps if g.check in ("templates", "states") and "Triage" not in g.message]
    assert wanted and all(g.action for g in wanted), wanted


def t_ancestors_stop_at_a_team_the_key_cannot_see():
    a, b = {"id": "a", "parent": {"id": "hidden"}}, {"id": "b", "parent": {"id": "a"}}
    assert lt.ancestors(b, [a, b]) == [a] and lt.ancestors(a, [a, b]) == []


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


def t_template_team_is_copied_and_held_to_the_standard():
    api = FakeLinear()
    run(api, "template", "--apply")
    assert checks(api, TPL) == ["duty", "sla"], checks(api, TPL)   # it is a working team: no exemptions
    api.team_list[0]["members"]["nodes"] = []
    assert checks(api, TPL) == ["duty", "members", "sla"], checks(api, TPL)
    api.team_list[0]["members"]["nodes"] = [{"id": "me"}]
    run(api, "template", "--apply", "--duty", "known@example.com")
    assert checks(api, TPL) == ["sla"], checks(api, TPL)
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


def t_a_refused_change_is_not_called_fixed():
    api = FakeLinear()
    api.new_team("PAY")
    api.refuse = ("teamUpdate",)
    code, out = run(api, "align", "PAY", "--apply")
    assert code == 2 and "fixed" not in out and "did not carry out teamUpdate" in out, out
    api = FakeLinear()
    api.refuse = ("teamCreate",)
    code, out = run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    assert code == 2 and "created" not in out, out


def t_sla_rule_must_really_cover_the_kind():
    rule = lambda name, conditions=None: {"name": name, "conditions": conditions or {}}
    assert not lt.covers(rule("Unsupported regions"), "support", "L1")
    assert lt.covers(rule("Customer support"), "support", "L1")
    assert lt.covers(rule("P1", {"labels": {"in": ["L1"]}}), "support", "L1")
    assert not lt.covers(rule("Support", {"labels": {"nin": ["L1"]}}), "support", "L1")
    assert not lt.covers(rule("Everything else", {"not": {"labels": ["L1"]}}), "support", "L1")
    assert lt.covers(rule("Support"), "support", None)


def t_sla_read_failure_is_not_blamed_on_the_plan():
    api = FakeLinear()
    api.new_team("PAY")
    api.sla_error = lt.LinearError("slow down", "ratelimited")
    code, out = run(api, "check", "PAY")
    assert code == 2 and "slow down" in out and "plan" not in out, out


def t_real_api_sorts_sla_errors():
    class Stub(lt.Api):
        def __init__(self, err):
            self.err = err

        def gql(self, q, variables=None):
            raise self.err
    assert Stub(lt.LinearError("no", "feature not accessible")).sla_rules("t") is None
    assert Stub(lt.LinearError("no", "Forbidden")).sla_rules("t") is None
    try:
        Stub(lt.LinearError("slow down", "ratelimited")).sla_rules("t")
        raise AssertionError("a rate limit was swallowed")
    except lt.LinearError:
        pass


def t_network_failure_is_a_plain_message():
    import os
    real, os.environ["LINEAR_API_KEY"] = urllib.request.urlopen, "x"

    def answer(body):
        return lambda *a, **k: contextlib.closing(io.BytesIO(body))
    try:
        for fake, expect in [
            (lambda *a, **k: (_ for _ in ()).throw(urllib.error.URLError("no route")), "couldn't reach Linear"),
            (lambda *a, **k: (_ for _ in ()).throw(TimeoutError("timed out")), "couldn't reach Linear"),
            (answer(b"<html>"), "wasn't JSON"),
            (answer(b"{}"), "no data"),
            (answer(b'{"errors": [{"message": "Query too complex"}]}'), "Query too complex"),
        ]:
            urllib.request.urlopen = fake
            try:
                lt.Api().gql("query { viewer { id } }")
                raise AssertionError(f"no error for {expect}")
            except lt.LinearError as err:
                assert expect in str(err), err
    finally:
        urllib.request.urlopen = real
        del os.environ["LINEAR_API_KEY"]


def t_labels_match_whatever_their_case():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    before = len(api.label_list)
    for lb in api.label_list:
        if lb["isGroup"]:
            lb["name"] = lb["name"].capitalize()
        elif lb["parent"]:
            lb["parent"]["name"] = lb["parent"]["name"].capitalize()
    run(api, "align", "PAY", "--apply")
    assert len(api.label_list) == before and checks(api, "PAY") == ["duty", "sla"]


def t_a_label_in_the_way_is_left_to_a_person():
    api = FakeLinear()
    api.label_list.append({"id": "x1", "name": "bau", "isGroup": False, "parent": None, "team": None})
    api.label_list.append({"id": "x2", "name": "type", "isGroup": True, "parent": None, "team": None})
    api.label_list.append({"id": "x3", "name": "Bug", "isGroup": False, "parent": None, "team": None})
    api.label_list.append({"id": "x4", "name": "spike", "isGroup": False, "parent": None, "team": {"id": "t"}})
    code, out = run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    assert code == 1, out                              # it finishes, and lists what is left
    assert "isn't a group" in out and "outside the type/ group" in out and "belongs to one team" in out, out
    created = [l["name"] for l in api.label_list if l["id"].startswith("id-")]
    assert "bau" not in created and "bug" not in created and "spike" not in created, created


def t_missing_description_file_is_a_finding():
    api = FakeLinear()
    run(api, "new", "--name", "Payments", "--key", "PAY", "--apply")
    api.team_list[0]["templates"]["nodes"] = []
    bau = {**M["bau"], "incident": {**M["bau"]["incident"], "template": {"description": "template-nope"}}}
    gaps = lt.check_all(api, {**M, "bau": bau}, ["PAY"])["PAY"]
    assert any("template-nope.md doesn't exist" in g.message and g.action is None for g in gaps)


def t_align_reports_what_is_really_left():
    api = FakeLinear()
    api.new_team("PAY")
    real, passes = lt.apply, []
    lt.apply = lambda a, gaps: passes.append(1) or real(a, gaps) or 1      # every pass claims progress
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            gaps = lt.align(api, "PAY", M, write=True)
    finally:
        lt.apply = real
    assert len(passes) == 6 and sorted({g.check for g in gaps}) == ["duty", "sla"], (passes, gaps)


def t_template_command_gives_no_circular_hint():
    _, out = run(FakeLinear(), "template", "--apply")
    assert "run `task team:template" not in out, out
    _, out = run(FakeLinear(), "new", "--name", "Payments", "--key", "PAY")
    assert "run `task team:template" in out, out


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
