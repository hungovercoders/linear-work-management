---
name: linear-team-setup
description: Check a Linear team against the recommended team setup and report what is still missing: a named owner, the shared issue states, Triage with someone on duty, an asks channel, an SLA rule and an issue template for each kind of BAU, steady cycles, parent issues that close with their last sub-issue, and initiatives for this quarter's objectives. Reads what Linear exposes and asks the team owner about the rest. Use when setting up a new team, adopting the Ways of Working, or checking an existing team's setup.
linear_skill: true
---

<!-- doc: team-setup.md -->

# linear-team-setup

Walk a team owner through the recommended team setup and tell them what is still to do. This
skill reports and explains. It changes nothing in Linear.

If the owner can run commands in the guide's repository, point them at the script first. It
does most of the setup and reads settings this skill can't:

```bash
task team:check -- PAY                               # what differs from the template team
task team:new -- --name Payments --key PAY --apply   # create a team to the standard
task team:align -- PAY --apply                       # bring an existing team into line
```

**Requires:** the **Linear MCP server** connected, to read the team, its states, labels and
cycles.

> Read what you can and ask the owner about the rest. SLA rules, the Slack asks channel and a few
> team settings can't be read through the MCP. Record those answers as stated, not as verified. An
> older or restricted connection may offer less, so ask about anything else it can't reach.

## What good looks like

- Every item is marked done, missing, or not checkable, with one line on how to finish it.
- Nothing is reported as done on an assumption.
- The owner leaves with a short list in the order to do it.

## Flow

1. Ask which team, and read it. Note its owner and members. A team of four to six
   is the size to aim for. Report a smaller or larger one as something to consider, since size
   is a default and the team may have a reason.
2. Check what Linear exposes:
   - The shared issue states exist: Triage, Backlog, Planning, Todo, In Progress, In Review,
     Done, Canceled, Duplicate. Extra states are fine. A missing or
     renamed shared state is a finding.
   - The four label groups exist with their values: `type/*`, `bau/*`,
     `spend/*`, `product/*`.
   - Triage is on, and somebody is on Triage responsibility now.
   - An issue template exists for each kind of BAU, and sets its `bau/*` label. A sub-team is given
     its parent's templates.
   - Cycles are on, and their length is steady.
   - The team leads an initiative for each of this quarter's objectives, each with an owner, Key
     Results and a target date.
3. Ask the owner about what Linear doesn't expose:
   - Must an issue have a priority before it leaves Triage (a team setting)?
   - Do parent issues close when their last sub-issue is done (a team setting)?
   - Is the team's asks channel connected in Slack, with templates switched on?
   - Is there an SLA rule for each kind of BAU the team handles? At least `bau/incident`,
     `bau/support`, and `bau/vulnerability` by priority (Urgent 7 days, High 30, Medium 90). Do
     those rules come before every rule Linear made itself? Only the first match applies, and
     Linear's own remove the SLA from a Medium or Low priority.
   - Does each person have one home team, and does each lead a project?
   - Where does the team see its objectives every day?
4. Report using the headings below. Put what to do next first.

## The report

```text
<team>: setup check

To do next
1. <the most useful missing item, and how to do it>
2. <...>

Done
- <item>

Not checkable here (as the owner stated)
- <item>: <their answer>
```

Finishing any of these is the owner's job. Offer to help with the ones a skill covers, such as
drafting the quarter's initiatives.
