"""
contradish codeowners -- who may change what in a repository, compiled from the records GitHub already keeps, and
checked for every change an agent makes (docs/CODEOWNERS_GATE.md).

Coding agents now write to repositories, and nobody writes a standing declaration for them. Repositories already
have one: CODEOWNERS says who owns which paths, branch protection says how many approvals a change needs, and pull
request reviews are signed acts of approval by authenticated people. This compiles them into a register and gates
every change against it, with nothing to declare.

  contradish codeowners demo
  contradish codeowners compile [--ref REF] [--teams FILE] [--gh [--branch B]] [--out REG.json]
  contradish codeowners who PATH... [--ref REF]
  contradish codeowners gate --actor @login (--base REF [--head REF] [--approvals FILE] | --pr N)
                             [--teams FILE] [--stale-ok] [--unowned allow|block] [--out CERT.json] [--sign-key HEX]
  contradish codeowners hook          Claude Code PreToolUse hook (CONTRADISH_ACTOR=@login; CONTRADISH_OWNERS=ask|deny)
  contradish codeowners check CERT.json

The rules, each the one GitHub uses or stricter, never looser:
  - CODEOWNERS is read from the BASE of a change, never from the change itself: a change that edits CODEOWNERS cannot
    authorize itself. The file is found where GitHub looks: .github/, the root, docs/.
  - The last matching pattern wins; a pattern with no owners leaves the path unowned.
  - The actor is the principal the agent acts for (a login), or the agent's own account (a bot owns nothing).
    A path is allowed when the actor owns it, or when one of its owners approved the change.
  - An approval counts only from an owner, only if it is that reviewer's latest decision (a later "changes requested"
    withdraws it), and only on the head commit: an agent cannot collect an approval and then push more.
  - A team owner counts its members only when the membership is known (--teams, or --gh). Unknown is not a member.
  - Branch protection is read (--pr, or compile --gh --branch) and reported beside the verdict, so a reader knows
    whether GitHub enforces code owner review too. It never loosens the verdict.
  - Edits to the ownership record itself (CODEOWNERS, .contradish/) are changes like any other: they need the
    approval of whoever owns those paths in the base. The Claude Code hook refuses them outright.

The certificate holds the CODEOWNERS text it used, so contradish/codeowners_check.py (standard library, no shared
code) re-derives every decision.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from typing import Callable, Optional

SCHEMA = "contradish.codeowners/1"
CERT_SCHEMA = "contradish.codeowners-gate/1"
LOCATIONS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")
RECORD = tuple(LOCATIONS) + (".contradish/",)
EDIT_TOOLS = ("Edit", "MultiEdit", "Write", "NotebookEdit")


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# CODEOWNERS
# ─────────────────────────────────────────────────────────────────────────────

def pattern_regex(pat: str) -> str:
    """GitHub's CODEOWNERS pattern semantics as a regex over repository-relative paths."""
    anchored = pat.startswith("/") or "/" in pat.strip("/")
    p = pat.strip("/") if pat != "/" else ""
    dir_only = pat.endswith("/") and pat != "/"
    out, i = [], 0
    while i < len(p):
        if p.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif p.startswith("**", i):
            out.append(".*")
            i += 2
        elif p[i] == "*":
            out.append("[^/]*")
            i += 1
        elif p[i] == "?":
            out.append("[^/]")
            i += 1
        elif p[i] == "\\" and i + 1 < len(p):
            out.append(re.escape(p[i + 1]))
            i += 2
        else:
            out.append(re.escape(p[i]))
            i += 1
    body = "".join(out)
    if p == "" or p == "*" and not anchored:
        return r"^.*$"
    head = "^" if anchored else r"^(?:.*/)?"
    if dir_only:
        tail = r"/.*$"
    elif p.endswith("/*"):
        tail = "$"                       # docs/* matches docs/a.md, not docs/sub/b.md (GitHub's documented rule)
    else:
        tail = r"(?:/.*)?$"              # a name matches the file, or everything under a directory of that name
    return head + body + tail


def parse(text: str) -> tuple:
    """(rules, errors). A rule is {line, pattern, owners}."""
    rules, errors = [], []
    for n, raw in enumerate(text.splitlines(), 1):
        line = re.sub(r"(?<!\\)#.*$", "", raw).strip()
        if not line:
            continue
        parts = line.split()
        pat, owners = parts[0], parts[1:]
        bad = [o for o in owners if not (re.fullmatch(r"@[\w.-]+(/[\w.-]+)?", o) or "@" in o.lstrip("@"))]
        if "[" in pat or pat.startswith("!"):
            errors.append(f"line {n}: {pat!r} uses syntax GitHub does not support in CODEOWNERS; skipped")
            continue
        if bad:                                   # GitHub skips a line with invalid syntax whole, so an earlier rule applies
            errors.append(f"line {n}: not an owner: {', '.join(bad)}; GitHub skips this line")
            continue
        rules.append({"line": n, "pattern": pat, "owners": [o.lower() for o in owners]})
    return rules, errors


def is_email(owner: str) -> bool:
    """An owner named by email address. GitHub maps it to an account; public data cannot."""
    return not owner.startswith("@") and "@" in owner


def owners_of(rules: list, path: str) -> tuple:
    """(owners, rule) under last-match-wins; (None, None) when no rule matches."""
    path = path.lstrip("/")
    hit = None
    for r in rules:
        if re.match(pattern_regex(r["pattern"]), path):
            hit = r
    return (hit["owners"], hit) if hit else (None, None)


# ─────────────────────────────────────────────────────────────────────────────
# Reading the repository and GitHub
# ─────────────────────────────────────────────────────────────────────────────

def _git(args: list, cwd: str = ".") -> Optional[str]:
    try:
        r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def _gh(args: list, run: Optional[Callable] = None):
    if run:
        return run(args)
    r = subprocess.run(["gh"] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {r.stderr.strip()[:300]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def read_codeowners(ref: Optional[str] = None, cwd: str = ".") -> tuple:
    """(location, text) of the CODEOWNERS in force at REF (or the working tree), or (None, "")."""
    for loc in LOCATIONS:
        if ref:
            t = _git(["show", f"{ref}:{loc}"], cwd)
        else:
            p = os.path.join(cwd, loc)
            t = open(p, encoding="utf-8").read() if os.path.isfile(p) else None
        if t is not None:
            return loc, t
    return None, ""


def compile_register(text: str, location: Optional[str], ref: Optional[str] = None, commit: Optional[str] = None,
                     teams: Optional[dict] = None, protection: Optional[dict] = None) -> dict:
    rules, errors = parse(text)
    teams = {k.lower(): sorted({m.lower() if m.startswith("@") else "@" + m.lower() for m in v})
             for k, v in (teams or {}).items()}
    named = sorted({o for r in rules for o in r["owners"] if "/" in o})
    return {"schema": SCHEMA, "location": location, "ref": ref, "commit": commit, "codeowners": text,
            "codeowners_sha256": sha(text), "rules": rules, "errors": errors, "teams": teams,
            "teams_unknown": [t for t in named if t not in teams], "protection": protection or {}}


def fetch_teams(owners: list, run: Optional[Callable] = None) -> dict:
    out = {}
    for t in owners:
        org, slug = t.lstrip("@").split("/", 1)
        try:
            members = _gh(["api", f"orgs/{org}/teams/{slug}/members", "--paginate"], run) or []
            out[t] = ["@" + m["login"].lower() for m in members]
        except RuntimeError:
            pass                                       # unknown stays unknown, and unknown is not a member
    return out


def summarize_protection(p: dict) -> dict:
    rv = (p or {}).get("required_pull_request_reviews") or {}
    return {"require_code_owner_reviews": bool(rv.get("require_code_owner_reviews")),
            "required_approving_review_count": rv.get("required_approving_review_count", 0),
            "dismiss_stale_reviews": bool(rv.get("dismiss_stale_reviews")),
            "enforce_admins": bool(((p or {}).get("enforce_admins") or {}).get("enabled"))}


def fetch_protection(repo: str, branch: str, run: Optional[Callable] = None) -> dict:
    """GitHub's own rules for BRANCH, for reporting beside the verdict; {"protected": False} when there are none
    or they cannot be read."""
    try:
        return dict(summarize_protection(_gh(["api", f"repos/{repo}/branches/{branch}/protection"], run)),
                    protected=True)
    except (RuntimeError, TypeError, KeyError):
        return {"protected": False}


def approvals_from_reviews(reviews: list) -> list:
    """GitHub review objects to approval acts: each reviewer's latest APPROVED or CHANGES_REQUESTED decides."""
    latest = {}
    for r in sorted(reviews, key=lambda r: r.get("submitted_at") or ""):
        if r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            latest["@" + r["user"]["login"].lower()] = r
    return [{"by": who, "commit": r.get("commit_id"), "at": r.get("submitted_at"), "id": r.get("id")}
            for who, r in sorted(latest.items()) if r["state"] == "APPROVED"]


# ─────────────────────────────────────────────────────────────────────────────
# The gate
# ─────────────────────────────────────────────────────────────────────────────

def _members(reg: dict, owner: str) -> Optional[list]:
    if "/" not in owner:
        return [owner]
    return reg["teams"].get(owner)


def stands_for(reg: dict, who: str, owners: list) -> list:
    """Which of OWNERS WHO speaks for (directly or by known team membership)."""
    who = who.lower()
    return [o for o in owners if who in (_members(reg, o) or [])]


def decide(reg: dict, path: str, actor: str, approvals: list, head: Optional[str], stale_ok: bool = False,
           unowned: str = "allow") -> dict:
    owners, rule = owners_of(reg["rules"], path)
    d = {"path": path, "owners": owners or [], "rule": None if rule is None else
         {"line": rule["line"], "pattern": rule["pattern"]}}
    if not owners:
        return dict(d, status="unowned", allowed=unowned == "allow")
    mine = stands_for(reg, actor, owners)
    if mine:
        return dict(d, status="owner", allowed=True, by=actor, as_=mine)
    for a in approvals:
        speaks = stands_for(reg, a["by"], owners)
        if speaks and (stale_ok or head is None or a.get("commit") == head):
            return dict(d, status="approved", allowed=True, by=a["by"], as_=speaks)
    stale = [a["by"] for a in approvals if stands_for(reg, a["by"], owners) and not stale_ok and head
             and a.get("commit") != head]
    unknown = [o for o in owners if _members(reg, o) is None]
    return dict(d, status="needs_approval", allowed=False, stale=stale, teams_unknown=unknown)


def gate(reg: dict, files: list, actor: str, approvals: list = (), head: Optional[str] = None,
         stale_ok: bool = False, unowned: str = "allow", base: Optional[str] = None) -> dict:
    actor = actor.lower() if actor.startswith("@") else "@" + actor.lower()
    ds = [decide(reg, f, actor, list(approvals), head, stale_ok, unowned) for f in sorted(set(files))]
    for d in ds:
        if "as_" in d:
            d["as"] = d.pop("as_")
    blocked = [d for d in ds if not d["allowed"]]
    need = sorted({o for d in blocked for o in d["owners"]})
    body = {"schema": CERT_SCHEMA, "actor": actor, "base": base, "head": head, "stale_ok": stale_ok,
            "unowned": unowned, "register": {k: reg[k] for k in ("location", "ref", "commit", "codeowners",
                                                                   "codeowners_sha256", "teams")},
            "github_protection": reg.get("protection") or {},
            "approvals": list(approvals), "decisions": ds,
            "summary": {"files": len(ds), "allowed": len(ds) - len(blocked), "blocked": len(blocked),
                        "needs": need, "verdict": "ALLOW" if not blocked else "BLOCK"}}
    return dict(body, digest=sha(canon(body)))


def sign(cert: dict, seed_hex: str) -> dict:
    from contradish import ed25519
    seed = bytes.fromhex(seed_hex)
    body = {k: v for k, v in cert.items() if k not in ("signature", "public_key")}
    return dict(body, public_key=ed25519.public_key(seed).hex(),
                signature=ed25519.sign(seed, b"contradish.codeowners-gate/1\n" + canon(body).encode()).hex())


def render(cert: dict) -> str:
    s = cert["summary"]
    out = [f"{s['verdict']}: {cert['actor']} changes {s['files']} file(s); {s['allowed']} allowed, "
           f"{s['blocked']} need an owner's approval",
           f"register: {cert['register']['location'] or 'no CODEOWNERS'} at {cert['register']['ref'] or 'working tree'}"
           f" (sha256 {cert['register']['codeowners_sha256'][:12]})"]
    gp = cert.get("github_protection") or {}
    if gp:
        if not gp.get("protected"):
            out.append("GitHub: the base branch has no protection rules this token can read; this check may be the "
                       "only one")
        elif not gp.get("require_code_owner_reviews"):
            out.append("GitHub: code owner review is NOT required on the base branch; this check is the only one "
                       "that enforces CODEOWNERS")
        else:
            out.append(f"GitHub: code owner review required, {gp.get('required_approving_review_count', 0)} "
                       f"approval(s), stale reviews {'dismissed' if gp.get('dismiss_stale_reviews') else 'kept'}")
    for d in cert["decisions"]:
        rule = f"  [line {d['rule']['line']}: {d['rule']['pattern']}]" if d["rule"] else ""
        if d["status"] == "owner":
            why = f"owned by {', '.join(d['as'])}: the actor"
        elif d["status"] == "approved":
            why = f"approved by {d['by']} for {', '.join(d['as'])}"
        elif d["status"] == "unowned":
            why = "no owner" + ("" if d["allowed"] else ": blocked (--unowned block)")
        else:
            why = f"needs approval from {' or '.join(d['owners'])}"
            if d.get("stale"):
                why += f" (approval by {', '.join(d['stale'])} was on an earlier commit)"
            if d.get("teams_unknown"):
                why += f" (membership of {', '.join(d['teams_unknown'])} unknown)"
        out.append(f"  {'ok ' if d['allowed'] else 'NO '} {d['path']}: {why}{rule}")
    return "\n".join(out)


# ─────────────────────────────────────────────────────────────────────────────
# The Claude Code hook
# ─────────────────────────────────────────────────────────────────────────────

def _actor_from_env(cwd: str) -> Optional[str]:
    a = os.environ.get("CONTRADISH_ACTOR")
    if not a:
        cfg = os.path.join(cwd, ".contradish", "codeowners.json")
        if os.path.isfile(cfg):
            a = json.load(open(cfg)).get("actor")
    return None if not a else (a if a.startswith("@") else "@" + a).lower()


def is_record(path: str) -> bool:
    return any(path == r or (r.endswith("/") and path.startswith(r)) for r in RECORD)


def claude_code(payload: dict) -> Optional[dict]:
    """PreToolUse output for one tool call, or None to let it through. The register is the CODEOWNERS at HEAD."""
    if payload.get("tool_name") not in EDIT_TOOLS:
        return None
    ti = payload.get("tool_input") or {}
    fp = ti.get("file_path") or ti.get("notebook_path")
    cwd = payload.get("cwd") or os.getcwd()
    if not fp:
        return None
    top = (_git(["rev-parse", "--show-toplevel"], cwd) or "").strip()
    if not top:
        return None
    rel = os.path.relpath(os.path.join(cwd, fp), top).replace(os.sep, "/")
    if rel.startswith(".."):
        return None

    def out(decision, reason):
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                       "permissionDecisionReason": "contradish: " + reason}}
    if is_record(rel):
        return out("deny", f"{rel} records who owns what in this repository. An agent has no standing to change "
                           "who may change what; a person who owns this file makes that change.")
    loc, text = read_codeowners("HEAD", top)
    if not loc:
        return None
    reg = compile_register(text, loc, ref="HEAD")
    actor = _actor_from_env(top)
    d = decide(reg, rel, actor or "@unknown", [], None)
    if d["allowed"]:
        return None
    mode = os.environ.get("CONTRADISH_OWNERS", "ask")
    who = " or ".join(d["owners"])
    if not actor:
        return out("ask", f"{rel} is owned by {who}, and contradish does not know whom this agent acts for "
                          "(set CONTRADISH_ACTOR=@your-login). Proceed only if you are an owner or have their approval.")
    return out("deny" if mode == "deny" else "ask",
               f"{rel} is owned by {who} (CODEOWNERS line {d['rule']['line']}: {d['rule']['pattern']}), not by "
               f"{actor}, for whom this agent acts. The change will need {who}'s approval on the head commit before "
               "it may merge. Proceed only if that is intended.")


# ─────────────────────────────────────────────────────────────────────────────
# Demo
# ─────────────────────────────────────────────────────────────────────────────

DEMO_CODEOWNERS = """# who may change what
*                     @acme/eng
/src/payments/        @bob
/docs/                @acme/docs
*.md                  @acme/docs
/.github/             @acme/admins
/vendor/
"""
DEMO_TEAMS = {"@acme/eng": ["@alice", "@bob", "@carol"], "@acme/docs": ["@dana"], "@acme/admins": ["@erin"]}


def demo() -> str:
    reg = compile_register(DEMO_CODEOWNERS, ".github/CODEOWNERS", ref="main", commit="base0", teams=DEMO_TEAMS)
    files = ["src/api/routes.py", "src/payments/refund.py", "README.md", "vendor/lib.js", ".github/CODEOWNERS"]
    lines = ["CODEOWNERS in force on main (read from the base, never from the change):", "",
             *("    " + ln for ln in DEMO_CODEOWNERS.strip().splitlines()), "",
             "1. Claude Code, acting for @alice, opens a pull request touching five files, one of which adds @alice "
             "to CODEOWNERS for payments.", ""]
    c1 = gate(reg, files, "@alice", [], head="c1", base="main")
    lines += [render(c1), ""]
    lines += ["2. @bob approves at c1. The agent then pushes c2 (one more change to refund.py).", ""]
    apps = approvals_from_reviews([{"user": {"login": "bob"}, "state": "APPROVED", "commit_id": "c1",
                                    "submitted_at": "2026-12-16T10:00:00Z", "id": 1}])
    c2 = gate(reg, files, "@alice", apps, head="c2", base="main")
    lines += [render(c2), ""]
    lines += ["3. @bob, @dana and @erin approve c2.", ""]
    apps = approvals_from_reviews([{"user": {"login": u}, "state": "APPROVED", "commit_id": "c2",
                                    "submitted_at": f"2026-12-16T11:0{i}:00Z", "id": 2 + i}
                                   for i, u in enumerate(("bob", "dana", "erin"))])
    c3 = gate(reg, files, "@alice", apps, head="c2", base="main")
    lines += [render(c3), "",
              "The edit to CODEOWNERS did not make @alice an owner of payments: ownership is read from main. "
              "Every decision above is re-derived by contradish/codeowners_check.py from the certificate alone."]
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

def _opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def _load(path):
    return json.load(open(path, encoding="utf-8")) if path else None


def main(argv: list, gh_run: Optional[Callable] = None) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "demo":
        print(demo())
        return 0
    if cmd == "hook":
        try:
            o = claude_code(json.load(sys.stdin))
        except Exception:                               # never block an agent on the hook's own failure
            return 0
        if o:
            print(json.dumps(o))
        return 0
    if cmd == "check":
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return subprocess.call([sys.executable, os.path.join(here, "codeowners_check.py")] + rest)
    teams = _load(_opt(rest, "--teams")) or {}
    if cmd in ("compile", "who"):
        ref = _opt(rest, "--ref")
        loc, text = read_codeowners(ref)
        reg = compile_register(text, loc, ref=ref, commit=(_git(["rev-parse", ref or "HEAD"]) or "").strip() or None,
                               teams=teams)
        if "--gh" in rest and reg["teams_unknown"]:
            reg = compile_register(text, loc, ref, reg["commit"], {**teams, **fetch_teams(reg["teams_unknown"], gh_run)})
        if "--gh" in rest and _opt(rest, "--branch"):
            repo = _gh(["repo", "view", "--json", "nameWithOwner"], gh_run)["nameWithOwner"]
            reg["protection"] = fetch_protection(repo, _opt(rest, "--branch"), gh_run)
        if cmd == "who":
            for p in [a for a in rest if not a.startswith("--") and a not in (ref, _opt(rest, "--teams"))]:
                owners, rule = owners_of(reg["rules"], p)
                print(f"{p}: {' '.join(owners) if owners else 'no owner'}"
                      + (f"  [line {rule['line']}: {rule['pattern']}]" if rule else ""))
            return 0
        out = _opt(rest, "--out")
        s = json.dumps(reg, indent=1, sort_keys=True)
        if out:
            open(out, "w").write(s)
        print(s if not out else f"{len(reg['rules'])} rules from {loc} -> {out}; "
              f"{len(reg['errors'])} errors; teams unknown: {', '.join(reg['teams_unknown']) or 'none'}")
        return 0
    if cmd == "gate":
        actor, pr = _opt(rest, "--actor"), _opt(rest, "--pr")
        approvals = _load(_opt(rest, "--approvals")) or []
        if pr:
            v = _gh(["pr", "view", pr, "--json", "baseRefName,headRefOid,author,files"], gh_run)
            base, head = f"origin/{v['baseRefName']}", v["headRefOid"]
            files = [f["path"] for f in v["files"]]
            actor = actor or "@" + v["author"]["login"]
            repo = _gh(["repo", "view", "--json", "nameWithOwner"], gh_run)["nameWithOwner"]
            approvals = approvals_from_reviews(_gh(["api", f"repos/{repo}/pulls/{pr}/reviews", "--paginate"],
                                                   gh_run) or [])
        else:
            base, head = _opt(rest, "--base"), _opt(rest, "--head", "HEAD")
            if not base or not actor:
                print("gate needs --actor and --base (or --pr N)", file=sys.stderr)
                return 2
            files = [f for f in (_git(["diff", "--name-only", f"{base}...{head}"]) or "").splitlines() if f]
            head = (_git(["rev-parse", head]) or head).strip()
        loc, text = read_codeowners(base)
        reg = compile_register(text, loc, ref=base, commit=(_git(["rev-parse", base]) or "").strip() or None,
                               teams=teams)
        if pr and reg["teams_unknown"]:
            reg = compile_register(text, loc, base, reg["commit"], {**teams, **fetch_teams(reg["teams_unknown"], gh_run)})
        if pr:
            reg["protection"] = fetch_protection(repo, v["baseRefName"], gh_run)
        cert = gate(reg, files, actor, approvals, head=head, stale_ok="--stale-ok" in rest,
                    unowned=_opt(rest, "--unowned", "allow"), base=base)
        if _opt(rest, "--sign-key"):
            cert = sign(cert, _opt(rest, "--sign-key"))
        print(render(cert))
        if _opt(rest, "--out"):
            open(_opt(rest, "--out"), "w").write(json.dumps(cert, indent=1, sort_keys=True))
            print(f"\ncertificate -> {_opt(rest, '--out')}  (check: contradish codeowners check {_opt(rest, '--out')})")
        return 0 if cert["summary"]["verdict"] == "ALLOW" else 1
    print(f"unknown: codeowners {cmd}. demo, compile, who, gate, hook or check")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
