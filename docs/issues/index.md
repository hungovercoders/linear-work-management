# Issues

<div class="lwm-lead" markdown>
<span class="lwm-for">For anyone doing the work</span>

An issue is one task: small enough for one person to finish, and clear enough that everyone
agrees when it's done.
</div>

[Open the issues list in Linear]({{ linear }}/team/{{ team }}/all){ .md-button }

??? abstract "See it as a diagram"
    ![Issue lifecycle: Triage and project work both lead to Backlog, then Planning, Todo, In Progress, In Review and Done.](../diagrams/issue-lifecycle.svg)

## Two kinds

Every issue is one or the other. Never both, never neither.

<div class="lwm-cards" markdown="block">

[<span class="lwm-kicker">Planned</span><b>Project work</b><span>Lives in a project and helps move its Key Result. Gets a <code>type/*</code> label.</span>](project-work.md){ .lwm-card .is-slate }

[<span class="lwm-kicker">Arrived</span><b>BAU work</b><span>An incident, a request, a reported fault. Gets one <code>bau/*</code> label and no project.</span>](triage.md){ .lwm-card .is-red }

</div>

Every issue also belongs to exactly one team, whichever kind it is. A project can span teams
under one lead team, but an issue can't ([how teams fit](../how-teams-work.md)).

## Write it so someone can start { #the-body-is-the-prompt }

Write the description for whoever picks it up, whether that's a colleague or an [AI agent](../agents.md). Say
what the problem is, what done looks like and what's out of scope. If they'd have to come and ask you something, it
isn't finished.

Leave the `## Plan` section empty. Whoever picks the issue up works out how to do it and writes
the plan there, so the approach can be reviewed before any code is.

## One parent, and a sub-issue for each release { #parents-and-sub-issues }

Shape a piece of work as a parent issue with [sub-issues](https://linear.app/docs/parent-and-sub-issues)
under it. This is our default.

The parent
:   Says what's wanted and what done looks like. It holds the project and the `type/*` or
    `bau/*` label.

Each sub-issue
:   One task that can be committed and released by itself, on its own branch. It takes its
    project and cycle from the parent when you create it there.

<ol class="lwm-flow">
  <li class="is-gate"><b>Parent</b>The brief, split in Planning</li>
  <li><b>Sub-issue</b>Branch, pull request, release</li>
  <li><b>Sub-issue</b>And again</li>
  <li class="is-done"><b>Parent closes</b>When the last one is done</li>
</ol>

The parent moves with its work. Split it while it's in Planning, move it to In Progress when
the first sub-issue starts, and leave it there until the last one is done. People pick up
sub-issues, and nobody picks up the parent.

Small releases keep work moving. Each sub-issue is reviewed and shipped in hours, so
nothing waits on one large pull request, and a parent that's half done has still delivered
something.

The parent closes by itself when its last sub-issue is done. That is a team setting in Linear,
and the [template team](../team-setup.md#the-template-team) has it switched on. Before the last
one closes, check the parent's "done" has been met. If it hasn't, add the sub-issue that's
missing.

A task that is a single release needs no sub-issues.

## Use Linear's fields { #native-fields-not-prose }

Assignee, priority, status, labels and links all have their own
[fields in Linear](https://linear.app/docs/issue-properties). Put them
there and keep them out of the description. Linear can filter, sort and report on fields. It
can't do that with text in a description.

## When to use a document { #documents }

A [Linear document](https://linear.app/docs/documents) is for something people will read more
than once: a design, some research, the notes from a meeting. Keep it on the project,
initiative or team it belongs to.

- Work to be done goes in an issue, even when a document explains it. Link the two.
- A decision goes on the issue it affects, so nobody has to hunt for it in the notes.
- The Key Result, scope and dates stay on the project or initiative.
- How the code works stays in the repository, next to the code.

If you move a private document to a project, everyone who can see the project may be able to
read it. Check it first.

## The states { #the-shared-lifecycle }

<ol class="lwm-flow">
  <li class="is-bau"><b>Triage</b>Waiting for a decision</li>
  <li class="is-quiet"><b>Backlog</b>Written down, no promise</li>
  <li class="is-gate"><b>Planning</b>Committed, working out the details</li>
  <li><b>Todo</b>Ready to pick up</li>
  <li><b>In Progress</b>Being worked on</li>
  <li><b>In Review</b>Being reviewed</li>
  <li class="is-done"><b>Done</b>Shipped and accepted</li>
</ol>

Project work starts in Backlog. BAU work starts in Triage and joins Backlog once it's
accepted. An issue can also end as `Canceled` or `Duplicate`.

### Backlog, Planning and Todo { #backlog-planning-todo-commitment-then-readiness }

These three are easy to confuse.

Backlog
:   A parking place. Nobody has promised anything, and nobody is counting how long it sits.

Planning
:   The team has said yes and is sharpening it: requirements, what done means, size, blockers.
    We count time here, because a growing Planning column means refinement can't keep up.

Todo
:   Ready. Someone can start without coming back to ask what it means.

Nothing starts from Backlog or Planning.

### What Done means { #done }

Done means a person has accepted the work and it's live. Merging moves an issue to Done, which
is right if merging also deploys. If your team ships on a schedule,
[use releases](../integrations.md#releases) so that Done waits until it ships.

