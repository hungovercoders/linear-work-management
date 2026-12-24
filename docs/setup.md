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

If a view or label group still has an old name that [`model.yml`](model.yml) knows, the command
renames it, and the labels stay on their issues. Linear's filters look for a label group by its
name, so the command puts the new name into the filters of the guide's own views. It changes
nothing else in a filter. It lists any other shared view that still looks for the old name, for
you to edit.

`task workspace:check` says what is still missing, and `model.yml` lists each view with its
filter under `workspace`.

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

- [ ] SLA rules for each kind of BAU the team handles, starting with `bau/vulnerability` by
      priority ([the rules](team-setup.md#service-levels)), and [above Linear's own](team-setup.md#rule-order)

---

#### Agents: [Working with agents](agents.md#where-an-agent-finds-the-rules)

- [ ] Workspace guidance pasted into Linear's AI and agents settings
- [ ] The review agent's auto-approval off, and smart issue linking off
- [ ] A spend limit set, if the workspace has bought [AI credits](linear-now.md#cost)

#### The weekly doctor: [Dashboards](dashboards.md)

- [ ] A read-only Linear API key saved as the repository secret `LINEAR_API_KEY`, so the doctor
      runs each Monday

## Per team (each team, on adoption) { #per-team }

[Set up a team](team-setup.md#set-it-up-in-linear) has the steps, whether the team is new or
already exists. `task team:check` says which are still open for each team.

- [ ] The [template team](team-setup.md#the-template-team) exists, with someone on Triage duty
      (`task team:template -- --duty you@example.com --apply`)
- [ ] This repository is linked to the template team in Linear's GitHub settings, so
      [what people raise](raise.md) arrives in its Triage
- [ ] Every other team has been through [Set up a team](team-setup.md), and `task team:check`
      reports nothing for it
- [x] Every team has a named owner and members ([membership](teams.md#membership))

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
