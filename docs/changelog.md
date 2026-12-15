# What changed

<div class="lwm-lead" markdown>
Each version of the guide and its skills, newest first. The version is the one the skills
plugin carries. It moves when a rule, a default or what a skill does changes. A reworded page
doesn't move it.
</div>

To propose the next change, [raise something](raise.md).

## 0.3.0, December 2026 { #0-3-0 }

From a review of the whole guide by a person and by an agent, each new to it.

Changed rules and defaults

- A team's quarterly objective is an initiative, owned by one member, with the team as its
  lead team. [Initiatives](initiatives.md#who-has-initiatives) now says so.
- An initiative has three Key Results, and never more than five.
- A project can't be planned with no initiative. The standalone route is gone, because rule 2
  couldn't be met on it.
- A project that shipped without moving its number is not `Completed`.
- The triage decision times are fixed for every team.
- A parent issue is split in Planning and sits in In Progress while its sub-issues run.

Changed in the skills

- `linear-project`, `linear-issue` and `linear-initiative` show a draft and wait for a yes
  before they write to Linear.
- `linear-issue` puts a BAU issue in Triage.
- The doctor checks `Planned` initiatives for a target date as well as `Active` ones.
- Skills that need initiatives check whether the Linear MCP can read them, and ask if it can't.

Changed for whoever maintains the guide

- `task ci` runs everything CI runs, and CI runs only that.
- The setup page is now the Linear setup checklist, and sits beside Set up a team.
- One name for each thing: decision time, fix deadline, service level (the promise) and SLA
  (Linear's timer).

## 0.2.0, December 2026 { #0-2-0 }

Changed defaults

- A squad is four to six people, and every member leads a project.
- Work is shaped as a parent issue with a sub-issue for each release. The parent closes when
  its last sub-issue is done.
- The template team owns the ways of working and works to them. It now needs members and
  someone on Triage duty, like any other team.

Added

- [Linear 101](linear-101.md), and a second one-hour talk for people new to Linear.
- [Set up a team](team-setup.md) by command, and the same for the
  [workspace's shared labels, statuses and views](setup.md).
- [Raise something](raise.md), three issue forms and the `linear-guide-feedback` skill.
- [Adopt this guide](adopt.md), `task adopt` and an MIT licence.
- [What's fixed and what's yours](whats-fixed.md), [Linear, as of now](linear-now.md),
  [Run a team](team-rhythm.md) and [Further reading](further-reading.md).
- The doctor checks every team against the template team, checks the shared workspace setup,
  and reports when the practices or Linear's features are due a review.

Changed for whoever maintains the guide

- The Linear workspace, the guide's address and its repository are set once in
  [`model.yml`](model.yml).
- Team setup became two pages, and three menu names changed: How teams work, Set up a team,
  Adoption checklist.

## 0.1.0, 2026 { #0-1-0 }

The first version: the three levels and BAU, the five rules, states and labels, Triage,
updates, dashboards, integrations, and the first eleven skills.
