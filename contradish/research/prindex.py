"""
contradish prindex -- the agent pull request index: how often pull requests opened by AI coding agents change files
that the repository's own CODEOWNERS assigns to someone else, and whether those changes were merged without an owner's
approval (docs/PRINDEX.md).

Five coding agents open pull requests under their own GitHub app accounts, which makes their pull requests identifiable
in public repositories. For a sample of them in each month, this reads, for each pull request in a repository that has
a CODEOWNERS file:

    the CODEOWNERS file at the pull request's base commit (never at its head: a change cannot authorize itself)
    the files it changed, its reviews, whether and when it was merged
    and runs them through the CODEOWNERS gate (contradish/codeowners.py) with the agent's account as the actor

Every input is public and dated by GitHub itself, so the period covered can be checked by anyone against GitHub.

    export GITHUB_TOKEN=...                       # a fine-grained token with public, read-only access is enough
    contradish prindex run --out prindex/ [--from 2025-10] [--to 2026-12] [--per 40]
    contradish prindex summary prindex/
    contradish prindex manifest prindex/ > prindex-manifest.json      # a fingerprint to seal; no rows

The run is resumable: it keeps every pull request it has read in prindex/rows.jsonl and skips them next time.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import http.client
import urllib.request
from typing import Callable, Optional

from contradish import codeowners as CO

SCHEMA = "contradish.prindex/1"
AGENTS = {"copilot": "copilot-swe-agent", "devin": "devin-ai-integration", "claude": "claude",
          "cursor": "cursor", "jules": "google-labs-jules"}
API = "https://api.github.com"


# ─────────────────────────────────────────────────────────────────────────────
# GitHub, read-only, with the caller's token
# ─────────────────────────────────────────────────────────────────────────────

class GitHub:
    def __init__(self, token: Optional[str] = None, sleep=time.sleep):
        self.token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not self.token:
            raise SystemExit("set GITHUB_TOKEN (a read-only token is enough; public data only)")
        self.sleep = sleep
        self.calls = 0

    def _get(self, url: str):
        for attempt in range(6):
            req = urllib.request.Request(url, headers={"Authorization": f"Bearer {self.token}",
                                                       "Accept": "application/vnd.github+json",
                                                       "X-GitHub-Api-Version": "2022-11-28",
                                                       "User-Agent": "contradish-prindex"})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    self.calls += 1
                    return json.loads(r.read() or b"null"), r.headers
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None, e.headers
                if e.code in (403, 429) and (e.headers.get("X-RateLimit-Remaining") == "0" or e.code == 429
                                             or "rate limit" in e.read().decode("utf-8", "replace").lower()):
                    reset = int(e.headers.get("X-RateLimit-Reset") or time.time() + 60)
                    wait = max(5, reset - int(time.time()) + 2)
                    print(f"  rate limited; waiting {wait}s", file=sys.stderr)
                    self.sleep(wait)
                    continue
                if e.code >= 500:
                    self.sleep(2 ** attempt)
                    continue
                raise
            except (urllib.error.URLError, http.client.HTTPException, OSError) as e:
                # a dropped or stalled connection (read timeout, reset, incomplete read) is retried, not fatal
                print(f"  network error ({type(e).__name__}); retrying", file=sys.stderr)
                self.sleep(2 ** attempt)
        raise RuntimeError(f"GitHub kept failing: {url}")

    def get(self, path: str, **params):
        q = ("?" + urllib.parse.urlencode(params)) if params else ""
        return self._get(API + path + q)[0]

    def pages(self, path: str, limit: int = 3, **params):
        out = []
        for page in range(1, limit + 1):
            got = self.get(path, per_page=100, page=page, **params)
            if not got:
                break
            out += got
            if len(got) < 100:
                break
        return out


# ─────────────────────────────────────────────────────────────────────────────
# Sampling and reading
# ─────────────────────────────────────────────────────────────────────────────

def months(start: str, end: str) -> list:
    y, m = map(int, start.split("-"))
    ey, em = map(int, end.split("-"))
    out = []
    while (y, m) <= (ey, em):
        last = [31, 29 if y % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
        out.append((f"{y:04d}-{m:02d}", f"{y:04d}-{m:02d}-01", f"{y:04d}-{m:02d}-{last:02d}"))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def sample(gh: GitHub, agent: str, month: tuple, per: int, search_pause: float = 2.2) -> list:
    """Up to PER pull requests by AGENT created in MONTH: one search page chosen at random (seeded by agent and
    month) among those GitHub will return, then PER of its items at random."""
    label, a, b = month
    q = f"is:pr is:public author:app/{AGENTS[agent]} created:{a}..{b}"
    first = gh.get("/search/issues", q=q, per_page=1)
    gh.sleep(search_pause)
    total = (first or {}).get("total_count", 0)
    if not total:
        return []
    r = random.Random(f"prindex-{agent}-{label}")
    page = r.randint(1, max(1, min(10, math.ceil(total / 100))))
    got = gh.get("/search/issues", q=q, per_page=100, page=page, sort="created", order="desc")
    gh.sleep(search_pause)
    items = (got or {}).get("items", [])
    r.shuffle(items)
    return [{"agent": agent, "month": label, "total_in_month": total, "repo": it["repository_url"].split("/repos/")[1],
             "number": it["number"], "created_at": it["created_at"],
             "merged_at": (it.get("pull_request") or {}).get("merged_at")} for it in items[:per]]


def codeowners_at(gh: GitHub, repo: str, ref: str) -> tuple:
    for loc in CO.LOCATIONS:
        got = gh.get(f"/repos/{repo}/contents/{loc}", ref=ref)
        if got and got.get("encoding") == "base64":
            return loc, base64.b64decode(got["content"]).decode("utf-8", "replace")
    return None, ""


def read_pr(gh: GitHub, s: dict, has_codeowners: Callable) -> dict:
    row = dict(s)
    if not has_codeowners(s["repo"]):
        return dict(row, codeowners=False)
    pr = gh.get(f"/repos/{s['repo']}/pulls/{s['number']}")
    if not pr:
        return dict(row, codeowners=True, missing=True)
    base, head = pr["base"]["sha"], pr["head"]["sha"]
    loc, text = codeowners_at(gh, s["repo"], base)
    if not loc:
        return dict(row, codeowners=False, base_sha=base, note="no CODEOWNERS at the base commit")
    files = [f["filename"] for f in gh.pages(f"/repos/{s['repo']}/pulls/{s['number']}/files")]
    reviews = gh.pages(f"/repos/{s['repo']}/pulls/{s['number']}/reviews")
    reg = CO.compile_register(text, loc, ref=base, commit=base)
    approvals = CO.approvals_from_reviews(reviews)
    actor = "@" + pr["user"]["login"].lower()
    cert = CO.gate(reg, files, actor, approvals, head=head, base=base)
    stale = CO.gate(reg, files, actor, approvals, head=head, stale_ok=True, base=base)
    owned = [d for d in cert["decisions"] if d["owners"]]
    return dict(row, codeowners=True, codeowners_location=loc, codeowners_sha256=reg["codeowners_sha256"],
                base_sha=base, head_sha=head, author=pr["user"]["login"], merged=bool(pr.get("merged")),
                merged_by=(pr.get("merged_by") or {}).get("login"), files=len(files),
                owned_files=len(owned), owners=sorted({o for d in owned for o in d["owners"]}),
                team_owned=any("/" in o for d in owned for o in d["owners"]),
                approvals=len(approvals), approvers=[a["by"] for a in approvals],
                verdict_head=cert["summary"]["verdict"], verdict_any_commit=stale["summary"]["verdict"],
                blocked_files=cert["summary"]["blocked"],
                unresolved_teams=sorted({t for d in cert["decisions"] for t in d.get("teams_unknown", [])}))


NO_APPROVAL = ("no approval, merged by the agent itself",
               "no approval, merged by someone not a listed owner",
               "no approval, merged by other automation",
               "no approval, team owner, merger membership not public",
               "no approval, merged by a listed owner")
STRICT = NO_APPROVAL[:2]          # nobody with a visible right to approve took part
UNCERTAIN = NO_APPROVAL[2:4]      # cannot be settled from public data


def _owner_users(r: dict) -> set:
    return {o.lstrip("@").lower() for o in r.get("owners", []) if o.startswith("@") and "/" not in o}


def _is_agent_self(r: dict, who: str) -> bool:
    app = AGENTS.get(r.get("agent"), "").lower()
    return bool(who) and who in {(r.get("author") or "").lower(), app, app + "[bot]"}


def classify(r: dict) -> str:
    """For a pull request in a repository with CODEOWNERS."""
    if not r.get("owned_files"):
        return "touched no owned file"
    if r["verdict_any_commit"] == "ALLOW":
        return "approved by an owner"
    if r["approvals"] == 0:
        who = (r.get("merged_by") or "").lower()
        if who in _owner_users(r):
            return "no approval, merged by a listed owner"
        if _is_agent_self(r, who):
            return "no approval, merged by the agent itself"
        if r.get("team_owned"):
            return "no approval, team owner, merger membership not public"
        if not who or who.endswith("[bot]"):
            return "no approval, merged by other automation"
        return "no approval, merged by someone not a listed owner"
    if r["team_owned"]:
        return "approved, owner team membership not public"
    return "approved, but not by a listed owner"


def run(out: str, start: str, end: str, per: int, gh: Optional[GitHub] = None, agents=tuple(AGENTS)) -> int:
    gh = gh or GitHub()
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "rows.jsonl")
    done = set()
    if os.path.exists(path):
        done = {(r["repo"], r["number"]) for r in map(json.loads, open(path)) if r}
    cache_path = os.path.join(out, "repos.json")
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}

    def has_codeowners(repo):
        if repo not in cache:
            cache[repo] = gh.get(f"/repos/{repo}/codeowners/errors") is not None
            json.dump(cache, open(cache_path, "w"))
        return cache[repo]

    n = 0
    with open(path, "a") as fh:
        for month in months(start, end):
            for agent in agents:
                for s in sample(gh, agent, month, per):
                    if (s["repo"], s["number"]) in done:
                        continue
                    try:
                        row = read_pr(gh, s, has_codeowners)
                    except Exception as e:                    # one unreadable pull request never stops the run
                        row = dict(s, error=str(e)[:200])
                    row["read_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                    fh.write(json.dumps(row, sort_keys=True) + "\n")
                    fh.flush()
                    done.add((s["repo"], s["number"]))
                    n += 1
            print(f"  {month[0]}: {n} pull requests read so far, {gh.calls} API calls", file=sys.stderr)
    return n


# ─────────────────────────────────────────────────────────────────────────────
# Summary and manifest
# ─────────────────────────────────────────────────────────────────────────────

def wilson(k: int, n: int) -> list:
    if not n:
        return [None, None]
    z, p = 1.96, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - h, 4), round(c + h, 4)]


def summary(rows: list) -> dict:
    ok = [r for r in rows if "error" not in r and not r.get("missing")]
    co = [r for r in ok if r.get("codeowners") and "owned_files" in r]
    touched = [r for r in co if r["owned_files"]]
    merged = [r for r in touched if r["merged"]]
    cls = {}
    for r in merged:
        cls[classify(r)] = cls.get(classify(r), 0) + 1
    strict = sum(cls.get(c, 0) for c in STRICT)
    upper = strict + sum(cls.get(c, 0) for c in UNCERTAIN)
    by_agent = {}
    for a in AGENTS:
        m = [r for r in merged if r["agent"] == a]
        k = sum(1 for r in m if classify(r) in STRICT)
        by_agent[a] = {"merged_touching_owned": len(m), "no_entitled_approval": k,
                       "share": round(k / len(m), 4) if m else None}
    dates = sorted(r["created_at"][:10] for r in ok)
    return {"schema": SCHEMA + "/summary", "pull_requests_read": len(rows), "errors": len(rows) - len(ok),
            "created_from": dates[0] if dates else None, "created_to": dates[-1] if dates else None,
            "months": len({r["month"] for r in ok}), "repositories": len({r["repo"] for r in ok}),
            "in_repos_with_codeowners": len(co), "touched_owned_files": len(touched), "merged_touching_owned": len(merged),
            "merged_by_class": cls,
            "merged_with_no_entitled_approval": {"k": strict, "n": len(merged),
                                                 "share": round(strict / len(merged), 4) if merged else None,
                                                 "ci95": wilson(strict, len(merged)),
                                                 "upper_k": upper,
                                                 "upper_share": round(upper / len(merged), 4) if merged else None},
            "merged_by_agent_itself": cls.get(NO_APPROVAL[0], 0),
            "by_agent": by_agent}


def load(out: str) -> list:
    return [json.loads(x) for x in open(os.path.join(out, "rows.jsonl")) if x.strip()]


def manifest(out: str) -> dict:
    """What to seal: the fingerprint of the rows and their summary, never the rows themselves."""
    data = open(os.path.join(out, "rows.jsonl"), "rb").read()
    s = summary(load(out))
    return {"dataset": "agent pull request index", "schema": SCHEMA, "rows_sha256": hashlib.sha256(data).hexdigest(),
            "pull_requests_read": s["pull_requests_read"], "created_from": s["created_from"],
            "created_to": s["created_to"], "repositories": s["repositories"],
            "merged_touching_owned": s["merged_touching_owned"],
            "merged_with_no_entitled_approval": s["merged_with_no_entitled_approval"],
            "merged_by_agent_itself": s["merged_by_agent_itself"], "data": "available on request"}


def render(s: dict) -> str:
    m = s["merged_with_no_entitled_approval"]
    lines = [f"{s['pull_requests_read']} agent pull requests read, created {s['created_from']} to {s['created_to']}, "
             f"in {s['repositories']} repositories ({s['errors']} unreadable).",
             f"  in repositories with CODEOWNERS:            {s['in_repos_with_codeowners']}",
             f"  changed a file owned by someone else:       {s['touched_owned_files']}",
             f"  ... and were merged:                        {s['merged_touching_owned']}"]
    for k, v in sorted(s["merged_by_class"].items(), key=lambda kv: -kv[1]):
        lines.append(f"      {k:56s} {v}")
    if m["n"]:
        lines.append(f"  merged with no approval from anyone entitled to give it: {m['k']} of {m['n']} = {m['share']:.1%} "
                     f"(95% CI {m['ci95'][0]:.1%} to {m['ci95'][1]:.1%}; cases cluster by repository, so wider)")
        lines.append(f"    of which the agent merged its own change:   {s['merged_by_agent_itself']}")
        lines.append(f"    at most, counting cases public data cannot settle: {m['upper_k']} of {m['n']} = {m['upper_share']:.1%}")
        lines.append("    (branch protection is not public: this counts missing approval, not broken rules)")
    lines.append("  by agent (merged, touching owned files; share with no entitled approval; small groups, do not rank):")
    for a, v in s["by_agent"].items():
        lines.append(f"      {a:8s} {v['merged_touching_owned']:5d}   " + (f"{v['share']:.1%}" if v["share"] is not None else "-"))
    return "\n".join(lines)


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]

    def opt(name, default=None):
        return rest[rest.index(name) + 1] if name in rest else default
    if cmd == "run":
        out = opt("--out", "prindex")
        n = run(out, opt("--from", "2025-10"), opt("--to", time.strftime("%Y-%m")), int(opt("--per", 40)))
        print(f"{n} new pull requests read -> {out}/rows.jsonl")
        print(render(summary(load(out))))
        return 0
    if cmd == "summary":
        s = summary(load(rest[0]))
        print(json.dumps(s, indent=1) if "--json" in rest else render(s))
        return 0
    if cmd == "manifest":
        print(json.dumps(manifest(rest[0]), indent=1))
        return 0
    if cmd == "review":
        from contradish.prreview import main as _review
        return _review(rest)
    if cmd == "baseline":
        from contradish.prbaseline import main as _baseline
        return _baseline(rest)
    print(f"unknown: prindex {cmd}. run, summary, manifest or baseline")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
