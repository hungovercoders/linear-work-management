# Linear, as of now

<div class="lwm-lead" markdown>
Everything in this guide that depends on Linear's plans and newest features, last checked on
23 December 2026. When Linear ships something, this is the page to correct.
</div>

!!! warning "How this was checked"
    Against [Linear's own documentation](https://linear.app/docs) on 23 December 2026. Signals
    and Autopilot aren't in it, so those two rows still rest on press coverage of Linear's Orbit
    event on 9 December. Prices and betas change quickly, so confirm one before you rely on it.

## Released in December 2026

| What | State when checked | What it means here |
|---|---|---|
| [Workbench](https://linear.app/docs/workbench), one place to start and review work with agents | Beta. Each person switches it on | A delegated issue can be built there. [The brief](issues/index.md#the-body-is-the-prompt) is what the agent starts from |
| Linear's cloud coding agent | Every current plan, charged by use. Claude Code and Codex can run on your own computer instead, on the subscription you already pay for | The person stays the assignee and [accepts the work](agents.md) |
| [Review agent](https://linear.app/docs/review-agent) | Private repositories only, charged for each review. Linear's docs disagree on the plan: one page says Basic and up, another Business and up | A first pass before a person reviews. [Leave auto-approval off](agents.md#linears-own-agents) |
| [Automations](https://linear.app/docs/automations), a prompt on a schedule or an event | Every current plan, charged by use | Can run the doctor, the service level check and the digest from our [skills](skills/index.md), or [look at a bug first](issues/triage.md#automation-first) |
| Signals, customer feedback beside the work | Waiting list when announced | Another source for [Triage](issues/triage.md) |
| Autopilot | Announced, with no date | Nothing yet |

## What it costs { #cost }

The charges come out of [AI credits](https://linear.app/docs/ai-credits) the workspace buys in
advance, and anyone who can use the feature can spend them. Before a team turns one on, its
owner should know who pays for it. When last checked:

- A Standard review cost $0.98 and a Deep one $2.60. Deep is the default.
- An automation run usually cost $0.07 to $0.20, plus any coding it started.
- The coding agent cost whatever its model used, plus the time its cloud machine ran.

An admin can see the spend and set limits under *Settings → Usage & limits*. When the credits
run out, the agents can't start new work until someone buys more. Linear tops them up by itself
only if automatic reload is on.

The coding agent can also use your own Anthropic or OpenAI account. The provider then bills you
for the model, and Linear's credits still pay for the machine.

## What depends on your plan

| Feature | Needs | Without it |
|---|---|---|
| [SLAs](https://linear.app/docs/sla) | Business or Enterprise | Keep the deadlines by hand, and check them weekly |
| [Linear Asks](https://linear.app/docs/linear-asks) | Business or Enterprise | Raise requests in the team's Triage directly |
| Settings for each asks channel | Enterprise | Keep a channel for each team by habit |
| A team leading an initiative | Business or Enterprise | Name the team in the initiative's description |
| [Saved initiative views](https://linear.app/docs/initiatives) | Enterprise | The doctor reports an initiative with no owner |
| [Releases](https://linear.app/docs/releases) | Business (15 pipelines) or Enterprise | [Merging is Done](issues/index.md#done) |
| Smart issue linking | Business or Enterprise | Nothing changes. [We leave it off](integrations.md#smart-linking) |
| [Review guides](https://linear.app/docs/reviews) | Basic, Business or Enterprise | Keep pull requests small |
| Risk ratings by Linear | The review agent, above | Decide the order yourself |
| [Insights](https://linear.app/docs/insights) | Business or Enterprise | Use the views on the [Flow](flow.md) page |

## What the API can't do

`task team:new` sets up most of a team. It leaves three things to a person, because
Linear's API can't do them:

- Creating an SLA rule. The API can read the rules, so the doctor still checks they exist.
- Connecting a Slack asks channel.
- Making anyone but the API key's own user a team owner.

Creating an initiative is also left to a person, by choice: an initiative and its Key Results
are its owner's to decide, so the skills draft the description and the owner creates it.

## What an agent can reach { #mcp }

The skills work through [Linear's MCP server](https://linear.app/docs/mcp). When last checked it
could read and change issues, projects, initiatives, their updates, labels, views, templates and
cycles. It could read who is on Triage duty. It can't read SLA rules or some team settings, so
those checks are in `task doctor`. An older or restricted connection may offer less. A skill that needs something
it can't reach asks you for it.

For an agent that should only report, connect it to `https://mcp.linear.app/mcp/readonly`. It
can read everything and change nothing.

## What the setup script can't do

`task workspace:setup` creates the shared labels, project statuses and views. It can't set how
a view is grouped or ordered, and a view it creates belongs to the API key's user.

## When this page is out of date

The date at the top is `guide.linear_checked` in [`model.yml`](model.yml). When it is
more than 100 days old, `task doctor` reports it. Whoever [owns the guide](whats-fixed.md#keeping-the-guide-current)
reads Linear's changelog, corrects this page and moves the date.
