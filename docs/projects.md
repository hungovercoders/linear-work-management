# Projects

<div class="lwm-lead" markdown>
<span class="lwm-for">For anyone leading a project</span>

A [project](https://linear.app/docs/projects) is a piece of work with a start, an end and one person
leading it. Its job is to move a Key Result on an [initiative](initiatives.md).
</div>

[Open the projects list in Linear]({{ linear }}/projects/all){ .md-button }

??? abstract "See it as a diagram"
    ![Project lifecycle: Idea and Scoping, the decision at Planned, then In Progress, Launching and Completed.](diagrams/project-lifecycle.svg)

## From idea to done

A project starts as an idea. If the idea holds up, it becomes committed work. These are our
[project statuses](https://linear.app/docs/project-status).

<ol class="lwm-flow">
  <li class="is-quiet"><b>Idea</b>Someone's thought of it</li>
  <li class="is-quiet"><b>Scoping</b>Working out cost and value</li>
  <li class="is-gate"><b>Planned</b>Agreed and dated</li>
  <li><b>In Progress</b>Being built</li>
  <li><b>Launching</b>Rolling out</li>
  <li class="is-done"><b>Completed</b>Delivered, and the Key Result moved</li>
</ol>

A project can also be `Paused` (with a reason and a review date) or `Canceled`.

`Idea` and `Scoping` are discovery: you're finding out whether there is something here. From
`Planned` on, it is a delivery project.

If everything shipped and the number hasn't moved, the idea behind the project was wrong. Say
so in the update. Then try something else under the same project, or cancel it and record
what you learned. Don't mark it `Completed`.
The [`linear-project`](skills/index.md) skill goes through this with you when a project looks
finished.

## Starting out: just an idea { #discovery-phase-is-there-something-here-idea-scoping }

Anyone can start a project in `Idea`. It's the easiest way to begin any piece of work.

<div class="lwm-need" markdown>

- One named lead
- A line on what you're exploring

</div>

It needs nothing else: no Key Result, no dates and no initiative.

## Who leads a project { #who-leads }

Anyone on a team can lead a project, and we'd like everyone to lead one. The lead shapes it,
builds it and manages it: they write the brief, break it into issues, keep its dates realistic
and post the update.

That used to be too much for one person. With [agents doing much of the building](agents.md#leading-a-project-with-agents),
it isn't. The lead's time goes on deciding what to build and checking what comes back.

## Becoming planned

Here an idea becomes a commitment. First decide what it has become:

<div class="lwm-cards">
  <div class="lwm-card is-slate"><span class="lwm-kicker">The usual route</span><b>Graduate</b><span>It joins an initiative: an existing one, or a new one its findings justify.</span></div>
  <div class="lwm-card is-quiet"><span class="lwm-kicker">A fine result</span><b>Drop</b><span>Cancel it and record the reason.</span></div>
</div>

A project can't be planned with no initiative, because the Key Result it moves is written on
one. If none fits and the findings don't justify a new one, it stays in `Scoping`.

A planned project then needs:

<div class="lwm-need" markdown>

- The Key Result it moves, and by how much ("activation, 22% → 30%")
- A start date and a target end date
- A priority, Urgent to Low
- A `spend/*` label (`capex` or `opex`) and a `product/*` label
- Any [dependencies](#dependencies-native-never-prose) on other projects

</div>

A project has one lead team, and other teams can contribute their own issues to it. It still
has one lead ([how teams fit](how-teams-work.md)).

Put all of these in Linear's own fields. The description is for what you're doing and how, the
Key Result, and what's out of scope.

## Every week while it's being built { #keep-everyone-posted }

The lead posts an [update](https://linear.app/docs/initiative-and-project-updates) to
`#project-updates`: what changed, whether it's on track, and any risks. Write it on the project in
Linear, or let the [`linear-project-update`](skills/index.md) skill draft it.

"On track" is a claim you should be able to back up. If plenty shipped but the number hasn't
moved, say that.

## Create one

=== "With the skill"

    Ask Claude to "start a project". The [`linear-project`](skills/index.md) skill asks whether
    it's a new idea, an idea ready to be planned, or work that's already agreed, and then asks
    only for what that stage needs.

=== "By hand"

    1. Create a project in [Linear]({{ linear }}/projects/all).
    2. Set the lead and status, plus everything in the list above if it's planned.
    3. Paste [`template.md`]({{ repo }}/blob/main/skills/linear-project/template.md)
       into the description and fill it in.
    4. Connect the `#project-updates` Slack channel.

## Dependencies { #dependencies-native-never-prose }

If your project can't start until another finishes, record it with Linear's **Blocked by** and
**Blocking** relations. Don't write it in the description, where it goes stale the moment a date
moves.

On the project, press `⌘K` and choose *Dependencies*. Or on the
[timeline]({{ linear }}/projects/all) ([how it
works](https://linear.app/docs/timeline)), drag from the end of one project's bar to another. The
line between them is blue while the dates work and red when they don't. Red means the two leads need
to talk.

??? note "Two special cases"
    A project whose outcome is already agreed can skip `Idea` and be created straight into
    `Planned`. A project that serves several initiatives names a Key Result for each.
