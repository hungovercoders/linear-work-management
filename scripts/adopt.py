#!/usr/bin/env python3
"""Point the guide at another organisation, Linear workspace and team.

docs/model.yml holds where the guide lives (`guide.site`, `guide.repo`) and which Linear
workspace it describes (`linear`). Guide pages and the scripts read those. A few files
can't: mkdocs.yml, the plugin files, the skills (installed as plain files) and the READMEs.
This script rewrites those files and the model together, so a clone becomes its owner's.

    task adopt -- --org acme --workspace acme --team PAY           # show what would change
    task adopt -- --org acme --workspace acme --team PAY --apply   # change it
    task adopt:check                                               # do the files agree with the model?

--owner says who looks after the guide, and is your organisation if you leave it out. --products
lists the product labels to show in the guide. Without it a new workspace starts with none, so
your copy never shows somebody else's products.

If only the workspace's address changed, add --same-workspace. The shared views' ids and the
published skills' ids are then kept, because they still point at the same things.

After merging from another copy, add --was-org, --was-workspace and --was-team, so the files
that came in naming that copy are turned back into yours.

--repo and --site default to the repo's current name under the new organisation, on GitHub
Pages. Run it again whenever one of the values changes. `task model:check` runs the same
check, so a file that names the old organisation fails the build.
"""
import argparse
import json
import pathlib
import re
import sys

import yaml

import model

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Files that name the organisation or workspace and can't read the model.
STAMPED = ["mkdocs.yml", "README.md", "CONTRIBUTING.md", ".claude-plugin", "skills", ".github/ISSUE_TEMPLATE"]
SUFFIXES = {".md", ".yml", ".yaml", ".json"}
# linear.app/<these>/ are Linear's own pages, on every workspace.
LINEAR_OWN = {"docs", "changelog", "method", "integrations", "developers", "blog", "now", "pricing", "features"}


def stamped_files() -> list[pathlib.Path]:
    out = []
    for entry in STAMPED:
        path = ROOT / entry
        if path.is_file():
            out.append(path)
        elif path.is_dir():
            out += sorted(p for p in path.rglob("*") if p.is_file() and p.suffix in SUFFIXES)
    return out


def values(m: dict) -> dict:
    """The strings that identify this copy of the guide, longest first when replacing."""
    repo = m["guide"]["repo"].rstrip("/")
    org, name = repo.split("/")[-2:]
    return {"site": m["guide"]["site"].rstrip("/"), "repo": repo, "slug": f"{org}/{name}",
            "org_url": f"https://github.com/{org}", "linear": m["linear"]["url"].rstrip("/"),
            "linear_path": m["linear"]["url"].split("://", 1)[-1].rstrip("/"),
            "workspace": m["linear"]["workspace"], "team": m["linear"]["team"], "org": org, "name": name}


def stale(m: dict) -> list[str]:
    """Files that can't read the model and name a different site, repo or workspace."""
    v, out = values(m), []
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    for key, want in (("site_url", v["site"] + "/"), ("repo_url", v["repo"])):
        got = re.search(rf"^{key}:\s*(\S+)", config, re.MULTILINE)
        if not got or got.group(1) != want:
            out.append(f"mkdocs.yml: {key} is {got.group(1) if got else 'missing'}; docs/model.yml says {want}")
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if plugin.get("homepage", "").rstrip("/") != v["site"]:
        out.append(f".claude-plugin/plugin.json: homepage is {plugin.get('homepage')}; docs/model.yml says {v['site']}/")
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    if market["owner"].get("url", "").rstrip("/") != v["org_url"]:
        out.append(f".claude-plugin/marketplace.json: owner.url is {market['owner'].get('url')}; "
                   f"docs/model.yml says {v['org_url']}")
    for path in stamped_files():
        text, rel = path.read_text(encoding="utf-8"), path.relative_to(ROOT)
        for slug in sorted(set(re.findall(r"linear\.app/([a-z0-9-]+)/", text)) - LINEAR_OWN - {v["workspace"]}):
            out.append(f"{rel}: links to the Linear workspace {slug!r}; docs/model.yml says {v['workspace']!r}")
        for site in sorted(set(re.findall(r"https://[\w-]+\.github\.io/[\w.-]+", text)) - {v["site"]}):
            out.append(f"{rel}: links to {site}; docs/model.yml says {v['site']}")
    return out


def replace_all(text: str, old: dict, new: dict) -> str:
    """Swap each old value for its new one, whole addresses before the names inside them."""
    for key in ("site", "repo", "org_url", "linear", "linear_path", "slug"):
        text = text.replace(old[key], new[key])
    text = re.sub(rf"\b{re.escape(old['team'])}-(\d+)\b", rf"{new['team']}-\1", text)       # issue ids
    text = re.sub(rf"(/team/){re.escape(old['team'])}\b", rf"\g<1>{new['team']}", text)
    text = re.sub(rf"`{re.escape(old['workspace'])}`", f"`{new['workspace']}`", text)
    text = re.sub(rf"\b{re.escape(old['workspace'])} workspace\b", f"{new['workspace']} workspace", text)
    if old["name"] != new["name"]:                                                       # the plugin's own name
        text = re.sub(rf"(?<![\w/.-]){re.escape(old['name'])}(?![\w.-]*/)", new["name"], text)
    return text


def flow(value) -> str:
    """A name or a list of names as YAML on one line, quoted only where it has to be."""
    return yaml.safe_dump(value, default_flow_style=True, width=float("inf"), allow_unicode=True).removesuffix("\n...\n").strip()


def adopt(m: dict, org: str, workspace: str, team: str, repo: str | None, site: str | None,
          write: bool, was: dict | None = None, same_workspace: bool = False,
          owner: str | None = None, products: list[str] | None = None) -> list[str]:
    old = values(m)
    if was:                                                  # files merged in from another copy name its values
        old = values({"guide": {"repo": f"https://github.com/{was['org']}/{was.get('repo') or old['name']}",
                                "site": f"https://{was['org']}.github.io/{was.get('repo') or old['name']}"},
                      "linear": {"url": f"https://linear.app/{was['workspace']}", "workspace": was["workspace"],
                                 "team": was["team"]}})
    if owner is None:
        owner = m["guide"]["owner"] if values(m)["org"] == org else org
    moved = values(m)["workspace"] != workspace and not same_workspace      # a different workspace, with other ids
    name = repo or values(m)["name"]
    new_model = {"guide": {**m["guide"], "repo": f"https://github.com/{org}/{name}",
                           "site": (site or f"https://{org}.github.io/{name}").rstrip("/")},
                 "linear": {**m["linear"], "url": f"https://linear.app/{workspace}", "workspace": workspace,
                            "team": team}}
    new, changed = values(new_model), []
    for path in stamped_files():
        before = path.read_text(encoding="utf-8")
        after = replace_all(before, old, new)
        if path.name == "marketplace.json" and old["org"] != new["org"]:
            after = after.replace(f'"name": "{old["org"]}"', f'"name": "{new["org"]}"')
        if after != before:
            changed.append(str(path.relative_to(ROOT)))
            if write:
                path.write_text(after, encoding="utf-8")
    sync_map = ROOT / "skills" / ".linear-skills.json"      # ids of skills synced to the old workspace
    if moved and sync_map.exists() and sync_map.read_text(encoding="utf-8").strip() != "{}":
        changed.append(str(sync_map.relative_to(ROOT)))
        if write:
            sync_map.write_text("{}\n", encoding="utf-8")
    # The model itself: change the values in place, so its comments stay.
    text = model.MODEL_FILE.read_text(encoding="utf-8")
    after = text
    for section, key, value in (("guide", "owner", flow(owner)), ("guide", "site", new["site"]), ("guide", "repo", new["repo"]),
                                ("linear", "url", new["linear"]), ("linear", "workspace", workspace),
                                ("linear", "team", team)):
        block = re.search(rf"^{section}:\n(?:[ #].*\n|\n)*", after, re.MULTILINE)
        line = re.search(rf"^(  {key}: )(\S.*?)(?=\s+#|$)", block.group(0), re.MULTILINE)
        start = block.start() + line.start(2)
        after = after[:start] + value + after[start + len(line.group(2)):]
    if products is None and moved:
        products = []
    if products is not None:
        after, found = re.subn(r"^(    examples: )\[.*\]", lambda x: x.group(1) + flow(products), after, count=1, flags=re.MULTILINE)
        if not found:
            raise ValueError("docs/model.yml has no labels.product.examples list to put the products in")
    if moved:                                               # another workspace has its own view ids and teams
        after = re.sub(r"^(  skills_team: )\S+", rf"\g<1>{team}", after, count=1, flags=re.MULTILINE)
        after = re.sub(r"^  views:\n(?:    .+\n)+", "  views: {}\n", after, count=1, flags=re.MULTILINE)
    if after != text:
        changed.append("docs/model.yml")
        if write:
            model.MODEL_FILE.write_text(after, encoding="utf-8")
    return changed


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="only report files that disagree with the model")
    parser.add_argument("--org", help="your GitHub organisation or user")
    parser.add_argument("--workspace", help="your Linear workspace, as in linear.app/<workspace>")
    parser.add_argument("--team", help="a team key to use in example links, such as PAY")
    parser.add_argument("--repo", help="your repo's name, if you renamed it")
    parser.add_argument("--site", help="where the guide is published, if not GitHub Pages")
    parser.add_argument("--owner", help="who looks after your copy of the guide; your organisation if left out")
    parser.add_argument("--products", help="your product labels to show in the guide, separated by commas")
    parser.add_argument("--same-workspace", action="store_true",
                        help="the workspace is the same one at a new address, so keep the ids of its views and skills")
    parser.add_argument("--was-org", help="after merging from another copy: the organisation its files name")
    parser.add_argument("--was-workspace", help="and its Linear workspace")
    parser.add_argument("--was-team", help="and its example team key")
    parser.add_argument("--apply", action="store_true", help="write the changes; without it, only report")
    args = parser.parse_args(argv)
    m = model.load()

    if args.check:
        problems = stale(m)
        for line in problems:
            print(f"  ✗ {line}")
        print("Adopt check: " + ("run `task adopt` with your values, or correct docs/model.yml."
                                 if problems else "every file agrees with docs/model.yml."))
        return 1 if problems else 0
    if not (args.org and args.workspace and args.team):
        parser.error("give --org, --workspace and --team (or --check)")
    was = None
    if args.was_org or args.was_workspace or args.was_team:
        if not (args.was_org and args.was_workspace and args.was_team):
            parser.error("give --was-org, --was-workspace and --was-team together")
        was = {"org": args.was_org, "workspace": args.was_workspace, "team": args.was_team.upper()}
    products = None if args.products is None else [p.strip() for p in args.products.split(",") if p.strip()]
    changed = adopt(m, args.org, args.workspace, args.team.upper(), args.repo, args.site, args.apply, was,
                    args.same_workspace, args.owner, products)
    for rel in changed:
        print(f"  {'changed' if args.apply else 'would change'}  {rel}")
    if not changed:
        print("Nothing to change: the guide already has these values.")
    elif args.apply and args.same_workspace:
        print("\nNext: run `task build`.")
    elif args.apply:
        print("\nNext: add your shared views' ids under linear.views in docs/model.yml, then run\n"
              "`task model:check`. It names any page that still shows another copy's product.")
    else:
        print("\nNothing was changed. Add --apply to do it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
