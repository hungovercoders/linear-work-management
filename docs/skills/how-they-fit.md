# How the skills fit together

<div class="lwm-lead" markdown>
<span class="lwm-for">For people and agents</span>

Each skill does one step of the work and leaves something in Linear for the next. This page
shows the order, and links to the reason each one behaves as it does.
</div>

![The skills in order: objectives and initiatives each quarter, then projects, issues, Triage and delivery as work comes up, then weekly and monthly reports that feed the end-of-quarter scoring.](../diagrams/skills-flow.svg)

You can start anywhere. If something breaks this afternoon, begin at `linear-triage` or
`linear-issue`. The skill asks for whatever an earlier step would have given it.

## What every skill does

Reads before it writes
:   It looks at what's already in Linear, so it works from the real issue or project.

Shows you a draft
:   A skill that writes to Linear asks first. The people named below decide.
    [Why a person decides](../agents.md#what-an-agent-may-do)

Uses Linear's fields
:   Owners, dates, priorities and labels go in fields, where Linear can filter and report on
    them. [Why not in the text](../issues/index.md#native-fields-not-prose)

Works in Claude Code or in Linear
:   The instructions are the same in both. `linear-stakeholder-deck` is the exception: it
    runs a script, so it needs Claude Code.

## Choose what matters

`linear-objectives`
:   Runs at each end of the quarter, and the team decides. It asks for three objectives, and
    scores them against the targets set at the start.
    [Why three, and why targets stretch](../team-rhythm.md#objectives-one-quarter-at-a-time)

`linear-initiative`
:   Runs for each objective, and its owner decides. It won't stop at a theme: there have to be Key
    Results. [Why Key Results come first](../hard-rules.md) ·
    [How to write them](../initiatives.md#writing-key-results)

## Shape the work and build it

`linear-project`
:   The lead decides. A new idea needs only a lead. To become `Planned` it has to name a Key Result
    and by how much it will move it, and it isn't `Completed` until that has happened.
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
:   The assignee decides. It checks the issue is ready, writes the plan, hands the work to an
    agent if you want that, and compares what comes back with what done says.
    [Why a person stays the assignee](../agents.md#who-can-hold-each-role) ·
    [Why three at a time](../agents.md#leading-a-project-with-agents)

## Say what moved

`linear-project-update`
:   Weekly, and the lead confirms it. A project can't be reported as healthier than its work.
    [Why health needs evidence](../projects.md#keep-everyone-posted)

`linear-initiative-update`
:   Monthly, and the owner confirms it. It reads the project updates underneath.
    [When each update is due](../communications.md)

`linear-team-digest`
:   Weekly, for the team's channel. It reports Key Results as well as what got done.
    [Who reads what](../communications.md)

`linear-service-level-check`
:   Weekly, for whoever is on duty. It finds BAU close to its deadline or missing one.
    [Why BAU is measured this way](../team-setup.md#service-levels)

`linear-stakeholder-deck`
:   Before a review. It turns the same figures into slides.
    [The meetings and updates it serves](../communications.md)

## Keep it all in order

These three can run at any time and aren't in the diagram.

`linear-doctor`
:   Lists whatever breaks the rules in one team or project, and fixes nothing.
    [What it checks](../hard-rules.md) · [Why it counts waiting time](../flow.md)

`linear-team-setup`
:   Reports what a team still has to switch on. [What good looks like](../team-setup.md)

`linear-guide-feedback`
:   Turns "this rule doesn't work for us" into an issue for the people who own the guide.
    [How changes are made](../raise.md)

## Which can run by themselves

The digest, the service level check and the doctor can run as Linear
[automations](../agents.md#linears-own-agents). They post a report and change nothing. The two
update skills can draft on a schedule, but the lead or owner still posts.
