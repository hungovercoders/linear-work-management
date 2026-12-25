---
name: linear-team-digest
description: Draft the weekly team digest for a Linear team: current-cycle progress (done, in flight, stalled) plus the triage digest (what arrived, how it was routed, what's still waiting), ready to post to the team's channel. Rolls up from live issue and Triage state. Use weekly, at the team's cadence point.
linear_skill: true
---

<!-- doc: communications.md -->

# linear-team-digest

Draft the **weekly team digest**: what the cycle achieved, what's in flight, and what arrived in
Triage. It's the team-level rhythm in the
[cadence](https://hungovercoders.github.io/linear-work-management/communications/); project and initiative updates
have their own skills.

**Requires:** the **Linear MCP server** connected, to read the team's cycle and Triage state.

This is the week's summary for the team's channel. For the SLA detail, and to raise issues for
service levels that slipped, use `linear-service-level-check`. The digest only counts them.

## What to gather

- The current cycle and its issues, for this team only: issues Done
  this week, In Progress or In Review, and anything stalled (no state change since last digest).
- Key Results: for each project the team leads that is In Progress or Launching, the Key Result it
  moves and the latest figure, from the project's last update. If the update gives no figure, say
  "no figure". Don't work one out from the issues.
- Triage activity: issues that arrived in Triage this week, how they were routed (accepted into a
  project, accepted as BAU, redirected, merged, declined), and what's still waiting, with the
  oldest item's age. Count those past their decision time, in working days: at once for an
  incident, 1 day for a vulnerability or support request, 2 for the rest.
- Queue ages: the oldest item in Planning, Todo and In Review, the
  [bottleneck evidence](https://hungovercoders.github.io/linear-work-management/flow/) the digest carries
  weekly. Backlog is the unmeasured pool and doesn't feature.
- BAU against its SLAs: issues whose SLA is at high risk or breached, and how many SLAs closed
  this week as achieved or failed. That share is how the team's BAU is measured.
- Updates overdue: a project the team leads that is In Progress or Launching with no update in
  10 days.
- Anything the team should flag upward, such as a slipped milestone or a blocked dependency.

## Flow

1. Ask which team the digest is for, and find its current cycle.
2. Read the week: gather the lists above with scoped, minimal queries (paginate, the team's slice
   only).
3. Fill the digest from [`template.md`](template.md) beside this skill, keeping each list to the
   items worth a sentence, with counts for the rest.
4. Hand it over to post to the team's channel. Team digests aren't a native Linear update type,
   so there's no connected-channel automation; the human posts it, or a scheduled agent does.

## On a schedule

An automation can run this with nobody there to answer. Then:

- Take the team from the automation's instructions or its scope. If neither names one, stop and
  say so.
- Read only. Post the digest where the instructions say, and change nothing in Linear.
- List anything you couldn't read at the end, and never fill a gap with a guess.

## Related

- [Updates](https://hungovercoders.github.io/linear-work-management/communications/) — the cadence this serves
- [Triage and BAU](https://hungovercoders.github.io/linear-work-management/issues/triage/) — the five outcomes it reports on
