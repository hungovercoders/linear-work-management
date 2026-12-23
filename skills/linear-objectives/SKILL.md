---
name: linear-objectives
description: Help a team choose its objectives for the quarter and draft them as Linear initiatives: review the mission, look at eight areas with real numbers, pick three objectives, give each three Key Results that stretch, mark which are must-haves, and form a first hypothesis for each. Use at the start of a quarter, when a team is setting OKRs, or when its current objectives no longer fit.
linear_skill: true
---

<!-- doc: team-rhythm.md -->

# linear-objectives

Coach a team through choosing three objectives for the quarter, then draft each as an
initiative the team leads. The team chooses. This skill asks the questions and writes up the
answers.

**Requires:** the **Linear MCP server** connected, to read the team's current projects.

> This skill hands back a description for each objective, for its owner to paste into a new
> initiative. The owner sets the owner, the lead team and the target date in Linear's own
> fields. The skill writes nothing to Linear.

Not for one initiative by itself, or one that leadership owns. Use `linear-initiative`.

## What good looks like

- Three objectives. With more than three, none gets enough attention.
- Three Key Results each, five at most. Most are measured, with a number, so partial success
  still counts.
- Targets the team is 70 to 80% likely to reach. Something that has to happen whatever else does is a
  committed Key Result, and that one is a must-have.
- One member owns each objective by name, and the team is its lead team.
- Each Key Result names where its evidence comes from.
- No objective for keeping the lights on. That is BAU, and its SLAs measure it.
- The whole team chose them. For each decision, everyone writes an answer alone or in twos,
  each group reads theirs out, then the team agrees one list.
- The projects that follow are spread across the team, so that everyone leads one.

## Flow

1. Mission. Ask for the team's mission and tenets. They rarely change. If the team has none,
   write them first, in a sentence or two.
2. Look at the numbers. Go through eight areas and ask what the data says about each:
   precision (can we tell which area needs attention), performance, deliverability, cost,
   reliability, risk, developer experience, and integration with other teams. If the team is
   guessing, make getting the numbers the first objective.
3. **Pick three areas, then three objectives.** Check each against existing initiatives: read
   them if your Linear MCP can read initiatives, and ask the team to name them if it doesn't.
   If one already covers it, the team's work belongs there as a project.
4. **Key Results.** Three for each objective. For each, ask whether it is measured (baseline,
   target, evidence) or committed (a definition of done), and whether the target stretches.
   Ask who owns each objective.
5. Sleep on it. Suggest confirming the next day. Objectives often look different then.
6. First hypotheses. For each objective, ask what the team believes would move a Key
   Result. Each hypothesis becomes a project in `Idea`, with a lead and a line on what it
   explores. Ask who will lead each, and prefer someone who isn't leading one already. List
   them in the summary, and hand each to `linear-project` to create once its lead agrees.
7. Write them up. Fill [`template.md`](template.md) once for the quarter. Then fill
   `linear-initiative`'s template for each objective (why it matters, the Key Results, what's
   out of scope), for its owner to create in Linear with the team as lead team.

## The objectives template

[`template.md`](template.md) beside this skill is the one-page summary of the quarter, for the
team's channel and wherever the team sees its objectives daily.
