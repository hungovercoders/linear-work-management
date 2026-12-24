# Triage and BAU

<div class="lwm-lead" markdown>
<span class="lwm-for">For whoever is on triage duty</span>

BAU (business as usual) is the work nobody planned: an incident, a request, a reported fault.
It arrives in Triage, and your job is to decide where it goes.
</div>

??? abstract "See it as a diagram"
    ![Triage on a page: work arrives from Slack, integrations and customers, whoever is on duty decides, and there are five outcomes.](../diagrams/triage-outcomes.svg)

## Why BAU exists

Every team keeps a few promises for as long as it exists, and BAU is the work of keeping
them. We call each promise a service level. Where Linear can time one, its timer is an
[SLA](https://linear.app/docs/sla): one for incidents, another for vulnerabilities, another
for support. Judge an item in Triage by asking
which SLA applies to it. [Set up a team](../team-setup.md#service-levels) shows the rules to
create.

## Your job on duty

[Triage](https://linear.app/docs/triage) is Linear's inbox for each team. New issues from Slack,
integrations and customers arrive there before they join the team's work.

One named person owns it at a time. You decide what happens to each item. You don't have to do
the work yourself.

The [`linear-triage`](../skills/index.md) skill will go through the inbox with you. An agent can
prepare each item, and [look into a bug before you get to it](#automation-first), but
[the decision stays yours](../agents.md).

## How work arrives

Most of it comes from Slack. Each team has an asks channel, and anything raised there with
[Linear Asks](https://linear.app/docs/linear-asks-slack) becomes an issue in that team's Triage.

To raise a request, a colleague can:

- post in the team's asks channel and react with 🎫
- type `/asks` and pick a template
- mention `@Linear Asks` in a message

They don't need a Linear account. Linear replies in the Slack thread with a link to the issue,
and comments stay in step on both sides, so you can ask a question from Linear and they answer
in Slack.

Integrations, [customer requests](https://linear.app/docs/customer-requests) and the API also feed
Triage, and anyone can move a stray issue there by hand. Another team's project can ask for
your help the same way: its issue arrives in your Triage already in their project, and you
accept it there. Linear is adding a way to pull customer
feedback in beside the work ([Linear, as of now](../linear-now.md)). Treat what it finds like any
other arrival: it goes through Triage, and someone decides.

## Five things you can do with an item

<div class="lwm-node is-red"><b>Something arrives in Triage</b><span>From Slack, an integration or a customer.</span></div>
<div class="lwm-arrow"><small>whoever is on duty decides</small>↓</div>
<div class="lwm-cards">
  <div class="lwm-card is-slate"><span class="lwm-kicker">Accept</span><b>Into a project</b><span>A project already owns what this touches. Add it to the project with a <code>type/*</code> label.</span></div>
  <div class="lwm-card is-red"><span class="lwm-kicker">Accept</span><b>As BAU</b><span>It stands alone. Keep one <code>bau/*</code> label and no project.</span></div>
  <div class="lwm-card is-quiet"><span class="lwm-kicker">Move to team</span><b>Redirect</b><span>It belongs to another team.</span></div>
  <div class="lwm-card is-quiet"><span class="lwm-kicker">Merge or mark duplicate</span><b>Merge</b><span>Another issue already covers it.</span></div>
  <div class="lwm-card is-quiet"><span class="lwm-kicker">Decline</span><b>Decline</b><span>We won't do it. Give a reason.</span></div>
</div>

The small label on each card is the button to press in Linear. "Leave it there" isn't an
option.

Work accepted as BAU joins the team's normal [states](index.md#the-shared-lifecycle) alongside
everything else. It isn't a lesser queue.

## Let an automation look at bugs first { #automation-first }

Linear's [automations](https://linear.app/docs/automations) can start on a bug as soon as it
arrives. It reads the code, comments with the likely cause and opens a draft pull request, so
you have evidence when you decide. The issue stays in Triage until then. A draft doesn't mean
the work is accepted: you can still decline the issue and close the draft.

??? note "Before you switch one on"
    - Tell it not to change the issue's status, priority, labels or assignee.
    - Try it on one bug. A linked pull request may move the issue out of Triage, which counts
      as accepting it. If it does, let the automation comment but not open pull requests.
    - Let it only read the code at first. Give it write access once its comments prove useful.
    - Take care with reports from outside the company. The agent reads whatever they say, and
      a report could be written to mislead it. Linear asks you to allow each outside source, so
      allow only the ones you need.
    - Check [what each run costs](../linear-now.md#cost).

## The `bau/*` labels

BAU work gets exactly one, and no `type/*` label. If the issue is about a product, add its
[`product/*` label](../teams.md#products) too, so you can see which products cause the most work.

`incident`
:   Something is down or degraded and needs a response now.

`vulnerability`
:   A security weakness. Its severity sets the deadline.

`defect`
:   A fault someone reported.

`query`
:   A one-off data question.

`compliance`
:   A regulatory or policy obligation.

`support`
:   A user or customer request.

`toil`
:   Recurring manual work worth recording.

## How fast { #two-clocks }

There are two times to keep. The decision time is how soon you decide where an item goes.
The fix deadline is how soon the work is done, and Linear's SLA measures it.

| Decision time for | Within |
|---|---|
| `incident` | Immediately |
| `vulnerability`, `support` | 1 working day |
| Everything else | 2 working days |

`task doctor` reports anything still in Triage past its time. It counts working days from when
the issue arrived, reports an incident after an hour, and leaves out what you have snoozed.

Every team fixes vulnerabilities to the same deadline: Urgent within 7 days, High within 30
and Medium within 90. A Low has none. Incidents and support requests have
whatever fix deadline your team has promised.

Set a priority as you decide. It orders the work and can drive the deadline.

!!! tip "When the same thing keeps arriving"
    If one kind of BAU work comes back every cycle, or one product keeps causing it, propose a [project](../projects.md) for it
    in the usual way. There's no shortcut that turns it into one.

??? note "Turning Triage on"
    Enable it under **Team settings → Triage**, and use **Triage responsibility** to put a named
    person on duty and rotate them.

    Integrations such as Sentry, GitHub, Zendesk and Intercom create issues straight into
    Triage. [Integrations](../integrations.md#linear-asks) covers setting up the asks channels.

    [Triage Intelligence](https://linear.app/docs/triage-intelligence) will suggest a label, a
    duplicate or an assignee. Treat it as a first guess.

??? note "Setting the deadlines up in Linear"
    Linear's SLAs measure time to completion, so they cover the fix deadline. Add the rules
    under *Settings → Issues → SLAs*: one for each kind of BAU, filtered by its `bau/*` label
    and, for vulnerabilities, by priority. [Set up a team](../team-setup.md#service-levels) lists
    them. Use business days for the durations, and [put them above
    Linear's own rules](../team-setup.md#rule-order), or a Medium vulnerability loses its SLA.

    A few things to know. Only the first matching rule applies. Rules apply to new or updated
    issues, and never to older ones. An issue can't have both an SLA and a due date. Each issue
    shows its SLA as low, medium or high risk, then breached, and Linear records it as achieved
    or failed when the issue closes.

    There's no SLA for "decide within a day", because nothing is completed at that point. That
    one relies on the rota, on showing time in status on the Triage state, and on the doctor.

    If you'd rather not depend on rules, the `linear-triage` skill sets the SLA on
    the issue by hand. A rule that removes SLAs can still take it off when the issue is next
    edited.

??? note "Why `defect` and `query`, when project work has `bug` and `analysis`?"
    Linear label names must be unique across the workspace. The `type/*` group already uses
    `bug` and `analysis`, so the BAU equivalents needed different names.

??? note "Writing up a BAU issue yourself"
    Most arrive without your help. When you do need to write one, the
    [`linear-issue`](../skills/index.md) skill sets the single `bau/*` label, adds the product
    if there is one, and writes the description. By hand, create it in the
    [team's view]({{ linear }}/team/{{ team }}/all) with one `bau/*` label and no
    project, using `template-bug` for a defect, `template-analysis` for a query and
    `template-action` for anything else.
