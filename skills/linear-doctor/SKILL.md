---
name: linear-doctor
description: Audit a scoped slice of the Linear workspace for drift from the Ways of Working: the five hard rules, the label taxonomy, stale initiative/project updates, issues languishing in Planning/Todo/In Review, and native fields buried in description prose. Reports (does not fix), grouped by rule with links. Scope it to a team, project or filter; whole-workspace sweeps run headless via task doctor instead. Use for a health check before a review or when drift is suspected.
linear_skill: true
---

<!-- doc: hard-rules.md -->

# linear-doctor

Report drift from the [Ways of Working](https://hungovercoders.github.io/linear-work-management/) model. The
doctor reports rather than fixes: it hands you a list, and you decide.

**Requires:** the **Linear MCP server** connected, to read the slice being audited.

> Two doctors share one rulebook. This skill is the interactive, scoped audit over a team, a
> project or a filter. The whole-workspace sweep is the headless `task doctor`
> (`scripts/linear_doctor.py` against the Linear API): it paginates in code, doesn't overflow a
> model's context, and runs in CI. Don't point this skill at a large workspace; that's what the
> script is for.

## What it checks

The [five hard rules](https://hungovercoders.github.io/linear-work-management/hard-rules/):

1. **Initiatives declare Key Results.** The description names measurable KRs with targets. The headings
   and placeholders of an unfilled template don't count.
2. **Projects name a KR + delta**, once past discovery (`Planned` onward).
3. **Every issue is classified**: in a project or exactly one `bau/*` label. Flag
   *unclassified* (neither) and *both*. A sub-issue with neither is classified by its parent,
   so check the parent before flagging it.
4. **Single named owner.** Initiatives have an owner, projects a lead.
5. **Time-bounds.** `Planned` and `Active` initiatives have a target date; `Planned`-plus projects have a start
   and target-end.

Completed and canceled initiatives and projects are finished, so none of the checks apply to
them. Neither do they apply to a done, canceled or duplicate issue.

Plus the operational layer:

- The taxonomy is present: the four label groups and their
  [canonical values](https://hungovercoders.github.io/linear-work-management/teams/) exist.
- Stale updates: a project In Progress or Launching with no update in about 10 days, an Active
  initiative with none in about 35 ([the cadence](https://hungovercoders.github.io/linear-work-management/communications/)).
- Native fields written into prose: owner, dates or priority put in a description body instead
  of set as fields.
- BAU with no SLA: an open `bau/incident`, `bau/vulnerability` or `bau/support` issue that
  carries no SLA. BAU is measured by its SLAs, so one without is unmeasured. The usual cause is
  a missing priority, or a label added after the SLA rule ran.
- Undecided in Triage: an issue still there after its decision time, counted in working days
  since it entered Triage. An incident is due at once, a vulnerability or support request within
  1 working day, anything else or with no label yet within 2. Leave out snoozed issues.
- Languishing issues ([Flow](https://hungovercoders.github.io/linear-work-management/flow/)): no activity for
  10 days in Planning, 14 in Todo, or 5 in In Review. Backlog is exempt by design, the
  unmeasured pool.

## Known limitations (say them, don't skip silently)

- Initiatives: read them and check rule 1 and the initiative side of rules 4 and 5. An older or
  restricted connection may not reach them. Then say in the report that they weren't checked and
  that `task doctor` covers them.
- Triage-state exemption: issues sitting in **Triage** are in-flight and awaiting a decision,
  not rule-3 violations. Distinguish them from the truly unclassified.
- Pre-model workspaces: if the taxonomy groups don't exist yet, report *that* (rule 3 is
  unsatisfiable until they do) instead of listing every issue.
- Slack connections aren't API-visible, so note them as unverified.
- Team setup: the headless script and `task team:check` check each team against the template
  team. `linear-team-setup` checks one team by reading what it can and asking about the rest. This
  skill doesn't check setup, so say so.
- Languishing is a proxy: Linear stores no entered-state timestamp outside per-issue history,
  so the check reads last activity instead. Any touch resets it, meaning it understates the
  true wait and every finding is real. It also matches the shared state *names*, which is safe
  only because teams may not rename them; a renamed shared state would
  silently escape the check (and is already a violation in its own right).

## How to run it

1. Scope first. Ask (or infer) the slice: a team, a project, or a filter, never "everything".
2. Read minimally. Read projects and issues with only the fields each check needs.
   The MCP has a query-complexity cap around 10k, and over-fetching nested fields (lead, members,
   teams, labels and initiatives together) trips it. Paginate explicitly and filter issues to
   non-terminal states.
3. Apply the checks above to the slice.
4. Report each finding with a direct link to the offending entity, grouped by rule, and state
   what this run could *not* check. Don't mutate anything.

## On a schedule

An automation can run this with nobody there to answer. Then:

- Take the slice from the automation's instructions or its scope. If neither names one, stop and
  say so. Never widen it to the whole workspace.
- Post the report where the instructions say, and change nothing in Linear.
- If nothing is wrong, say what was checked in one line.

## Related

- [The five rules](https://hungovercoders.github.io/linear-work-management/hard-rules/)
- [States and labels](https://hungovercoders.github.io/linear-work-management/teams/) — the enums it tests against
- `task doctor` — the headless whole-workspace sweep (CI-friendly, covers initiatives)
