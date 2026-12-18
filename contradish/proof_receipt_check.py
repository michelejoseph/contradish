#!/usr/bin/env python3
"""
proof_receipt_check.py -- independent checker for contradish receipts (contradish.receipt/1).

A receipt says whether an AI agent's action was allowed: who had the right to permit it, whether one of them did, and
when. This checker shares no code with contradish (ed25519.py is loaded by path from beside it) and uses the standard
library only. It checks the issuer's signature over the receipt, then re-derives the verdict from what the receipt
carries. Any disagreement rejects it.

    python proof_receipt_check.py RECEIPT.json        exit 0 VERIFIED, 1 REJECTED

The rule it re-derives. The action touched one or more groups of things (files, for a pull request), each with the
people entitled to permit changes to it. A group is permitted when one of its entitled people approved (before a
merge, on the final commit) or carried out the action themselves. Team owners count through the members the receipt
lists; a team whose members could not be read leaves its group unsettled.
    allowed        every group is permitted
    not allowed    a group is not permitted, and nothing about it is unsettled
    unsettled      a group is not permitted, and its team members could not be read or a bot other than the agent
                   carried out the action, so public data cannot say
    needs permission   (before the action is carried out) a group still lacks an entitled approval
"""
import hashlib
import importlib.util
import json
import os
import sys

SCHEMA = "contradish.receipt/1"


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _ed25519():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ed25519.py")
    spec = importlib.util.spec_from_file_location("_receipt_ed25519", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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
    problems = []
    if rc.get("schema") != SCHEMA:
        return ["not a contradish receipt (schema %r)" % rc.get("schema")]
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


def main(argv):
    if len(argv) != 1:
        print(__doc__.strip())
        return 2
    try:
        with open(argv[0]) as f:
            rc = json.load(f)
    except (OSError, ValueError) as e:
        print("REJECTED  %s: cannot read a receipt (%s)" % (argv[0], e))
        return 1
    problems = check(rc)
    act = rc.get("action", {})
    print("%s  %s: %s" % ("VERIFIED" if not problems else "REJECTED", act.get("ref", "?"), rc.get("verdict")))
    for p in problems:
        print("  " + p)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
