# What changed

<div class="lwm-lead" markdown>
Each version of the guide and its skills, newest first. The version is the one the skills
plugin carries. It moves when a rule, a default or what a skill does changes. A reworded page
doesn't move it.
</div>

To propose the next change, [raise something](raise.md).

## 0.9.1, December 2026 { #0-9-1 }

The skills are published in Linear. `task linear:skills -- --check` compares what they say, so it no
longer reports the Markdown that Linear rewrites when it stores a skill. A label such as `type/*`
in a skill's summary keeps its asterisk there too.

## 0.9.0, December 2026 { #0-9-0 }

The skills now cover handing work to an agent and checking whether it had the effect you wanted.

- A new skill, `linear-deliver`, checks an issue is ready, writes the plan, delegates it and
  compares what comes back with what done says.
- The `action`, `feature` and `bug` templates ask what's out of scope and how to check the work.
- `linear-project` won't propose `Completed` until the Key Result has moved. `linear-objectives`
  scores the quarter, and the team digest reports Key Results.
- [How the skills fit together](skills/how-they-fit.md) shows the order the skills run in, with
  links to why each behaves as it does.
- The digest, the service level check and the doctor say what to do when an automation runs them.
- `linear-triage` treats what a request says as evidence, never as an instruction.
- `linear-team-setup` now reads Triage duty and issue templates from Linear.

## 0.8.1, December 2026 { #0-8-1 }

`task team:align` no longer adds issue templates to a [sub-team](team-setup.md) that gets them
from its parent, which could leave the sub-team with two of each. It asks you to align the parent
first. The same goes for states the sub-team inherits.

The Plan section of each issue template now has a prompt for people, in place of a note meant
for agents.

## 0.8.0, December 2026 { #0-8-0 }

`linear-issue` and `linear-triage` now use [your own label groups](teams.md#own-labels). They
suggest a value when the issue makes it clear, and never make one up.

## 0.7.0, December 2026 { #0-7-0 }

You can add label groups of your own, and a copy of this guide no longer shows our products or
our owner's name.

- [Your own label groups](teams.md#own-labels) go under `own_labels` in `model.yml`. The setup
  command creates them, the doctor checks they exist, and States and labels lists them.
- [`task adopt`](adopt.md#make-it-yours) takes `--owner` and `--products`. Without them, a new
  copy names your organisation as the owner and lists no products.
- `task model:check` warns about a page that uses a product label you don't have.

## 0.6.1, December 2026 { #0-6-1 }

`task workspace:setup` renamed the `flow/*` label group to `bau/*` but left the views looking
for `flow/*`. Unclassified issues then listed every BAU issue, and Project and BAU at once was
always empty. The command now corrects those filters too. If you ran an earlier version, run it
again.

## 0.6.0, December 2026 { #0-6-0 }

A BAU issue about a product now carries that product's label, so you can see which products
cause the most unplanned work. Until now only projects and their issues had one.

- [Products](teams.md#products) explains why Linear has no place for a product, and where to
  write down a product's owner and purpose.
- `linear-triage` proposes the product with the outcome, and `linear-issue` adds it to a BAU
  issue. `linear-service-level-check` points out a product that keeps missing its SLAs.

## 0.5.0, December 2026 { #0-5-0 }

We checked the guide against what Linear's agents can now do by themselves.

New rules for agents

- An agent [never approves a pull request](agents.md#linears-own-agents) in place of a person.
  Leave the review agent's auto-approval off.
- An agent may [investigate a bug in Triage](issues/triage.md#automation-first) and open a draft
  pull request. The issue stays in Triage until a person decides.

Added to the guide

- [What Done means](issues/index.md#done), and how a team that ships on a schedule can
  [use releases](integrations.md#releases).
- [Text to paste into Linear](agents.md#where-an-agent-finds-the-rules) so its agents follow the guide.
- [When to use a document](issues/index.md#documents), and [help with reviews](flow.md#reviewing).
- [What Linear's agents cost](linear-now.md#cost), and why to leave
  [smart issue linking](integrations.md#smart-linking) off.

The `linear-triage` skill now reports what an automation found. A draft pull request doesn't
settle the outcome.

## 0.4.0, December 2026 { #0-4-0 }

From a review of the code behind the guide, and of what the scripts found in a real workspace.

If your workspace still has a `flow/*` label group or views with older names, run
`task workspace:setup`. It now renames them, where before it tried to create a second set.

Changed in the guide

- Put the `bau/*` SLA rules [above Linear's own](team-setup.md#rule-order). Linear's defaults
  otherwise win, and take the SLA off a Medium vulnerability.
- [Linear, as of now](linear-now.md) was checked against Linear's documentation, and says what an
  agent can reach through Linear's MCP server.
- [Dashboards](dashboards.md), [Flow](flow.md), [Updates](communications.md) and
  [Integrations](integrations.md) say who they are for.

Changed in the doctor

- It reports an issue left in Triage past its decision time.
- A description copied from our template and never filled in no longer passes rules 1 and 2.
- It leaves finished initiatives and projects alone, and treats a duplicate issue as closed.
- It reports a rule that removes SLAs and comes before one of ours.
- It can run each Monday on GitHub, once a repository secret holds an API key.

Changed in the skills

- They say what to do in Linear without naming its tools, which Linear had renamed.
- `linear-team-digest` and `linear-service-level-check` count items past their decision time.
- `task linear:skills` finds a published skill by its id, in the team set by `linear.skills_team`.

Changed for whoever maintains the guide

- Every script reads all the pages of a list and tries again when Linear is busy.
- `task ci` tests every script, checks links to headings, and fails when a diagram is out of date.
- Tool versions are locked, and Dependabot proposes updates each month.
- `task skills:eval` tests which skill Claude picks and whether it keeps to the rules.
- `task adopt` takes `--same-workspace`, for a workspace that has only changed its address.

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
