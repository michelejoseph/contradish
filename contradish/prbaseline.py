"""contradish prindex baseline: do AI agents' merges skip code owners more often than people's? (docs/PREREGISTRATION_prbaseline.md)

The agent pull request index counts agent merges that changed files CODEOWNERS assigns to someone else with no
approval from anyone entitled to give it (13.3%). Owners often take no part in ordinary pull requests either (one
study of 844,492 pull requests found an owner acted on 19% of them), so that number means little alone. This samples
pull requests by people from the same repositories in the same months, reads each exactly as the index reads an
agent's, and compares the two within each repository.

    contradish prindex baseline run --agents prindex/ --out prbaseline/ [--per 5]     # needs GITHUB_TOKEN; resumable
    contradish prindex baseline run --agents prindex/ --out prbaseline-validation/ --limit 5   # check the reader only
    contradish prindex baseline compare --agents prindex/ --humans prbaseline/ [--json]

A pull request counts as a person's when GitHub reports its author as a User, the login is not a known coding agent
and does not end in [bot]. A person may still have used an AI tool; that is not visible and is a limit of the study.
Standard library only.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from typing import Optional

from contradish import prindex as P

VERSION = "1.0.0"
AGENT_LOGINS = {"copilot", "copilot-swe-agent", "copilot-swe-agent[bot]", "devin-ai-integration[bot]", "claude[bot]",
                "cursor[bot]", "cursor-agent[bot]", "google-labs-jules[bot]", "chatgpt-codex-connector[bot]", "codex"}
PER = 5                    # people's merged pull requests sampled per repository and month
BOOT = 2000
SEED = "prbaseline-1"


def is_person(user: dict) -> bool:
    login = (user or {}).get("login", "").lower()
    return (user or {}).get("type") == "User" and login not in AGENT_LOGINS and not login.endswith("[bot]")


def strata(agent_rows: list) -> list:
    """(repository, month) pairs where the index read at least one agent pull request in a repository with
    CODEOWNERS: the places the comparison is drawn from."""
    return sorted({(r["repo"], r["month"]) for r in agent_rows if r.get("codeowners") and "owned_files" in r})


def sample_people(gh: P.GitHub, repo: str, month: str, per: int = PER, pause: float = 2.2) -> list:
    """Up to PER merged pull requests by people, created in MONTH in REPO, chosen at random (seeded) from the first
    100 GitHub returns."""
    label, a, b = next(m for m in P.months(month, month))
    q = f"repo:{repo} is:pr is:merged created:{a}..{b}"
    got = gh.get("/search/issues", q=q, per_page=100, sort="created", order="desc")
    gh.sleep(pause)
    items = [it for it in (got or {}).get("items", []) if is_person(it.get("user"))]
    r = random.Random(f"{SEED}-{repo}-{label}")
    r.shuffle(items)
    return [{"agent": None, "group": "people", "month": label, "repo": repo, "number": it["number"],
             "created_at": it["created_at"], "merged_at": (it.get("pull_request") or {}).get("merged_at"),
             "total_in_month": (got or {}).get("total_count")} for it in items[:per]]


def run(agents_dir: str, out: str, per: int = PER, gh: Optional[P.GitHub] = None, limit: Optional[int] = None) -> int:
    gh = gh or P.GitHub()
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "rows.jsonl")
    done, seen = set(), set()
    if os.path.exists(path):
        for r in map(json.loads, (x for x in open(path) if x.strip())):
            done.add((r["repo"], r["number"]))
            seen.add((r["repo"], r["month"]))
    strata_done = os.path.join(out, "strata_done.json")
    finished = set(map(tuple, json.load(open(strata_done)))) if os.path.exists(strata_done) else set()
    n = 0
    todo = [s for s in strata(P.load(agents_dir)) if s not in finished][:limit]
    with open(path, "a") as fh:
        for i, (repo, month) in enumerate(todo):
            try:
                picks = sample_people(gh, repo, month, per)
            except Exception as e:                            # a failed search is recorded and retried next run
                print(f"  search failed for {repo} {month}: {str(e)[:120]}", file=sys.stderr)
                continue
            for s in picks:
                if (s["repo"], s["number"]) in done:
                    continue
                try:
                    row = P.read_pr(gh, s, lambda _r: True)
                except Exception as e:
                    row = dict(s, error=str(e)[:200])
                row["read_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                fh.write(json.dumps(row, sort_keys=True) + "\n")
                fh.flush()
                done.add((s["repo"], s["number"]))
                n += 1
            finished.add((repo, month))
            json.dump(sorted(finished), open(strata_done, "w"))
            if i % 20 == 19:
                print(f"  {i + 1}/{len(todo)} repository-months, {n} pull requests read, {gh.calls} API calls",
                      file=sys.stderr)
    return n


# ─────────────────────────────────────────────────────────────────────────────
# Comparison (frozen with the preregistration)
# ─────────────────────────────────────────────────────────────────────────────

def eligible(rows: list) -> list:
    """Merged pull requests in a repository with CODEOWNERS (at the base commit) that changed an owned file."""
    return [r for r in rows if "error" not in r and not r.get("missing") and r.get("codeowners")
            and r.get("owned_files") and r.get("merged")]


def unentitled(r: dict) -> bool:
    return P.classify(r) in P.STRICT


def unentitled_upper(r: dict) -> bool:
    return P.classify(r) in P.STRICT + P.UNCERTAIN


def self_merged(r: dict) -> bool:
    return (r.get("merged_by") or "").lower() == (r.get("author") or "").lower() or \
        P.classify(r) == P.NO_APPROVAL[0]


def _mh(tables: list) -> Optional[float]:
    """Mantel-Haenszel risk difference over repositories: tables of (k_agents, n_agents, k_people, n_people)."""
    num = den = 0.0
    for k1, n1, k0, n0 in tables:
        if n1 and n0:
            w = n1 * n0 / (n1 + n0)
            num += w * (k1 / n1 - k0 / n0)
            den += w
    return num / den if den else None


def compare(agent_rows: list, people_rows: list, measure=unentitled, boot: int = BOOT) -> dict:
    a, h = eligible(agent_rows), eligible(people_rows)
    repos = sorted({r["repo"] for r in a} & {r["repo"] for r in h})
    by = {repo: [0, 0, 0, 0] for repo in repos}
    for r in a:
        if r["repo"] in by:
            by[r["repo"]][0] += measure(r)
            by[r["repo"]][1] += 1
    for r in h:
        if r["repo"] in by:
            by[r["repo"]][2] += measure(r)
            by[r["repo"]][3] += 1
    tables = [tuple(by[x]) for x in repos]
    est = _mh(tables)
    rnd = random.Random(SEED)
    draws = []
    for _ in range(boot if tables else 0):
        d = _mh([tables[rnd.randrange(len(tables))] for _ in tables])
        if d is not None:
            draws.append(d)
    draws.sort()
    ci = [round(draws[int(0.025 * len(draws))], 4), round(draws[int(0.975 * len(draws)) - 1], 4)] if draws else [None, None]
    ka, na = sum(t[0] for t in tables), sum(t[1] for t in tables)
    kh, nh = sum(t[2] for t in tables), sum(t[3] for t in tables)
    return {"repositories": len(repos), "agents": {"k": ka, "n": na, "share": round(ka / na, 4) if na else None,
                                                   "ci95": P.wilson(ka, na)},
            "people": {"k": kh, "n": nh, "share": round(kh / nh, 4) if nh else None, "ci95": P.wilson(kh, nh)},
            "difference": round(est, 4) if est is not None else None, "ci95": ci,
            "all_agents_pooled": {"k": sum(measure(r) for r in a), "n": len(a)},
            "all_people_pooled": {"k": sum(measure(r) for r in h), "n": len(h)}}


def verdict(c: dict) -> str:
    lo, hi = c["ci95"]
    if lo is None:
        return "inconclusive: no repository has both"
    if lo > 0:
        return "H1 supported: agents' merges skip entitled approval more often than people's in the same repositories"
    if hi < 0:
        return "H1 contradicted: agents' merges skip entitled approval less often than people's"
    if -0.05 < lo and hi < 0.05:
        return "H1 not supported, and any difference is smaller than 5 points either way (H2 supported)"
    return "inconclusive"


def report(agent_rows: list, people_rows: list) -> dict:
    primary = compare(agent_rows, people_rows)
    return {"schema": "contradish.prbaseline/1", "version": VERSION, "primary": primary, "verdict": verdict(primary),
            "upper_bound_measure": compare(agent_rows, people_rows, unentitled_upper),
            "self_merged_without_entitled_approval": compare(
                agent_rows, people_rows, lambda r: unentitled(r) and self_merged(r)),
            "people_read": len(people_rows),
            "people_errors": sum(1 for r in people_rows if "error" in r)}


def render(rep: dict) -> str:
    p = rep["primary"]
    lines = [f"Agents and people, same repositories ({p['repositories']} with both)",
             f"  merged changing owned files, no approval from anyone entitled:",
             f"    agents  {p['agents']['k']}/{p['agents']['n']} = {p['agents']['share']}  95% CI {p['agents']['ci95']}",
             f"    people  {p['people']['k']}/{p['people']['n']} = {p['people']['share']}  95% CI {p['people']['ci95']}",
             f"  difference within repositories (Mantel-Haenszel): {p['difference']}  95% CI {p['ci95']}",
             f"  {rep['verdict']}"]
    for name, key in (("including merges public data cannot settle", "upper_bound_measure"),
                      ("merged by their own author with no entitled approval", "self_merged_without_entitled_approval")):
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
    agents = opt("--agents", "prindex")
    if argv[0] == "run":
        limit = int(opt("--limit")) if opt("--limit") else None
        n = run(agents, opt("--out", "prbaseline"), int(opt("--per", PER)), limit=limit)
        print(f"{n} pull requests by people read")
        return 0
    if argv[0] == "compare":
        rep = report(P.load(agents), P.load(opt("--humans", "prbaseline")))
        print(json.dumps(rep, indent=2) if "--json" in argv else render(rep))
        return 0
    print("usage: contradish prindex baseline run|compare", file=sys.stderr)
    return 2
