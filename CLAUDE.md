# Repo instructions

Project-local guidance for anyone (human or agent) authoring in this repo. The published guide
lives in `docs/` and is the product; the notes here are about *building* it.

## Tooling

Everything humans, agents and CI run goes through [Task](https://taskfile.dev), so versions and
commands stay identical across contexts. Prefer a Taskfile target over an ad-hoc command.
CI runs `task ci` and nothing else, so a check added there runs everywhere. `task model:check`
fails if a task is missing from the list below, or a skill from `skills/README.md` or
`docs/skills/how-they-fit.md`.

```bash
task setup         # create the virtualenv and install the tooling (other tasks run it for you)
task ci            # everything CI runs: generate, check, test, lint the prose, build
task serve         # live-preview the docs at http://127.0.0.1:8000
task build         # strict static build into ./site
task diagrams      # render docs/diagrams/*.d2 to SVG (needs the d2 CLI)
task diagrams:check  # every committed SVG was made from its current source
task skills:index  # regenerate docs/skills/index.md from skills/*/SKILL.md
task lint:prose    # AI-tell gate on the guide + skill prose
task links         # check the links out of the guide (monthly in CI, not part of task ci)
task model:check   # the guide and skills agree with docs/model.yml
task llms          # generate llms.txt and llms-full.txt, the guide as plain text
task slides        # build the two one-hour slide decks from the guide
task lock          # resolve requirements.in into the exact versions in requirements.txt
task scripts:test  # exercise the client, skills sync, deck, adopt, generators and checks
task skills:eval   # ask Claude which skill each test request calls for (needs the claude CLI)
task doctor        # audit the Linear workspace against the hard rules (-- --counts for no names)
task doctor:test   # exercise the doctor's checks without a workspace
task team:new      # create a Linear team to the recommended setup (-- --name N --key K [--apply])
task team:align    # bring an existing team into line (-- KEY [--apply])
task team:template # create or repair the template team (-- --duty EMAIL [--apply])
task team:check    # report how each team differs from the template team
task team:test     # exercise the team script against an in-memory workspace
task workspace:setup  # create the shared labels, project statuses and views (-- --apply to write)
task workspace:check  # report which of those the workspace is missing
task workspace:test   # exercise the workspace script against an in-memory workspace
task adopt            # point the guide at another organisation and workspace (-- --org O --workspace W --team K)
task adopt:check      # the files that can't read the model still agree with it
task deck             # print a Marp stakeholder deck from live Linear state
task linear:skills    # publish the skills to Linear as Agent Skills (-- --check, -- --dry-run)
```

## The model file

`docs/model.yml` is the one source of the model's facts: states, labels, the SLA and template
for each kind of BAU, update cadences and the doctor's thresholds. Change a value there first.
`task model:check` (and CI) then names any page or skill that still states the old one. The
doctor reads its labels and thresholds from the same file.

`linear` in the same file holds the workspace's address, its name, an example team key and
the ids of the shared views. A guide page never writes the workspace address. It writes
`{{ linear }}/inbox`, `{{ team }}`, `{{ workspace }}` or `{{ view: SLA health }}`, and the
site build, the slides and `llms.txt` fill those in. `task model:check` fails on a page that
names the workspace outright.

`guide.site` and `guide.repo` say where the guide is published and kept, and pages write
`{{ site }}`, `{{ repo }}`, `{{ org }}`, `{{ plugin }}` or `{{ marketplace }}`. A few files can't
read the model: `mkdocs.yml`, the plugin files, the skills, the READMEs and the issue forms.
`task adopt` rewrites those, and `task model:check` fails when one disagrees.

`{{ products }}` lists the products under `labels.product`. Don't name one of our products
anywhere but the worked example. `{{ own_labels }}` gives the table rows for `own_labels`, where
an organisation adds label groups of its own. `model.load()` adds those to `labels`.

The file also says who owns the guide and when Linear's own features were last checked
(`guide`), and which statements are fixed, a default or an example (`standing`).
`docs/linear-now.md` is the one page for detail that depends on Linear's plans and newest
releases. Put that kind of detail there, and move `guide.linear_checked` when you recheck it.

## The template team

`team` in the model file describes the template team. `scripts/linear_team.py` creates a team
to match and checks teams against it, and the doctor runs the same check. A new setting needs
an entry in `SETTING_CHECK` in that script, which `task model:check` enforces. `task team:test`
runs it against an in-memory workspace, so it needs no Linear account.

The template team is a working team: it owns this guide, and what people raise about the guide
arrives in its Triage (`docs/raise.md`). It uses only the standard labels and templates,
because new teams copy its settings.

## The workspace

`workspace` in the model file lists what every team shares beyond the label groups: project
statuses and the shared views, each with Linear's own filter. `scripts/linear_workspace.py`
creates what is missing and the doctor reports it. It knows a view by its id in `linear.views`,
so renaming one in the model renames it in Linear. To rename a label group, give it the new name
and put the old one in `was`. A view added there must be named on the
Dashboards or Flow page, which `task model:check` enforces.

## The scripts

Every call to Linear goes through `scripts/linear_api.py`, which pages, retries when that is safe
and turns a failure into one plain message. Write a check as a function that takes data and
returns its findings, so a test can call it. `check_model.py` lists its checks in `CHECKS`, and
each needs an entry in `BREAKS` in `test_scripts.py` that proves it can fail.

Versions are locked. Change `requirements.in`, then run `task lock`. Actions are pinned to a
commit with the version beside it. Dependabot proposes updates to both each month.

A skill describes what to do in Linear and never names one of the MCP server's tools, because
Linear renames them. When you change a skill's description or what it refuses to do, run
`task skills:eval` and commit `evals/results.md`.

## The slide decks

There are two one-hour talks. `docs/slides-101.yml` is Linear 101, for people new to Linear,
and `docs/slides.yml` is How we use Linear, which assumes the first. `task slides` renders each
into `docs/slides/` (a build output, not committed), under the name its `file` key gives. Linear
101 takes most of its facts from `docs/linear-101.md`. A slide takes its facts from a section of a
guide page, a value in `docs/model.yml` or a diagram, so the deck needs no editing when
wording or a number changes. It does need editing when something it names is renamed or
removed: the build fails and says which slide. Titles, questions for the room and presenter's
notes are written in `slides.yml`. Keep a slide to one point, and prefer a question, a diagram
or a number to a paragraph lifted from the page. The talk has to fit `talk_minutes` (45, leaving 15
of the hour for questions). A slide marked `optional` goes after the Questions slide as a spare
and isn't counted.

## Diagrams

Each guide page has one summary diagram, in a collapsed `??? abstract "See it as a diagram"` block
under the lead. It shows the whole page in one picture, so it should add something the text and
cards don't: the branches, the order, what feeds what.

Diagrams are **D2** in `docs/diagrams/*.d2`, pre-rendered to committed SVGs with `task diagrams`
(offline via the d2 CLI) and embedded as images (`![alt](diagrams/<name>.svg)`; use
`../diagrams/…` from pages in subfolders). Edit the `.d2`, run `task diagrams`, commit the SVG
beside it with `docs/diagrams/.rendered.json`, which records the source each SVG was made from.
`task diagrams:check` (and CI) fails when a source has changed since.

Every diagram imports `docs/diagrams/shared/classes.d2` (`...@shared/classes`) and styles its
nodes and arrows with those classes, so the colours match the site: use a class, never a one-off
colour. Text is set in IBM Plex Sans from `docs/diagrams/fonts/`. Mermaid is available via
` ```mermaid ` for sequence/gantt (client-side).

## Writing

Repo content and skill prose follow [`STYLE.md`](STYLE.md) — plain, varied, human writing that
doesn't read as machine-drafted. The countable tells are enforced by `task lint:prose`, which
also runs in CI (`.github/workflows/deploy.yml`) and blocks the build on failure. `STYLE.md` is
an authoring instruction for this repo, not part of the Ways of Working the guide teaches.

## Versions

`.claude-plugin/plugin.json` carries the version. Move it when a rule, a default or what a skill
does changes, and add an entry to `docs/changelog.md`. `task model:check` fails if the current
version has no entry. Move `guide.practices_reviewed` in the model file after each quarterly
review of the practices.

## Conventions

- Conventional commits (`feat:`, `fix:`, `chore:`, …).
- Branch, commit, and open a draft PR for changes; only mark ready/merge on request.
