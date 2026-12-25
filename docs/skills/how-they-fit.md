# How the skills fit together

<div class="lwm-lead" markdown>
<span class="lwm-for">For people and agents</span>

Each skill does one step of the work and leaves something in Linear for the next. Here is the
order, with a link to the reason for each one's rules.
</div>

![The skills in order: objectives and initiatives each quarter, then projects, issues, Triage and delivery as work comes up, then weekly and monthly reports that feed the end-of-quarter scoring.](../diagrams/skills-flow.svg)

You can start anywhere. If something breaks this afternoon, begin at `linear-triage` or
`linear-issue`. The skill asks you for anything an earlier step would have given it.

## What every skill does

Reads before it writes
:   It starts from the issue or project as it stands in Linear.

Shows you a draft
:   It asks before it writes to Linear. The person named under each skill decides.
    [Why a person decides](../agents.md#what-an-agent-may-do)

Uses Linear's fields
:   Owners, dates, priorities and labels go in fields, where Linear can filter and report on
    them. [Why not in the text](../issues/index.md#native-fields-not-prose)

Works in Claude Code or in Linear
:   The instructions are the same in both. Only `linear-stakeholder-deck` needs Claude Code,
    because it runs a script.

## Choose what matters

`linear-objectives`
:   The team decides. At the start of the quarter it asks for three objectives. At the end it
    scores them against the targets you set.
    [Why three, and why targets stretch](../team-rhythm.md#objectives-one-quarter-at-a-time)

`linear-initiative`
:   The objective's owner decides. It keeps asking until the objective has Key Results. [Why Key Results come first](../hard-rules.md) ·
    [How to write them](../initiatives.md#writing-key-results)

## Shape the work and build it

`linear-project`
:   The lead decides. A new idea needs only a lead. To become `Planned`, a project has to
    name a Key Result and how far it will move it. It isn't `Completed` until the Key Result
    has moved.
    [Why the stage matters](../projects.md#from-idea-to-done)

`linear-issue`
:   Whoever raises the work decides. It puts the issue in a project or gives it one `bau/*` label,
    and leaves the plan empty.
    [Why never both](../hard-rules.md) ·
    [Why the brief comes first](../issues/index.md#the-body-is-the-prompt)

`linear-triage`
:   The person on Triage duty decides. It offers one of five outcomes for each item.
    [Why only five](../issues/triage.md)

`linear-deliver`
:   The assignee decides. It checks the issue is ready, writes the plan and, if you want,
    hands the work to an agent. Then it checks what comes back against the issue.
    [Why a person stays the assignee](../agents.md#who-can-hold-each-role) ·
    [Why three at a time](../agents.md#leading-a-project-with-agents)

## Say what moved

`linear-project-update`
:   Weekly. The lead confirms it. If the work has stalled, it won't call the project healthy.
    [Why health needs evidence](../projects.md#keep-everyone-posted)

`linear-initiative-update`
:   Monthly. The owner confirms it. It draws on the updates from the initiative's projects.
    [When each update is due](../communications.md)

`linear-team-digest`
:   Weekly, for the team's channel. It reports what got done and where the Key Results stand.
    [Who reads what](../communications.md)

`linear-service-level-check`
:   Weekly, for whoever is on duty. It finds BAU that is near its deadline, past it, or has none.
    [Why BAU is measured this way](../team-setup.md#service-levels)

`linear-stakeholder-deck`
:   Before a review. It turns the same figures into slides.
    [Which reviews there are](../communications.md)

## Keep Linear in order

Use these three at any time. They aren't in the diagram.

`linear-doctor`
:   Lists what breaks the rules in one team or project. It fixes nothing.
    [What it checks](../hard-rules.md) · [Why it counts waiting time](../flow.md)

`linear-team-setup`
:   Lists what a team still has to set up. [What good looks like](../team-setup.md)

`linear-guide-feedback`
:   Turns "this rule doesn't work for us" into an issue for the people who own the guide.
    [How changes are made](../raise.md)

## Run them on a schedule

The digest, the service level check and the doctor can run as Linear
[automations](../agents.md#linears-own-agents). They post a report and change nothing else.
The two update skills can draft on a schedule, but the lead or owner still posts.
