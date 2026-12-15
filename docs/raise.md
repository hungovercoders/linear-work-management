# Raise something

<div class="lwm-lead" markdown>
<span class="lwm-for">For anyone who uses this guide</span>

The ways of working are never finished. If a rule is wrong, a page is out of date, a skill
misbehaves or your team has found a better way, say so. One team owns the guide, and it treats
what you raise like any other work: it arrives in Triage, someone decides, and the change ships.
</div>

??? abstract "See it as a diagram"
    ![Raising something about the guide: from Slack, GitHub, a page's footer or Claude it lands in the owning team's Triage, becomes a fault, a question or a change of practice, and ships as a pull request and a changelog entry.](diagrams/raise.svg)

## Four ways in { #ways-in }

In Slack
:   Post in the asks channel of the team that owns the guide, and react with 🎫. You don't need
    a Linear account.

On GitHub
:   Use one of the three forms:
    [something is wrong]({{ repo }}/issues/new?template=1-wrong.yml),
    [we work differently now]({{ repo }}/issues/new?template=2-practice.yml) or
    [a skill or script misbehaved]({{ repo }}/issues/new?template=3-tool.yml).
    For a question, start a [discussion]({{ repo }}/discussions).

From the page
:   Every page of this guide ends with a link that raises an issue about that page.

From Claude
:   Say what's wrong, and the `linear-guide-feedback` [skill](skills/index.md) finds the
    sentence, drafts the issue and raises it once you agree.

## Who owns it { #who-owns-it }

The Template team (`TPL`) owns the ways of working. It is also the team every new team
[copies its settings from](team-setup.md#the-template-team), and it works to this guide like
any other team: it has [Triage]({{ linear }}/team/TPL/triage), someone on duty, cycles and
service levels. This repository is linked to that team and no other, so an issue raised on
GitHub arrives in the same Triage as one raised in Slack.

## What it becomes { #what-it-becomes }

| You say | It becomes | Then |
|---|---|---|
| The guide, a skill or a script is wrong | A `bau/defect` in Triage | Decided within two working days, then fixed in priority order |
| I can't tell what the guide wants | A `bau/query` in Triage | Answered, and the page made clearer if others would ask too |
| We work differently now | An issue in the project that keeps the guide current | Discussed, tried, then written in |

These are the [standard kinds](issues/triage.md). The owning team uses no labels or templates
of its own, because new teams would inherit them.

## How a change ships { #how-a-change-ships }

1. Whoever is on Triage duty accepts it, asks a question or declines it with a reason.
2. The change is a pull request against this repository. Anyone can open one.
3. A fact changes in [`model.yml`](model.yml) first, and the checks name every page and skill
   that still states the old value.
4. The guide's owner merges it. [What changed](changelog.md) gets a line, and the version
   moves if a rule, a default or a skill's behaviour changed.

## Who decides { #who-decides }

A default
:   The guide's owner, named under `guide` in `model.yml`. A team that wants to differ doesn't
    need to wait: it [records its difference](team-setup.md#staying-set-up) and carries on.

One of the five rules
:   The team owners together, in the quarterly review. A rule rarely changes, and everyone
    affected hears first.

An example
:   Whoever spots a better one.

[What's fixed and what's yours](whats-fixed.md) says which statements are which.

## The quarterly review { #quarterly-review }

Each quarter the owner goes through the open issues about the guide with the team owners,
then moves `guide.practices_reviewed` in `model.yml`. The doctor reports the guide when that
date is more than 100 days old.

??? note "If you run your own copy"
    Raise it here when the shared guide is wrong for everyone. Raise it in your own repository
    when the change is your organisation's choice. [Adopt this guide](adopt.md) explains how
    to pull later improvements into your copy.
