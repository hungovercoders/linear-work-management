---
name: linear-project
description: Draft or refine a Linear project to the Ways of Working standard: a bounded piece of work that names the Key Result(s) it moves and by how much, has a single named lead, start + target-end dates, a priority, and spend and product labels. Coaches the KR-delta and produces the project description ready to create in Linear. Use when starting a new project, graduating one out of discovery, tidying an existing one, or deciding whether one is finished.
linear_skill: true
---

<!-- doc: projects.md -->

# linear-project

Draft or refine a Linear project to the Ways of Working standard: what you'll do and how, the
Key Result(s) it moves and by how much, a single named lead, dates from `Planned` onward.

Requires the Linear MCP server connected, to read the workspace, link initiatives and set
fields.

> This skill coaches the project to standard and drafts it. It creates or changes the project
> in Linear only once the lead has seen the draft and agreed. Weekly updates
> are `linear-project-update`'s job.

## What good looks like

- Rule 2: names the Key Result(s) it moves and the delta (say, "activation 22% → 30%"). No KR
  named, no project (once it's past discovery).
- Rule 4: one named lead, the deliverer, never a team or a pair. Anyone on the team can lead,
  and we'd like everyone to lead one. The lead shapes the project, builds it and manages
  it, with agents doing much of the building. If the same person leads most of the team's
  projects, say so and suggest another lead.
- Shape its work as parent issues, each with a sub-issue for every task that can be released
  by itself. Offer to draft them with `linear-issue` once the project is `Planned`. The
  sub-issues are written later, while each parent is in the Planning state.
- Rule 5: start + target-end dates from `Planned` onward, so it can be sequenced.
- From `Planned` it serves one or more initiatives (many-to-many), and names the KR + delta on
  each. A project with no initiative can't be planned, because its Key Result is written on
  one.
- It carries the *what & how*, the milestones, dependencies and scope. Never the *why*, which
  is the initiative's, and never the individual tasks, which are its issues.

## The phase decides which rules apply

A project can enter the model at any point and move on its own timeline, so the skill's first
job is to locate it on the lifecycle. Its position decides which rules apply, so there is no fixed
checklist to run every time:

- **Discovery** (`Idea` / `Scoping`): needs only a single named lead (rule 4, from day one)
  and a description of what's being explored. No KR, no dates, no initiative required. Don't
  force them onto an idea.
- **The `Planned` gate**: crossing into delivery is where rules 2 (KR + delta) and 5 (dates)
  switch on, and where the initiative decision is made: graduate (link an existing initiative
  or start a new one), stay in `Scoping` until one fits, or drop (`Canceled`).
- **Delivery** (`Planned` / `In Progress` / `Launching`): fully committed; every rule applies.

- Finishing (`Launching` → `Completed`): the work has shipped, and the question is whether the
  Key Result moved.

So the flow forks up front into the four ways a project shows up, rather than assuming
a create-from-scratch path.

## Flow

1. Locate it. Ask two things, *new or existing?* and *which phase is it in, or entering?*,
then take one of four routes.

**Route A · a new idea (enters discovery).** Draft the project for `Idea` (or `Scoping`) with a
single named lead and a description of the question it's exploring. Set nothing else: no KR, no
dates, no initiative. It crosses the gate later, via Route B. Go to the final step.

**Route B · graduate an existing project (crossing the `Planned` gate).** The project already
exists in discovery; this is a transition, not a creation. Decide its fate at the gate:

- Read the project, its issues and what they found.
- Graduate → link the initiative it matures under. For a
  brand-new outcome, run `linear-initiative` to write one *from those findings*, then link it.
  No initiative fits → it stays in `Scoping`; say so and stop. Drop → propose `Canceled` with
  the reason, and make the change once the lead agrees.
- Then run the gate checklist below. The status moves to `Planned` in the final step.

**Route C · a new delivery project (born committed).** The outcome is already known, so it skips
discovery. Run the gate checklist straight away.

**Route D · finish a project.** `Completed` means delivered *and* the Key Result moved. Shipping
everything isn't enough.

- Read the Key Result, its baseline and its target, and ask for the figure now and where it comes
  from. For a committed Key Result, check its definition of done instead.
- List any issue still open. The lead decides whether each is finished, moved or dropped.
- It moved → propose `Completed`, with a last update that gives the figure and what was learned.
- It's too soon to tell → leave it in `Launching`, and agree when to look again.
- It didn't move → don't propose `Completed`. Either try something else under the same project, or
  propose `Canceled` and record what was learned.

Never adjust the baseline or the target to fit the result. Go to the final step.

The gate checklist (Routes B & C, rules 2 · 4 · 5):

- Key Result(s) + delta: for each initiative served, name which KR and the delta
  (baseline → target). This is rule 2. Serving several initiatives means a row per initiative.
  If the lead can't say by how much yet, the project stays in `Scoping`. Say that both the Key
  Result and the size of the move are needed, and don't fill in a figure for them.
- Lead: one named deliverer (rule 4). Set the project's lead team as well, and add any teams
  that will contribute issues. A lead team says which team drives the work. It doesn't replace
  the named lead.
- Dates: start + target-end (rule 5).
- Priority & labels: a priority (Urgent → Low) to sequence it; `spend/*` (capex/opex) at
  planning; `product/*` for the product it serves (carries onto its issues).
- Dependencies: any Blocked by / Blocking relations to other projects, as native project
  relations (never prose); now that both ends have dates, the timeline can warn on conflicts.

**Final · show it, then create or update it in Linear.** Show the lead the description and
every field you would set. A project, its Key Result and its dates are the lead's to decide
([Working with agents](https://hungovercoders.github.io/linear-work-management/agents/)), so
write nothing until they say yes. Then set the lead, status, dates, priority, initiative
link(s), the `spend/*` / `product/*` labels and any milestones (dated checkpoints) as the
project's native Linear fields, never as text, and connect the `#project-updates` Slack channel
so updates post there. Put only the description body (what & how · KR(s) + delta · out of scope
· context) from [`template.md`](template.md) into the description.

## The project template

[`template.md`](template.md) beside this skill is the single source of truth for the description
body. Fill each placeholder using the flow above; add a KR + delta row per initiative served.

The lead, status, dates, priority, initiative link(s), labels and milestones are native Linear
fields: set them on the project itself, never in the description text. Keeping them native is
what lets Linear filter, sort and roll them up, and what lets `linear-doctor` check them.
