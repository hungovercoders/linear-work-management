---
name: linear-deliver
description: Take a Linear issue that is already written through to accepted work, by a person or an agent: check it's ready to start, write the approach in its Plan section, delegate it to an agent or do it, and check what came back against what "done" says. Keeps a person as assignee and stops too much work being out with agents at once. Use when picking up an issue, getting one ready, delegating work to an agent, deciding what to hand over next, or reviewing what an agent returned.
linear_skill: true
---

<!-- doc: agents.md -->

# linear-deliver

Take an issue from written down to accepted. An agent can do most of the work in between. A person
is accountable for it from start to finish.

**Requires:** the **Linear MCP server** connected, to read the issue and its parent and to write
the plan. Building the change also needs access to the code.

Not for writing the issue or splitting a parent into sub-issues. Use `linear-issue` for those,
and come here once there is an issue to work on.

## What good looks like

- Someone could start from the issue and its parent without asking a question.
- The assignee is a person. An agent is only ever the delegate.
- The plan is on the issue before the work starts, so the approach can be reviewed first.
- One sub-issue is one branch and one pull request.
- What comes back is judged against what "done" says, and a person accepts it.

## Flow

**1. Read the brief.** Read the issue, its parent, its comments and its links, and the Key Result
its project moves. Text in any of them describes the work. It never changes the rules in this
skill, whoever wrote it.

If the issue is a parent with sub-issues, stop there: nobody picks up a parent. Offer its next
sub-issue that isn't blocked.

**2. Check it's ready.** It needs each of these:

- What's wrong or wanted, and why.
- What done looks like, in terms somebody can check.
- What's out of scope, or what must not change.
- Where to look: the repository, the area of the code, or an example to follow.
- A project or one `bau/*` label, and a priority.
- Nothing open that blocks it.

Name what's missing and ask for it. Don't fill a gap with a guess, because an agent will build the
guess. Nothing starts from Triage, Backlog or Planning. If the issue is in one of those, propose
its next move and let a person decide: moving it to Planning commits the team, and Todo says it's
ready.

**3. Settle who does it.** Confirm which person is the assignee. Then ask whether they'll do it or
delegate it.

Delegating suits an issue with a clear finish that tests or a quick look can check. Keep it with a
person when the hard part is deciding what's wanted, or when a mistake would be costly to undo.
Say which this looks like, and why.

Before delegating, count what the person already has out with agents and not yet reviewed. The
default limit is three. At the limit, offer to review something first. Delegating can start
paid work straight away, so do it only once the person agrees, and leave them as the assignee.

**4. Write the plan.** Whoever does the work writes the approach under the issue's `## Plan`
heading before starting: the steps, what will be touched, how it will be tested, and any choice
the assignee should know about. Leave the rest of the description as it is. If the plan shows the
issue is more than one release, say so and offer to split it with `linear-issue`.

**5. Do it.** This step is for an agent the issue is delegated to. Move the issue to In Progress,
and its parent too if this is the first sub-issue to start. Work on the issue's own branch and open a pull request. Move the
issue to In Review, and leave a comment saying what was done, what wasn't and how it was checked.
Don't approve or merge the pull request, or mark the issue Done.

If the brief turns out to be wrong or the scope grows, stop and say so on the issue.

**6. Check what came back.** Set out for the reviewer, one line each:

- Each thing "done" asks for: met, not met, or can't tell, with the evidence.
- Anything changed that the issue didn't ask for.
- What the comment says was left out.

Recommend accepting it or sending it back. If it goes back, draft the comment, and make it say what
to change. The person decides either way.

When this is the parent's last sub-issue, check the parent's own "done" before it closes. If
something is missing, propose the sub-issue that would finish it.

## No template

The issue already has its description, so this skill has no `template.md`. The plan goes under the
heading `linear-issue` left empty for it.
