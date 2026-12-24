# Glossary

Every term the guide and the skills use, one line each.

## The model

Initiative
:   An outcome we want, with Key Results that say how we'll know it worked. [Initiatives](initiatives.md)

Objective
:   What a team sets out to achieve in a quarter. In Linear it is an initiative, with the team as its lead team and one member as its owner. [Run a team](team-rhythm.md#objectives-one-quarter-at-a-time)

Project
:   A piece of work with one lead that moves a Key Result. [Projects](projects.md)

Issue
:   One task a person can pick up and finish. [Issues](issues/index.md)

Team
:   The group that owns a set of issues, with its own Triage, cycles and states. A team can lead projects and initiatives that other teams also work on. An issue belongs to one team only. [Teams](how-teams-work.md)

Template team
:   The team that owns the ways of working and works to them. It holds the recommended settings, new teams copy it, and the doctor checks every team against it. [Raise something](raise.md) [Set up a team](team-setup.md#the-template-team)

Team owner
:   The named person who answers for a team's setup in Linear: its members, Triage duty, SLAs and cycles. [States and labels](teams.md)

Squad
:   A team of four to six where every member leads a project. Small enough to follow what everyone's agents are doing, with enough people to cover for each other. [Run a team](team-rhythm.md#squads)

Parent issue
:   An issue that holds the brief for a piece of work, with a sub-issue under it for each release. It closes when the last sub-issue does. [Issues](issues/index.md#parents-and-sub-issues)

Sub-issue
:   One task under a parent issue that can be committed and released by itself

Fixed, default, example
:   The three kinds of statement in this guide: the same for everyone, where a team starts, and an illustration. [What's fixed and what's yours](whats-fixed.md)

Workspace setup
:   The shared labels, project statuses and views every team uses, created by `task workspace:setup`. [Linear setup checklist](setup.md)

Lead team
:   The one team named as driving a project or an initiative. Other teams can still contribute

Service level
:   A standing promise a team keeps, such as how fast it fixes a vulnerability. It doesn't reset each quarter, and BAU work exists to keep it. [Set up a team](team-setup.md#service-levels)

SLA
:   Linear's timer for a service level: a [rule]({{ view: SLA health }}) that puts a deadline on every issue of one kind of BAU. Some service levels, such as uptime, have no SLA because Linear can't see them

Delegate
:   The agent doing the work on an issue. The assignee is always a person, and stays accountable. [Working with agents](agents.md)

Workspace guidance
:   Instructions Linear gives to every agent working in the workspace. [Working with agents](agents.md#where-an-agent-finds-the-rules)

Automation
:   A prompt Linear's agent runs on a schedule or when something happens. Linear used to call them loops. [Working with agents](agents.md#linears-own-agents)

Key Result (KR)
:   How an initiative is measured. Either measured (a number with a baseline and a target) or committed (done or not done, with a definition of done)

Delta
:   How far a project promises to move a Key Result, such as "activation 22% → 30%". The guide mostly says "by how much"

Health
:   On track, at risk or off track. Always a claim backed by evidence. [Updates](communications.md#health-is-a-claim-with-evidence)

## Projects growing up

Discovery
:   The `Idea` and `Scoping` states, where a project explores. It needs a lead and a line on what it's exploring

The `Planned` gate
:   The point where a project commits. It now needs a Key Result, a delta and dates

Graduation
:   A discovery project becoming delivery work under an initiative

Aggregation
:   Starting one initiative from what several projects found

## Issues and triage

Classification
:   Rule 3: every issue is in a project or carries exactly one `bau/*` label

Unclassified
:   An issue with neither, which nobody can place

BAU work
:   Business as usual: work nobody planned that arrived (incidents, requests, compliance, support, toil). It has a `bau/*` label and no project, and it's measured against the team's service levels. [Triage and BAU](issues/triage.md)

Linear Asks
:   Linear's way of turning a Slack message into an issue. Each team has an asks channel that feeds its Triage. [Integrations](integrations.md#linear-asks)

Triage responsibility
:   Linear's duty rota for a team's [Triage]({{ linear }}/team/{{ team }}/triage). The named person who decides what happens to each item in Triage

The five outcomes
:   What a triage decision can be: accept into a project, accept as BAU, redirect, merge or decline

Decision time
:   How quickly an item in Triage must be routed. At once for incidents, one or two working days otherwise

Fix deadline
:   How quickly a vulnerability must be fixed: 7, 30 or 90 days by priority. Linear's SLA measures it

Planning (issue state)
:   The state between Backlog and Todo, where the team has committed and is working out the details. Different from a project being `Planned`

Time in state
:   How long an issue has sat in its current state. Backlog isn't counted. [Flow](flow.md)

The agent plan
:   The description is the brief, written when the issue is created. The `## Plan` section is filled in when someone picks it up. [Issues](issues/index.md#the-body-is-the-prompt)

Release
:   Linear's record of which issues shipped together. Only teams that ship on a schedule need it. [Integrations](integrations.md#releases)

Native fields
:   Anything Linear has a field for (owner, dates, priority, labels, milestones, dependencies) goes in that field and stays out of the description

## Labels

`type/*`
:   The kind of project issue: `action` (default), `feature`, `bug`, `analysis` or `spike`. [Labels](teams.md#the-label-taxonomy)

`bau/*`
:   The kind of BAU issue: `incident`, `vulnerability`, `defect`, `query`, `compliance`, `support` or `toil`

`spend/*`
:   How a project is funded: `capex` or `opex`

`product/*`
:   Which product the work is for. It goes on a project and its issues, and on a BAU issue about a product. [Products](teams.md#products)

## Keeping it honest

The doctor
:   `linear-doctor` (one team or project, interactive) and `task doctor` (the whole workspace). Both report problems and neither fixes them

Drift
:   Anything that has slipped out of line with the rules. The drift views are the six shared views that should be empty. [Dashboards](dashboards.md)

Delivery project
:   A project that is `Planned` or later, so it has a Key Result, dates and a place in the order

Pulse
:   Linear's [feed]({{ linear }}/pulse) of project and initiative updates. [Updates](communications.md)

