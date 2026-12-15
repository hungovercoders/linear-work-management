---
name: linear-project-update
description: Post the weekly status update for an active Linear project to the shared #project-updates channel, covering what changed, a health claim (on track / at risk / off track) backed by evidence, and any risks. Rolls up from the project's issue and cycle progress and flags stale or missing movement. Uses Linear's project status updates. Use weekly while a project is In Progress or Launching.
linear_skill: true
---

<!-- doc: projects.md -->

# linear-project-update

Post the weekly update for a project that's **In Progress** or **Launching**. Health is a claim
with evidence, and the issue and cycle progress is that evidence.

**Requires:** the **Linear MCP server** connected, to read the project and post the update.

> The update posts to the shared `#project-updates` Slack channel automatically, as long as that
> channel is connected to the project (done when the project is created).

## What to gather

- The project, its Key Result(s) and delta, and its last update.
- The issues in the project and their state and cycle progress, since the movement rolls up from
  these.
- Whether the current cycle is on track, and any milestone that slipped.
- What materially changed, any risks, and anything you need to unblock it.

## Flow

1. Identify the project and read its KR(s), dates and last update (`get_project`,
   `get_status_updates` with `type: project`).
2. Check the movement underneath, since the last update. Take the last update's timestamp as the
   window and list the project's issues updated since it (`list_issues` with `updatedAt`) plus
   the cycle (`list_cycles`). "What changed" is exactly that delta, pre-gathered rather than
   remembered. Note anything stalled (nothing moved in the window, or the cycle slipped).
3. Fill the update body from [`template.md`](template.md): what changed, KR and delta progress,
   risks, and the progress-reporting note (stalled work or a slipped cycle, or that it's on
   track).
4. Decide **health** (on track / at risk / off track), justified by that movement. A project
   can't be greener than the issues moving its KR, so if work has stalled or the cycle slipped,
   temper the health and say why.
5. Show the lead the draft and the health you propose. Health is their claim, so post only once
   they confirm. Post with `save_status_update` (`type: project`, `project: <name or id>`, `health`, `body`).

## The update template

[`template.md`](template.md) beside this skill is the single source of truth for the update
**body**. Health is a native field on the status update; set it there, backed by the movement
shown in the body, never as a line of prose instead.
