"""contradish agent-check history: what the agent pull request index recorded about one repository.

The index (docs/PRINDEX.md) read every agent pull request it sampled from October 2025 to December 2026 and checked each
one against the repository's own CODEOWNERS at the base commit. Its fingerprint is entry 26 of the public record, sealed
2026-12-17, so what it says about a repository provably existed on that date. Nobody can go back and produce it later.

    contradish agent-check history --repo OWNER/NAME [--rows prindex/rows.jsonl]
        the report for one repository, as Markdown
    contradish agent-check history --all --out DIR [--rows prindex/rows.jsonl] [--include-uncertain]
        one report per repository where an agent changed owned code and nobody entitled to approve took part,
        plus DIR/INDEX.md listing them

A report states facts anyone can check on GitHub: the pull request, the files' listed owners, who approved, who merged.
It does not say anything was wrong. Many repositories keep CODEOWNERS without requiring code owner review, and a
merger may have had authority that public data does not show. It says what happened and how to have it checked next
time. Standard library only.
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict
from typing import Optional

from contradish import prindex as P

SEAL = ("entry 26 of the public record (https://github.com/michelejoseph/contradish/tree/main/record), sealed "
        "2026-12-17 and anchored in Bitcoin")
INSTALL = """```yaml
# .github/workflows/agent-check.yml
on: pull_request
permissions: {contents: read, pull-requests: write}
jobs:
  agent-check:
    runs-on: ubuntu-latest
    steps:
      - uses: michelejoseph/contradish/agent-check@v1.88.0
```"""


def load(path: str) -> list:
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def owned_merges(rows: list, repo: Optional[str] = None) -> list:
    return [r for r in rows if r.get("merged_at") and r.get("owned_files") and (repo is None or r["repo"] == repo)]


def _cell(xs) -> str:
    return ", ".join(f"`{x}`" for x in xs) if xs else "none"


def report(repo: str, rows: list) -> str:
    mine = sorted(owned_merges(rows, repo), key=lambda r: r["merged_at"])
    sampled = [r for r in rows if r["repo"] == repo]
    lines = [f"# Agent pull requests in {repo}", "",
             f"The agent pull request index sampled {len(sampled)} pull request(s) by AI coding agents in this "
             f"repository. {len(mine)} were merged and changed files that this repository's CODEOWNERS, at the base "
             "commit, assigns to listed owners.", ""]
    if not mine:
        return "\n".join(lines + ["Nothing to report.", ""])
    strict = [r for r in mine if P.classify(r) in P.STRICT]
    unsettled = [r for r in mine if P.classify(r) in P.UNCERTAIN]
    if strict:
        lines += [f"In {len(strict)} of them, no listed owner approved and no listed owner merged: nobody with a "
                  "visible right to approve took part.", ""]
    if unsettled:
        lines += [f"In {len(unsettled)}, public data cannot settle whether someone entitled took part (an owning "
                  "team whose membership is private, or a merge by other automation).", ""]
    lines += ["| Pull request | Agent | Merged | Owned files | Listed owners | Approved by | Merged by | Finding |",
              "|---|---|---|---|---|---|---|---|"]
    for r in mine:
        url = f"https://github.com/{repo}/pull/{r['number']}"
        lines.append(f"| [#{r['number']}]({url}) | {r['agent']} | {r['merged_at'][:10]} | {r['owned_files']} | "
                     f"{_cell(r.get('owners', []))} | {_cell(r.get('approvers', []))} | "
                     f"`{r.get('merged_by') or 'unknown'}` | {P.classify(r)} |")
    lines += ["",
              "## What this does and does not say", "",
              "These are facts from GitHub, read through its public API, and each one can be checked on the pull "
              "request itself. They do not say anything went wrong. CODEOWNERS only requests reviews unless branch "
              "protection requires code owner review, and the person who merged may hold authority that public data "
              "does not show. If ownership was not meant to be enforced on these files, there is nothing to do.", "",
              "## When this was recorded", "",
              f"These rows are part of the index whose fingerprint is {SEAL}. That proves they existed on that date.", "",
              "## Having it checked on every pull request", "",
              "If you do want an owner's approval whenever an agent changes owned code, this workflow comments on "
              "each such pull request and, by default, fails only when nobody entitled took part:", "",
              INSTALL, "",
              "Details: https://github.com/michelejoseph/contradish/blob/main/docs/AGENT_CHECK.md. "
              "Questions or corrections: open an issue at https://github.com/michelejoseph/contradish/issues.", ""]
    return "\n".join(lines)


def flagged_repos(rows: list, include_uncertain: bool = False) -> list:
    want = P.STRICT + (P.UNCERTAIN if include_uncertain else ())
    by = defaultdict(int)
    for r in owned_merges(rows):
        if P.classify(r) in want:
            by[r["repo"]] += 1
    return sorted(by.items(), key=lambda kv: (-kv[1], kv[0]))


def _opt(argv: list, name: str, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv: list) -> int:
    rows_path = _opt(argv, "--rows", "prindex/rows.jsonl")
    if "-h" in argv or "--help" in argv:
        print(__doc__.strip())
        return 0
    if not os.path.exists(rows_path):
        print(f"no index rows at {rows_path} (the data is on request: docs/PRINDEX.md)", file=sys.stderr)
        return 2
    rows = load(rows_path)
    if "--all" in argv:
        out = _opt(argv, "--out")
        if not out:
            print("usage: contradish agent-check history --all --out DIR", file=sys.stderr)
            return 2
        os.makedirs(out, exist_ok=True)
        repos = flagged_repos(rows, "--include-uncertain" in argv)
        index = ["# Repositories to notify", "", "| Repository | Pull requests | Report |", "|---|---|---|"]
        for repo, n in repos:
            name = repo.replace("/", "__") + ".md"
            with open(os.path.join(out, name), "w") as f:
                f.write(report(repo, rows))
            index.append(f"| {repo} | {n} | [{name}]({name}) |")
        with open(os.path.join(out, "INDEX.md"), "w") as f:
            f.write("\n".join(index) + "\n")
        print(f"{len(repos)} reports in {out}")
        return 0
    repo = _opt(argv, "--repo")
    if not repo:
        print("usage: contradish agent-check history --repo OWNER/NAME | --all --out DIR", file=sys.stderr)
        return 2
    print(report(repo, rows))
    return 0
