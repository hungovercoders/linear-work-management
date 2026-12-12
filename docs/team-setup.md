# Set up a team

<div class="lwm-lead" markdown>
<span class="lwm-for">For team owners</span>

One command sets a team up in Linear to the recommended standard, and a short list covers what
is left to do by hand. Once the team exists, [Run a team](team-rhythm.md) covers how it works
quarter by quarter.
</div>

??? abstract "See it as a diagram"
    ![Setting a team up: one command copies the template team and applies the settings, you finish five steps by hand, and the doctor keeps checking.](diagrams/team-setup.svg)

## What every team should have

<div class="lwm-need" markdown>

- A mission that rarely changes, and a few tenets for how the team works
- Three objectives a quarter, each with three Key Results
- An SLA and an issue template in Linear for each kind of BAU it handles
- [Triage](issues/triage.md) switched on, one person on duty, and an asks channel in Slack
- [Cycles](https://linear.app/docs/use-cycles) at a steady length
- Its objectives somewhere every member sees them daily

</div>

## Set it up in Linear

One command creates a team to this standard. Run it without `--apply` first, and it tells
you what it would do.

```bash
task team:new -- --name Payments --key PAY --duty sam@example.com --apply
```

The new team copies its settings from the [template team](#the-template-team), and then gets:

<div class="lwm-need" markdown>

- Triage on, with a priority required before an issue leaves it
- The person you named on Triage duty
- Cycles on, a week long to start with
- Parent issues that close when their last sub-issue is done
- The [shared issue states](teams.md#issue-states)
- An issue template for each kind of BAU, setting its `bau/*` label and priority

</div>

Linear's API can't do the rest, so the command lists these for you to finish by hand:

1. Add the members, and give each person one home team.
2. [Connect the team's asks channel](integrations.md#linear-asks) and switch the templates on
   in it.
3. Check an [SLA rule](#service-levels) covers each kind of BAU the team handles.
4. Create one [initiative](initiatives.md) for each [objective](team-rhythm.md#objectives-one-quarter-at-a-time), with your team as its lead team.
5. Add the team's initiatives and current cycle to everyone's sidebar favourites, and keep the
   cycle views open to other teams.

For a team that already exists, `task team:align -- PAY --apply` makes the same changes and
leaves everything else alone.

### The template team { #the-template-team }

A team called Template team (`TPL`) holds the recommended settings, and new teams copy it. It
is a working team too: it [owns this guide](raise.md#who-owns-it) and works to it, so the
settings are in use every week. Add nothing to it that other teams shouldn't get. If you create a team by hand, pick it under *Copy settings from* and you get
most of the same result. Its settings are listed under `team` in [`model.yml`](model.yml), and
`task team:template -- --apply` creates or repairs it.

### Staying set up

`task doctor` checks every team against the template each time it runs. `task team:check` runs
that check alone.

The settings are a default, so a team can choose differently. If yours runs without cycles,
say so under `team.differences` in `model.yml`, with the reason. The doctor then stops
reporting it, and the choice is on record.

The `linear-team-setup` [skill](skills/index.md) talks an owner through what is still
missing. The [adoption checklist](setup.md) has the same steps as a list to tick off, and
adds what the whole workspace needs once.

## BAU, measured with Linear's SLAs { #service-levels }

Objectives change every quarter, but service levels stay. Every team has a few promises it keeps
for as long as it exists, and BAU is the work of keeping them.

Linear has [SLAs](https://linear.app/docs/sla) built in, so use them. An SLA rule puts a
deadline on every issue that matches it, and you can match on team, label and priority. Give
each kind of BAU the team handles its own rule:

| Rule, in this order | Matches | SLA |
|---|---|---|
| Incident | `bau/incident` | Your promise for restoring service |
| Critical vulnerability | `bau/vulnerability`, Urgent | 7 days |
| High vulnerability | `bau/vulnerability`, High | 30 days |
| Medium vulnerability | `bau/vulnerability`, Medium | 90 days |
| Support | `bau/support` | Your promise to the customer |

Only the first rule that matches an issue applies, so put the most urgent at the top. Add a
rule for any other kind where you've made a promise.

An SLA only starts if the issue has the right label and priority, and people forget labels.
So make an [issue template](https://linear.app/docs/issue-templates) for each kind of BAU. The
template sets the `bau/*` label and a default priority, and gives the description its
headings. Offer the same templates in the team's asks channel, and a request raised from Slack
arrives already labelled, with its SLA running.

| Template | Sets | Description from |
|---|---|---|
| Incident | `bau/incident`, Urgent | `template-action` |
| Vulnerability | `bau/vulnerability`, priority by severity | `template-action` |
| Defect | `bau/defect` | `template-bug` |
| Query | `bau/query` | `template-analysis` |
| Support | `bau/support` | `template-action` |

The description templates are in the
[`linear-issue` folder]({{ repo }}/tree/main/skills/linear-issue).

From then on Linear does the measuring:

- Each issue shows its SLA and how close it is: low, medium or high risk, then breached.
- Linear warns subscribers and the team's Slack channel a day before a breach.
- When the issue closes, Linear records the SLA as achieved or failed.
- The [SLA health view](dashboards.md) lists what's open. [Insights](https://linear.app/docs/insights)
  shows the share achieved for each kind of BAU.

That share is how you measure BAU. "We achieved 96% of our vulnerability SLAs this quarter" is
a number a team can report and improve every quarter.

It's also how you size the work. An item in Triage matters because an SLA applies to it. One
that no SLA covers can wait, or be declined.

Some service levels sit outside Linear, such as 99.95% uptime, or nothing running within three
months of its end of life. Measure those in your monitoring tools, check them [weekly](team-rhythm.md#the-rhythm), and raise
a BAU issue whenever one slips. The SLA then applies to that issue.

BAU comes before the objectives, and it should be the smaller share of the team's time. If the
share of SLAs achieved keeps falling, or BAU starts taking most of the week, don't absorb that
quietly. Use it as evidence, and make fixing the cause one of next quarter's objectives, with a
project to do it.

