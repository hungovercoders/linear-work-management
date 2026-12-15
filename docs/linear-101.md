# Linear 101

<div class="lwm-lead" markdown>
<span class="lwm-for">For anyone new to Linear</span>

Linear is where we keep every piece of work: what it is, who has it and how far along it is.
This page covers what you'll see when you open it and what to do in your first week. It
assumes you have never used it. The home page, [How we use Linear](index.md), then explains why the work is
arranged the way it is.
</div>

??? abstract "See it as a diagram"
    ![A day in Linear: check your inbox, your issues and the cycle each morning, take an issue from Todo to Done, and raise new work in a project or through Triage.](diagrams/linear-day.svg)

## What you'll see { #what-youll-see }

Eight words cover most of Linear. The [glossary](glossary.md) has the rest. Each link on this
page opens that place in our Linear workspace. Where a link names the `{{ team }}` team,
swap in your team's key.

Workspace
:   Everything we keep in Linear. There is one, and every team shares it.

[Team]({{ linear }}/team/{{ team }}/all)
:   The group you belong to. It has its own issues, its own Triage and its own cycles, and it
    sits in your sidebar.

[Issue]({{ linear }}/team/{{ team }}/active)
:   One task. It has an ID such as `{{ team }}-123`, an assignee, a status, a priority and labels.

[Project]({{ linear }}/projects/all)
:   A piece of work made of issues, with one lead and a target date.

[Initiative]({{ linear }}/initiatives)
:   An outcome we want, which projects serve.

[Cycle]({{ linear }}/team/{{ team }}/cycles)
:   The issues your team has agreed to do in a set period, a week by default.

[Triage]({{ linear }}/team/{{ team }}/triage)
:   Your team's inbox for work nobody planned. Whoever is on duty decides what happens to it.

[View]({{ linear }}/views/issues)
:   A saved filter, such as every open bug or everything due this month.

## Where to look each morning { #each-morning }

[Inbox]({{ linear }}/inbox)
:   Your notifications: an issue assigned to you, a mention, a reply. Clear it first.

[My Issues]({{ linear }}/my-issues/assigned)
:   Everything assigned to you, across every team.

[Your team's current cycle]({{ linear }}/team/{{ team }}/cycle/active)
:   What the team agreed to do this week, by status. This is the board to stand in front of.

[Favourites](https://linear.app/docs/favorites)
:   Star a project, a view or a cycle and it stays at the top of your sidebar.

## Take an issue from Todo to Done { #todo-to-done }

1. Open your team's current cycle and take the top issue in Todo. Assign it to yourself. If
   it has sub-issues, take one of those: the parent is the brief, and nobody picks it up.
2. Read the description. If you would have to ask someone a question, ask it in a comment
   before you start.
3. Write how you'll do it under the issue's Plan heading.
4. Copy the branch name from the issue and create your branch with it. When you push, the
   issue moves to In Progress.
5. Open a pull request and the issue moves to In Review. Merge it and the issue moves to Done.
6. If the work has no code, move the status yourself.

[The states](issues/index.md#the-shared-lifecycle) explains each status, and
[GitHub](integrations.md#github) explains how a branch moves an issue.

## Raise something { #raise }

Work you plan to do for a project
:   Open the [project]({{ linear }}/projects/all) and create an [issue in it](issues/project-work.md), with a
    type and a priority.

Something broke, or someone asked for help
:   Post it in your team's asks channel in Slack. It lands in [Triage](issues/triage.md), and
    whoever is on duty picks it up.

An idea nobody has agreed to yet
:   If it's one task, an issue in your team's [Backlog]({{ linear }}/team/{{ team }}/backlog).
    Nobody has promised it, and nobody is counting how long it waits. If it's bigger, a
    [project in `Idea`](projects.md#discovery-phase-is-there-something-here-idea-scoping).

## Keys worth learning { #keys }

| Press | To |
|---|---|
| `C` | Create an issue |
| `Cmd/Ctrl` `K` | Open the command menu, and do anything by typing its name |
| `G` then `I` | Go to your inbox |
| `G` then `M` | Go to My Issues |
| `Cmd/Ctrl` `Shift` `.` | Copy an issue's branch name |
| `?` | See every shortcut |

## Your first week { #first-week }

<div class="lwm-need" markdown>

- Ask your [team owner](glossary.md) to add you to your home team
- Star your team's current cycle and its initiatives
- Connect Slack and GitHub under your own [account settings]({{ linear }}/settings/account/connections) in Linear
- Install [the skills](skills/index.md), so Claude can do the routine parts
- Take one issue from Todo to Done
- Raise one issue yourself

</div>

## Habits that keep it working { #habits }

Use the fields
:   Status, assignee, priority and labels each have [their own field](issues/index.md#native-fields-not-prose).
    Linear can filter and report on a field, and it can't on a sentence in the description.

One person on each issue
:   An issue is assigned to a person. Work can be [handed to an agent](agents.md), and the
    person still answers for it.

Keep the status true
:   If you stop working on something, move it back to Todo, so nobody thinks it is in hand.

Say it on the issue
:   Put questions and decisions in the issue's comments, where the next person will find them.

Leave the states and labels alone
:   Every team shares them. If one seems missing, ask your team owner.

Once this is familiar, the home page ([How we use Linear](index.md)) and [the five rules](hard-rules.md) are
the next hour.
