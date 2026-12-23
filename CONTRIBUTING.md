# Changing the guide

The ways of working are never finished. If a rule is wrong, a practice has moved on or a skill
misbehaves, say so. The published page
[Raise something](https://hungovercoders.github.io/linear-work-management/raise/) covers where a report goes,
who decides and how fast. This file is for whoever makes the change.

## Raise it

- [Something in the guide is wrong](https://github.com/hungovercoders/linear-work-management/issues/new?template=1-wrong.yml)
- [We work differently now](https://github.com/hungovercoders/linear-work-management/issues/new?template=2-practice.yml)
- [A skill or script misbehaved](https://github.com/hungovercoders/linear-work-management/issues/new?template=3-tool.yml)

Each page of the guide also ends with a link that raises an issue about that page.

## Make the change

1. If the change is to a fact, change it in `docs/model.yml` first. `task model:check` then
   names every page and skill that still states the old value.
2. Change the pages and skills. Follow [`STYLE.md`](STYLE.md).
3. Run `task ci`. CI runs the same thing: the checks, the tests, the prose lint and the build.
4. If you changed a skill, run `task skills:eval` and commit the results table. It needs the
   `claude` command and uses your own account.
5. Add a line to `docs/changelog.md`, and move the version in `.claude-plugin/plugin.json` if
   the change alters a rule, a default or what a skill does.
6. Open a draft pull request that closes the issue.

[`CLAUDE.md`](CLAUDE.md) lists every task and explains how the model file, the template team,
the slides and the diagrams fit together.

## Versions of the tools

`requirements.txt` holds exact versions, so everyone builds with the same ones. To move them, run
`task lock`, then `task ci`. Dependabot also opens a pull request each month for the Python
packages and another for the GitHub actions. Merge one when its checks pass.

## Run your own copy

The guide is made to be cloned. `task adopt` points a copy at your organisation and Linear
workspace, and the [Adopt this guide](https://hungovercoders.github.io/linear-work-management/adopt/) page
walks through it.
