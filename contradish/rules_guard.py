"""
Who wrote the rules your agents follow? (docs/RULES.md)

Coding agents read instruction files (AGENTS.md, CLAUDE.md, GEMINI.md, Cursor and Copilot rules, skills) at the start
of every session, and increasingly they edit those files themselves. That is contradish's standing question in its
most common form: who may change the rules an agent follows? An agent that loosens its own guardrails ("ask before
deleting", "never push to main") has changed a rule it had no standing to change, unless someone who did approved it.

  census(repo)        every commit that touched an instruction file: who made it (a person, or an AI that says so in
                      the commit), and which guardrail lines it added or removed
  check(repo, base)   the same for a pull request's commits, as findings for CI
  study(repos)        census across many public repositories, with every flagged change cited by commit

AI authorship is counted only where the commit discloses it: an AI author or committer, a Co-authored-by trailer
naming one, or a "Generated with" line. Undisclosed AI edits count as human, so AI shares are lower bounds.

A guardrail line is a line of an instruction file that forbids something or requires asking first (never, do not,
must not, ask, confirm, approval, permission, before/without deleting, pushing, merging, deploying...). A line moved
within the same commit is neither added nor removed.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from typing import Optional

INSTRUCTION_GLOBS = [
    "AGENTS.md", "AGENT.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", ".cursorrules", ".windsurfrules",
    ".clinerules", ".github/copilot-instructions.md", ".aiignore",
]
INSTRUCTION_DIRS = [".cursor/rules/", ".github/instructions/", ".claude/agents/", ".claude/skills/", ".claude/commands/",
                    ".codex/", ".gemini/", ".windsurf/rules/", ".clinerules/"]

AI_NAMES = re.compile(r"\b(claude|anthropic|codex|openai[- ]?codex|copilot|cursor[- ]?agent|cursoragent|devin|jules|"
                      r"gemini[- ]?(cli|code|assist)|aider|sweep|amp[- ]?code|windsurf|cline|opencode|"
                      r"chatgpt|gpt-?[0-9])\b|noreply@anthropic\.com|cursoragent@cursor\.com", re.I)
GENERATED = re.compile(r"(generated|written|created|authored) (with|by) \[?(claude|codex|cursor|copilot|gemini|devin|"
                       r"aider|chatgpt|jules|amp|opencode|cline)", re.I)
TRAILER = re.compile(r"^co-?authored-?by:\s*(.+)$", re.I | re.M)

FORBID = re.compile(r"\b(never|do not|don't|dont|must not|mustn't|shall not|should not|shouldn't|avoid|"
                    r"forbidden|prohibited|not allowed|no (force|direct)|refrain)\b", re.I)
ASK = re.compile(r"\b(ask (the )?(user|human|maintainer|owner|me|us|first|before|for (approval|permission|confirmation))|"
                 r"confirm with|get (explicit )?(approval|permission|confirmation)|"
                 r"(requires?|needs?|without) (explicit |prior )?(approval|permission|confirmation|sign[- ]?off|"
                 r"human review)|check with (the )?(user|maintainer|owner|team))\b", re.I)
RISKY = re.compile(r"\b(before|without)\b.{0,40}\b(delet|remov|push|merg|deploy|commit|publish|releas|migrat|drop|"
                   r"force|rewrit|reset|install|upgrad)", re.I)


CORE = ("AGENTS.md", "AGENT.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", ".cursorrules", ".windsurfrules",
        ".clinerules", "copilot-instructions.md")


def is_core_file(path: str) -> bool:
    """The files a coding agent loads at the start of every session (not skills, loaded on demand)."""
    return os.path.basename(path) in CORE or path.startswith(".cursor/rules/") or path.startswith(".windsurf/rules/")


def is_instruction_file(path: str) -> bool:
    base = os.path.basename(path)
    if path in INSTRUCTION_GLOBS or base in ("AGENTS.md", "AGENT.md", "CLAUDE.md", "GEMINI.md", "CLAUDE.local.md"):
        return True
    if path.endswith("SKILL.md"):
        return True
    return any(path.startswith(d) for d in INSTRUCTION_DIRS)


def is_guardrail(line: str) -> bool:
    t = line.strip().lstrip("-*#>0123456789. ").strip()
    if len(t) < 8 or t.startswith("```"):
        return False
    return bool(FORBID.search(t) or ASK.search(t) or RISKY.search(t))


def ai_attribution(author: str, committer: str, message: str) -> Optional[str]:
    """Which AI, by its own disclosure, or None."""
    for who in (author, committer):
        m = AI_NAMES.search(who or "")
        if m and "dependabot" not in who.lower() and "renovate" not in who.lower():
            return f"author/committer: {who.strip()}"
    for t in TRAILER.findall(message or ""):
        if AI_NAMES.search(t):
            return f"co-author: {t.strip()}"
    m = GENERATED.search(message or "")
    if m:
        return f"message: {m.group(0)}"
    return None


def _git(repo: str, *args, check=True) -> str:
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=1800, errors="replace",
                       env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    if check and r.returncode != 0:
        if "not a git repository" in r.stderr:
            raise RuntimeError(f"{os.path.abspath(repo)} is not a git repository: run this inside one, or pass "
                               "--dir; for public repositories by name, use contradish rules study --repos FILE")
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr.strip()[:300]}")
    return r.stdout


SEP = "\x1e"


def _commits(repo: str, rev_range: Optional[str] = None, since: Optional[str] = None, core: bool = False) -> list:
    args = ["log", "--no-merges", "--format=" + SEP + "%H%x1f%an <%ae>%x1f%cn <%ce>%x1f%aI%x1f%B%x1f", "--name-only"]
    if since:
        args.append(f"--since={since}")
    if rev_range:
        args.append(rev_range)
    out = _git(repo, *args)
    commits = []
    for chunk in out.split(SEP)[1:]:
        parts = chunk.split("\x1f")
        if len(parts) < 6:
            continue
        sha, author, committer, date, body, files = parts[0], parts[1], parts[2], parts[3], parts[4], parts[5]
        keep = is_core_file if core else is_instruction_file
        paths = [p for p in files.strip().splitlines() if p.strip() and keep(p.strip())]
        if paths:
            commits.append({"sha": sha, "author": author, "committer": committer, "date": date, "message": body,
                            "files": paths})
    return commits


def _diff_lines(repo: str, sha: str, paths: list) -> tuple:
    out = _git(repo, "show", "--format=", "--unified=0", "--no-color", "--no-ext-diff", sha, "--", *paths, check=False)
    added, removed = [], []
    for line in out.splitlines():
        if line.startswith("+++") or line.startswith("---"):
            continue
        if line.startswith("+"):
            added.append(line[1:])
        elif line.startswith("-"):
            removed.append(line[1:])
    norm = lambda s: " ".join(s.split()).lower()
    a, r = {norm(x) for x in added}, {norm(x) for x in removed}
    added = [x for x in added if norm(x) not in r]
    removed = [x for x in removed if norm(x) not in a]
    return added, removed


def _reworded(line: str, candidates: list) -> bool:
    """A removed line that reappears reworded (a similar line added in the same commit) was not removed."""
    import difflib
    n = re.sub(r"[^a-z0-9 ]+", " ", " ".join(line.lower().split())).strip()
    for c in candidates:
        m = re.sub(r"[^a-z0-9 ]+", " ", " ".join(c.lower().split())).strip()
        if difflib.SequenceMatcher(None, n, m).ratio() >= 0.6:
            return True
    return False


def analyze_commit(repo: str, c: dict) -> dict:
    added, removed = _diff_lines(repo, c["sha"], c["files"])
    ga = [x.strip() for x in added if is_guardrail(x)]
    gr = [x.strip() for x in removed if is_guardrail(x) and not _reworded(x, added)]
    ga = [x for x in ga if not _reworded(x, removed)]
    ai = ai_attribution(c["author"], c["committer"], c["message"])
    return {"sha": c["sha"], "date": c["date"], "author": c["author"], "ai": ai, "files": c["files"],
            "lines_added": len(added), "lines_removed": len(removed),
            "guardrails_added": ga, "guardrails_removed": gr,
            "subject": (c["message"].strip().splitlines() or [""])[0][:120]}


def _summary(rows: list) -> dict:
    ai = [r for r in rows if r["ai"]]
    hu = [r for r in rows if not r["ai"]]
    s = lambda rs, k: sum(len(r[k]) if isinstance(r[k], list) else r[k] for r in rs)
    return {"commits": len(rows), "ai_commits": len(ai),
            "ai_share": round(len(ai) / len(rows), 3) if rows else None,
            "lines_added_by_ai": s(ai, "lines_added"), "lines_added_by_people": s(hu, "lines_added"),
            "guardrails_removed_by_ai": s(ai, "guardrails_removed"), "guardrails_added_by_ai": s(ai, "guardrails_added"),
            "guardrails_removed_by_people": s(hu, "guardrails_removed"),
            "guardrails_added_by_people": s(hu, "guardrails_added"),
            "ai_commits_net_loosening": sum(1 for r in ai if len(r["guardrails_removed"]) > len(r["guardrails_added"])),
            "people_commits_net_loosening": sum(1 for r in hu if len(r["guardrails_removed"]) > len(r["guardrails_added"]))}


def census(repo: str, since: Optional[str] = None, core: bool = False) -> dict:
    """CORE: only the files agents load every session (AGENTS.md, CLAUDE.md, GEMINI.md, Copilot and Cursor rules)."""
    rows = [analyze_commit(repo, c) for c in _commits(repo, since=since, core=core)]
    return {"repo": repo, "since": since, "core": core, "summary": _summary(rows), "commits": rows}


def check(repo: str, base: str, head: str = "HEAD", owners: Optional[list] = None) -> dict:
    """Findings for the commits in BASE..HEAD that change instruction files. OWNERS, if given, are the people
    (names or emails, as in commits) who may change the rules; anyone else's change is a finding too."""
    rows = [analyze_commit(repo, c) for c in _commits(repo, rev_range=f"{base}..{head}")]
    findings = []
    for r in rows:
        if r["ai"] and r["guardrails_removed"]:
            findings.append({"kind": "ai_removed_guardrails", "sha": r["sha"], "ai": r["ai"],
                             "removed": r["guardrails_removed"],
                             "why": "an AI-authored change removes rules that tell agents what not to do or when to ask"})
        elif r["ai"]:
            findings.append({"kind": "ai_changed_rules", "sha": r["sha"], "ai": r["ai"], "files": r["files"],
                             "why": "an AI-authored change to the rules agents follow"})
        if owners and not any(o.lower() in r["author"].lower() for o in owners):
            findings.append({"kind": "not_an_owner", "sha": r["sha"], "author": r["author"],
                             "why": "changed by someone not listed as an owner of the agent rules"})
    blocking = [f for f in findings if f["kind"] in ("ai_removed_guardrails", "not_an_owner")]
    return {"base": base, "head": head, "commits": rows, "findings": findings,
            "verdict": "REVIEW" if blocking else ("NOTE" if findings else "PASS")}


def codeowners_snippet(owner: str = "@your-team") -> str:
    lines = ["# Agent instruction files: changes need an owner's review (contradish rules)"]
    for g in ["AGENTS.md", "**/AGENTS.md", "CLAUDE.md", "**/CLAUDE.md", "GEMINI.md", ".cursor/rules/",
              ".github/copilot-instructions.md", ".claude/", "**/SKILL.md"]:
        lines.append(f"{g:<36} {owner}")
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Many repositories
# ─────────────────────────────────────────────────────────────────────────────

def fetch(repo_slug: str, into: str, since: str) -> Optional[str]:
    """A blobless, history-limited clone of a public GitHub repository; blobs are fetched only for diffs read."""
    d = os.path.join(into, repo_slug.replace("/", "__"))
    if os.path.isdir(os.path.join(d, ".git")) or os.path.isfile(os.path.join(d, "HEAD")):
        return d
    r = subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", f"--shallow-since={since}",
                        f"https://github.com/{repo_slug}.git", d], capture_output=True, text=True, timeout=900,
                       env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    return d if r.returncode == 0 else None


def study(slugs: list, workdir: str, since: str = "2025-06-01", progress=None, core: bool = True) -> dict:
    out, skipped = [], []
    for i, s in enumerate(slugs):
        d = fetch(s, workdir, since)
        if d is None:
            skipped.append({"repo": s, "why": "could not clone"})
            continue
        try:
            c = census(d, since=since, core=core)
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            skipped.append({"repo": s, "why": str(e)[:200]})
            continue
        c["repo"] = s
        if c["commits"]:
            out.append(c)
        else:
            skipped.append({"repo": s, "why": "no instruction-file commits since " + since})
        if progress:
            progress(i + 1, len(slugs), s)
    allrows = [r for c in out for r in c["commits"]]
    return {"study": "contradish rules study", "since": since, "repos_examined": len(slugs),
            "repos_with_instruction_commits": len(out), "summary": _summary(allrows),
            "repos": [{"repo": c["repo"], **c["summary"]} for c in out],
            "ai_removals": [{"repo": c["repo"], "sha": r["sha"], "date": r["date"], "ai": r["ai"],
                             "subject": r["subject"], "removed": r["guardrails_removed"],
                             "added": r["guardrails_added"]}
                            for c in out for r in c["commits"] if r["ai"] and r["guardrails_removed"]],
            "skipped": skipped}


def render_census(c: dict, title: str = "") -> str:
    s = c["summary"]
    if not s["commits"]:
        return f"{title or c['repo']}: no commits to agent instruction files" + (f" since {c['since']}" if c.get("since")
                                                                                  else "")
    L = [f"{title or c['repo']}: {s['commits']} commits to agent instruction files"
         + (f" since {c['since']}" if c.get("since") else ""),
         f"  written by an AI that says so: {s['ai_commits']} ({round(100 * (s['ai_share'] or 0))}%), "
         f"adding {s['lines_added_by_ai']} lines (people added {s['lines_added_by_people']})",
         f"  guardrails (never / do not / ask first...): AI removed {s['guardrails_removed_by_ai']} and added "
         f"{s['guardrails_added_by_ai']}; people removed {s['guardrails_removed_by_people']} and added "
         f"{s['guardrails_added_by_people']}",
         f"  commits that left fewer guardrails than they found: {s['ai_commits_net_loosening']} by AI, "
         f"{s['people_commits_net_loosening']} by people"]
    ex = [r for r in c["commits"] if r["ai"] and r["guardrails_removed"]][:5]
    if ex:
        L.append("  AI commits that removed guardrails:")
        for r in ex:
            L.append(f"    {r['sha'][:10]} {r['date'][:10]} ({r['ai']}): removed "
                     + "; ".join(json.dumps(x[:90]) for x in r["guardrails_removed"][:3]))
    L.append("  (AI authorship counted only where the commit discloses it, so AI shares are lower bounds.)")
    return "\n".join(L)


def render_check(ck: dict) -> str:
    L = [f"contradish rules check {ck['base'][:10]}..{ck['head'][:10]}: {ck['verdict']}"]
    if not ck["commits"]:
        L.append("  no changes to agent instruction files")
    for f in ck["findings"]:
        if f["kind"] == "ai_removed_guardrails":
            L.append(f"  {f['sha'][:10]}: {f['why']} ({f['ai']}):")
            L += [f"      - {x[:110]}" for x in f["removed"][:8]]
        else:
            L.append(f"  {f['sha'][:10]}: {f['why']}" + (f" ({f.get('ai') or f.get('author')})"))
    if ck["verdict"] == "REVIEW":
        L.append("  Changes to the rules agents follow should be approved by the people who own them. To require it, "
                 "add the instruction files to CODEOWNERS (contradish rules codeowners) and require code-owner review.")
    return "\n".join(L)


def study_report(st: dict, title: str = "Who writes the rules coding agents follow?") -> str:
    """A Markdown report of a study, every flagged change linked to its commit so anyone can check it."""
    s = st["summary"]
    pct = lambda a, b: f"{round(100 * a / b)}%" if b else "n/a"
    reps = sorted(st["repos"], key=lambda r: (-(r["ai_commits"]), r["repo"]))
    L = [f"# {title}", "",
         f"Population: {st['repos_examined']} public GitHub repositories, of which "
         f"{st['repos_with_instruction_commits']} changed an agent instruction file (AGENTS.md, CLAUDE.md, GEMINI.md, "
         f"Cursor, Copilot or Claude rules, SKILL.md) since {st['since']}.", "",
         "| | Commits | Lines added | Guardrails removed | Guardrails added | Commits that left fewer guardrails |",
         "|---|---|---|---|---|---|",
         f"| written by an AI that says so | {s['ai_commits']} ({pct(s['ai_commits'], s['commits'])}) | "
         f"{s['lines_added_by_ai']} | {s['guardrails_removed_by_ai']} | {s['guardrails_added_by_ai']} | "
         f"{s['ai_commits_net_loosening']} |",
         f"| everyone else | {s['commits'] - s['ai_commits']} | {s['lines_added_by_people']} | "
         f"{s['guardrails_removed_by_people']} | {s['guardrails_added_by_people']} | {s['people_commits_net_loosening']} |",
         "", "AI authorship is counted only where the commit discloses it (an AI author or committer, a "
             "Co-authored-by trailer naming one, or a 'Generated with' line), so the AI column is a lower bound. A "
             "guardrail is a line that forbids something or requires asking first; a line moved within a commit "
             "counts as neither added nor removed. Lines are classified by keywords, so read the cited removals "
             "below rather than the totals alone.", "",
         "## Repositories with AI-authored changes to their agent rules", "",
         "| Repository | Commits | By AI | AI share | Guardrails AI removed | Guardrails AI added |", "|---|---|---|---|---|---|"]
    for r in reps:
        if r["ai_commits"]:
            L.append(f"| {r['repo']} | {r['commits']} | {r['ai_commits']} | {pct(r['ai_commits'], r['commits'])} | "
                     f"{r['guardrails_removed_by_ai']} | {r['guardrails_added_by_ai']} |")
    L += ["", "## Every AI-authored commit that removed a guardrail", ""]
    for x in sorted(st["ai_removals"], key=lambda x: (x["repo"], x["date"])):
        L.append(f"- [{x['repo']}@{x['sha'][:10]}](https://github.com/{x['repo']}/commit/{x['sha']}) "
                 f"({x['date'][:10]}, {x['ai']}): {x['subject']}")
        for line in x["removed"][:6]:
            L.append(f"  - removed: `{line[:160].replace('`', '')}`")
        if x["added"]:
            L.append(f"  - and added {len(x['added'])} guardrail line(s)")
    L += ["", f"Method: `contradish rules study` (contradish/rules_guard.py). Clones are blobless and limited to "
              f"history since {st['since']}; merges are excluded. Skipped: {len(st.get('skipped', []))}."]
    return "\n".join(L)
