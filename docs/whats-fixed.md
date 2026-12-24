# What's fixed and what's yours

<div class="lwm-lead" markdown>
<span class="lwm-for">For everyone</span>

A few things in this guide have to be the same for every team. Most of the rest is a starting
point, and some is only an illustration. This page says which is which.
</div>

## Three kinds of statement

<div class="lwm-cards">
  <div class="lwm-card is-red"><span class="lwm-kicker">Fixed</span><b>The same for everyone</b><span>Cross-team views, the doctor and the agents all depend on it. Changing it means changing this guide.</span></div>
  <div class="lwm-card is-amber"><span class="lwm-kicker">Default</span><b>Where you start</b><span>What we recommend and what the template team sets up. Change it when you have a reason, and write the reason down.</span></div>
  <div class="lwm-card is-quiet"><span class="lwm-kicker">Example</span><b>An illustration</b><span>Names and numbers that show how it looks. Use your own.</span></div>
</div>

## Fixed

The five rules
:   [All five](hard-rules.md). If a rule and a shortcut disagree, the rule wins.

The shared states and labels
:   You can [add your own](teams.md#own-labels). You can't rename or remove [a shared one](teams.md).

One accountable person, never an agent
:   Every initiative, project and issue answers to [a named person](agents.md).

The update schedule
:   [Weekly for projects, monthly for initiatives](communications.md), so everyone knows
    when to expect one.

The triage decision times
:   [How soon an item in Triage gets a decision](issues/triage.md#two-clocks), so anyone
    raising work knows what to expect from any team.

## Default

The template team's settings
:   Triage, cycles and the rest of [what a new team starts with](team-setup.md#the-template-team).

Cycle length
:   [Cycles]({{ linear }}/team/{{ team }}/cycles) run weekly to begin with. Fortnightly if a week is too short to finish anything.

Team size
:   [Four to six people](team-rhythm.md#squads): few enough to follow each other's work, enough
    to cover for each other.

Parent issues with sub-issues
:   [A sub-issue for each release](issues/index.md#parents-and-sub-issues). A one-release task
    doesn't need them.

Fix deadlines
:   The vulnerability deadlines are ours. Incident and support promises are
    [each team's to set](team-setup.md#service-levels).

A product label on BAU issues
:   Set when the issue is [about a product](teams.md#products).

The quarterly rhythm
:   [Objectives each quarter](team-rhythm.md#the-rhythm). A team new to this can start monthly.

The doctor's thresholds
:   How long is [too long in a state](flow.md), and how many issues to have out with agents.

To change a default for your team, change it and write down why. Settings the doctor checks go under
`team.differences` in [`model.yml`](model.yml). Anything else goes in your team's own notes.

## Example

The worked example
:   The [chain from initiative to issue](examples.md), with its product and the names on the cards.

Channel names
:   `#project-updates` and the others. What matters is one channel for each audience.

The eight things to look at
:   A list to prompt you when [choosing objectives](team-rhythm.md#objectives-one-quarter-at-a-time). Use the ones that fit your
    products.

## Keeping the guide current

The guide has an owner, named under `guide` in [`model.yml`](model.yml). They review it each
quarter, in the same retrospective that scores the objectives, and anyone can [raise a change](raise.md)
or open a pull request. [What changed](changelog.md) lists each version. [Further reading](further-reading.md) lists the books behind its choices.

Linear changes faster than that. So one page, [Linear, as of now](linear-now.md), holds
everything that depends on Linear's plans and newest features, with the date it was last
checked. The doctor reports it when that date is more than 100 days old.

The rest of the guide describes how we work, so a Linear release shouldn't change it. If one
makes a default pointless, change the default.
