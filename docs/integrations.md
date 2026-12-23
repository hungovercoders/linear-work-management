# Integrations

<div class="lwm-lead" markdown>
<span class="lwm-for">For whoever switches Linear on, and for team owners</span>

GitHub moves issues along as code ships. Slack carries updates out and brings requests in. Both are
set up once in [Linear settings]({{ linear }}/settings/integrations).
</div>

??? abstract "See it as a diagram"
    ![GitHub to Linear: pushing, opening a pull request and merging each move the issue along.](diagrams/github-flow.svg)

## GitHub

The [GitHub integration](https://linear.app/docs/github-integration) is connected to the
[{{ org }}](https://github.com/{{ org }}) organisation. For code
work, you never need to move an issue by hand.

1. Copy the branch name from the issue (`Cmd/Ctrl` `Shift` `.`) and create your branch with it.
2. Push, open a pull request and merge as usual.

<ol class="lwm-flow">
  <li><b>Push the branch</b>Issue moves to In Progress</li>
  <li><b>Open a pull request</b>Issue moves to In Review</li>
  <li class="is-done"><b>Merge</b>Issue moves to Done</li>
</ol>

If you didn't start from the issue's branch name, write *Fixes {{ team }}-123* in the pull request
description. That links the issue and closes it on merge.

### If merging doesn't ship it { #releases }

In a mobile app or a monthly release, code can be merged weeks before anyone gets it. Linear's
[releases](https://linear.app/docs/releases) (Business and Enterprise plans) connect to your
build and record which issues shipped in each one. To make Done wait for the release:

1. Add a `Merged` state to your team, of Linear's Started type, after In Review.
2. Change the team's pull request automation so that merging moves an issue to `Merged`.
3. Set up a release pipeline, and have a completed release move its issues to Done.

`Merged` is your team's own state, so the shared ones don't change. A parent issue then closes
when its last sub-issue is released.

### Leave smart issue linking off { #smart-linking }

On the same plans, Linear can link a merged pull request to the issue it seems to match, or
create an issue if it finds none. An issue made that way records work nobody agreed to, and it
may break [rule 3](hard-rules.md). With the setting off, Linear still suggests a match and a
person decides. If you turn it on, watch the
[Unclassified issues]({{ view: Unclassified issues }}) view.

## Slack

[Slack](https://linear.app/docs/slack) does two jobs: it carries updates out, and it brings requests
in.

### Updates going out

`#initiative-updates`
:   Monthly initiative updates. Connect the channel on each initiative.

`#project-updates`
:   Weekly project updates. Connect the channel on each project.

`#announcements`
:   Launches and incidents, posted by whoever ships or responds.

Channels get updates only, so nobody is pinged for every state change. When a decision is
made in a Slack thread, write it on the issue. Slack is for talking and Linear is the record.

### Requests coming in { #linear-asks }

[Linear Asks](https://linear.app/docs/linear-asks-slack) turns a Slack message into an issue. Each
team has its own asks channel, connected to that team's [Triage](issues/triage.md). Whoever is on
duty picks requests up from there.

Colleagues raise a request by reacting to a message with 🎫, typing `/asks`, or mentioning
`@Linear Asks`. They don't need a Linear account, and replies stay in step between the Slack
thread and the issue.

To connect a team's channel:

1. In Linear, open **Settings → Features → Asks**.
2. Add the team's Slack channel and link it to the team.
3. Turn on the templates you want people to choose from, one for each kind of BAU. Each
   template sets the `bau/*` label and priority, which is what
   [starts the SLA](team-setup.md#service-levels).
4. In Slack, run `/invite @Linear Asks` in that channel.

??? note "What depends on the Linear plan"
    Asks is on the Business and Enterprise plans. Linear's docs list per-channel settings,
    private channels and creating an Ask from every new message as Enterprise features. On
    Business, people can still raise an Ask from any public channel and choose the team's
    template, so a channel per team works as a habit even where Linear doesn't enforce it.

