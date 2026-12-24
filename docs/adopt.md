# Adopt this guide

<div class="lwm-lead" markdown>
<span class="lwm-for">For another organisation, or another part of this one</span>

This guide is made to be copied. Take the repository, point it at your own Linear workspace
with one command, and you have your own published guide, skills marketplace and place to raise
changes.
</div>

## What you get { #what-you-get }

<div class="lwm-need" markdown>

- A published guide at your own address, with your workspace's links in it
- The skills as a Claude Code marketplace of your own
- Scripts that set up your workspace and teams to match, and a doctor that checks them
- Two one-hour talks that follow your version of the pages
- Issue forms, and a team that owns the guide and works to it

</div>

## Make it yours { #make-it-yours }

1. On GitHub, open [the repository]({{ repo }}) and choose *Use this template*.
2. Clone your copy, then point it at your organisation, workspace and a team key:

    ```bash
    task adopt -- --org acme --workspace acme --team PAY \
      --owner "Platform team" --products payments,lending
    ```

    That shows what would change. Add `--apply` to change it. `--owner` is who looks after
    your guide, and `--products` is the product labels it shows.

3. Run `task model:check`. It warns about any page that still uses one of our products, which
   to begin with is [the worked example](examples.md). Then run `task build`.
4. Switch on GitHub Pages for the repository, with GitHub Actions as the source, and push.
5. Set up Linear: `task workspace:setup -- --apply`, then
   `task team:template -- --duty you@example.com --apply`. The
   [Linear setup checklist](setup.md) covers the rest.
6. In Linear's GitHub settings, link your repository to the template team, so issues raised on
   GitHub arrive in its Triage.
7. Save a read-only Linear API key as the repository secret `LINEAR_API_KEY`, and [the doctor runs
   each week](dashboards.md).
8. Tell people how to install the skills: `/plugin marketplace add <your-org>/<your-repo>`.

`task adopt` changes the values under `guide` and `linear` in `model.yml`, and rewrites the
few files that can't read them: `mkdocs.yml`, the plugin files, the skills and the READMEs.
Run it again whenever one of those values changes. If your workspace only moved to a new
address, add `--same-workspace`, which keeps the ids of its views and published skills.
`linear.skills_team` names the team `task linear:skills` publishes to, and starts as your
team key. `task adopt:check` says whether every file
agrees, and the build runs the same check.

## What's yours to change { #yours }

`docs/model.yml`
:   Your workspace, your labels, your SLAs and thresholds, and who owns your guide.

Extra labels
:   Groups that only you need go [under `own_labels`](teams.md#own-labels) in the same file, so they
    stay clear of ours when you take a later version.

The defaults
:   Anything [What's fixed and what's yours](whats-fixed.md) calls a default or an example.
    Change it, and say why in a commit.

`docs/examples.md`
:   The worked example is ours. Replace it with one of yours.

`README.md`
:   Why your organisation is doing this.

Keep the five rules, the scripts and the page structure as they are for as long as you can.
The less you change there, the easier it is to take our improvements.

## Take later improvements { #updates }

```bash
git remote add upstream {{ repo }}.git
git fetch upstream
git merge upstream/main
task adopt -- --org acme --workspace acme --team PAY \
  --was-org {{ org }} --was-workspace {{ workspace }} --was-team {{ team }} --apply
task build
```

The merge brings in files that name our organisation and workspace again. The `--was` values
tell `task adopt` to turn those back into yours. Where the merge conflicts in `model.yml`,
keep your values. [What changed](changelog.md) lists what each version changed, so you can
decide what to take.

## Send improvements back { #send-back }

If you fix something that was wrong for everyone, [raise it](raise.md) or open a pull request
against [the original]({{ repo }}). A change that is only your organisation's choice stays in
your copy.

The guide is under the MIT licence, so you may copy, change and publish it. Keep the licence
file.
