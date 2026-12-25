#!/usr/bin/env python3
"""Exercise the scripts that aren't covered by the doctor, team and workspace tests.

The Linear ones run against made-up answers, so no account is needed. The ones that write files
work on a temporary copy of the repository.

    task scripts:test      # or: python scripts/test_scripts.py
"""
import contextlib
import datetime
import io
import json
import pathlib
import re
import shutil
import socket
import sys
import tempfile
import urllib.error

import adopt
import check_diagrams
import check_links
import check_model
import eval_skills
import gen_llms
import gen_slides
import linear_api
import linear_deck
import linear_skills_sync as sync
import model
import prose_lint
from linear_api import LinearError

ROOT = model.ROOT


@contextlib.contextmanager
def swapped(thing, **values):
    """Set attributes for the length of a test."""
    before = {name: getattr(thing, name) for name in values}
    for name, value in values.items():
        setattr(thing, name, value)
    try:
        yield
    finally:
        for name, value in before.items():
            setattr(thing, name, value)


@contextlib.contextmanager
def copy_of_the_repo():
    """A temporary copy, with every script that reads the repository pointed at it."""
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp) / "repo"
        shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", ".venv", "site", "__pycache__", "node_modules"))
        with swapped(model, ROOT=root, MODEL_FILE=root / "docs/model.yml"), swapped(adopt, ROOT=root), \
                swapped(check_model, ROOT=root), swapped(prose_lint, ROOT=root):
            yield root


def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name} no longer says {old!r}; update this test"
    path.write_text(text.replace(old, new), encoding="utf-8")


def quietly(call, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = call(*args)
    return code, out.getvalue()


# ---- The client ------------------------------------------------------------------------

class Flaky(linear_api.Client):
    """Fails with each error in turn, then answers."""

    def __init__(self, *kinds):
        self.errors, self.sent = [LinearError("no", k) for k in kinds], 0

    def send(self, q, variables=None):
        self.sent += 1
        if self.errors:
            raise self.errors.pop(0)
        return {"ok": True}


def tries(q, *kinds):
    waited, api = [], Flaky(*kinds)
    with swapped(linear_api.time, sleep=waited.append):
        try:
            api.gql(q)
            return "answered", api.sent, waited
        except LinearError:
            return "failed", api.sent, waited


def t_the_client_waits_and_tries_again():
    assert tries("query", "ratelimited", "unreachable") == ("answered", 3, [2, 10])
    assert tries("query", *["ratelimited"] * 4) == ("failed", 4, [2, 10, 30])
    assert tries("query", "invalid input") == ("failed", 1, [])


def t_a_write_is_repeated_only_when_nothing_happened():
    assert tries("mutation($id: ID!)", "ratelimited") == ("answered", 2, [2])
    assert tries("mutation($id: ID!)", "unreachable") == ("failed", 1, [])


def t_the_client_reads_every_page():
    class Paged(linear_api.Client):
        def gql(self, q, variables=None):
            last = variables["after"] == "b"
            return {"initiative": {"projects": {"nodes": [variables["id"] + ("2" if last else "1")],
                                                "pageInfo": {"hasNextPage": not last, "endCursor": "b"}}}}
    assert Paged().pages("q", "initiative.projects", {"id": "x"}) == ["x1", "x2"]


# ---- Publishing the skills ----------------------------------------------------------------

class Published(linear_api.Client):
    def __init__(self, *skills):
        self.skills, self.wrote = list(skills), []

    def pages(self, q, root, variables=None):
        return self.skills

    def gql(self, q, variables=None):
        if "teams(" in q:
            return {"teams": {"nodes": [{"id": "T1", "key": variables["k"]}]}}
        name = "agentSkillUpdate" if "agentSkillUpdate" in q else "agentSkillCreate"
        self.wrote.append((name, variables))
        return {name: {"success": True, "agentSkill": {"id": variables.get("id", "new"), "slugId": "s", "title": "t"}}}


def publish(api, saved, *argv):
    with tempfile.TemporaryDirectory() as tmp:
        file = pathlib.Path(tmp) / "map.json"
        file.write_text(json.dumps(saved), encoding="utf-8")
        code, out = quietly(sync.main, list(argv), api, file)
        return code, out, json.loads(file.read_text(encoding="utf-8"))


def t_a_published_skill_is_found_by_its_id():
    moved = {"id": "I1", "title": "an old title", "body": "", "teamId": "T2", "slugId": "s"}
    api = Published(moved)
    code, out, saved = publish(api, {"linear-initiative": {"id": "I1", "slugId": "s"}})
    updated = [v for n, v in api.wrote if n == "agentSkillUpdate"]
    assert code == 0 and [v["id"] for v in updated] == ["I1"] and "teamId" not in updated[0]["input"]
    assert "linear-initiative isn't in the team" in out, out
    assert len(saved) == len(api.wrote) and saved["linear-doctor"]["id"] == "new"


def t_a_published_skill_is_found_by_its_title():
    ours = {"id": "I1", "title": "linear-doctor", "body": "", "teamId": "T1", "slugId": "s"}
    other = {**ours, "id": "I2", "title": "linear-triage", "teamId": "T2"}      # another team's skill of the same name
    assert sync.match(["linear-doctor", "linear-triage"], [ours, other], {}, "T1") == {"linear-doctor": ours}


def t_the_skills_check_reports_drift():
    api = Published()
    code, out, _ = publish(api, {}, "--check")
    assert code == 1 and "not published" in out and not api.wrote


def t_the_skills_check_ignores_linears_own_markdown():
    ours = "_Set bau/\\* and type/\\*._\n\n- One `bau/*`\n\n| A | B |\n|---|---|\n| ~1 | [x](https://e.org/) |\n"
    theirs = "*Set bau/\\* and type/\\*.*\n\n* One `bau/*`\n\n| A | B |\n| -- | -- |\n| \\~1 | [x](<https://e.org/>) |"
    assert sync.plain(ours) == sync.plain(theirs)
    assert sync.plain(ours) != sync.plain(theirs.replace("One", "Two"))
    assert sync.plain(ours) != sync.plain(theirs.replace("type/\\*", "type/")), "a lost label asterisk is a change"
    body = sync.build_body(sync.parse_skill(sync.SKILLS_DIR / "linear-issue/SKILL.md"))
    assert r"type/\*" in body.splitlines()[0]


# ---- The stakeholder deck ---------------------------------------------------------------

def t_the_deck_reads_every_project():
    ini = {"id": "I", "name": "Onboarding", "status": "Active", "targetDate": None, "description": "", "content": "",
           "url": "u", "owner": None, "updates": {"nodes": []}}
    project = {"name": "", "url": "u", "startDate": None, "targetDate": None, "status": {"name": "Idea"}, "lead": None,
               "updates": {"nodes": [{"health": "onTrack", "createdAt": "2026-12-01T00:00:00Z"}]}}

    class Portfolio(linear_api.Client):
        def pages(self, q, root, variables=None):
            return [{**ini}] if root == "initiatives" else [{**project, "name": f"Project {n}"} for n in range(60)]
    code, out = quietly(linear_deck.main, Portfolio())
    assert code == 0 and "Onboarding" in out and "Project 59" in out, out[-300:]

    class Down(linear_api.Client):
        def pages(self, *a):
            raise LinearError("couldn't reach Linear")
    assert quietly(linear_deck.main, Down())[0] == 2


# ---- Adopting the guide -------------------------------------------------------------------

def t_adopt_there_and_back():
    m = model.load()
    here = adopt.values(m)
    with copy_of_the_repo() as root:
        watched = [p for p in root.rglob("*") if p.is_file() and p.suffix in (".md", ".yml", ".json")]
        before = {p: p.read_text(encoding="utf-8") for p in watched}
        adopt.adopt(m, "acme", "acme-linear", "PAY", None, None, write=True)
        there = model.load()
        assert there["linear"]["url"] == "https://linear.app/acme-linear" and there["linear"]["team"] == "PAY"
        assert there["linear"]["skills_team"] == "PAY" and there["linear"]["views"] == {}
        assert json.loads((root / "skills/.linear-skills.json").read_text()) == {}
        assert adopt.stale(there) == [] and "acme" in (root / "mkdocs.yml").read_text()
        assert there["guide"]["owner"] == "acme" and model.products(there) == []
        kept = {p: model.expand(p.read_text(encoding="utf-8"), there) for p in check_model.guide_pages()}
        for name in model.products(m):                      # only the worked example still has one of ours
            assert {p.name for p, text in kept.items() if f"`{name}`" in text or f"product/{name}" in text} <= {"examples.md"}, name
        assert "docs/examples.md uses the label product/dogadopt" in " ".join(check_model.unknown_products(there))
        assert [p for check in check_model.CHECKS for p in check(there)] == []      # a warning, so the copy still builds
        adopt.adopt(there, here["org"], here["workspace"], here["team"], here["name"], here["site"], write=True)
        changed = {p.relative_to(root).as_posix() for p in watched if p.read_text(encoding="utf-8") != before[p]}
        assert changed <= {"docs/model.yml", "skills/.linear-skills.json"}, changed      # the ids don't come back


def t_adopt_keeps_the_ids_of_the_same_workspace():
    m = model.load()
    here = adopt.values(m)
    with copy_of_the_repo() as root:
        adopt.adopt(m, here["org"], "new-address", here["team"], None, here["site"], write=True, same_workspace=True)
        there = model.load()
        assert there["linear"]["url"].endswith("/new-address") and there["linear"]["views"] == m["linear"]["views"]
        assert there["linear"]["skills_team"] == m["linear"]["skills_team"]
        assert there["guide"]["owner"] == m["guide"]["owner"] and model.products(there) == model.products(m)
        assert (root / "skills/.linear-skills.json").read_text() == (ROOT / "skills/.linear-skills.json").read_text()


def t_adopt_sets_the_owner_and_the_products():
    with copy_of_the_repo():
        args = ["--org", "acme", "--workspace", "acme", "--team", "PAY", "--owner", "Platform: the team",
                "--products", "payments, Home loans", "--apply"]
        assert quietly(adopt.main, args)[0] == 0
        there = model.load()
        assert there["guide"]["owner"] == "Platform: the team" and model.products(there) == ["payments", "Home loans"]
        assert model.expand("{{ products }}", there) == "`payments` · `Home loans` · …"
        assert quietly(adopt.main, args[:6] + ["--apply"])[0] == 0            # run again without them, they stay
        assert model.load()["guide"] == there["guide"] and model.products(model.load()) == model.products(there)


def t_a_product_from_another_copy_is_a_warning():
    m = model.load()
    assert check_model.unknown_products(m) == []                  # and a web address isn't a label
    m["labels"]["product"]["values"] = ["payments"]
    assert model.expand("{{ products }}", m) == "`payments`"
    assert len(check_model.unknown_products(m)) == 1


# ---- The model and its check ---------------------------------------------------------------

def t_placeholders():
    m = model.load()
    url = m["linear"]["url"]
    assert model.expand("{{ linear }}/inbox", m) == f"{url}/inbox"
    assert model.expand("{{ view: SLA health }}", m).endswith(m["linear"]["views"]["SLA health"])
    for bad in ("{{ nonsense }}", "{{ view: No such view }}"):
        try:
            model.expand(bad, m)
        except ValueError:
            continue
        raise AssertionError(f"{bad} was filled in")


def t_decision_times():
    days = model.decision_days(model.load())
    assert days["incident"] == 0 and days["support"] == 1 and days["toil"] == 2
    try:
        model.decision_days({"bau": {"query": {"decide_within": "soon"}}})
    except ValueError:
        return
    raise AssertionError("'soon' was accepted")


BREAKS = [                                                # check, file, what it says now, what it would say if wrong
    ("workspace_links", "docs/flow.md", "# Flow\n", "# Flow\n\n{{ nonsense }}\n"),
    ("stamped_files", "mkdocs.yml", "https://hungovercoders.github.io/linear-work-management/", "https://acme.github.io/x/"),
    ("label_names", "docs/flow.md", "# Flow\n", "# Flow\n\n`bau/chore`\n"),
    ("labels_and_states_listed", "docs/issues/triage.md", "toil", "drudgery"),
    ("rules_page", "docs/hard-rules.md", "## 1. ", "## One. "),
    ("doctor_thresholds", "docs/flow.md", "| Todo | 14 days |", "| Todo | 15 days |"),
    ("triage_times", "docs/issues/triage.md", "| `vulnerability`, `support` | 1 working day |", "| `vulnerability`, `support` | 3 working days |"),
    ("triage_times", "docs/issues/triage.md", "| Everything else | 2 working days |", "| Everything else | 5 working days |"),
    ("fix_deadlines", "docs/issues/triage.md", "High within 30\nand Medium within 90", "High within 90\nand Medium within 30"),
    ("team_setup", "docs/raise.md", "TPL", "XYZ"),
    ("team_shape", "docs/glossary.md", "A team of four to six", "A team of any size"),
    ("whats_fixed", "docs/whats-fixed.md", "Cycle length", "Sprints"),
    ("lists_are_whole", "CLAUDE.md", "task slides  ", "task slide  "),
    ("lists_are_whole", "skills/README.md", "| `linear-doctor` |", "| the doctor |"),
    ("lists_are_whole", "docs/skills/how-they-fit.md", "\n`linear-doctor`\n", "\nThe doctor\n"),
    ("shared_views", "docs/dashboards.md", "[SLA health](", "[Deadlines]("),
    ("dates_and_version", "docs/linear-now.md", "last checked on\n", "last checked before\n1 January 2020 and not on\n"),
    ("no_tool_names", "skills/linear-issue/SKILL.md", "# linear-issue\n", "# linear-issue\n\nCall `save_issue`.\n"),
]


def t_every_model_check_can_fail():
    names = {check.__name__ for check in check_model.CHECKS}
    assert names == {b[0] for b in BREAKS}, "each check needs a line in BREAKS"
    with copy_of_the_repo() as root:
        m = model.load()
        assert [p for check in check_model.CHECKS for p in check(m)] == []
        for name, rel, now, wrong in BREAKS:
            path = root / rel
            before = path.read_text(encoding="utf-8")
            edit(path, now, wrong)
            if name == "dates_and_version":
                path.write_text(re.sub(r"23 December 2026", "", path.read_text(encoding="utf-8")), encoding="utf-8")
            assert getattr(check_model, name)(m), f"{name} missed {wrong!r} in {rel}"
            path.write_text(before, encoding="utf-8")


def t_overdue_reviews_only_warn():
    m = model.load()
    last = max(m["guide"]["linear_checked"], m["guide"]["practices_reviewed"])
    assert check_model.overdue(m, last) == []
    assert len(check_model.overdue(m, last + datetime.timedelta(days=101))) == 2


# ---- Generated pages, links, diagrams and prose --------------------------------------------

def t_plain_text_keeps_the_rule_numbers():
    page = "index.md"
    flat = gen_llms.flatten(model.expand((ROOT / "docs" / page).read_text(encoding="utf-8")), page)
    for number in range(1, 6):
        assert f"**{number}. " in flat, number
    assert "<div" not in flat and "lwm-" not in flat


def t_plain_text_opens_the_folded_notes():
    flat = gen_llms.flatten('??? note "More"\n    See [flow](../flow.md#x).\n\nAfter.\n', "issues/triage.md")
    assert "**More**\nSee [flow](" in flat and "/flow/#x)" in flat and flat.endswith("After.\n"), flat


def t_a_slide_fails_when_its_section_goes():
    assert gen_slides.section_of("flow.md", "What the doctor flags")
    for page, heading in (("flow.md", "No such section"), ("no-such-page.md", "intro")):
        try:
            gen_slides.section_of(page, heading)
        except gen_slides.DeckError:
            continue
        raise AssertionError(f"{page} › {heading} was found")
    kinds = [k for k, _ in gen_slides.blocks_of("Text.\n\nTerm\n:   Meaning.\n\n| a |\n|---|\n\n- item\n\n```\ncode\n```\n")]
    assert kinds == ["p", "dl", "table", "list", "code"], kinds


def t_an_old_svg_is_noticed():
    with tempfile.TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        (folder / "shared").mkdir()
        (folder / "shared/classes.d2").write_text("a")
        (folder / "one.d2").write_text("x")
        assert "no one.svg" in check_diagrams.problems(folder)[0]
        (folder / "one.svg").write_text("<svg/>")
        assert quietly(check_diagrams.main, ["--record"], folder)[0] == 0
        assert quietly(check_diagrams.main, [], folder)[0] == 0
        for changed in ("one.d2", "shared/classes.d2"):
            (folder / changed).write_text("y")
            assert "older one.d2" in check_diagrams.problems(folder)[0], changed
            quietly(check_diagrams.main, ["--record"], folder)
        (folder / "two.svg").write_text("<svg/>")
        assert "two.svg has no" in check_diagrams.problems(folder)[0]


def t_links_out_of_the_guide():
    text = "See [a](https://a.org/x_(y)), <https://b.org/#top>. `https://c.org`, and https://d.org/z."
    assert check_links.addresses(text) == {"https://a.org/x_(y)", "https://b.org/", "https://c.org", "https://d.org/z"}
    m = model.load()
    assert not any(url.startswith(m["linear"]["url"]) for url in check_links.collect(m))

    def http(code):
        return urllib.error.HTTPError("u", code, "", None, None)
    nowhere = urllib.error.URLError(socket.gaierror(socket.EAI_NONAME, "unknown"))
    states = [check_links.verdict(e)[0] for e in (None, http(404), nowhere, http(403), http(503), TimeoutError("slow"))]
    assert states == ["ok", "broken", "broken", "unsure", "unsure", "unsure"], states


def t_the_prose_lint_reads_the_repo_files_too():
    with copy_of_the_repo() as root:
        assert quietly(prose_lint.main)[0] == 0
        for rel in ("README.md", "CONTRIBUTING.md", "CLAUDE.md", "docs/flow.md", "skills/linear-issue/SKILL.md"):
            path = root / rel
            before = path.read_text(encoding="utf-8")
            path.write_text(before + "\nA — b — c — d — e — f.\n", encoding="utf-8")
            code, out = quietly(prose_lint.main)
            assert code == 1 and rel in out, rel
            path.write_text(before, encoding="utf-8")


def t_the_skill_evals_cover_every_skill():
    skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    picks, rules = eval_skills.cases(dict.fromkeys(skills))
    assert all(c["expect"] and c["linear"] and c["ask"] for c in rules)
    try:
        eval_skills.cases(dict.fromkeys(skills | {"linear-new"}))
    except ValueError as err:
        assert "linear-new" in str(err)
    else:
        raise AssertionError("a skill with no request was accepted")
    assert eval_skills.verdicts('Here: [{"met": true}]', 1) == [{"met": True}]
    text = eval_skills.table([(picks[0], True, "a|b")], [(rules[0], False, "it wrote first")], "1.0.0", datetime.date(2026, 1, 2))
    assert "1 of 1" in text and "0 of 1" in text and "a\\|b" in text


def main() -> int:
    tests = [(n[2:].replace("_", " "), f) for n, f in globals().items() if n.startswith("t_")]
    failed = 0
    for name, test in tests:
        try:
            test()
            print(f"  ✓ {name}")
        except Exception as err:                          # any error is a failed test, and the rest still run
            failed += 1
            print(f"  ✗ {name}: {type(err).__name__}: {err}")
    print(f"\n{len(tests) - failed}/{len(tests)} script checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
