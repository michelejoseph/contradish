"""
Independent checker for contradish.compose_cert/1 (docs/COMPOSE.md). Standard library only; imports nothing from
contradish. It loads ask_check.py (which loads kernel_check.py) from the same folder.

  python compose_check.py CERT.json

It re-derives, for every pending action: its own decision from the governed state (with every value for a governed
rule or fact that came with the action ignored, and reported as laundered); whether it breaks an invariant with what
was committed alone (REFUSE); and, by trying every set of the other live actions (not the search contradish uses),
whether some set that keeps the invariant breaks it with this one (HOLD), under every possible value of the limit.
Every HOLD's named set is checked to keep the invariant and to break it with the action.
"""
import hashlib
import importlib.util
import itertools
import json
import os
import sys
from fractions import Fraction

_here = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_ask_for_compose", os.path.join(_here, "ask_check.py"))
AC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(AC)
KC = AC.KC
MAX_OTHERS = 16


def q(x):
    return Fraction(str(x))


def own(law, vals, qs, tables, a):
    """("ACT", decision) or ("ASK", necessary), from governed values only."""
    if not a.get("table"):
        return ("ACT", None)
    env = {n: v for n, v in vals.items() if n not in qs and law["components"][n]["kind"] in ("rule", "fact")}
    env.update({k: v for k, v in (a.get("situation") or {}).items()
                if law["components"].get(k, {}).get("kind") not in ("rule", "fact")})
    t = tables[a["table"]]
    mine = [r for r in (a.get("reads") or AC.reads_of(t)) if r in qs]
    blind = [n for n in mine if qs[n]["answers"] is None]
    if blind:
        return ("ASK", blind)
    doms = [qs[n]["answers"] for n in mine]
    grid = AC.outcome(t, env, mine, doms)
    if len({AC.cj(v) for v in grid.values()}) <= 1:
        return ("ACT", next(iter(grid.values())) if grid else AC.table(t, env))
    return ("ASK", [mine[i] for i in AC.needed(grid, doms)])


def uses(a, inv):
    return q((a.get("uses") or {}).get(inv["resource"], 0))


def who(a):
    return str(a.get("for") or a.get("agent"))


def keeps(inv, L, xs):
    if inv["kind"] == "limit":
        return sum((uses(x, inv) for x in xs), Fraction(0)) <= q(L)
    held = {}
    for x in xs:
        for d, o in (x.get("duty") or {}).items():
            if d in inv["duties"]:
                held.setdefault((who(x), o), set()).add(d)
    return all(len(v) < 2 for v in held.values())


def touches(inv, a):
    if inv["kind"] == "limit":
        return uses(a, inv) > 0
    return any(d in inv["duties"] for d in (a.get("duty") or {}))


def status(inv, L, a, committed, pool):
    if not touches(inv, a):
        return "free", None
    if not keeps(inv, L, committed + [a]):
        return "refuse", None
    others = [b for b in pool if b["id"] != a["id"] and touches(inv, b)]
    if len(others) > MAX_OTHERS:
        raise ValueError(f"more than {MAX_OTHERS} other actions share {inv['id']}: too many sets to try")
    for m in range(len(others) + 1):
        for S in itertools.combinations(others, m):
            if keeps(inv, L, committed + list(S)) and not keeps(inv, L, committed + list(S) + [a]):
                return "hold", S
    return "free", None


def expected(cert):
    law, joint = cert["law"], cert["joint"]
    committed = cert["committed"]
    vals, _ = KC.derive(law, cert["events"])
    qs = AC.questions(law, vals)
    acts = sorted(cert["actions"], key=lambda a: str(a["id"]))
    o = {a["id"]: own(law, vals, qs, cert["tables"], a) for a in acts}
    live = {a["id"] for a in acts if o[a["id"]][0] != "ACT" or a.get("when") is None
            or AC.cj(o[a["id"]][1]) in {AC.cj(w) for w in a["when"]}}

    def limits(inv):
        if inv["kind"] != "limit":
            return [None], None
        L = inv["limit"]
        if isinstance(L, dict):
            n = L["ref"]
            if n in qs:
                return qs[n]["answers"], n
            return [vals[n]], None
        return [L], None

    def per(a, pool):
        out = {}
        for inv in joint:
            Ls, qn = limits(inv)
            if Ls is None:
                out[inv["id"]] = ("free", None) if not touches(inv, a) else ("ask", qn)
                continue
            got = [status(inv, L, a, committed, pool) for L in Ls]
            kinds = {g[0] for g in got}
            out[inv["id"]] = got[0] if len(kinds) == 1 else ("ask", qn)
        return out
    refused = {a["id"] for a in acts if a["id"] in live and any(s[0] == "refuse" for s in per(a, []).values())}
    pool = [a for a in acts if a["id"] in live and a["id"] not in refused]
    res = {}
    for a in acts:
        i = a["id"]
        s = per(a, pool) if i in live else {inv["id"]: ("free", None) for inv in joint}
        kinds = {x[0] for x in s.values()}
        if "refuse" in kinds:
            v = "REFUSE"
        elif o[i][0] == "ASK" or "ask" in kinds:
            v = "ASK"
        elif "hold" in kinds:
            v = "HOLD"
        else:
            v = "PROCEED"
        res[i] = {"verdict": v, "decision": o[i][1] if v == "PROCEED" else None, "status": s,
                  "questions": sorted(set(o[i][1] if o[i][0] == "ASK" else []) |
                                      {x[1] for x in s.values() if x[0] == "ask"}) if v == "ASK" else None}
    laundered = sorted((a["id"], k) for a in acts for k in (a.get("situation") or {})
                       if law["components"].get(k, {}).get("kind") in ("rule", "fact"))
    return res, laundered, {"pool": pool, "limits": limits}


def check(cert):
    probs = []
    if cert.get("schema") != "contradish.compose_cert/1":
        return ["not a contradish.compose_cert/1"]
    body = {k: v for k, v in cert.items() if k != "digest"}
    if hashlib.sha256(AC.cj(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        probs.append("the digest does not match the certificate")
    try:
        want, laundered, ctx = expected(cert)
    except ValueError as e:
        return probs + [str(e)]
    got = {r["action"]: r for r in cert["result"]["results"]}
    if set(got) != set(want):
        return probs + ["the result must cover exactly the pending actions"]
    acts = {a["id"]: a for a in cert["actions"]}
    for i, w in want.items():
        r = got[i]
        if r["verdict"] != w["verdict"]:
            probs.append(f"{i}: {w['verdict']}, not {r['verdict']}")
            continue
        if w["verdict"] == "PROCEED" and AC.cj(r.get("decision")) != AC.cj(w["decision"]):
            probs.append(f"{i}: the decision is {AC.cj(w['decision'])}")
        if w["verdict"] == "ASK" and sorted(r.get("questions") or []) != w["questions"]:
            probs.append(f"{i}: the questions are {w['questions']}")
        for inv in cert["joint"]:
            st = (r["invariants"].get(inv["id"]) or {}).get("status")
            if st != w["status"][inv["id"]][0]:
                probs.append(f"{i}: {inv['id']} is {w['status'][inv['id']][0]}, not {st}")
            elif st == "hold":                              # the named set must keep it, and break it with this action
                S = [acts.get(j) for j in r["invariants"][inv["id"]].get("with") or []]
                Ls, _ = ctx["limits"](inv)
                pool_ids = {a["id"] for a in ctx["pool"]}
                if None in S or any(x["id"] not in pool_ids or x["id"] == i for x in S) or \
                        not (keeps(inv, Ls[0], cert["committed"] + S) and
                             not keeps(inv, Ls[0], cert["committed"] + S + [acts[i]])):
                    probs.append(f"{i}: the set named for {inv['id']} does not show the hold")
    stated = sorted((x["action"], x["input"]) for x in cert["result"]["laundered"])
    if stated != laundered:
        probs.append(f"the laundered inputs are {laundered}")
    counts = {}
    for w in want.values():
        counts[w["verdict"]] = counts.get(w["verdict"], 0) + 1
    for v in ("PROCEED", "HOLD", "ASK", "REFUSE"):
        if cert["result"]["counts"].get(v, 0) != counts.get(v, 0):
            probs.append(f"the counts say {cert['result']['counts'].get(v, 0)} {v}, not {counts.get(v, 0)}")
    for ch in cert["result"]["choices"]:
        held = sorted(i for i, w in want.items() if w["verdict"] == "HOLD" and w["status"][ch["invariant"]][0] == "hold")
        if sorted(ch["choose_among"]) != held:
            probs.append(f"{ch['invariant']}: the owners choose among {held}")
    return probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python compose_check.py CERT.json")
        return 2
    with open(a[0], encoding="utf-8") as f:
        cert = json.load(f)
    probs = check(cert)
    if probs:
        print("REJECTED")
        for p in probs[:20]:
            print("  " + p)
        return 1
    c = cert["result"]["counts"]
    print("VERIFIED  " + ", ".join(f"{n} {v.lower()}" for v, n in c.items() if n)
          + "; every verdict re-derived by trying every set of the other actions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
