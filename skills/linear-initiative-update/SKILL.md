---
name: linear-initiative-update
description: Post the monthly status update for an active Linear initiative to #initiative-updates, covering Key Result movement, a health claim (on track / at risk / off track) backed by evidence, and any risks. Uses Linear's initiative status updates. Use monthly while an initiative is Active.
linear_skill: true
---

<!-- doc: initiatives.md -->

# linear-initiative-update

Post the monthly update for an **Active** initiative. Health is a claim with evidence, and the
Key Result movement is that evidence.

**Requires:** the **Linear MCP server** connected, to read the initiative and post the update.

> The update posts to the `#initiative-updates` Slack channel automatically, as long as that
> channel is connected to the initiative (done when the initiative is created).

## What to gather

- The initiative and its Key Results (their targets).
- The current value of each KR (measured) or done / not-done (committed), and the trend since
  the last update.
- The projects under the initiative and each one's latest status update, since the KR movement
  rolls up from these.
- What materially changed, any risks, and anything you need from leadership.

## Flow

1. Identify the initiative and read its Key Results and last update (`get_initiative`,
   `get_status_updates` with `type: initiative`). If your Linear MCP has no initiative tools,
   ask the owner to paste the Key Results and the last update.
2. Check the feeding projects. List the initiative's projects and each one's latest status
   update (`get_status_updates`, `type: project`). Note any project with no update, or none in the last
   10 days.
3. Fill the update body from [`template.md`](template.md): the KR movement table, what changed,
   risks and asks, and the project-reporting note (which projects are missing or stale, or that
   all reported).
4. Decide **health** (on track / at risk / off track), justified by the KR movement. An
   initiative can't be greener than the projects moving its KRs, so if feeding projects are
   silent or stale, temper the health and say why.
5. Show the owner the draft and the health you propose. Health is their claim, so post only
   once they confirm. Post with `save_status_update` (`type: initiative`, `initiative: <name or id>`, `health`,
   `body`).

## The update template

[`template.md`](template.md) beside this skill is the single source of truth for the update
**body**. Health is a native field on the status update; set it there, backed by the movement
shown in the body, never as a line of prose instead.
