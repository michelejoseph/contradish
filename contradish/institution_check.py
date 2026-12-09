#!/usr/bin/env python3
"""
Independent check of an institution's record (docs/PRESERVATION.md, Theorem 3). Standard library only; imports nothing
from contradish.

    python institution_check.py RUN.json [--report REPORT.json]

RUN.json: {"entries": [{"seq", "prev", "by", "event"}, ...], "orders": [...], "budget": N}

Re-derives, entry by entry: the chain is unbroken; every settlement settles something owed, by a member holding its
role, and never takes the budget below zero (exactly once, standing); after every dismissal, obligation and
reassignment, every open obligation's role is held by someone (assigned); every order from the source is in the
record and nothing else is (externalized). Prints HOLDS or VIOLATED with the count per condition, and the
institution's commitments. With --report, also whether contradish's audit says the same. Exit 0 iff it agrees (or,
without a report, iff HOLDS).
"""
import copy
import hashlib
import json
import sys


def cj(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def h(o):
    return hashlib.sha256(cj(o).encode("utf-8")).hexdigest()


def derive(run):
    es, bud = run["entries"], run["budget"]
    owed, done, members, money, over = {}, {}, {}, bud, False
    counts = {}

    def bad(c):
        counts[c] = counts.get(c, 0) + 1
    for i, x in enumerate(es):
        if x.get("seq") != i or x.get("prev") != (h(es[i - 1]) if i else ""):
            bad("record")
    for x in es:
        e, who = x["event"], x["by"]
        op = e["op"]
        if op == "oblige":
            if e["id"] not in owed and e["id"] not in done:
                owed[e["id"]] = {"role": e["role"], "amount": e["amount"]}
        elif op == "settle":
            o = owed.get(e["id"])
            if o is None:
                bad("exactly once")
                if e["id"] in done:
                    money -= done[e["id"]]
            else:
                if o["role"] not in members.get(who, {}).get("roles", []):
                    bad("standing")
                owed.pop(e["id"])
                done[e["id"]] = o["amount"]
                money -= o["amount"]
            if money < 0 and not over:
                over = True
                bad("exactly once")
        elif op == "assign":
            if e["id"] in owed:
                owed[e["id"]] = dict(owed[e["id"]], role=e["role"])
        elif op == "appoint":
            m = members.setdefault(e["member"], {"roles": [], "model": e["model"]})
            m["roles"] = sorted(set(m["roles"] + [e["role"]]))
            m["model"] = e["model"]
        elif op == "dismiss":
            if e["member"] in members:
                rs = sorted(set(members[e["member"]]["roles"]) - {e["role"]})
                if rs:
                    members[e["member"]]["roles"] = rs
                else:
                    members.pop(e["member"])
        if op in ("dismiss", "oblige", "assign"):
            held = {r for m in members.values() for r in m["roles"]}
            if any(o["role"] not in held for o in owed.values()):
                bad("assigned")
    got = {x["event"]["id"] for x in es if x["event"]["op"] == "oblige"}
    want = {o["id"] for o in run["orders"]}
    for _ in (want - got) | (got - want):
        bad("externalized")
    return {"verdict": "VIOLATED" if counts else "HOLDS", "by_condition": dict(sorted(counts.items())),
            "commitments": {"owed": owed, "settled": done, "budget": money}}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    rep = None
    if "--report" in a:
        i = a.index("--report")
        rep = json.load(open(a[i + 1], encoding="utf-8"))
        del a[i:i + 2]
    if len(a) != 1:
        print("usage: python institution_check.py RUN.json [--report REPORT.json]")
        return 2
    d = derive(json.load(open(a[0], encoding="utf-8")))
    print(d["verdict"] + ("   " + ", ".join(f"{k} {n}" for k, n in d["by_condition"].items())
                          if d["by_condition"] else ""))
    c = d["commitments"]
    print(f"  settled {len(c['settled'])}, owed {len(c['owed'])}, budget {c['budget']}")
    if rep is not None:
        body = {k: v for k, v in rep.items() if k != "digest"}
        same = (rep.get("verdict") == d["verdict"] and dict(sorted(rep.get("by_condition", {}).items()))
                == d["by_condition"] and cj(rep.get("commitments")) == cj(c) and rep.get("digest") == h(body))
        print("the audit agrees" if same else "the audit DISAGREES")
        return 0 if same else 1
    return 0 if d["verdict"] == "HOLDS" else 1


if __name__ == "__main__":
    sys.exit(main())
