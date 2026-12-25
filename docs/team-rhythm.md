# Run a team

<div class="lwm-lead" markdown>
<span class="lwm-for">For team owners and their teams</span>

This is a starting point for running a team quarter by quarter: who is in it, how it chooses
objectives and what it does each week. Treat it as a first draft. Run a retrospective on it
like anything else, and change what doesn't work. To create the team in Linear, start with
[Set up a team](team-setup.md).
</div>

??? abstract "See it as a diagram"
    ![A team's rhythm: set objectives at the start of the quarter, run repeated cycles, then score and reflect at the end.](diagrams/team-rhythm.svg)

## A small squad where everyone leads something { #squads }

Four to six people is the size to aim for.

Keep it small because each person is directing several agents, each working on something
different, and one person can only keep track of so much. A bigger team multiplies that past
what anyone can follow, and people stop knowing what their teammates' agents are doing.

Have at least four so that there is cover. When someone is on holiday or off sick, there is
still a person who knows the project, can take Triage duty and can review the work.

Past six, split the team, and give each half its own Triage and cycles.

Everyone leads a project
:   Each member leads at least one [project](projects.md): they shape it, build it and post
    its weekly update. Most of the building can be [delegated to agents](agents.md#leading-a-project-with-agents),
    so one person can run a whole project.

One name, and the team's work
:   [Rule 4](hard-rules.md) puts one name on each project so there is someone to ask. The
    objectives still belong to the team, and every member's job is to help the team reach
    them.

Duties move round
:   Triage duty, the weekly service level check and running the retrospective change hands
    each cycle. Nobody becomes the only person who knows how.

Everyone reviews
:   Agents do more of the building now, so review is where the team's judgement counts.
    Review each other's work, including work an agent did for someone else.

Objectives are chosen together
:   Use the same three steps for each decision in the quarterly sessions. Everyone writes
    their answer alone or in twos, for five to fifteen minutes. Each group reads theirs out.
    Then the team agrees one list. That way the first person to speak doesn't decide.

## Objectives, one quarter at a time

An objective is an [initiative]({{ linear }}/initiatives), and its Key Results measure it. A project is a hypothesis about
how to move a Key Result, and its issues are the work that tests it.

Pick three objectives. With more than three, none gets enough attention.

One member owns each objective by name ([rule 4](hard-rules.md)), and the team is its lead
team.

Give each one three Key Results, and never more than five. Write most of them as
[measured](initiatives.md#writing-key-results) Key Results, with a number, so partial success
still counts. Getting to 70% of a stretching target usually beats hitting an easy one. Aim for
targets the team is 70 to 80% likely to reach. Where something has to happen whatever else does, write it
as a committed Key Result. That one is a must-have.

Then use the objectives for every decision about priority. A request that serves none of them is a
fair "no", and because other teams can see your objectives, they can see why.

The team measures BAU separately, against
[service levels that stay the same every quarter](team-setup.md#service-levels).

## The rhythm

| When | What | For how long |
|---|---|---|
| Start of the quarter | Scene setting: the company's strategy, the team's mission and tenets | Up to a day |
| | Choose objectives and Key Results. Sleep on them before confirming | Up to two days |
| | Impact planning: turn the best hypotheses into projects and first issues | Up to two days |
| Every [cycle]({{ linear }}/team/{{ team }}/cycles) | Plan it around one goal that names the Key Result it serves | Up to 90 minutes |
| | Review what moved, then a retrospective | Up to an hour, then up to 90 minutes |
| Every week | Refinement: move issues through [Backlog, Planning and Todo](issues/index.md#backlog-planning-todo-commitment-then-readiness) | Up to two hours |
| | Service level check: SLAs at risk or breached, plus errors, vulnerabilities and ageing software | Up to an hour |
| Every day | Stand-up. Walk [the cycle's board]({{ linear }}/team/{{ team }}/cycle/active) from right to left, so the talk is about finishing work | 15 minutes |
| End of the quarter | Score the Key Results, hold a retrospective, and celebrate | Up to four hours |

The times are upper limits, and they suit a fortnightly cycle. On the default weekly cycle, plan
in half an hour, review in half an hour, and hold the retrospective every second cycle. That
keeps the week's meetings to about four hours.

Linear supports each of these. The cycle review feeds the weekly
[project update](communications.md). The service level check uses the
[SLA health and drift views](dashboards.md). Refinement uses the [Flow](flow.md) views.

Two [skills](skills/index.md) help here. `linear-objectives` helps choose the quarter's
objectives and score them at the end, and `linear-service-level-check` runs the weekly check.

## What to avoid

A second way of prioritising
:   If objectives decide some things and a separate list decides others, the team is back to
    arguing in every planning session.

One person leading everything
:   If the team owner leads every project, the rest of the team is waiting to be told what to
    do. Spread the projects out.

Key Results tied to anyone's pay
:   People start gaming the number and lose sight of the shared goal. Reward what someone did for
    their own skills, their team and other teams.

Objectives nobody sees
:   If they only appear at the quarterly review, they won't steer the daily work.

Refining requests that serve no objective
:   Look at every unplanned request in refinement. If it serves no objective, decline it.

??? note "If this is new to the team"
    Start with monthly objectives. You'll find out sooner whether they're working, and you can
    change course before committing to a full quarter.

??? note "Choosing objectives: eight things to look at"
    Go through these with real numbers in front of you. If you find you're guessing, make
    getting the numbers your first objective.

    Precision
    :   Can we tell which of the others needs attention? Do we have the data?

    Performance
    :   How well are our products doing? Conversion, satisfaction, coverage.

    Deliverability
    :   How fast can we ship a change? Lead time, deploys a day, rollbacks.

    Cost
    :   What are we spending on cloud and contracts?

    Reliability
    :   Uptime, and how many alerts we get.

    Risk
    :   Critical vulnerabilities and compliance events.

    Developer experience
    :   Is the team happy building here? Complexity, skills coverage.

    Integration
    :   How easily can other teams use what we produce?

??? note "Where this comes from"
    The cadence, the weekly service level check and the eight things to look at come from
    [Integrating OKR Cycles into the Agile Framework](https://hungovercoders.com/blog/2024-02-24-okr-agile-cycles/),
    adapted to how this guide uses Linear. The post calls BAU "objective zero" and the weekly check
    "zero tolerance". Here BAU stays outside the objectives, because its service levels never
    expire. A team leading an initiative needs Linear's Business
    or Enterprise plan. On other plans, name the team in the initiative's description.
