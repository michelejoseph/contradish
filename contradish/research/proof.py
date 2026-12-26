"""contradish proof: a receipt that says whether an AI agent was allowed to do what it did. (docs/PROOF.md)

A receipt names the action, who had the right to permit it, whether one of them did, and when. It is signed by
whoever issued it and checkable by anyone, offline, with a program that shares no code with contradish or with a web
page that sends nothing anywhere. The verdict is re-derived from the receipt's own contents, so a receipt that says
"allowed" when its contents do not is rejected. The contents themselves are the issuer's word: anyone can sign a
receipt under any name. Trust them only from a key you know (--issuer-key), or read them again (--github).

    contradish proof keygen [--out issuer.key]                 a signing key; keep it
    contradish proof pr NUMBER --repo OWNER/NAME --key issuer.key [--issuer NAME] [--out receipt.json]
                                                               a receipt for an AI agent's pull request
    contradish proof verify receipt.json [--issuer-key HEX] [--github]
                                                               VERIFIED or REJECTED, the verdict, and what was not
                                                               checked. --issuer-key: only this signer. --github: read
                                                               the pull request again and compare every fact
    contradish proof page --out verify.html                    the verify page: drop a receipt on it, nothing is sent
    contradish proof publish receipt.json                      add it to the public receipt log (contradish.com/api/log)
    contradish proof logged receipt.json                       is it in the log? the inclusion proof is checked here

Today a receipt covers an agent's pull request, judged by the repository's CODEOWNERS at the base commit. The format
(contradish.receipt/1) is general: an action, groups of things it touched, who was entitled to permit each, and who did.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from typing import Optional

from contradish import ed25519 as E

SCHEMA = "contradish.receipt/1"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _groups(owned: list) -> list:
    by = {}
    for d in owned:
        by.setdefault(tuple(sorted(d["owners"])), []).append(d["path"])
    return [{"entitled": list(k), "things": sorted(v)} for k, v in sorted(by.items())]


def from_pr(r: dict) -> dict:
    """The unsigned receipt for one evaluated pull request (agentpr.evaluate's result)."""
    i = r["receipt_inputs"]
    return {
        "schema": SCHEMA,
        "action": {"kind": "pull request", "system": "github", "ref": f"{r['repo']}#{r['number']}", "url": r.get("url"),
                   "title": i.get("title"), "actor": r["author"], "agent": r.get("agent"),
                   "final_commit": r["head_sha"], "carried_out_by": r.get("merged_by") if r["merged"] else None,
                   "carried_out_at": i.get("merged_at")},
        "authority": {"source": "CODEOWNERS", "location": r["codeowners_location"], "commit": r["base_sha"],
                      "sha256": i["codeowners_sha256"], "groups": _groups(i["owned"]),
                      "teams": {t: m for t, m in i["teams"].items()}},
        "permission": [{"by": a["by"], "commit": a.get("commit"), "at": a.get("at")} for a in i["approvals"]],
        "ai_approvals": [{"by": a["by"], "commit": a.get("commit"), "at": a.get("at")}
                         for a in i.get("ai_approvals", [])],
    }


def sign(rc: dict, seed: bytes, issuer: str, at: Optional[str] = None) -> dict:
    chk = _checker()
    body = dict(rc, issuer={"name": issuer, "public_key": E.public_key(seed).hex()},
                issued_at=at or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    body["verdict"] = chk.derive(body)[0]
    return dict(body, digest="sha256:" + hashlib.sha256(canon(body)).hexdigest(), signature=E.sign(seed, canon(body)).hex())


def differences(rc: dict, fresh: dict) -> list:
    """Every fact in a pull request receipt that GitHub does not show. FRESH is agentpr.evaluate's result for the same
    pull request, read now. Empty means every fact the verdict rests on was confirmed."""
    if "receipt_inputs" not in fresh:
        return ["GitHub does not show this pull request with owned files (%s)" % fresh.get("reason", "nothing to compare")]
    now, out = from_pr(fresh), []
    low = lambda x: x.lower() if isinstance(x, str) else x  # noqa: E731
    was, act = rc["action"], now["action"]
    for k in ("ref", "url", "actor", "final_commit", "carried_out_by", "carried_out_at"):
        if low(was.get(k)) != low(act.get(k)):
            out.append("action.%s: the receipt says %r, GitHub says %r" % (k, was.get(k), act.get(k)))
    for k in ("source", "location", "commit", "sha256"):
        if rc["authority"].get(k) != now["authority"].get(k):
            out.append("authority.%s: the receipt says %r, GitHub says %r" % (k, rc["authority"].get(k),
                                                                             now["authority"].get(k)))
    groups = lambda a: sorted((sorted(map(low, g["entitled"])), sorted(g["things"])) for g in a["groups"])  # noqa: E731
    if groups(rc["authority"]) != groups(now["authority"]):
        out.append("authority.groups: GitHub shows different owned files or owners")
    teams = lambda a: {low(t): sorted(map(low, m)) for t, m in (a.get("teams") or {}).items()}  # noqa: E731
    if teams(rc["authority"]) != teams(now["authority"]):
        out.append("authority.teams: the team members listed are not the ones GitHub shows this token")
    seen = lambda x: {(low(p["by"]), p.get("commit")) for p in x.get("permission") or []}  # noqa: E731
    out += ["permission: GitHub shows no approval by %s on %s" % p for p in sorted(seen(rc) - seen(now), key=str)]
    out += ["permission: GitHub shows an approval by %s on %s that the receipt leaves out" % p
            for p in sorted(seen(now) - seen(rc), key=str)]
    return out


def recheck(rc: dict, gh=None) -> list:
    """Read a valid receipt's pull request again and return the differences."""
    import re
    a = rc["action"]
    m = re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)", a.get("ref") or "")
    if a.get("kind") != "pull request" or a.get("system") != "github" or not m:
        return ["only a GitHub pull request can be read again"]
    from contradish import agentpr as A
    return differences(rc, A.evaluate(gh or A.P.GitHub(), m.group(1), int(m.group(2)), all_authors=True))


def _checker():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_proof_receipt_check", os.path.join(HERE, "proof_receipt_check.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def page() -> str:
    with open(os.path.join(HERE, "proof_page.html")) as f:
        return f.read()


def _opt(argv: list, name: str, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def _write(text: str, out: Optional[str]) -> None:
    if out:
        with open(out, "w") as f:
            f.write(text)
        print(f"wrote {out}")
    else:
        print(text)


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd = argv[0]
    if cmd == "keygen":
        out = _opt(argv, "--out", "issuer.key")
        if os.path.exists(out):
            print(f"{out} exists; not overwriting", file=sys.stderr)
            return 2
        seed = E.generate_seed()
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(seed.hex() + "\n")
        print(f"wrote {out} (keep it private). Public key: {E.public_key(seed).hex()}")
        return 0
    if cmd == "pr":
        repo, key = _opt(argv, "--repo") or os.environ.get("GITHUB_REPOSITORY"), _opt(argv, "--key")
        if len(argv) < 2 or not repo or not key:
            print("usage: contradish proof pr NUMBER --repo OWNER/NAME --key issuer.key", file=sys.stderr)
            return 2
        from contradish import agentpr as A
        r = A.evaluate(A.P.GitHub(), repo, int(argv[1]), all_authors=True)
        if r["status"] == "skip" and "receipt_inputs" not in r:
            print(f"no receipt: {r['reason']}", file=sys.stderr)
            return 1
        seed = bytes.fromhex(open(key).read().strip())
        rc = sign(from_pr(r), seed, _opt(argv, "--issuer", "contradish"))
        _write(json.dumps(rc, indent=2, sort_keys=True) + "\n", _opt(argv, "--out"))
        print(f"{rc['action']['ref']}: {rc['verdict']}", file=sys.stderr)
        return 0
    if cmd == "verify":
        if len(argv) < 2:
            print("usage: contradish proof verify receipt.json [--issuer-key HEX] [--github]", file=sys.stderr)
            return 2
        rest = [a for a in argv[1:] if a != "--github"]
        code = subprocess.call([sys.executable, "-I", os.path.join(HERE, "proof_receipt_check.py"), *rest])
        if code or "--github" not in argv:
            return code
        path = next(a for i, a in enumerate(rest) if not a.startswith("--") and (i == 0 or rest[i - 1] != "--issuer-key"))
        with open(path, encoding="utf-8") as f:
            diff = recheck(json.load(f))
        if diff:
            print("  NOT CONFIRMED by GitHub, so do not rely on it (or the pull request changed after it was issued):")
            for d in diff:
                print("    " + d)
            return 1
        print("  CONFIRMED: every fact the verdict rests on was read again from GitHub just now, and matches")
        return 0
    if cmd in ("publish", "logged", "head"):
        from contradish import translog
        return translog.main(argv)
    if cmd == "page":
        _write(page(), _opt(argv, "--out", "verify.html"))
        return 0
    print(f"unknown: proof {cmd}. keygen, pr, verify, page, publish, logged or head", file=sys.stderr)
    return 2
