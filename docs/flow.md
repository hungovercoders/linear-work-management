# Flow

<div class="lwm-lead" markdown>
<span class="lwm-for">For teams and team owners</span>

How to tell where work is getting stuck. When one stage can't keep up, issues pile up in the
state before it. Look at how long they've waited and the bottleneck shows itself.
</div>

## What a long wait means

Planning
:   Refinement can't keep up. *Schedule refinement time, pull less in, and move what you won't
    do soon back to Backlog.*

Todo
:   Ready work nobody is starting. *Start what's refined before refining more.*

In Progress
:   Issues are too big, or quietly blocked. *Split them, and record blockers as [relations](https://linear.app/docs/issue-relations).*

In Review
:   Not enough reviewing. *Make changes smaller, or review before starting something new.*
    Linear's [review tools](#reviewing) help too.

When agents do the building, In Progress empties quickly and the waits move to either side of
it. Watch Planning, where briefs are written, and In Review, where a person has to accept the
work. [Limit how much you delegate at once](agents.md#leading-a-project-with-agents) so In
Review doesn't fill up.

Backlog is left out on purpose. An old item there is an idea someone parked, and that's allowed.

Use the numbers to start a conversation with evidence behind it.

## Getting through reviews { #reviewing }

Linear's [Reviews](https://linear.app/docs/reviews) page shows each pull request with its issue.
When In Review is filling up, these parts of it help:

Risk rating
:   Linear rates each pull request from low to very high risk. Review the riskiest first, while
    you're fresh. A person still has to accept a low-risk one.

Guides
:   Linear explains a large change part by part, starting with the code that matters most. If
    you often need one, your sub-issues are too big.

Stacks
:   When one pull request builds on another, you can review the second before the first has
    merged.

[Linear, as of now](linear-now.md) says which plan each one needs.

## Set up the views

You only need a few shared views in Linear.

1. One view for each waiting state: [Waiting in Planning]({{ view: Waiting in Planning }}),
   [Waiting in Todo]({{ view: Waiting in Todo }}) and
   [Waiting in Review]({{ view: Waiting in Review }}).
   `task workspace:setup` creates them with their filters. Then sort each oldest first and
   turn on **time in status** in the [display options](https://linear.app/docs/display-options).
   The top issue is your longest wait.
2. A board of open issues grouped by state, to see how deep each queue is.
3. With [Linear Insights](https://linear.app/docs/insights), chart open issues by state with average
   age and watch the trend.

## What the doctor flags

`task doctor` picks up long waits even when nobody is watching the views.

| State | Flagged after |
|---|---|
| Planning | 10 days |
| Todo | 14 days |
| In Review | 5 days |

Issues still in Triage past their [decision time](issues/triage.md#two-clocks) are reported too.

In Progress isn't flagged. Work in hand changes daily, so the cycle's board shows it sooner
than a threshold would.

??? note "How the doctor measures the wait"
    Linear doesn't record when an issue entered its state, so the doctor uses the last activity.
    Any edit resets that, so it can only underestimate. Everything it flags has waited at least
    that long.
