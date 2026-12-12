---
title: Start here
hide:
  - navigation
  - toc
---

<div class="lwm-hero" markdown>

# How we use Linear

Every task connects to a project, and every project to an outcome someone cares about, so
anyone can see why they're doing what they're doing. Five minutes here is enough to get going.

[See a real example](examples.md){ .md-button .md-button--primary }
[The five rules](hard-rules.md){ .md-button }
[New to Linear?](linear-101.md){ .md-button }

</div>

??? abstract "See it as a diagram"
    ![The operating model: planned work runs from initiative to project to issue, and BAU work arrives through Triage.](diagrams/model.svg)

## Three levels of planned work, plus BAU

Planned work sits on three levels. Each one answers "why?" for the level below it.

<div class="lwm-levels" markdown="block">
<div class="lwm-level" markdown="span">[Initiative](initiatives.md){ .lwm-name }<span>An outcome we want, and how we'll measure it.<small>Effortless rescue-dog adoption</small></span></div>
<div class="lwm-level" markdown="span">[Project](projects.md){ .lwm-name }<span>A piece of work that moves one of those measures.<small>Onboard the 12 Welsh rescues</small></span></div>
<div class="lwm-level" markdown="span">[Issue](issues/index.md){ .lwm-name }<span>One task someone can pick up and finish.<small>Show a rescue's dogs on the search page</small></span></div>
<div class="lwm-level is-bau" markdown="span">[BAU](issues/triage.md){ .lwm-name }<span>Things break and people ask for help. This business-as-usual work arrives through Triage and gets a <code>bau/*</code> label, with no project needed.<small>A rescue emails: "you're still showing a dog we rehomed"</small></span></div>
</div>

## Where teams fit

An initiative or a project can have a lead team and still take work from other teams. An issue
is different: it belongs to exactly one team. [How teams work](how-teams-work.md)

## The five rules

If a rule and a shortcut disagree, the rule wins.

<div class="lwm-rules">
  <div class="lwm-rule"><div><b>Every initiative says how it will be measured.</b><span>Write its Key Results before any project goes under it.</span></div></div>
  <div class="lwm-rule"><div><b>Every project says which Key Result it moves, and by how much.</b><span>This applies once the project is planned. Ideas can wait.</span></div></div>
  <div class="lwm-rule"><div><b>Every issue is in a project or has one <code>bau/*</code> label.</b><span>It must be one or the other. An issue with neither gets lost.</span></div></div>
  <div class="lwm-rule"><div><b>One named person owns each initiative and each project.</b><span>It has to be a person. Teams and pairs don't count.</span></div></div>
  <div class="lwm-rule"><div><b>Initiatives and projects have dates once they're planned.</b><span>Without dates, nothing can be put in order.</span></div></div>
</div>

[Why these five](hard-rules.md) · [What's fixed and what's yours](whats-fixed.md)

## Find your page

<div class="lwm-cards is-three" markdown="block">

[<span class="lwm-kicker">Leadership</span><b>Initiatives</b><span>You own an outcome and how it's measured.</span>](initiatives.md){ .lwm-card .is-slate }

[<span class="lwm-kicker">Delivery leads</span><b>Projects</b><span>You own a piece of work: what, how and when.</span>](projects.md){ .lwm-card .is-slate }

[<span class="lwm-kicker">Delivery teams</span><b>Project work</b><span>You pick up issues and finish them.</span>](issues/project-work.md){ .lwm-card .is-slate }

[<span class="lwm-kicker">On triage duty</span><b>Triage and BAU</b><span>You decide what happens to whatever arrives.</span>](issues/triage.md){ .lwm-card .is-red }

[<span class="lwm-kicker">Team owners</span><b>Set up a team</b><span>You're creating a team, or bringing one into line.</span>](team-setup.md){ .lwm-card .is-amber }

[<span class="lwm-kicker">Anyone with agents</span><b>Working with agents</b><span>You hand work to agents and answer for the result.</span>](agents.md){ .lwm-card .is-green }

</div>

Once a team is going, [Run a team](team-rhythm.md) covers its week and its quarter, and
[Flow](flow.md) shows where work is waiting.

## What to create

An outcome we want by a date
:   An [initiative](initiatives.md).

Work that moves one of its measures
:   A [project](projects.md) under that initiative.

One task within that work
:   An [issue](issues/project-work.md) in the project.

A task with more than one release in it
:   A parent issue, with [a sub-issue for each release](issues/index.md#parents-and-sub-issues).

Something broke, or someone asked
:   An issue through [Triage](issues/triage.md). Colleagues can raise one from Slack by posting
    in your team's asks channel.

An idea you want to explore
:   A project in `Idea`. It needs a lead and a line on what you're exploring. This is the easiest
    way to start anything.

In Linear: [your inbox](https://linear.app/happydevs/inbox) · [My Issues](https://linear.app/happydevs/my-issues/assigned) ·
[initiatives](https://linear.app/happydevs/initiatives) · [projects](https://linear.app/happydevs/projects/all)

## Let the skills do the routine parts

You don't have to remember the templates. Ask Claude to "draft an initiative", "write up this
bug" or "work through Triage with me", and a [skill](skills/index.md) does it to this standard.

[Further reading](further-reading.md) lists the books behind these choices, in the order to
read them.
