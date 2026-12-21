#!/usr/bin/env python3
"""
proof_receipt_check.py -- independent checker for contradish receipts (contradish.receipt/1).

A receipt says whether an AI agent's action was allowed: who had the right to permit it, whether one of them did, and
when. This checker shares no code with contradish (ed25519.py is loaded by path from beside it) and uses the standard
library only. It checks the issuer's signature over the receipt, then re-derives the verdict from what the receipt
carries. Any disagreement rejects it.

    python proof_receipt_check.py RECEIPT.json                      exit 0 VERIFIED, 1 REJECTED
    python proof_receipt_check.py RECEIPT.json --issuer-key HEX     also reject it unless this key signed it

VERIFIED does not mean the facts are true. They are the issuer's word, anyone can sign a receipt, and the issuer's
name is free text. Know whose key it is (--issuer-key), or read the facts again from their source: for a pull request,
`contradish proof verify RECEIPT.json --github`.

The rule it re-derives. The action touched one or more groups of things (files, for a pull request), each with the
people entitled to permit changes to it. A group is permitted when one of its entitled people approved (before a
merge, on the final commit) or carried out the action themselves. Team owners count through the members the receipt
lists; a team whose members could not be read leaves its group unsettled.
    allowed        every group is permitted
    not allowed    a group is not permitted, and nothing about it is unsettled
    unsettled      a group is not permitted, and its team members could not be read or a bot other than the agent
                   carried out the action, so public data cannot say
    needs permission   (before the action is carried out) a group still lacks an entitled approval

The format is frozen: docs/SPEC-receipt-1.md, conformance vectors in conformance/receipt-1.json.
"""
import hashlib
import importlib.util
import json
import os
import sys

SCHEMA = "contradish.receipt/1"
VERDICTS = ("allowed", "not allowed", "unsettled", "needs permission")
HEXDIGITS = set("0123456789abcdef")


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _ed25519():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ed25519.py")
    spec = importlib.util.spec_from_file_location("_receipt_ed25519", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _hex(x, n):
    return isinstance(x, str) and len(x) == n and set(x) <= HEXDIGITS


def _values_ok(v):
    """Version 1 holds strings (valid Unicode), null, arrays and objects only: no numbers, no booleans."""
    if v is None:
        return True
    if isinstance(v, str):
        return not any(0xD800 <= ord(c) <= 0xDFFF for c in v)
    if isinstance(v, list):
        return all(_values_ok(x) for x in v)
    if isinstance(v, dict):
        return all(_values_ok(k) and _values_ok(x) for k, x in v.items())
    return False


def _strs(x):
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def shape(rc):
    """What makes a receipt malformed (SPEC-receipt-1 section 3), before any signature is looked at."""
    if not _values_ok(rc):
        return ["the receipt holds a number, a boolean or text that is not valid Unicode, which version 1 does not allow"]
    p = []
    act, auth = rc.get("action"), rc.get("authority")
    if not isinstance(act, dict):
        p.append("action is missing or not an object")
    else:
        if not (isinstance(act.get("final_commit"), str) and act["final_commit"]):
            p.append("action.final_commit must be a non-empty string")
        cob = act.get("carried_out_by")
        if not (cob is None or (isinstance(cob, str) and cob)):
            p.append("action.carried_out_by must be a non-empty string or null")
        if not (act.get("actor") is None or isinstance(act.get("actor"), str)):
            p.append("action.actor must be a string or null")
    if not isinstance(auth, dict):
        p.append("authority is missing or not an object")
    else:
        gs = auth.get("groups")
        if not (isinstance(gs, list) and all(isinstance(g, dict) and _strs(g.get("entitled")) and _strs(g.get("things"))
                                             for g in gs)):
            p.append("authority.groups must be a list of {entitled: [strings], things: [strings]}")
        if "teams" in auth:
            t = auth["teams"]
            if not (isinstance(t, dict) and all(_strs(m) for m in t.values())):
                p.append("authority.teams must be an object of team name to a list of members")
            elif len({k.lower() for k in t}) != len(t):
                p.append("authority.teams names the same team twice, differing only in case")
    if "permission" in rc:
        pm = rc["permission"]
        if not (isinstance(pm, list) and all(isinstance(a, dict) and isinstance(a.get("by"), str) and a["by"]
                                             and (a.get("commit") is None or isinstance(a.get("commit"), str))
                                             for a in pm)):
            p.append("permission must be a list of {by: non-empty string, commit: string or null}")
    iss = rc.get("issuer")
    if not (isinstance(iss, dict) and _hex(iss.get("public_key"), 64)):
        p.append("issuer.public_key must be 64 lower-case hex digits")
    if not _hex(rc.get("signature"), 128):
        p.append("signature must be 128 lower-case hex digits")
    if rc.get("verdict") not in VERDICTS:
        p.append("verdict must be one of: " + ", ".join(VERDICTS))
    return p


def derive(rc):
    act, auth = rc["action"], rc["authority"]
    done = bool(act.get("carried_out_by"))
    by = (act.get("carried_out_by") or "").lower()
    agent = {(act.get("actor") or "").lower(), (act.get("actor") or "").lower() + "[bot]"}
    approvers = {a["by"].lower() for a in rc.get("permission", [])
                 if done or a.get("commit") == act.get("final_commit")}
    teams = {k.lower(): [m.lower() for m in v] for k, v in auth.get("teams", {}).items()}
    groups = []
    for g in auth["groups"]:
        people, unknown = set(), False
        for o in g["entitled"]:
            o = o.lower()
            if "/" in o:
                if o in teams:
                    people |= set(teams[o])
                else:
                    unknown = True
            else:
                people.add(o)
        ok = bool(people & approvers) or ("@" + by) in people
        groups.append({"things": len(g["things"]), "permitted": ok, "unknown_team": unknown})
    if all(g["permitted"] for g in groups):
        verdict = "allowed"
    elif not done:
        verdict = "needs permission"
    elif any(g["unknown_team"] for g in groups if not g["permitted"]) or (by.endswith("[bot]") and by not in agent):
        verdict = "unsettled"
    else:
        verdict = "not allowed"
    return verdict, groups


def check(rc):
    if not isinstance(rc, dict) or rc.get("schema") != SCHEMA:
        return ["not a contradish receipt (schema %r)" % (rc.get("schema") if isinstance(rc, dict) else None)]
    problems = shape(rc)
    if problems:
        return problems
    body = {k: v for k, v in rc.items() if k not in ("signature", "digest")}
    if rc.get("digest") != "sha256:" + hashlib.sha256(canon(body)).hexdigest():
        problems.append("the digest does not match the receipt's contents")
    try:
        ok = _ed25519().verify(bytes.fromhex(rc["issuer"]["public_key"]), canon(body), bytes.fromhex(rc["signature"]))
    except (KeyError, ValueError, TypeError):
        ok = False
    if not ok:
        problems.append("the issuer's signature does not verify")
    try:
        verdict, _ = derive(rc)
        if verdict != rc.get("verdict"):
            problems.append("the receipt says %r; its own contents say %r" % (rc.get("verdict"), verdict))
    except (KeyError, TypeError, AttributeError) as e:
        problems.append("the receipt is incomplete (%s)" % e)
    return problems


def check_text(text):
    """Check a receipt given as UTF-8 JSON text (bytes or str). Returns the list of problems; empty means valid."""
    try:
        rc = json.loads(text.decode("utf-8") if isinstance(text, bytes) else text)
    except (ValueError, UnicodeDecodeError) as e:
        return ["not JSON (%s)" % e]
    return check(rc)


def limits(rc, trusted=False):
    """What a valid receipt leaves open, in words a reader cannot miss."""
    iss = rc["issuer"]
    name = iss.get("name") if isinstance(iss.get("name"), str) else "no name"
    out = ["checked: the signature, and that the verdict follows from the facts in the receipt"]
    if trusted:
        out.append("signed by the key you named; the facts are that signer's word")
    else:
        out.append("NOT checked: whether those facts are true. Anyone can sign a receipt, under any name.")
        out.append("signed by key %s, which calls itself %s" % (iss["public_key"], json.dumps(name)))
    return out


def main(argv):
    argv, want = list(argv), None
    if "--issuer-key" in argv:
        i = argv.index("--issuer-key")
        want = argv[i + 1].strip().lower() if i + 1 < len(argv) else ""
        del argv[i:i + 2]
        if not _hex(want, 64):
            print("--issuer-key takes the issuer's public key: 64 hex digits")
            return 2
    if len(argv) != 1:
        print(__doc__.strip())
        return 2
    try:
        with open(argv[0], "rb") as f:
            rc = json.loads(f.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print("REJECTED  %s: cannot read a receipt (%s)" % (argv[0], e))
        return 1
    problems = check(rc)
    if not problems and want and rc["issuer"]["public_key"] != want:
        problems = ["signed by key %s, not by the key you named" % rc["issuer"]["public_key"]]
    rc = rc if isinstance(rc, dict) else {}
    act = rc.get("action") if isinstance(rc.get("action"), dict) else {}
    ref = "".join(c if c.isprintable() else "?" for c in str(act.get("ref", "?")))     # no forged extra lines
    print("%s  %s: %s" % ("VERIFIED" if not problems else "REJECTED", ref, rc.get("verdict")))
    for p in problems or limits(rc, trusted=bool(want)):
        print("  " + p)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
