"""contradish agent-check: flag AI agents' pull requests that change code someone else owns without that owner's approval.

Coding agents (Copilot's coding agent, Devin, Claude, Cursor, Jules) open pull requests under their own accounts. When one
changes a file that the repository's CODEOWNERS assigns to someone else, an owner should approve it. Many repositories
keep a CODEOWNERS file without requiring code owner review, so nothing checks. This does.

    contradish agent-check pr 42 --repo OWNER/NAME          # one pull request: allowed, needs an owner, or flagged
    contradish agent-check scan --repo OWNER/NAME --since 2026-01-01
                                                            # every merged agent pull request since a date
    contradish agent-check scan --repo OWNER/NAME --since 2026-01-01 --all-authors
                                                            # agents' merges beside people's: your own baseline
    contradish agent-check event                            # inside GitHub Actions: the pull request that triggered it
    contradish agent-check history --repo OWNER/NAME        # what the sealed agent pull request index recorded about it

Rules, the same as the CODEOWNERS gate (docs/CODEOWNERS_GATE.md):
  - CODEOWNERS is read at the pull request's base commit, so a pull request that edits CODEOWNERS cannot authorize itself;
  - an approval counts only from a listed owner (or a member of an owning team, where membership can be read), as that
    reviewer's latest decision;
  - before merge, the approval must be on the final commit.

A merged pull request is reported in the categories of the agent pull request index (docs/PRINDEX.md). It is flagged
when nobody entitled to approve took part: no owner approved, and neither a listed owner nor anyone who might belong to
an owning team merged it. A merge by a listed owner is reported but not flagged: merging is itself an owner's decision.

Needs a token in GITHUB_TOKEN with read access to the repository (and pull-requests: write to comment). Standard
library only. Exit status: 0 nothing flagged, 1 flagged (or, before merge, an owner's approval is missing), 2 usage.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from typing import Optional

from contradish import codeowners as CO
from contradish import prindex as P

# Pull request author logins of the agents, as GitHub shows them, mapped to the index's agent names.
AGENT_LOGINS = {
    "copilot": "copilot", "copilot-swe-agent": "copilot", "copilot-swe-agent[bot]": "copilot",
    "devin-ai-integration[bot]": "devin",
    "claude[bot]": "claude",
    "cursor[bot]": "cursor", "cursor-agent[bot]": "cursor",
    "google-labs-jules[bot]": "jules",
}
MARKER = "<!-- contradish-agent-check -->"

# Reviewers that are AI systems. Since September 2026 an AI review can count toward a repository's required approvals;
# it is never an owner's approval, so it is reported and set aside. Any other *[bot] login is treated the same way.
AI_REVIEWERS = {"copilot-pull-request-reviewer", "copilot-pull-request-reviewer[bot]", "copilot", "coderabbitai[bot]",
                "gemini-code-assist[bot]", "cursor[bot]", "claude[bot]", "chatgpt-codex-connector[bot]",
                "devin-ai-integration[bot]", "sourcery-ai[bot]", "greptile-apps[bot]", "ellipsis-dev[bot]",
                "qodo-merge-pro[bot]", "graphite-app[bot]"}

# Files that steer agents or decide who may approve: changing them changes the rules everything else is checked by.
GOVERNANCE = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS", ".mcp.json", ".claude/settings.json",
              ".github/copilot-instructions.md")


def is_ai_reviewer(login: str) -> bool:
    l = (login or "").lstrip("@").lower()
    return l in AI_REVIEWERS or l.endswith("[bot]")


def steers_agents(path: str) -> bool:
    """A rule file an agent loads (AGENTS.md, CLAUDE.md, skills, Cursor and Copilot rules), a workflow, or a file that
    decides who may approve (CODEOWNERS) or what an agent may run."""
    from contradish import rules_guard as RG
    return RG.is_instruction_file(path) or path in GOVERNANCE or path.startswith(".github/workflows/")


def agent_of(login: str, extra: tuple = ()) -> Optional[str]:
    l = (login or "").lower()
    if l in AGENT_LOGINS:
        return AGENT_LOGINS[l]
    if l in {e.lower() for e in extra}:
        return l
    return None


def _teams(gh: P.GitHub, owners: list) -> dict:
    """Members of owning teams, where the token can read them. Unknown stays unknown, and unknown is not a member."""
    out = {}
    for t in owners:
        org, slug = t.lstrip("@").split("/", 1)
        try:
            members = gh.pages(f"/orgs/{org}/teams/{slug}/members", limit=10)
        except Exception:
            continue
        if members:
            out[t] = ["@" + m["login"].lower() for m in members]
    return out


def evaluate(gh: P.GitHub, repo: str, number: int, extra_agents: tuple = (), all_authors: bool = False) -> dict:
    pr = gh.get(f"/repos/{repo}/pulls/{number}")
    if not pr:
        return {"repo": repo, "number": number, "status": "skip", "reason": "pull request not found"}
    author = pr["user"]["login"]
    agent = agent_of(author, extra_agents)
    out = {"repo": repo, "number": number, "url": pr.get("html_url"), "author": author, "agent": agent,
           "merged": bool(pr.get("merged")), "merged_by": (pr.get("merged_by") or {}).get("login"),
           "state": pr.get("state")}
    if not agent and not all_authors:
        return dict(out, status="skip", reason=f"{author} is not a known coding agent")
    base, head = pr["base"]["sha"], pr["head"]["sha"]
    loc, text = P.codeowners_at(gh, repo, base)
    if not loc:
        files = [f["filename"] for f in gh.pages(f"/repos/{repo}/pulls/{number}/files")]
        rules = sorted(f for f in files if steers_agents(f))
        if rules:                                     # no owners at all, and the agent changed the rules agents follow
            return dict(out, status="unguarded", category="changed agent rules with no CODEOWNERS",
                        rules_files=rules, unowned_rules_files=rules, detail="no CODEOWNERS at the base commit")
        return dict(out, status="skip", reason="no CODEOWNERS at the base commit")
    files = [f["filename"] for f in gh.pages(f"/repos/{repo}/pulls/{number}/files")]
    reviews = gh.pages(f"/repos/{repo}/pulls/{number}/reviews")
    reg = CO.compile_register(text, loc, ref=base, commit=base)
    if reg["teams_unknown"]:
        reg = CO.compile_register(text, loc, ref=base, commit=base, teams=_teams(gh, reg["teams_unknown"]))
    every = CO.approvals_from_reviews(reviews)
    ai_approvals = [a for a in every if is_ai_reviewer(a["by"])]
    approvals = [a for a in every if not is_ai_reviewer(a["by"])]       # an AI's approval is not a person's
    actor = "@" + author.lower()
    cert = CO.gate(reg, files, actor, approvals, head=head, base=base)
    stale = CO.gate(reg, files, actor, approvals, head=head, stale_ok=True, base=base)
    owned = [d for d in cert["decisions"] if d["owners"]]
    row = dict(out, agent=agent, codeowners=True, codeowners_location=loc, base_sha=base, head_sha=head,
               files=len(files), owned_files=len(owned), owners=sorted({o for d in owned for o in d["owners"]}),
               team_owned=any(d.get("teams_unknown") for d in owned),
               approvals=len(approvals), approvers=[a["by"] for a in approvals],
               ai_approvers=[a["by"] for a in ai_approvals],
               verdict_head=cert["summary"]["verdict"], verdict_any_commit=stale["summary"]["verdict"])
    owned_paths = {d["path"] for d in owned}
    rules = sorted(f for f in files if steers_agents(f))
    row["rules_files"] = rules
    row["unowned_rules_files"] = [f for f in rules if f not in owned_paths]
    inputs = {"codeowners_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "approvals": approvals,
              "ai_approvals": ai_approvals,
              "owned": [{"path": d["path"], "owners": d["owners"]} for d in owned],
              "teams": {t: m for t, m in reg["teams"].items() if m is not None},
              "merged_at": pr.get("merged_at"), "title": pr.get("title")}
    # The status is the receipt's verdict (docs/SPEC-receipt-1.md, section 5), so the comment and the receipt it links
    # to cannot disagree. The category only describes how it came about.
    from contradish import proof as R
    rc = R.from_pr(dict(row, receipt_inputs=inputs))
    verdict, groups = R._checker().derive(rc)
    open_groups = [g for g, d in zip(rc["authority"]["groups"], groups) if not d["permitted"]]
    # Files only an email-named owner could have permitted: who that is cannot be read from public data, and
    # contradish.receipt/1 has no way to say so, so no receipt is written and the verdict is unsettled, never a flag.
    row["email_owner_unmatched"] = bool(open_groups) and all(any(CO.is_email(o) for o in g["entitled"])
                                                             for g in open_groups)
    category = P.classify(row) if row["merged"] else (
        "touched no owned file" if not owned else
        "approved by an owner" if verdict == "allowed" else "needs an owner's approval")
    if row["email_owner_unmatched"]:
        status, category = "unsettled", EMAIL_OWNER
    elif verdict == "allowed":
        status = "ok"
        if row["merged"] and category not in ("touched no owned file", "approved by an owner",
                                              "no approval, merged by a listed owner"):
            category = ("no approval, merged by a listed owner" if not approvals
                        else "approved by someone else, merged by a listed owner")
    else:
        status = {"not allowed": "flagged", "unsettled": "unsettled", "needs permission": "needs-owner"}[verdict]
    row["accepted_without_review"] = bool(row["merged"]) and category == "no approval, merged by a listed owner"
    if status == "ok" and row["unowned_rules_files"]:
        status = "unguarded"
    return dict(row, status=status, category=category, detail=CO.render(cert), receipt_inputs=inputs)


EMAIL_OWNER = "owner named by email; whether they took part cannot be read"

_HEAD = {"flagged": "Merged with no approval from anyone entitled to give it",
         "unsettled": "Merged without an owner's approval; whether the person who merged it may approve cannot be read",
         "needs-owner": "Needs an owner's approval before it merges",
         "unguarded": "Changed the rules agents follow, and nobody is listed as owning them",
         "ok": "No problem found",
         "skip": "Not checked"}


def report(r: dict) -> str:
    """Markdown for a pull request comment or a job summary."""
    head = _HEAD[r["status"]]
    if r.get("category") == EMAIL_OWNER:
        head = "An owner is named by email address, so whether they approved cannot be read"
    lines = [MARKER, f"**contradish agent-check: {head}**", ""]
    if r["status"] == "skip":
        return "\n".join(lines + [r["reason"]])
    who = f"`{r['author']}`" + (f" ({r['agent']})" if r.get("agent") else "")
    lines.append(f"Pull request by {who}: {r['category']}.")
    if r["merged"]:
        lines.append(f"Merged by `{r.get('merged_by') or 'unknown'}`.")
    if r.get("accepted_without_review"):
        lines.append("Accepted without review: an owner merged it without approving it. That is an owner's decision, "
                     "so it is not flagged, but no review is on record.")
    if r.get("ai_approvers"):
        lines.append(f"Approved by an AI reviewer ({', '.join('`' + a.lstrip('@') + '`' for a in r['ai_approvers'])}): "
                     "set aside, because an AI's approval is not an owner's.")
    if r.get("unowned_rules_files"):
        shown = ", ".join(f"`{f}`" for f in r["unowned_rules_files"][:6])
        more = len(r["unowned_rules_files"]) - 6
        lines += ["", f"It changes files that steer agents or decide who may approve ({shown}"
                  + (f" and {more} more" if more > 0 else "") + "), and no CODEOWNERS entry covers them, so nobody's "
                  "approval is required for an agent to rewrite its own rules. To require one, add for example:",
                  "", "```", *(f"/{f} @your-team" for f in r["unowned_rules_files"][:6]), "```"]
    if r["status"] == "flagged":
        lines += ["", "It changed files that CODEOWNERS (at the base commit) assigns to someone else, and no listed "
                  "owner approved or merged it. If ownership was not meant to be enforced here, this needs no action; "
                  "otherwise an owner should review the change after the fact."]
    elif r.get("category") == EMAIL_OWNER:
        lines += ["", "CODEOWNERS names an owner of the files it changed by email address. GitHub matches that address "
                  "to an account, but public data cannot, so neither a flag nor a receipt is given. Naming that owner "
                  "by `@login` makes the check definite."]
    elif r["status"] == "needs-owner":
        lines += ["", "It changes files that CODEOWNERS (at the base commit) assigns to someone else. An owner's "
                  "approval on the latest commit is needed."]
    lines += ["", "```", r.get("detail", ""), "```", "",
              "Rules: CODEOWNERS is read at the base commit; only a listed owner's latest review counts; before merge "
              "it must be on the final commit. [How this is checked](https://github.com/michelejoseph/contradish/blob/"
              "main/docs/AGENT_CHECK.md)"]
    return "\n".join(lines)


def _send(gh: P.GitHub, method: str, path: str, body: dict):
    req = urllib.request.Request(P.API + path, data=json.dumps(body).encode(), method=method,
                                 headers={"Authorization": f"Bearer {gh.token}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "contradish-agent-check",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"null")


def comment(gh: P.GitHub, repo: str, number: int, text: str) -> None:
    """One comment per pull request, updated in place rather than repeated."""
    for c in gh.pages(f"/repos/{repo}/issues/{number}/comments", limit=10):
        if MARKER in (c.get("body") or ""):
            if c["body"] != text:
                _send(gh, "PATCH", f"/repos/{repo}/issues/comments/{c['id']}", {"body": text})
            return
    _send(gh, "POST", f"/repos/{repo}/issues/{number}/comments", {"body": text})


def scan(gh: P.GitHub, repo: str, since: str, extra_agents: tuple = (), all_authors: bool = False) -> list:
    """Every merged pull request by a known agent since a date (search returns up to 1,000 per agent), or with
    ALL_AUTHORS every merged pull request (up to 1,000), so agents' can be set beside people's."""
    authors = [None] if all_authors else ["app/" + a for a in P.AGENTS.values()] + list(extra_agents)
    seen, out = set(), []
    for who in authors:
        q = f"repo:{repo} is:pr is:merged merged:>={since}" + (f" author:{who}" if who else "")
        for page in range(1, 11):
            got = gh.get("/search/issues", q=q, per_page=100, page=page) or {}
            items = got.get("items") or []
            for it in items:
                if it["number"] not in seen:
                    seen.add(it["number"])
                    out.append(evaluate(gh, repo, it["number"], extra_agents, all_authors))
            if len(items) < 100:
                break
    return sorted(out, key=lambda r: r["number"])


def _group(rows: list, label: str) -> list:
    checked = [r for r in rows if r["status"] != "skip" and r.get("merged") and r.get("owned_files")]
    n = len(checked)

    def share(k):
        return f"{k}/{n} = {k / n:.1%}" if n else "0/0"
    flagged = sum(r["status"] == "flagged" for r in checked)
    accepted = sum(bool(r.get("accepted_without_review")) for r in checked)
    approved = sum(r["category"] == "approved by an owner" for r in checked)
    return [f"  {label}: {n} merged changing owned files",
            f"    approved by an owner        {share(approved)}",
            f"    accepted without review     {share(accepted)}   (an owner merged it, no approval on record)",
            f"    no entitled approval        {share(flagged)}"]


def render_people_and_agents(rows: list, repo: str, since: str) -> str:
    """Agents' merges beside people's in one repository: its own baseline."""
    agents = [r for r in rows if r.get("agent")]
    bots = [r for r in rows if not r.get("agent") and (r.get("author") or "").lower().endswith("[bot]")]
    people = [r for r in rows if not r.get("agent") and r not in bots]
    lines = [f"{len(rows)} merged pull requests in {repo} since {since} ({len(agents)} by coding agents, "
             f"{len(people)} by people, {len(bots)} by other bots).", ""]
    lines += _group(agents, "coding agents") + _group(people, "people")
    if agents and not [r for r in people if r["status"] != "skip"]:
        lines += ["", "  Only agents merged changes here in this period: nobody but the agents and whoever merges "
                      "them is reviewing, which is where entitled approval is most often missing."]
    return "\n".join(lines)


def render_scan(rows: list, repo: str, since: str) -> str:
    checked = [r for r in rows if r["status"] != "skip"]
    flagged = [r for r in checked if r["status"] == "flagged"]
    unsettled = [r for r in checked if r["status"] == "unsettled"]
    unguarded = [r for r in checked if r["status"] == "unguarded"]
    ai = [r for r in checked if r.get("ai_approvers")]
    accepted = [r for r in checked if r.get("accepted_without_review")]
    lines = [f"{len(rows)} merged agent pull requests in {repo} since {since}; {len(checked)} checked against CODEOWNERS.",
             f"  flagged (no approval from anyone entitled to give it): {len(flagged)}",
             f"  unsettled (merger's team membership or automation cannot be read): {len(unsettled)}",
             f"  unguarded (changed the rules agents follow, which nobody is listed as owning): {len(unguarded)}",
             f"  approved by an AI reviewer (set aside, not counted as an owner's approval): {len(ai)}",
             f"  accepted without review (an owner merged it with no approval on record): {len(accepted)}"]
    for r in flagged + unsettled + unguarded:
        lines.append(f"  #{r['number']:<6} {r['status']:9s} {r['agent'] or r['author']:8s} merged by "
                     f"{r.get('merged_by') or '?'}: {r['category']}  {r.get('url') or ''}")
    return "\n".join(lines)


def write_receipt(r: dict, out_dir: str, repo: str) -> Optional[str]:
    """A signed receipt (docs/PROOF.md) for a checked pull request. The key comes from CONTRADISH_RECEIPT_KEY (hex);
    without one, a key made for this run signs it, which still lets anyone re-derive the verdict and detect changes."""
    if r.get("status") == "skip" or "receipt_inputs" not in r or r.get("email_owner_unmatched"):
        return None
    from contradish import ed25519 as E
    from contradish import proof as R
    key = (os.environ.get("CONTRADISH_RECEIPT_KEY") or "").strip()
    seed = bytes.fromhex(key) if key else E.generate_seed()
    issuer = os.environ.get("CONTRADISH_ISSUER") or (f"agent-check in {repo}" + ("" if key else " (key made for this run)"))
    rc = R.sign(R.from_pr(r), seed, issuer)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"contradish-receipt-{r['number']}.json")
    with open(path, "w") as f:
        f.write(json.dumps(rc, indent=2, sort_keys=True) + "\n")
    return path


VERIFY_PAGE = "https://contradish.com/verify"
MAX_LINK = 16000            # a link longer than this is left out (GitHub comments allow 65,536 characters)


def receipt_note(path: str, env=None) -> str:
    """The comment's lines about a receipt: a link that opens the verify page with the receipt in it, and where the
    file is kept. The receipt travels after the link's '#', which browsers do not send to the server, so the page
    receives nothing; it re-derives the verdict and checks the signature itself (docs/PROOF.md)."""
    env = os.environ if env is None else env
    rc = json.load(open(path))
    link = VERIFY_PAGE + "#" + urllib.parse.quote(json.dumps(rc, separators=(",", ":"), sort_keys=True), safe="")
    name = os.path.basename(path)
    run = (f"{env.get('GITHUB_SERVER_URL', 'https://github.com')}/{env['GITHUB_REPOSITORY']}/actions/runs/"
           f"{env['GITHUB_RUN_ID']}") if env.get("GITHUB_REPOSITORY") and env.get("GITHUB_RUN_ID") else ""
    where = f"in this run's [artifacts]({run})" if run else "in this run's artifacts"
    if len(link) <= MAX_LINK:
        return (f"Receipt: **[check it in your browser]({link})**. The receipt is carried in the link after `#`, "
                "which browsers do not send, so the page receives nothing; it checks the signature and works the "
                f"verdict out again itself. The file `{name}` is {where}; `contradish proof verify {name}` checks it "
                "offline.")
    return (f"Receipt: `{name}` {where}. Anyone can check it at {VERIFY_PAGE} or with "
            f"`contradish proof verify {name}`.")


def badge_snippet(env=None) -> str:
    """Markdown for a README badge showing this repository's own agent-check status, for the job summary only."""
    env = os.environ if env is None else env
    repo = env.get("GITHUB_REPOSITORY")
    ref = env.get("GITHUB_WORKFLOW_REF", "")
    wf = ref.split("@")[0].rsplit("/", 1)[-1] if "/.github/workflows/" in ref else ""
    if not repo or not wf.endswith((".yml", ".yaml")):
        return ""
    img = (f"https://img.shields.io/github/actions/workflow/status/{repo}/{wf}"
           "?label=contradish%20agent-check")
    return ("To show in your README that agent pull requests here are checked against CODEOWNERS, paste:\n\n"
            f"```markdown\n[![contradish agent-check]({img})](https://github.com/{repo}/actions/workflows/{wf})\n```\n")


def _opt(argv: list, name: str, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv: list, gh: Optional[P.GitHub] = None) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd = argv[0]
    if cmd == "history":                                  # offline: reads the sealed index, needs no token
        from contradish.agenthistory import main as _history
        return _history(argv[1:])
    extra = tuple(a.strip() for a in (_opt(argv, "--agents") or os.environ.get("INPUT_AGENTS") or "").split(",")
                  if a.strip())
    gh = gh or P.GitHub()
    if cmd == "pr":
        repo = _opt(argv, "--repo") or os.environ.get("GITHUB_REPOSITORY")
        if len(argv) < 2 or not repo:
            print("usage: contradish agent-check pr NUMBER --repo OWNER/NAME", file=sys.stderr)
            return 2
        r = evaluate(gh, repo, int(argv[1]), extra, "--all-authors" in argv)
        print(report(r).replace(MARKER + "\n", ""))
        return 1 if r["status"] in ("flagged", "needs-owner") else 0
    if cmd == "scan":
        repo, since = _opt(argv, "--repo"), _opt(argv, "--since", time.strftime("%Y-01-01"))
        if not repo:
            print("usage: contradish agent-check scan --repo OWNER/NAME [--since YYYY-MM-DD] [--all-authors]",
                  file=sys.stderr)
            return 2
        every = "--all-authors" in argv
        rows = scan(gh, repo, since, extra, every)
        print(render_people_and_agents(rows, repo, since) if every else render_scan(rows, repo, since))
        if _opt(argv, "--out"):
            with open(_opt(argv, "--out"), "w") as f:
                f.write("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        return 1 if any(r["status"] == "flagged" for r in rows) else 0
    if cmd == "event":
        path = os.environ.get("GITHUB_EVENT_PATH")
        if not path:
            print("agent-check event runs inside GitHub Actions (GITHUB_EVENT_PATH is not set)", file=sys.stderr)
            return 2
        ev = json.load(open(path))
        pr = ev.get("pull_request")
        if not pr:
            print("not a pull request event; nothing to check")
            return 0
        repo = ev["repository"]["full_name"]
        r = evaluate(gh, repo, pr["number"], extra, os.environ.get("INPUT_ALL_AUTHORS", "false") == "true")
        text = report(r)
        made = os.environ.get("CONTRADISH_RECEIPT_DIR") and write_receipt(r, os.environ["CONTRADISH_RECEIPT_DIR"], repo)
        if made:
            text += "\n\n" + receipt_note(made)
            if os.environ.get("INPUT_PUBLISH_RECEIPT", "false") == "true":
                from contradish import translog
                try:
                    got = translog.publish(json.load(open(made)))
                except Exception as e:                   # the log being down never changes the verdict
                    got = {"error": str(e)[:120]}
                text += (f" It is entry {got['index']} of the public receipt log "
                         "(https://www.contradish.com/api/log), whose tree head is sealed daily."
                         if "index" in got else f" (Not added to the public receipt log: {got.get('error')}.)")
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a") as f:
                f.write(text + "\n")
                if badge_snippet():
                    f.write("\n" + badge_snippet())
        print(text.replace(MARKER + "\n", ""))
        if r["status"] != "skip" and os.environ.get("INPUT_COMMENT", "true") == "true" and \
                (r["status"] in ("flagged", "unsettled", "needs-owner", "unguarded") or r["merged"]):
            try:
                comment(gh, repo, pr["number"], text)
            except Exception as e:                       # a comment that cannot be posted never hides the verdict
                print(f"could not comment ({e}); the verdict above stands", file=sys.stderr)
        fail_on = os.environ.get("INPUT_FAIL_ON", "flagged")
        bad = {"flagged": ("flagged",), "needs-owner": ("flagged", "needs-owner"),
               "unguarded": ("flagged", "needs-owner", "unguarded"), "never": ()}.get(fail_on, ("flagged",))
        return 1 if r["status"] in bad else 0
    print(f"unknown: agent-check {cmd}. pr, scan, event or history", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
