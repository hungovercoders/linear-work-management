# States and labels

<div class="lwm-lead" markdown>
The shared lists every team uses. If a value isn't on this page, it isn't shared.
</div>

## What's shared, and what's yours

A few things have to mean the same everywhere, or cross-team views stop working: the
[five rules](hard-rules.md), the states and labels on this page, the
[update schedule](communications.md) and the [triage decision times](issues/triage.md#two-clocks).

How your team runs day to day is up to you. You can add your own states and labels. You can't
remove or rename a shared one. [Add your own labels](#own-labels) says where to put them.

!!! example "For example"
    The `{{ workspace }}` team has a Review Requested state next to the shared ones, and that's fine.
    Renaming `Done` would not be.

## Labels { #the-label-taxonomy }

Browse them in [Linear settings]({{ linear }}/settings/labels). Linear's docs explain
[label groups](https://linear.app/docs/labels).

| Group | Values | Goes on |
|---|---|---|
| `type/*` | `action` · `feature` · `bug` · `analysis` · `spike` | Project issues |
| `bau/*` | `incident` · `vulnerability` · `defect` · `query` · `compliance` · `support` · `toil` | BAU issues, one each |
| `spend/*` | `capex` · `opex` | Projects |
| `product/*` | {{ products }} | Projects and their issues, and BAU issues about a product |
{{ own_labels }}

An issue never has both a `type/*` and a `bau/*` label. The old Improvement label belongs to no
group, so don't use it on new work.

## Add your own labels { #own-labels }

For one team
:   Add a team label in Linear's settings. It needs no change here, and nothing checks it.

For everyone
:   Add a label group under `own_labels` in [`model.yml`](model.yml), such as `region` with
    `emea` and `apac`. Say what it goes on, and whether it is for issues, projects or both. Then
    run `task workspace:setup -- --apply`.

A group in the file appears in the table above, and the doctor reports it if it goes missing from
Linear. When an agent [writes up or triages an issue](skills/index.md), it suggests a value if the
issue makes one clear. Give the group a description in Linear, so the agent knows what it's for.
Nothing checks that people use the group, because the [five rules](hard-rules.md) only look at
the shared groups. Add one when you have a question it will answer, such as how much work each region
gets. Every extra label is one more thing to fill in.

## Products { #products }

Linear has no place for a product. It tracks work, and work finishes, while a product carries on
for years. So we show which product work is for with a `product/*` label.

A project
:   Has one from `Planned` onwards. Its issues get the same label.

A BAU issue
:   Has one when it's about a product, set in [Triage](issues/triage.md).
    Some aren't, such as a compliance request about the whole company, and they go without.

Give an issue one product. If the work covers two, split it. If it can't be split, use the
product it mainly serves. Add a value only for a real product, because a list full of features
and components stops being useful.

A label can't say who owns the product or what it's for. Write that in one
[Linear document](issues/index.md#documents) for each product: its owner, its purpose, its
service levels and its links. Keep it on the home page of the team that looks after it.

Don't keep a project or an initiative open to stand for a product. Both need an end date
([rule 5](hard-rules.md)), and a product hasn't got one.

??? note "See everything for one product"
    Make an issue view filtered to the product's label. It shows planned and unplanned work
    together, and grouping it by label shows what kind of BAU keeps coming back. Linear keeps
    project labels apart from issue labels, so the product's projects need a view of their own.

## States { #the-shared-state-sets }

The closing state is spelled `Canceled`, the way Linear spells it.

### Initiatives

<ol class="lwm-flow">
  <li class="is-quiet"><b>Proposed</b></li>
  <li class="is-gate"><b>Planned</b></li>
  <li><b>Active</b></li>
  <li class="is-done"><b>Completed</b></li>
</ol>

These are built into Linear, so there's nothing to set up. [More on initiatives](initiatives.md)

### Projects

<ol class="lwm-flow">
  <li class="is-quiet"><b>Idea</b></li>
  <li class="is-quiet"><b>Scoping</b></li>
  <li class="is-gate"><b>Planned</b></li>
  <li><b>In Progress</b></li>
  <li><b>Launching</b></li>
  <li class="is-done"><b>Completed</b></li>
</ol>

There are also `Paused` and `Canceled`. They're set once for the workspace under Settings →
Projects.
[More on projects](projects.md)

### Issues { #issue-states }

<ol class="lwm-flow">
  <li class="is-bau"><b>Triage</b></li>
  <li class="is-quiet"><b>Backlog</b></li>
  <li class="is-gate"><b>Planning</b></li>
  <li><b>Todo</b></li>
  <li><b>In Progress</b></li>
  <li><b>In Review</b></li>
  <li class="is-done"><b>Done</b></li>
</ol>

There are also `Canceled` and `Duplicate`. Each team sets its own. [More on issues](issues/index.md)

## Suggestions for teams { #team-settings-recommended-not-required }

These are defaults. The [template team](team-setup.md#the-template-team) has them switched on,
and a team that chooses differently [records why](team-setup.md#staying-set-up).
[What's fixed and what's yours](whats-fixed.md) has the whole list.

[Set up a team](team-setup.md#what-every-team-should-have) lists them, and the
[Linear setup checklist](setup.md) has the same items to tick off. One more suggestion sits
outside Linear's settings: if you estimate, use the numbers for your own planning and don't
compare them across teams.

## Membership { #membership }

Every team has a named owner and named members. [How teams work](how-teams-work.md) explains what a team
owns and what it doesn't. We suggest each person has one home team, even
if they work across several projects. Manage teams in
[Linear settings]({{ linear }}/settings/teams).
