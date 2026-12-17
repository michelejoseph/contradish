#!/usr/bin/env python3
"""
allowed_check.py -- independent checker for contradish allowed reports (contradish.allowed.report/1).

Standard library only; shares no code with contradish (ed25519.py is loaded by path from beside this file). It checks
that the grants carry a valid signature from the key they name, that every action's ID is the hash of its contents,
and re-derives every verdict and the summary from the grants, the actions and the person's own list of actions they
did themselves. Any disagreement rejects the report.

    python allowed_check.py REPORT.json        exit 0 VERIFIED, 1 REJECTED
"""
import hashlib
import importlib.util
import json
import os
import sys


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _ed25519():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ed25519.py")
    spec = importlib.util.spec_from_file_location("_allowed_ed25519", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def signed(doc):
    body = {k: v for k, v in doc.items() if k != "signature"}
    try:
        return _ed25519().verify(bytes.fromhex(doc["public_key"]), canon(body), bytes.fromhex(doc["signature"]))
    except (KeyError, ValueError, TypeError):
        return False


def domain(addr):
    return addr.rsplit("@", 1)[-1].lower()


def covers(g, a):
    if g.get("kind") != a.get("kind"):
        return False
    if g.get("from") and a["when"] < g["from"]:
        return False
    if g.get("until") and a["when"] > g["until"]:
        return False
    if a["kind"] == "purchase":
        if g.get("merchant_any") and not any(m.lower() in a.get("merchant", "").lower() for m in g["merchant_any"]):
            return False
        if g.get("max_amount") is not None and a.get("amount", 0) > g["max_amount"]:
            return False
    elif a["kind"] == "email":
        if g.get("to_any") or g.get("to_domains"):
            names = {x.lower() for x in g.get("to_any", [])}
            doms = {d.lower() for d in g.get("to_domains", [])}
            if any(r not in names and domain(r) not in doms for r in a.get("to", [])):
                return False
    elif a["kind"] == "event":
        o = a.get("organizer", "")
        if g.get("organizer_any") or g.get("organizer_domains"):
            if o not in {x.lower() for x in g.get("organizer_any", [])} and \
                    domain(o) not in {d.lower() for d in g.get("organizer_domains", [])}:
                return False
    else:
        return False
    return True


def check(rep):
    errs = []
    if rep.get("schema") != "contradish.allowed.report/1":
        return ["not a contradish.allowed.report/1"]
    grants = rep.get("grants") or {}
    if grants.get("schema") != "contradish.allowed.grants/1" or not signed(grants):
        errs.append("the grants' signature does not verify against the key they name")
    acts = rep.get("actions") or []
    for a in acts:
        body = {k: v for k, v in a.items() if k != "id"}
        if hashlib.sha256(canon(body)).hexdigest()[:12] != a.get("id"):
            errs.append(f"action {a.get('id')}: its ID is not the hash of its contents")
    mine = set(rep.get("mine") or [])
    results = {r.get("id"): r for r in rep.get("results") or []}
    if len(results) != len(acts):
        errs.append("there is not exactly one verdict per action")
    count = {"covered": 0, "mine": 0, "not shown": 0}
    for a in acts:
        g = next((g for g in grants.get("grants", []) if covers(g, a)), None)
        want = "covered" if g else ("mine" if a["id"] in mine else "not shown")
        count[want] += 1
        r = results.get(a["id"]) or {}
        if r.get("verdict") != want:
            errs.append(f"action {a['id']}: report says {r.get('verdict')}, re-derived {want}")
        elif want == "covered" and r.get("grant") != g["id"]:
            errs.append(f"action {a['id']}: covered by {g['id']}, report names {r.get('grant')}")
    s = rep.get("summary") or {}
    if (s.get("actions"), s.get("covered"), s.get("mine"), s.get("not_shown")) != \
            (len(acts), count["covered"], count["mine"], count["not shown"]):
        errs.append(f"summary differs from the re-derived counts {count}")
    return errs


def main(argv):
    if len(argv) != 1:
        print(__doc__.strip())
        return 2
    try:
        rep = json.load(open(argv[0]))
    except (OSError, ValueError) as e:
        print(f"REJECTED: cannot read {argv[0]}: {e}")
        return 1
    errs = check(rep)
    if errs:
        print("REJECTED")
        for e in errs[:20]:
            print("  " + e)
        return 1
    s = rep["summary"]
    print(f"VERIFIED: {s['actions']} actions; {s['covered']} covered by grants signed by key "
          f"{rep['grants']['public_key'][:16]}..., {s['mine']} marked as the person's own, "
          f"{s['not_shown']} not shown to be allowed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
