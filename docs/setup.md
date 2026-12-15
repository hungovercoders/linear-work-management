# Linear setup checklist

<div class="lwm-lead" markdown>
<span class="lwm-for">For whoever switches Linear on, and for team owners</span>

Everything that needs switching on in Linear for this [way of working](index.md). Ticked items
are already done in `{{ workspace }}`, and each heading links to the page that explains it.
</div>

Adopting this in another workspace? Set its address and a team key under `linear` in
[`model.yml`](model.yml), and every link in the guide follows.

This is one-time setup. For keeping things in order afterwards, use the
[dashboards and the doctor](dashboards.md).

---

## Workspace level (once, for everyone)

One command creates the shared labels, project statuses and views that are missing. Run it
without `--apply` first, and it lists what it would create.

```bash
task workspace:setup -- --apply
```

It leaves alone any view that already has the same name, so compare the names it reports with
the views you have. `task workspace:check` says what is still missing, and
[`model.yml`](model.yml) lists each view with its filter under `workspace`.

#### Workflow states: [States and labels](teams.md#the-shared-state-sets)

- [x] Project statuses: Idea → Scoping → Planned → In Progress → Launching →
      Completed / Canceled ([settings]({{ linear }}/settings/projects))
- [ ] **Paused** project status added. The command tries to add it, and tells you if Linear
      refuses. Adding it in settings takes one click
- [x] Initiative statuses: Proposed / Planned / Active / Completed / Canceled, Linear-native
      with nothing to configure

#### Labels: [the label groups](teams.md#the-label-taxonomy) ([settings]({{ linear }}/settings/labels))

- [x] `type/` group: `action` (default) · `feature` · `bug` · `analysis` · `spike`
- [x] `bau/` group: `incident` · `vulnerability` · `defect` · `query` · `compliance` · `support` · `toil`
- [x] `spend/` group: `capex` · `opex`
- [x] `product/` group: one value per product (grows over time)
- [ ] Legacy flat labels retired (`Improvement` remains; retire when nothing depends on it)
- [x] Teams know they can add states and labels, but not remove or rename shared ones

#### Views: [Dashboards](dashboards.md)

- [x] The six drift views, SLA health and delivery ranking exist and are shared
- [ ] The three [Flow](flow.md#set-up-the-views) views exist, sorted oldest first with time in
      status showing

#### Integrations: [Integrations](integrations.md) ([settings]({{ linear }}/settings/integrations))

- [x] GitHub connected; PR → issue state automation per team
- [x] Slack connected
- [ ] `#initiative-updates` and `#project-updates` connected on each initiative and project
      (check the channel spelling first)
- [ ] `#announcements` channel exists for launches and incidents

#### Update reminders: [Updates](communications.md#making-the-cadence-stick)

- [ ] Native update reminders enabled (workspace settings): weekly, targeting project leads and
      initiative owners

#### SLAs: [Triage and BAU](issues/triage.md)

- [x] The `slaBreachesAt` fallback (the `linear-triage` skill), which works on every plan
- [ ] SLA rules for each kind of BAU the team handles, starting with `bau/vulnerability` by
      priority ([the rules](team-setup.md#service-levels))

---

## Per team (each team, on adoption)

`task team:new` creates a team with most of this done, and `task team:align` brings an existing
team into line. [Set up a team](team-setup.md#set-it-up-in-linear) shows both. `task team:check`
says what is still open.

#### The template team: [what new teams copy](team-setup.md#the-template-team)

- [ ] The template team exists, with someone on Triage duty (`task team:template -- --duty you@example.com --apply`)
- [ ] This repository is linked to the template team in Linear's GitHub settings, so [what people raise](raise.md) arrives in its Triage

#### Issue states: [the shared set](teams.md#issue-states)

- [ ] Triage · Backlog · Planning · Todo · In Progress · In Review · Done · Canceled · Duplicate
      (teams may add their own; Planning is a `backlog`-type state ordered after
      Backlog)

#### Triage: [where BAU work arrives](issues/triage.md)

- [x] Triage enabled for the team
- [ ] **Triage Responsibility** rota assigned (the duty is to decide)
- [ ] Priority required before an issue leaves Triage (team setting)
- [ ] An issue template for each kind of BAU, setting its `bau/*` label and priority
- [ ] The team's asks channel connected to its Triage, with those templates switched on
      ([how](integrations.md#linear-asks))

#### Parent issues: [a sub-issue for each release](issues/index.md#parents-and-sub-issues)

- [ ] Parent issues close when their last sub-issue is done (team setting)

#### Cycles: [team-owned](teams.md#team-settings-recommended-not-required)

- [ ] Cycles configured at the team's cadence (weekly recommended); Current and Upcoming views
      visible to others

#### Ownership & membership: [rule 4](hard-rules.md) · [membership](teams.md#membership)

- [x] Team has a named owner and members
- [x] Every initiative and project carries a single named owner or lead (watched by the
      [drift views](dashboards.md))

---

## Check it worked

- Run `task doctor`, which checks the whole workspace, including each team against the
  template team. A clean run means the rules hold, and any
  findings point at the box above that still needs attention.
- Look over the [drift views](dashboards.md). Each one should be empty.

## Related

- [States and labels](teams.md): the shared lists this checklist sets up
- [Dashboards](dashboards.md): keeping things in order afterwards
- [Integrations](integrations.md): GitHub and Slack in detail
