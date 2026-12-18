"""contradish prindex review: do code owners accept AI agents' changes without reviewing them more often than people's?
(docs/PREREGISTRATION_prreview.md)

The human baseline (results/prbaseline/RESULT.md) found, exploratorily, that owners merged agents' changes with no
approval on record in 28% of cases against 2% for people's. This tests that on new data: a fresh sample of agent pull
requests from the same months, in repositories the index never read, set beside people's pull requests from the same
repositories and months.

    contradish prindex review agents --out prreview/agents [--per 40]          # needs GITHUB_TOKEN; resumable
    contradish prindex review people --agents prreview/agents --out prreview/people
    contradish prindex review compare --agents prreview/agents --people prreview/people [--json]

Standard library only.
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
import time
from typing import Optional

from contradish import prbaseline as B
from contradish import prindex as P

VERSION = "1.0.0"
SEED = "prreview-1"
START, END = "2025-10", "2026-11"          # whole months only, all before this study was registered
PER = 40
ACCEPTED = "no approval, merged by a listed owner"


def sample_fresh(gh: P.GitHub, agent: str, month: tuple, per: int, exclude: set, pause: float = 2.2) -> list:
    """Like the index's sample, with its own seed, keeping only repositories the index never read."""
    label, a, b = month
    q = f"is:pr is:public author:app/{P.AGENTS[agent]} created:{a}..{b}"
    first = gh.get("/search/issues", q=q, per_page=1)
    gh.sleep(pause)
    total = (first or {}).get("total_count", 0)
    if not total:
        return []
    r = random.Random(f"{SEED}-{agent}-{label}")
    page = r.randint(1, max(1, min(10, math.ceil(total / 100))))
    got = gh.get("/search/issues", q=q, per_page=100, page=page, sort="created", order="asc")
    gh.sleep(pause)
    items = [it for it in (got or {}).get("items", [])
             if it["repository_url"].split("/repos/")[1] not in exclude]
    r.shuffle(items)
    return [{"agent": agent, "month": label, "total_in_month": total, "repo": it["repository_url"].split("/repos/")[1],
             "number": it["number"], "created_at": it["created_at"],
             "merged_at": (it.get("pull_request") or {}).get("merged_at")} for it in items[:per]]


def run_agents(out: str, index_dir: str = "prindex", per: int = PER, gh: Optional[P.GitHub] = None) -> int:
    gh = gh or P.GitHub()
    os.makedirs(out, exist_ok=True)
    exclude = {r["repo"] for r in P.load(index_dir)}
    path = os.path.join(out, "rows.jsonl")
    done = {(r["repo"], r["number"]) for r in P.load(out)} if os.path.exists(path) else set()
    marks = os.path.join(out, "months_done.json")
    finished = set(map(tuple, json.load(open(marks)))) if os.path.exists(marks) else set()
    cache_path = os.path.join(out, "repos.json")
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}

    def has_codeowners(repo):
        if repo not in cache:
            cache[repo] = gh.get(f"/repos/{repo}/codeowners/errors") is not None
            json.dump(cache, open(cache_path, "w"))
        return cache[repo]
    n = 0
    with open(path, "a") as fh:
        for month in P.months(START, END):
            for agent in P.AGENTS:
                if (month[0], agent) in finished:
                    continue
                try:
                    picks = sample_fresh(gh, agent, month, per, exclude)
                except Exception as e:
                    print(f"  search failed for {agent} {month[0]}: {str(e)[:120]}", file=sys.stderr)
                    continue
                for s in picks:
                    if (s["repo"], s["number"]) in done:
                        continue
                    try:
                        row = P.read_pr(gh, s, has_codeowners)
                    except Exception as e:
                        row = dict(s, error=str(e)[:200])
                    row["read_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                    fh.write(json.dumps(row, sort_keys=True) + "\n")
                    fh.flush()
                    done.add((s["repo"], s["number"]))
                    n += 1
                finished.add((month[0], agent))
                json.dump(sorted(finished), open(marks, "w"))
            print(f"  {month[0]}: {n} agent pull requests read, {gh.calls} API calls", file=sys.stderr)
    return n


def accepted_without_review(r: dict) -> bool:
    return P.classify(r) == ACCEPTED


def approved_by_owner(r: dict) -> bool:
    return P.classify(r) == "approved by an owner"


def verdict(c: dict) -> str:
    lo, hi = c["ci95"]
    if lo is None:
        return "inconclusive: no repository has both"
    if lo > 0:
        return "H1 supported: owners accept agents' changes without review more often than people's"
    if hi < 0:
        return "H1 contradicted: owners accept people's changes without review more often"
    return "inconclusive"


def report(agent_rows: list, people_rows: list) -> dict:
    primary = B.compare(agent_rows, people_rows, accepted_without_review)
    return {"schema": "contradish.prreview/1", "version": VERSION, "primary": primary, "verdict": verdict(primary),
            "approved_by_an_owner": B.compare(agent_rows, people_rows, approved_by_owner),
            "no_entitled_approval": B.compare(agent_rows, people_rows, B.unentitled),
            "agents_read": len(agent_rows), "people_read": len(people_rows)}


def render(rep: dict) -> str:
    p = rep["primary"]
    lines = [f"Accepted without review (an owner merged it, no approval on record), {p['repositories']} repositories",
             f"    agents  {p['agents']['k']}/{p['agents']['n']} = {p['agents']['share']}  95% CI {p['agents']['ci95']}",
             f"    people  {p['people']['k']}/{p['people']['n']} = {p['people']['share']}  95% CI {p['people']['ci95']}",
             f"  difference within repositories: {p['difference']}  95% CI {p['ci95']}",
             f"  {rep['verdict']}"]
    for name, key in (("approved by an owner", "approved_by_an_owner"), ("no entitled approval", "no_entitled_approval")):
        c = rep[key]
        lines.append(f"  {name}: agents {c['agents']['share']}, people {c['people']['share']}, "
                     f"difference {c['difference']} {c['ci95']}")
    return "\n".join(lines)


def main(argv: list) -> int:
    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    if argv[0] == "agents":
        print(f"{run_agents(opt('--out', 'prreview/agents'), opt('--index', 'prindex'), int(opt('--per', PER)))} "
              "agent pull requests read")
        return 0
    if argv[0] == "people":
        print(f"{B.run(opt('--agents', 'prreview/agents'), opt('--out', 'prreview/people'))} pull requests by people read")
        return 0
    if argv[0] == "compare":
        rep = report(P.load(opt("--agents", "prreview/agents")), P.load(opt("--people", "prreview/people")))
        print(json.dumps(rep, indent=2) if "--json" in argv else render(rep))
        return 0
    print("usage: contradish prindex review agents|people|compare", file=sys.stderr)
    return 2
