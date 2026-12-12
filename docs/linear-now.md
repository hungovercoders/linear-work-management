# Linear, as of now

<div class="lwm-lead" markdown>
What in this guide depends on Linear's plans and newest features. Last checked on
12 December 2026. The rest of the guide is written to outlast a Linear release, and this page
is the part that won't.
</div>

!!! warning "How this was checked"
    The section on new releases comes from press coverage of Linear's Orbit event on
    9 December 2026. Linear's own site couldn't be reached when it was written. Confirm a
    detail on [Linear's changelog](https://linear.app/changelog) before you rely on it.

## Released in December 2026

| What | State when checked | What it means here |
|---|---|---|
| Workbench, a cloud workspace for coding agents | Beta, switched on by choice | A delegated issue can be built there. [The brief](issues/index.md#the-body-is-the-prompt) is what the agent starts from |
| Linear Code, Linear's coding agent | Beta. Other agents can be connected | The person stays the assignee and [accepts the work](agents.md) |
| Review agent | Beta, paid plans, charged for each review | A first pass before a person reviews |
| Automations, a prompt on a schedule | Available, charged by use | Can run the doctor, the service level check and the digest from our [skills](skills/index.md) |
| Signals, customer feedback beside the work | Waiting list | Another source for [Triage](issues/triage.md) |
| Autopilot | Announced, with no date | Nothing yet |

Cloud agents and automations moved to charging by use on 10 December 2026. Before a team
turns one on, its owner should know who sees the bill.

## What depends on your plan

| Feature | Needs | Without it |
|---|---|---|
| [SLAs](https://linear.app/docs/sla) | Business or Enterprise | The `linear-triage` skill sets the deadline on each issue |
| [Linear Asks](https://linear.app/docs/linear-asks-slack) | Business or Enterprise | Raise requests in the team's Triage directly |
| Settings for each asks channel | Enterprise | A channel for each team as a habit |
| A team leading an initiative | Business or Enterprise | Name the team in the initiative's description |
| [Insights](https://linear.app/docs/insights) | Business or Enterprise | Use the views on the [Flow](flow.md) page |

## What the API can't do

`task team:new` sets up most of a team. Three things it leaves to a person, because Linear's
API has no way to do them:

- Creating an SLA rule. The API can read the rules, so the doctor still checks they exist.
- Connecting a Slack asks channel.
- Making anyone but the API key's own user a team owner.

## When this page is out of date

The date at the top is `guide.linear_checked` in [`model.yml`](model.yml). When it is
more than 100 days old, `task doctor` reports it. Whoever [owns the guide](whats-fixed.md#keeping-the-guide-current)
reads Linear's changelog, corrects this page and moves the date.
