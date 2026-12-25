---
name: linear-issue
description: Capture a Linear issue to the Ways of Working standard: one discrete task got down clearly (the problem and what "done" means), classified in a project or under one bau/* label (never both), with a type/*, a priority and the product/* it inherits. Proposes the native fields and, once the person agrees, creates it: a project issue in Backlog ready to refine, a BAU issue in Triage. Also splits a parent issue into sub-issues that can each be released alone. Use when capturing planned project work, breaking an issue down, or writing up a BAU item. The how, the agent plan, comes later when the issue is picked up.
linear_skill: true
---

<!-- doc: issues/index.md -->

# linear-issue

Capture a Linear issue to the Ways of Working standard: get one discrete task down (the problem
and what "done" means), classified correctly, with the native fields set. A project issue starts in Backlog and a
BAU issue in Triage.
This is capture rather than planning; the *how* (the agent plan) is worked out later, when the
issue is picked up.

**Requires:** the **Linear MCP server** connected, to read the project, set the native fields
and create the issue. It creates the issue only once the person has seen the draft and agreed.

> Issues have no status-update object. Progress shows through state and cycle, so there's no
> update skill.

## What good looks like

- Rule 3, classified: in a project *or* carrying exactly one `bau/*` label, never both, never
  neither. This is the first decision, and it sets the shape of everything after.
- Understood before it starts, so the problem and what "done" means are clear enough to hand to
  someone (or something) without a follow-up question.
- A `type/*` for project issues, where `action` is the default (any work that needs doing) and
  `feature`, `bug`, `analysis` (a data question or report) or `spike` when it's specifically that.
- A priority, Urgent → Low, so it orders against the others.
- `product/*` copied from the project, unchanged. A BAU issue gets one if it's about a product.
- A body that reads as a prompt: the problem, what "done" means and what's out of scope, enough
  for a person or an agent to act on. The plan
  for *how* is added at pickup, not now.

## Parent and sub-issues

The default shape is a parent issue with a sub-issue for each task that can be committed and
released by itself. The parent holds the brief, the project and the `type/*` or `bau/*` label.
Each sub-issue is one branch and one release, and takes its project from the parent.

- Capture the parent first. The split happens while the parent is in Planning, so offer it
  then, and propose the sub-issues. Create them once the person agrees. The parent moves to In
  Progress when its first sub-issue starts, and nobody picks the parent up.
- Give each sub-issue a title that names what ships, and a line on how to tell it worked.
- A task that is one release needs no sub-issues.
- The parent closes when its last sub-issue is done, so its "done" must be met by then.

## The kind decides the shape

The skill's first job is to classify, and that fork decides everything after it:

- A project issue sits in a project and helps move that project's Key Result. It gets a `type/*`, inherits the
  project's `product/*`, and carries no `bau/*`.
- A BAU issue arrived through Triage. It carries one `bau/*` label and no project, no
  `type/*`. Where BAU work arrives, the five outcomes and the SLAs are on the
  [Triage and BAU](https://hungovercoders.github.io/linear-work-management/issues/triage/) page; this skill just sets the issue up correctly.

## Flow

1. Classify it (rule 3). Ask whether this is planned project work or something that arrived:
a project issue or a BAU issue. One or the other, never both.

2a. Project issue.

- Identify the project it belongs to, and read which Key Result it moves.
- Pick the `type/*`, defaulting to `action` (any work that needs doing); use `feature`, `bug`,
  `analysis` (a data question to answer or report to produce) or `spike` when the work is
  specifically that. `analysis` differs from `spike` in that it delivers an answer or report
  rather than a build decision.
- Write the body from the template for that `type/*`, one per type, beside this skill:
  [`template-action.md`](template-action.md) (default and base) ·
  [`template-feature.md`](template-feature.md) · [`template-bug.md`](template-bug.md) ·
  [`template-analysis.md`](template-analysis.md) · [`template-spike.md`](template-spike.md).
  Attach resources (docs, designs, logs, related issues) as the issue's native **Links** rather
  than a body section. `product/*` inherits from the project.
- `spike` is the free-wheeling one: a scratchpad for gathering context, notes and planning a
  backlog before the work is understood. Fill the sections only as far as they help, since the
  time box is what bounds it. Follow-ups become new issues in the project.

2b. BAU issue.

- Pick the single `bau/*` label (`incident` · `vulnerability` · `defect` · `query` ·
  `compliance` · `support` · `toil`), with no project and no `type/*`. `bau/defect` is a fault
  reported from outside, and `bau/query` an ad-hoc data question or report from outside a
  project: the BAU counterparts of `type/bug` and `type/analysis`, named differently because
  Linear label names are unique across groups.
- If it's about a product, add that `product/*` label from the values the workspace already has.
  If it isn't, or you can't tell, leave it off and say so.
- Write the body from the template that matches the kind where one exists:
  [`template-bug.md`](template-bug.md) for `bau/defect`, [`template-analysis.md`](template-analysis.md)
  for `bau/query`, otherwise the general [`template-action.md`](template-action.md). Triage decides
  its fate, which is the `linear-triage` skill's job.
- Set the same `bau/*` label the team's own issue template for that kind would. The label and
  the priority are what make the team's Linear SLA rule match, so a BAU issue of a kind that
  carries an SLA (`incident`, `vulnerability`, `support`) with no priority goes unmeasured.

2c. The organisation's own labels. A workspace may have label groups beyond `type/*`, `bau/*`,
`spend/*` and `product/*`, such as `region/*`. Read which ones it has and what their descriptions
say they're for.

- Suggest a value where the request or the project makes it clear, and say what made it clear.
- If a group seems to apply but you can't tell the value, name the group and leave it off.
- Use only values that exist. Never invent one, and never hold up the issue for one of these.

3. Propose the native fields. They go on the issue itself, never in the description: the
**team** (an issue belongs to exactly one, even when its project spans several), the
**status** (Backlog for a project issue, Triage for a BAU issue), the project *or* `bau/*`
classification, the `type/*` (project issues), the `product/*` and any of the organisation's own labels. Suggest a
**priority** (Urgent → Low). Leave a project issue unassigned unless the person names
someone, and leave a BAU issue's priority to whoever is on Triage duty unless it is urgent.

4. Show the draft and the fields, and ask. A priority is a person's call
([Working with agents](https://hungovercoders.github.io/linear-work-management/agents/)).
Create the issue once they agree.

That's capture, so stop here. The issue is down and classified. Two things happen *later*,
and `linear-deliver` covers both:

- Work it up: when the team commits, the issue moves **Backlog → Planning** for requirements,
  refinement and sizing, then to Todo once accepted as ready (the readiness gate). Nothing
  starts from Backlog or Planning, and the move out of Backlog is a decision, never drift.
- Write the plan: when the issue is picked up, whoever works it (person or agent) works out the
  *how* and stores it in the description's `## Plan` section, left empty at creation so the
  approach is reviewable before the code is.

## The issue templates

One template per `type/*` beside this skill is the source of truth for the issue **description
body** at capture. Pick the one matching the type:

| `type/*` | Template | Body |
|---|---|---|
| `action` (default/base) | [`template-action.md`](template-action.md) | What needs doing? / Why? / When is it done? / Out of scope / Context / Plan |
| `feature` | [`template-feature.md`](template-feature.md) | What needs doing? / Why (user value) / Acceptance criteria / Out of scope / Context / Plan |
| `bug` | [`template-bug.md`](template-bug.md) | What's broken? / Steps to reproduce / Expected vs actual / Impact / Out of scope / Context / Plan |
| `analysis` | [`template-analysis.md`](template-analysis.md) | The question / Why it's needed / When it's answered / Context / Plan |
| `spike` | [`template-spike.md`](template-spike.md) | The question / Why (what it unblocks) / Time box / Notes / Plan |

`action` is the base and also serves BAU kinds with no bespoke template. Every template keeps
the same fixed parts: the native-fields header, a why, and the `## Plan` section left empty
at creation and filled at pickup. Resources go in native Links, never a body section.

The priority, status, project or `bau/*` classification and `type/*` or `product/*`
labels are native Linear fields; set them on the issue, never in the description text. Keeping
them native is what lets Linear filter, sort and cycle them, and what lets `linear-doctor` check
classification.
