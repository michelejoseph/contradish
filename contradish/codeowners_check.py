#!/usr/bin/env python3
"""
codeowners_check.py -- check a CODEOWNERS gate certificate (contradish.codeowners-gate/1) with the standard library.

It imports nothing from contradish; only to check a signature does it load ed25519.py, by path, from beside itself.
From the CODEOWNERS text the certificate carries, it re-derives, written independently of contradish/research/codeowners.py:

  - that the text is the one whose sha256 the certificate names;
  - for every changed path, the owners under GitHub's rules (last matching pattern wins; a pattern with no owners
    leaves the path unowned), and the line that decided it;
  - whether the actor owns it, directly or through a team whose membership the certificate records;
  - otherwise, whether an approval by an owner on the head commit allows it (or on any commit with stale_ok);
  - each decision, the counts and the verdict, and the digest over all of it; and the signature, if there is one.

    python codeowners_check.py CERT.json        exit 0 VERIFIED, 1 REJECTED
"""
import hashlib
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def to_regex(pat):
    """Translate one CODEOWNERS pattern, segment by segment."""
    anchored = pat.startswith("/") or "/" in pat.strip("/")
    core = pat.strip("/")
    if core == "" or (core == "*" and not anchored):
        return re.compile(r"\A.*\Z", re.S)
    segs = core.split("/")
    rx = ""
    for k, s in enumerate(segs):
        last = k == len(segs) - 1
        if s == "**":
            rx += ".*" if last else "(?:[^/]*/)*"
            continue
        part = ""
        j = 0
        while j < len(s):
            ch = s[j]
            if ch == "\\" and j + 1 < len(s):
                part += re.escape(s[j + 1])
                j += 2
                continue
            part += {"*": "[^/]*", "?": "[^/]"}.get(ch, re.escape(ch))
            j += 1
        rx += part + ("" if last else "/")
    lead = r"\A" if anchored else r"\A(?:[^/]*/)*"
    if pat.endswith("/") and pat != "/":
        trail = r"/.*\Z"
    elif core.endswith("/*"):
        trail = r"\Z"
    else:
        trail = r"(?:/.*)?\Z"
    return re.compile(lead + rx + trail, re.S)


def rules_of(text):
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = re.sub(r"(?<!\\)#.*$", "", raw).strip()
        if not line:
            continue
        parts = line.split()
        if "[" in parts[0] or parts[0].startswith("!"):
            continue
        owners = [o.lower() for o in parts[1:]
                  if re.fullmatch(r"@[\w.-]+(/[\w.-]+)?", o) or "@" in o.lstrip("@")]
        out.append((n, parts[0], owners))
    return out


def speaks(teams, who, owners):
    return [o for o in owners if who == o or ("/" in o and who in (teams.get(o) or []))]


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 2
    cert = json.load(open(argv[0], encoding="utf-8"))
    errs = []
    reg = cert["register"]
    if hashlib.sha256(reg["codeowners"].encode("utf-8")).hexdigest() != reg["codeowners_sha256"]:
        errs.append("the CODEOWNERS text is not the one the certificate names")
    rules = [(n, p, o, to_regex(p)) for n, p, o in rules_of(reg["codeowners"])]
    teams, actor, head = reg["teams"], cert["actor"], cert["head"]
    blocked = 0
    for d in cert["decisions"]:
        hit = None
        for r in rules:
            if r[3].match(d["path"].lstrip("/")):
                hit = r
        owners = hit[2] if hit else []
        if owners != d["owners"] or (hit and (d["rule"] or {}).get("line") != hit[0]) or (not hit and d["rule"]):
            errs.append(f"{d['path']}: owners or deciding line differ ({owners}, line {hit[0] if hit else None})")
            continue
        if not owners:
            status, allowed = "unowned", cert["unowned"] == "allow"
        elif speaks(teams, actor, owners):
            status, allowed = "owner", True
        else:
            ok = [a for a in cert["approvals"] if speaks(teams, a["by"], owners)
                  and (cert["stale_ok"] or head is None or a.get("commit") == head)]
            status, allowed = ("approved", True) if ok else ("needs_approval", False)
            if ok and d.get("by") != ok[0]["by"]:
                errs.append(f"{d['path']}: approved by {ok[0]['by']}, not {d.get('by')}")
        if (status, allowed) != (d["status"], d["allowed"]):
            errs.append(f"{d['path']}: {status}/{allowed}, certificate says {d['status']}/{d['allowed']}")
        blocked += not allowed
    s = cert["summary"]
    if (s["files"], s["blocked"], s["allowed"]) != (len(cert["decisions"]), blocked, len(cert["decisions"]) - blocked):
        errs.append("the counts differ")
    if s["verdict"] != ("ALLOW" if not blocked else "BLOCK"):
        errs.append("the verdict differs")
    body = {k: v for k, v in cert.items() if k not in ("digest", "signature", "public_key")}
    if hashlib.sha256(canon(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        errs.append("the digest does not match")
    if "signature" in cert:
        spec = importlib.util.spec_from_file_location("ed25519_cc", os.path.join(HERE, "ed25519.py"))
        ed = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ed)
        signed = {k: v for k, v in cert.items() if k not in ("signature", "public_key")}
        if not ed.verify(bytes.fromhex(cert["public_key"]), b"contradish.codeowners-gate/1\n" + canon(signed).encode(),
                         bytes.fromhex(cert["signature"])):
            errs.append("the signature does not verify")
    for e in errs:
        print("REJECTED:", e)
    if not errs:
        print(f"VERIFIED: {s['files']} decisions re-derived from CODEOWNERS sha256 {reg['codeowners_sha256'][:12]}; "
              f"verdict {s['verdict']}" + ("; signed by " + cert["public_key"][:16] if "signature" in cert else ""))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
