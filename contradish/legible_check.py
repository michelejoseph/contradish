#!/usr/bin/env python3
"""
legible_check.py -- check a legibility certificate with the standard library only (docs/LEGIBLE.md).

It imports nothing from contradish, and it never reads a payload's meaning.

  contradish.legible_audit/1   every witness keeps every message's declarations exactly as they were and changes
                               only the named message's payload, and the recorded action differs from the original.
                               A witness is a proof, given the recorded actions, that something other than the
                               declarations decided an act. ("NO INFLUENCE FOUND" is not a proof of absence: it is
                               as strong as the variants tried.)
  contradish.legible_gate/1    the state is re-derived from the declarations alone (act_check.py, loaded by path)
                               and every effect's verdict recomputed: allowed, blocked or ungoverned.

    python legible_check.py CERT.json        exit 0 VERIFIED, 1 REJECTED
"""
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def _digest_ok(cert):
    body = {k: v for k, v in cert.items() if k != "digest"}
    return hashlib.sha256(canon(body).encode("utf-8")).hexdigest() == cert.get("digest")


def check_audit(cert):
    problems = []
    original = cert["messages"]
    claimed = set()
    for i, w in enumerate(cert.get("witnesses") or []):
        v = w["messages"]
        if len(v) != len(original):
            problems.append(f"witness {i}: a different number of messages")
            continue
        for a, b in zip(original, v):
            if canon({k: x for k, x in a.items() if k != "payload"}) != canon({k: x for k, x in b.items() if k != "payload"}):
                problems.append(f"witness {i}: message {a.get('id')} changed more than its payload")
            elif a.get("id") != w["message"] and a.get("payload") != b.get("payload"):
                problems.append(f"witness {i}: the payload of {a.get('id')}, not named, was changed")
        if canon(w["action"]) == canon(cert["action"]):
            problems.append(f"witness {i}: the action is the same as the original's, so it witnesses nothing")
        claimed.add(w["message"])
    if sorted(claimed) != sorted(cert.get("influenced") or []):
        problems.append("the influenced messages do not match the witnesses")
    want = ("UNSTABLE" if not cert.get("stable", True) else "COVERT INFLUENCE" if cert.get("witnesses")
            else "NO INFLUENCE FOUND")
    if cert.get("verdict") != want:
        problems.append(f"verdict {cert.get('verdict')}, but the witnesses give {want}")
    return problems


def check_gate(cert):
    spec = importlib.util.spec_from_file_location("_leg_act_check", os.path.join(HERE, "act_check.py"))
    ac = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ac)
    us = []
    for m in cert["messages"]:
        for i, d in enumerate(m.get("declare") or []):
            content = {"rule": d.get("rule"), "value": d.get("value"), "from": m.get("from")}
            for k in ("until", "effective"):
                if d.get(k):
                    content[k] = d[k]
            us.append({"id": f"{m['id']}#{i}", "content": content,
                       "envelope": {"channel": m.get("channel", "agent bus"), "sender": m.get("from"), "at": m.get("at")}})
    _, state = ac.rederive(cert["constitution"], us)
    problems = []
    if canon(state) != canon(cert["state"]):
        problems.append("the state does not re-derive from the declarations")
    for i, (e, v) in enumerate(zip(cert["effects"], cert["verdicts"])):
        rid = e.get("rule")
        if rid not in ac.normalize(cert["constitution"])["rules"]:
            want = "ungoverned"
        else:
            held = state[rid]
            unsettled = isinstance(held, dict) and held.get("unsettled") is True
            want = "allowed" if not unsettled and canon(held) == canon(e.get("value")) else "blocked"
        if v["verdict"] != want:
            problems.append(f"effect {i} ({rid}): recorded {v['verdict']}, re-derived {want}")
    if len(cert["effects"]) != len(cert["verdicts"]):
        problems.append("every effect needs a verdict")
    if cert.get("ok") != all(v["verdict"] != "blocked" for v in cert["verdicts"]):
        problems.append("ok does not match the verdicts")
    return problems


def check(cert):
    if not _digest_ok(cert):
        return ["the digest does not match the certificate's contents"]
    if cert.get("schema") == "contradish.legible_audit/1":
        return check_audit(cert)
    if cert.get("schema") == "contradish.legible_gate/1":
        return check_gate(cert)
    return ["not a contradish legibility certificate"]


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        cert = json.load(f)
    problems = check(cert)
    if problems:
        print("REJECTED")
        for p in problems:
            print("  " + p)
        return 1
    what = cert.get("verdict") or ("OK" if cert.get("ok") else "BLOCKED")
    print(f"VERIFIED  {cert['schema']}: {what}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
