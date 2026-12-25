---
name: linear-guide-feedback
description: Turn a complaint, question or suggestion about the Ways of Working into a clear issue for the team that owns the guide. Works out whether it is a fault in the guide or a tool (bau/defect), a question (bau/query) or a change of practice, finds the page and the sentence it concerns, drafts the issue from the template, and raises it in that team's Triage once the person agrees. Use when someone says a rule doesn't work for them, a page is wrong or out of date, a skill or script misbehaved, or their team has started working differently and the guide should catch up.
linear_skill: true
---

<!-- doc: raise.md -->

# linear-guide-feedback

Help someone tell the guide's owners that something in the Ways of Working is wrong, unclear
or out of date. The guide stays useful only if that is easy. This skill drafts the issue.
The person decides whether to send it.

**Requires:** the **Linear MCP server** connected, to raise the issue. Without it, the skill
still drafts the issue and gives a link to raise it on GitHub.

The team that owns the guide is the Template team (`TPL`). It works to the guide's own rules,
so feedback arrives in its Triage like any other unplanned work.

## What good looks like

- The issue names the page and quotes the sentence it is about.
- It says what happened, and what the person wants instead. One issue, one point.
- It carries the right kind, so the team's SLA starts.
- Nothing is sent until the person has read the draft and said yes.

## Flow

1. Ask what went wrong or what they would change, if they haven't said. Ask which page or
   skill it concerns, and find the sentence. The whole guide is in one file at
   `https://hungovercoders.github.io/linear-work-management/llms-full.txt`.
2. Decide which of three it is:

   | They are saying | It is | Label |
   |---|---|---|
   | The guide, a skill or a script is wrong or broken | A fault | `bau/defect` |
   | They can't tell what the guide wants them to do | A question | `bau/query` |
   | They work differently now, or think everyone should | A change of practice | none; the duty person adds it to a project |

   If it is a change of practice, check the guide's "What's fixed and what's yours" page. Say
   in the issue whether it touches one of the five rules or a default, because a rule takes
   more agreement to change.
3. If they raise several points, draft one issue for each.
4. Fill in [`template.md`](template.md). Keep their words where you can. Don't strengthen the
   complaint or add reasons they didn't give.
5. Show the draft. Ask whether to raise it, change it or drop it.
6. On yes, create the issue in the Template team, in Triage, with the label
   from step 2 and no project. Leave the priority for whoever is on duty. If a skill or script
   is damaging real work, say so in the issue's first line and suggest Urgent to the person.
7. Give them the issue's link. Tell them the person on Triage duty decides what happens next,
   and that a change they want sooner can be a pull request.

Without the Linear MCP, or if the workspace has no Template team, give them the matching form
instead:

- A fault in the guide: `https://github.com/hungovercoders/linear-work-management/issues/new?template=1-wrong.yml`
- A change of practice: `https://github.com/hungovercoders/linear-work-management/issues/new?template=2-practice.yml`
- A fault in a skill or script: `https://github.com/hungovercoders/linear-work-management/issues/new?template=3-tool.yml`
- A question: `https://github.com/hungovercoders/linear-work-management/discussions`

## Limits

This skill raises issues. It doesn't change the guide, accept the issue, set its priority or
put it in a project.
Those belong to the team that owns the guide and the person on duty.
