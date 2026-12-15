# Linear Ways of Working

The single source of truth for how we use Linear: the guidelines, the expectations,
and the AI skills that go with them.

📖 **Published guide:** https://hungovercoders.github.io/linear-work-management/
**[Start here](docs/index.md)**

---

## Why this exists

Work was invisible and dependencies unknown. Prioritising meant arguing from memory, and nobody
could draw a line from the strategy deck to what they'd be doing on Tuesday. Project admin was
manual, stakeholder feedback arduous, and there was no one place to look.

This repo is that place.

---

## The five rules

1. Every initiative says how it will be measured.
2. Every project says which Key Result it moves, and by how much.
3. Every issue is in a project or has one `bau/*` label. Never both, never neither.
4. One named person owns each initiative and each project.
5. Initiatives and projects have dates once they're `Planned`.

Everything else here expands on those; see **[The five rules](docs/hard-rules.md)**.

---

## What's in here

| Path | What |
|---|---|
| [`docs/index.md`](docs/index.md) | Start here: the model, the five rules and where to go next. |
| [`docs/hard-rules.md`](docs/hard-rules.md) | The hard rules, expanded. |
| [`docs/model.yml`](docs/model.yml) | The model as data: states, labels, SLAs, cadences and thresholds. The guide, skills and doctor are checked against it. |
| `llms.txt`, `llms-full.txt` | The guide as plain text for agents. Generated at build time by `task llms` and served from the site root; not committed. |
| [`scripts/linear_team.py`](scripts/linear_team.py) | Creates a Linear team to the recommended setup and checks teams against the template team. Run it with `task team:new`, `task team:align` and `task team:check`. |
| [`scripts/linear_workspace.py`](scripts/linear_workspace.py) | Creates the workspace's shared labels, project statuses and views. Run it with `task workspace:setup` and `task workspace:check`. |
| [`docs/slides-101.yml`](docs/slides-101.yml), [`docs/slides.yml`](docs/slides.yml) | The running orders of two one-hour talks: Linear 101 for newcomers, then How we use Linear. `task slides` builds each from the guide pages it names, served under `/slides/`. |
| `skills/` | Claude Code skills — the source of the installable plugin. |
| `scripts/` | Shared helpers used by skills, `Taskfile.yml` and CI (no duplication). |

---

## Local development

Uses [Task](https://taskfile.dev); everything humans, agents and CI run goes through it.

```bash
task serve         # live-preview the docs at http://127.0.0.1:8000
task build         # strict static build into ./site
task ci            # everything CI runs: checks, tests, prose lint and the build
task skills:index  # regenerate docs/skills/index.md from skills/*/SKILL.md
task diagrams      # re-render docs/diagrams/*.d2 to committed SVGs (needs the d2 CLI)
task doctor        # audit the workspace against the hard rules and the template team
task team:new -- --name Payments --key PAY   # say what creating a team would do; add --apply to do it
task team:check    # report how each team differs from the template team
task workspace:setup   # say which shared labels, statuses and views are missing; add -- --apply to create them
```

Each page has one summary diagram. They are **D2** sources in `docs/diagrams/*.d2`, rendered to
committed SVGs with `task diagrams` (needs the [d2](https://d2lang.com) CLI) and styled from one
shared file so they match the site. Edit a `.d2`, run `task diagrams`, and commit the SVG with it.

Content and skill prose follow [`STYLE.md`](STYLE.md) (enforced by `task lint:prose`); repo
authoring notes live in [`CLAUDE.md`](CLAUDE.md).

## Using the skills

```text
/plugin marketplace add hungovercoders/linear-work-management
/plugin install linear-work-management@linear-work-management
```

Then invoke by name, e.g. *"run linear-doctor on my team"*. For the whole workspace, use
`task doctor`.

## Deployment

CI builds the site `--strict` on every pull request and push. A push to `main` also deploys it to
**GitHub Pages** (`.github/workflows/deploy.yml`). This needs no secrets, only Pages switched on
once with **GitHub Actions** as the source (repo Settings → Pages → Build and deployment).

---

## Change it

The ways of working are never finished. To say a rule is wrong, a practice has moved on or a
skill misbehaved, use the link at the foot of any page of the guide, or raise an
[issue](https://github.com/hungovercoders/linear-work-management/issues/new/choose).
[`CONTRIBUTING.md`](CONTRIBUTING.md) covers making the change, and
[`docs/changelog.md`](docs/changelog.md) lists what each version altered.

## Make it yours

The repository is a template. Copy it, run `task adopt` with your organisation, Linear
workspace and a team key, and you have your own guide and skills marketplace.
[`docs/adopt.md`](docs/adopt.md) walks through it, including how to take later improvements.

Licensed under the [MIT licence](LICENSE).
