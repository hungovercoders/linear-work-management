# Dashboards

<div class="lwm-lead" markdown>
<span class="lwm-for">For people who own or lead work, and team owners</span>

Shared [Linear views](https://linear.app/docs/custom-views) that show when something has slipped, so
nobody has to go hunting.
</div>

## Views that should be empty

Each of these lists something that breaks a rule. We call them the drift views. Anything
that appears in one needs a conversation.

[Unclassified issues]({{ view: Unclassified issues }})
:   Open issues with no project and no `bau/*` label. Issues still in Triage don't count.

[Project and BAU at once]({{ view: Project and BAU at once }})
:   Issues that are in a project and also carry a `bau/*` label.

[Ownerless projects]({{ view: Ownerless projects }})
:   Open projects with no named lead.

[Ownerless initiatives]({{ view: Ownerless initiatives }})
:   Initiatives with no named owner.

[Undated delivery projects]({{ view: Undated delivery projects }})
:   Projects that are `Planned` or later with a start or end date missing.

[Violated dependencies]({{ view: Violated dependencies }})
:   Projects whose [dependency lines](projects.md#dependencies-native-never-prose) have turned
    red.

Views can't read descriptions, so they can't check rules 1 and 2. The doctor does that, and it
also lists any incident, vulnerability or support issue that has no SLA and so isn't being
measured. Run
the [`linear-doctor`](skills/index.md) skill on one team or project, or `task doctor` for
everything.

The doctor also runs each Monday on GitHub, in the repository's [doctor workflow]({{ repo }}/actions/workflows/doctor.yml).
[Whoever owns the guide](whats-fixed.md#keeping-the-guide-current) reads the result. It fails when
it finds something and shows only the counts, because the log is public. Run `task doctor` for
the names. It needs a Linear API key saved as a repository secret called `LINEAR_API_KEY`, and
does nothing without one.

## Views for running the work

[SLA health]({{ view: SLA health }})
:   Open issues with an [SLA](https://linear.app/docs/sla) deadline.

[Delivery ranking]({{ view: Delivery ranking }})
:   Delivery projects by priority, with health alongside. Use it to decide what comes first.

[All projects]({{ linear }}/projects/all)
:   Group by status to see how many projects are at each stage. Switch to Timeline to see
    dependencies.

## When to look

Whoever runs the weekly [service level check](team-rhythm.md#the-rhythm) looks over the drift
views as part of it, and anything they find goes in
the [team digest](communications.md). Before a review, run the doctor on whatever is being
reviewed.

Stuck work has its own views on the [Flow](flow.md) page.

??? note "Creating these views"
    `task workspace:setup -- --apply` creates whichever of these views are missing, with their
    filters, and shares them with everyone. A view that already exists keeps its
    filter, apart from a label group's [old name](setup.md#workspace-level-once-for-everyone). Set the grouping and ordering by hand afterwards. Each filter is listed under
    `workspace` in [`model.yml`](model.yml).
