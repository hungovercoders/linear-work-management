#!/usr/bin/env python3
"""Exercise every one of the doctor's checks without a Linear workspace.

    task doctor:test      # or: python scripts/test_doctor.py
"""
import contextlib
import datetime
import io
import re
import sys

import linear_doctor as doctor
import linear_team
import model
from linear_api import LinearError

SKILLS = model.ROOT / "skills"
NOW = datetime.datetime(2026, 12, 9, 12, 0, tzinfo=datetime.timezone.utc)      # a Wednesday
MEASURED = "## Key Results\n\n| Key Result | Baseline | Target | Evidence |\n|---|---|---|---|\n| Activation | 22% | 30% | TBD |\n"
COMMITTED = "## Key Results\n\n| Key Result | Definition of Done | Evidence |\n|---|---|---|\n| SOC 2 report | Type II report issued | TBD |\n"
DELTA = "## Key Results it moves\n\n| Initiative | Key Result | Delta (baseline → target) |\n|---|---|---|\n| Onboarding | Activation | 22% → 30% |\n"


def ago(days=0, hours=0):
    return (NOW - datetime.timedelta(days=days, hours=hours)).isoformat().replace("+00:00", "Z")


def labels(*pairs):
    return {"nodes": [{"name": n, "parent": {"name": g}} for g, n in pairs]}


def issue(*, bau=(), project=False, state="In Progress", kind="started", sla=None, parent=None, **more):
    return {"parent": parent, "identifier": "GRI-1", "title": "t", "url": "u", "state": {"name": state, "type": kind},
            "project": {"id": "p"} if project else None, "slaBreachesAt": sla, "createdAt": ago(90),
            "updatedAt": ago(), "labels": labels(*[("bau", b) for b in bau]), **more}


def initiative(**more):
    return {"name": "Onboarding", "url": "u", "status": "Active", "targetDate": "2026-12-31", "description": "",
            "content": MEASURED, "owner": {"displayName": "Sam"}, "lastUpdate": {"nodes": [{"createdAt": ago(2)}]}, **more}


def project(kind="started", status="In Progress", **more):
    return {"name": "Emails", "url": "u", "startDate": "2026-12-01", "targetDate": "2026-12-31", "description": "",
            "content": DELTA, "status": {"name": status, "type": kind}, "lead": {"displayName": "Sam"},
            "lastUpdate": {"nodes": [{"createdAt": ago(2)}]}, **more}


def rules(found):
    return [re.split(r" — ", rule)[0] for rule, _ in found]


def expect(found, *want):
    assert rules(found) == list(want), (rules(found), want)


def t_rule_3_and_missing_slas():
    f = doctor.issue_findings
    expect(f(issue(project=True)))
    expect(f(issue()), "rule 3")
    expect(f(issue(project=True, bau=["defect"])), "rule 3")
    expect(f(issue(bau=["defect", "query"])), "rule 3")
    expect(f(issue(kind="triage")))
    expect(f(issue(bau=["incident"])), "BAU with no SLA")
    expect(f(issue(bau=["vulnerability"])), "BAU with no SLA")
    expect(f(issue(bau=["support"], sla=ago())))
    expect(f(issue(bau=["query"])))


def t_a_sub_issue_is_classified_by_its_parent():
    f = doctor.issue_findings
    expect(f(issue(parent=issue(project=True))))
    expect(f(issue(parent=issue(bau=["defect"]))))
    expect(f(issue(parent=issue())), "rule 3")


def t_a_duplicate_is_not_open():
    assert '"duplicate"' in doctor.Q_ISSUES.split("nin:")[1].split("]")[0]
    for view in model.load()["workspace"]["views"]:
        closed = view["filter"].get("state", {}).get("type", {}).get("nin")
        assert not closed or view["lists"] != "issues" or "duplicate" in closed, view["name"]


def t_an_unfilled_template_states_no_key_result():
    for skill in ("linear-initiative", "linear-project"):
        blank = (SKILLS / skill / "template.md").read_text(encoding="utf-8")
        assert not doctor.has_key_results(blank) and not doctor.has_kr_delta(blank), skill
    expect(doctor.initiative_findings(initiative(content=(SKILLS / "linear-initiative/template.md").read_text())), "rule 1")
    expect(doctor.project_findings(project(content=(SKILLS / "linear-project/template.md").read_text())), "rule 2")


def t_a_filled_template_does():
    blank = (SKILLS / "linear-initiative/template.md").read_text(encoding="utf-8")
    measured = blank.replace("| <metric>   | <from>   | <to>   |", "| Activation | 22% | 30% |")
    committed = blank.replace("| <deliverable> | <concrete criteria that prove it shipped> |", "| SOC 2 | Report issued |")
    assert measured != blank != committed
    assert doctor.has_key_results(measured) and doctor.has_key_results(committed)
    filled = (SKILLS / "linear-project/template.md").read_text(encoding="utf-8").replace(
        "| <initiative> | <KR it moves> | <from → to> |", "| Onboarding | Activation | 22% → 30% |")
    assert doctor.has_kr_delta(filled)
    example = re.sub(r"^ *> ?", "", (model.ROOT / "docs/examples.md").read_text(encoding="utf-8"), flags=re.M)
    before, after = example.split("## 2. The project")
    assert len(doctor.key_result_lines(before)) == 3 and doctor.has_kr_delta(after)


def t_key_results_written_other_ways():
    yes, delta = doctor.has_key_results, doctor.has_kr_delta
    assert yes(COMMITTED) and delta(COMMITTED) and delta(MEASURED)
    assert yes("## Key Results\n- Activation from 22% to 30%\n") and delta("## Key Results\n- Activation from 22% to 30%\n")
    assert yes("**Key Results**\n\n1. SOC 2 report issued\n")
    assert yes("Key Results: activation 22% → 30%")
    assert delta("Moves the activation Key Result, 22% → 30%.")
    assert not yes("We will add key results later.") and not yes("") and not yes(None)
    assert not yes("## Key Results\n\nTBD\n\n## Context\n\n- 4 teams\n")
    assert not yes("## Key Results\n\n| Key Result | Baseline | Target | Evidence |\n|---|---|---|---|\n| Activation | TBD | TBD | |\n")
    assert not delta("The pipeline goes source → store.") and not delta("We are committed to this.")
    assert not delta("## Key Results it moves\n\n- Activation\n")


def t_initiatives():
    f = doctor.initiative_findings
    expect(f(initiative()))
    expect(f(initiative(content="A theme.")), "rule 1")
    expect(f(initiative(owner=None)), "rule 4")
    expect(f(initiative(targetDate=None)), "rule 5")
    expect(f(initiative(status="Planned", targetDate=None)), "rule 5")
    expect(f(initiative(status="Proposed", targetDate=None)))
    expect(f(initiative(lastUpdate={"nodes": []})), "stale updates")
    expect(f(initiative(lastUpdate={"nodes": [{"createdAt": ago(36)}]})), "stale updates")
    expect(f(initiative(content=MEASURED + "\nOwner: Sam\n")), "native fields in prose")


def t_projects():
    f = doctor.project_findings
    expect(f(project()))
    expect(f(project(content="Send emails.")), "rule 2")
    expect(f(project(startDate=None)), "rule 5")
    expect(f(project(lead=None)), "rule 4")
    expect(f(project(lastUpdate={"nodes": [{"createdAt": ago(11)}]})), "stale updates")
    expect(f(project(content=DELTA + "\nStatus: fine\n")), "native fields in prose")
    expect(f(project("backlog", "Idea", content="An idea.", startDate=None, targetDate=None, lastUpdate={"nodes": []})))
    expect(f(project("planned", "Planned", lastUpdate={"nodes": []})))


def t_finished_work_is_left_alone():
    bare = {"content": "Lead: nobody", "lastUpdate": {"nodes": []}, "targetDate": None}
    for status in ("Completed", "Canceled"):
        expect(doctor.initiative_findings(initiative(status=status, owner=None, **bare)))
        expect(doctor.project_findings(project(status.lower(), status, lead=None, **bare)))
    view = next(v for v in model.load()["workspace"]["views"] if v["name"] == "Ownerless initiatives")
    assert set(view["filter"]["status"]["nin"]) == doctor.CLOSED_INITIATIVES


def t_long_waits():
    f = doctor.wait_findings
    expect(f(issue(state="Todo", updatedAt=ago(13))))
    expect(f(issue(state="Todo", updatedAt=ago(15))), "languishing issues")
    expect(f(issue(state="In Review", updatedAt=ago(6))), "languishing issues")
    expect(f(issue(state="Backlog", kind="backlog", updatedAt=ago(400))))


def t_triage_decisions_are_timed():
    def waiting(*bau, hours=0, **more):
        return doctor.wait_findings(issue(bau=bau, state="Triage", kind="triage", startedTriageAt=ago(hours=hours), **more))
    expect(waiting("incident", hours=0.5))
    expect(waiting("incident", hours=2), "undecided in Triage")
    expect(waiting("support", hours=20))
    expect(waiting("support", hours=30), "undecided in Triage")
    expect(waiting("defect", hours=30))
    expect(waiting("defect", hours=50), "undecided in Triage")
    expect(waiting(hours=30))                                                  # no label yet: the longest limit
    expect(waiting(hours=50), "undecided in Triage")
    expect(waiting("defect", hours=50, snoozedUntilAt=ago(-1)))
    expect(waiting("defect", hours=50, snoozedUntilAt=ago(1)), "undecided in Triage")


def t_weekends_do_not_count():
    friday, monday = NOW + datetime.timedelta(days=2), NOW + datetime.timedelta(days=5)
    assert doctor.working_days(friday, monday) == 1.0 and doctor.working_days(NOW, NOW) == 0


def t_taxonomy():
    every = [{"name": v, "parent": {"name": g}} for g, vs in doctor.EXPECTED_LABELS.items() for v in (vs or {"x"})]
    assert doctor.taxonomy_findings(every) == ([], True)
    found, whole = doctor.taxonomy_findings([lb for lb in every if lb["name"] != "toil"])
    assert whole and [m for _, m in found] == ["label `bau/toil` is missing"]
    old = [{**lb, "parent": {"name": "flow"}} if lb["parent"]["name"] == "bau" else lb for lb in every]
    found, whole = doctor.taxonomy_findings(old)
    assert not whole and len(found) == 1 and "still calls it `flow/`" in found[0][1], found


def t_only_a_missing_bau_group_stops_rule_3():
    every = [{"name": v, "parent": {"name": g}} for g, vs in doctor.EXPECTED_LABELS.items() for v in (vs or {"x"})]
    rest = [lb for lb in every if lb["parent"]["name"] != "product"]
    found, checkable = doctor.taxonomy_findings(rest)
    assert checkable and [m for _, m in found] == ["label group `product/` is missing entirely"]
    empty = {"name": "product", "isGroup": True, "parent": None}          # there, with no products yet
    assert doctor.taxonomy_findings(rest + [empty]) == ([], True)


def t_setup_and_guide():
    gap = linear_team.Gap("cycles", "cycles are off")
    label = linear_team.Gap("labels", "the label bau/toil is missing")

    def down():
        raise LinearError("slow down")
    expect(doctor.setup_findings(lambda: {"PAY": [gap], "OPS": []}, lambda: [label]), "team setup")
    found = doctor.setup_findings(down, down)
    assert len(found) == 2 and all("not checkable: slow down" in m for _, m in found)
    guide, day = model.load()["guide"], datetime.timedelta(days=1)
    last = max(guide["linear_checked"], guide["practices_reviewed"])
    assert doctor.guide_findings(guide, last) == []
    assert len(doctor.guide_findings(guide, last + day * 101)) == 2


class Workspace(doctor.linear_api.Client):
    """Answers the doctor's four queries. Team and workspace checks are replaced."""

    def __init__(self, **lists):
        self.lists = lists

    def pages(self, q, root, variables=None):
        if self.lists.get("down"):
            raise LinearError("couldn't reach Linear")
        return self.lists.get(root, [])


def run(api, *argv):
    out, real = io.StringIO(), doctor.setup_findings
    doctor.setup_findings = lambda *a: []
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = doctor.main(list(argv), api)
    finally:
        doctor.setup_findings = real
    return code, out.getvalue()


def t_the_whole_run():
    every = [{"name": v, "parent": {"name": g}} for g, vs in doctor.EXPECTED_LABELS.items() for v in (vs or {"x"})]
    code, out = run(Workspace(issueLabels=every, initiatives=[initiative()], projects=[project()], issues=[issue(project=True)]))
    assert code == 0 and "Clean bill of health" in out, out
    code, out = run(Workspace(issueLabels=[], issues=[issue(), issue(state="Todo", updatedAt=ago(20))]))
    assert code == 1 and "not checkable: the workspace has no `bau/*` labels" in out and "languishing issues (1)" in out, out
    assert "unclassified" not in out, out
    assert run(Workspace(down=True))[0] == 2


def t_counts_name_nothing():
    secret = initiative(name="Secret plan", url="https://linear.app/secret", content="", owner=None)
    code, out = run(Workspace(initiatives=[secret]), "--counts")
    assert code == 1 and "ecret" not in out and "- rule 1 — initiatives declare Key Results: 1" in out, out


def main() -> int:
    doctor.now = lambda: NOW
    tests = [(n[2:].replace("_", " "), f) for n, f in globals().items() if n.startswith("t_")]
    failed = 0
    for name, test in tests:
        try:
            test()
            print(f"  ✓ {name}")
        except AssertionError as err:
            failed += 1
            print(f"  ✗ {name}: {err}")
    print(f"\n{len(tests) - failed}/{len(tests)} doctor checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
