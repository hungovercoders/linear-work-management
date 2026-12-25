# Skills — conventions

The AI-ready skills that create and maintain Linear work to the
[Ways of Working](https://hungovercoders.github.io/linear-work-management/) operating model. They ship as a
Claude Code plugin and are the executable half of the guide, and every skill has a human-readable
companion page in the docs.

Each skill lives in `skills/<name>/` and follows the conventions below. New skills conform to
these. Skill prose follows the
[writing style](../STYLE.md), checked by `task lint:prose`.

## Layout

```
skills/<name>/
  SKILL.md          # frontmatter (name, description) + the coaching flow
  template.md       # the artefact the skill produces — the description BODY, source of truth
  template-<x>.md   # OR a set, one per value of a native field, when the shape differs by kind
```

Most skills ship a single `template.md`. Where the artefact's shape differs by a
native field, a skill ships one template per value instead: `linear-issue` has one per `type/*`
(`template-action.md` is the default and base, then `feature` · `bug` · `analysis` · `spike`).
Skills that produce a decision or a report in their own words carry no template at all:
`linear-deliver`, `linear-doctor`, `linear-triage`, `linear-team-setup` and `linear-stakeholder-deck` are
`SKILL.md`-only.

The generated catalogue at `docs/skills/index.md` is built from each `SKILL.md` by
`scripts/gen_skill_index.py` (`task skills:index`); never hand-edit it.

## The conventions

1. **Template(s) beside the skill.** Any skill that produces a Linear artefact keeps its
   `template.md` in the same directory as the single source of truth, or one or more
   `template-<x>.md` when the artefact's shape differs by a native field (say `linear-issue`,
   one per `type/*`). The skill fills it and a human can copy it by hand, both from the same file.
2. **Native fields, not prose.** Templates are the description body only. Everything Linear
   models as a field, whether name, lead or owner, status, dates, priority, initiative links,
   labels or the connected Slack channel, is set as a native Linear field rather than baked into
   the description text. That's what lets Linear filter, sort and roll up, and lets
   `linear-doctor` check it. Each template opens with an HTML comment listing the fields to set.
3. **Self-contained.** A skill needs nothing but its own files and the tooling it declares. Where
   a neighbouring skill does a similar job, each says in one line which to use for what.
4. **Linear MCP is the prerequisite.** These skills act on the workspace through the **Linear MCP
   server**, and each `SKILL.md` states it under a `**Requires:**` line.
5. **Docs round-trip.** Each `SKILL.md` carries a `<!-- doc: <page>.md -->` marker pointing at its
   companion guide page. The skill is the *how* and the page the *why*, and they stay in lockstep.
6. **Links go to the guide.** A skill links its companion page on the published site. Links into
   the Linear workspace belong on the guide's pages, which fill in the workspace address.
7. **Opt in to Linear's own Agent Skills.** A skill marked `linear_skill: true` in its frontmatter
   is mirrored into Linear as a team-shared Agent Skill by `task linear:skills`, so the Linear
   Agent (chat, Slack, automations) runs the same instructions Claude Code does. The repo stays the
   single source of truth; `scripts/linear_skills_sync.py` inlines each companion template (Linear
   skills can't reach repo files) and upserts idempotently. `task linear:skills -- --check` reports
   drift from a manual Linear edit; `-- --dry-run` prints the generated body without publishing.
   Every skill is marked except `linear-stakeholder-deck`, which runs a local script with an
   API key and so can't work inside Linear.

8. Actions, not tool names. Linear's MCP server renames its tools as it grows, so a skill
   says what to do ("list the team's issues in Triage") and leaves the agent to find the tool.
   `task model:check` fails on a tool name.
9. **Agent limits.** A skill never does more than [Working with agents](https://hungovercoders.github.io/linear-work-management/agents/)
   allows. It drafts and proposes. A person confirms a Triage outcome, a priority, a health
   claim and anything that commits the team, and a person owns every initiative and project.

## The skills

| Skill | Produces | Companion page |
|-------|----------|----------------|
| `linear-initiative` | An initiative description (why + Key Results) | [Initiatives](https://hungovercoders.github.io/linear-work-management/initiatives/) |
| `linear-initiative-update` | The monthly `#initiative-updates` update | [Initiatives](https://hungovercoders.github.io/linear-work-management/initiatives/) |
| `linear-project` | A project description (what & how + KR delta) | [Projects](https://hungovercoders.github.io/linear-work-management/projects/) |
| `linear-project-update` | The weekly `#project-updates` update | [Projects](https://hungovercoders.github.io/linear-work-management/projects/) |
| `linear-issue` | An issue description (the problem and what done means) | [Issues](https://hungovercoders.github.io/linear-work-management/issues/) |
| `linear-deliver` | An issue taken from ready to accepted: the plan, the hand-over and the check on what came back | [Working with agents](https://hungovercoders.github.io/linear-work-management/agents/) |
| `linear-triage` | A routing decision per inbound issue (five outcomes) | [Triage and BAU](https://hungovercoders.github.io/linear-work-management/issues/triage/) |
| `linear-team-digest` | The weekly team digest (cycle + triage roll-up) | [Updates](https://hungovercoders.github.io/linear-work-management/communications/) |
| `linear-doctor` | A drift report — hard rules, taxonomy, stale updates | [The five rules](https://hungovercoders.github.io/linear-work-management/hard-rules/) |
| `linear-team-setup` | A setup report: what a team has in place and what is missing | [Set up a team](https://hungovercoders.github.io/linear-work-management/team-setup/) |
| `linear-objectives` | A quarter's three objectives and their Key Results, and the scores at the end | [Run a team](https://hungovercoders.github.io/linear-work-management/team-rhythm/) |
| `linear-service-level-check` | The weekly report of BAU against its SLAs | [Set up a team](https://hungovercoders.github.io/linear-work-management/team-setup/) |
| `linear-stakeholder-deck` | A Marp slide deck of the live portfolio | [Updates](https://hungovercoders.github.io/linear-work-management/communications/) |
| `linear-guide-feedback` | An issue about the guide, in the owning team's Triage | [Raise something](https://hungovercoders.github.io/linear-work-management/raise/) |
