"""
Independent checker for contradish.foreclose_cert/1 (docs/FORECLOSE.md). Standard library only; imports nothing from
contradish. It loads ask_check.py (which loads kernel_check.py) from the same folder.

  python foreclose_check.py CERT.json

From the law, the events and the declared actions it re-derives, for every question someone decides, whether it is
settled or open and which answers are still achievable after the executed actions; then, for every pending action,
its own decision, which achievable answers it would make impossible, and so its verdict and what it names.
"""
import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_ask_for_foreclose", os.path.join(_here, "ask_check.py"))
AC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(AC)
KC = AC.KC


def j(x):
    return AC.cj(x)


def answers_of(law, vals, name):
    c = law["components"][name]
    v = vals.get(name)
    if isinstance(v, dict) and v.get("unsettled") is True:
        if c.get("values") is not None:
            return "open", list(c["values"])
        u = {}
        for x in v["positions"].values():
            u[j(x)] = x
        return "open", [u[k] for k in sorted(u)]
    if v is None and "initial" not in c:
        return "open", (list(c["values"]) if c.get("values") is not None else None)
    return "settled", [v]


def removed(a, name, ans):
    """The answers in ANS that action A makes impossible; None when ANS is unknown and A touches the question."""
    hit = name in (a.get("commits") or {}) or name in (a.get("excludes") or {})
    if not hit:
        return []
    if ans is None:
        return None
    out = {}
    for x in ans:
        if name in (a.get("commits") or {}) and j(x) != j(a["commits"][name]):
            out[j(x)] = x
        if j(x) in {j(y) for y in (a.get("excludes") or {}).get(name, [])}:
            out[j(x)] = x
    return [out[k] for k in sorted(out)]


def own_decision(law, vals, qs, tables, a):
    if not a.get("table"):
        return ("ACT", None)
    env = {n: v for n, v in vals.items() if n not in qs and law["components"][n]["kind"] in ("rule", "fact")}
    env.update({k: v for k, v in (a.get("situation") or {}).items()
                if law["components"].get(k, {}).get("kind") not in ("rule", "fact")})
    t = tables[a["table"]]
    mine = [r for r in (a.get("reads") or AC.reads_of(t)) if r in qs]
    if any(qs[n]["answers"] is None for n in mine):
        return ("ASK", None)
    doms = [qs[n]["answers"] for n in mine]
    grid = AC.outcome(t, env, mine, doms)
    if len({j(v) for v in grid.values()}) <= 1:
        return ("ACT", next(iter(grid.values())) if grid else AC.table(t, env))
    return ("ASK", None)


def expected(cert):
    law = cert["law"]
    vals, _ = KC.derive(law, cert["events"])
    qs = AC.questions(law, vals)
    names = sorted({n for a in cert["actions"] + cert["executed"] for k in ("commits", "excludes")
                    for n in (a.get(k) or {})})
    status, reach, lost = {}, {}, []
    for n in names:
        st, ans = answers_of(law, vals, n)
        status[n] = (st, ans)
        if st == "open" and ans is not None:
            gone = set()
            for e in cert["executed"]:
                g = removed(e, n, ans) or []
                if g:
                    lost.append((str(e["id"]), n))
                    gone |= {j(x) for x in g}
            reach[n] = [x for x in ans if j(x) not in gone]
        else:
            reach[n] = ans
    out = {}
    for a in cert["actions"]:
        verdict, dec = own_decision(law, vals, qs, cert["tables"], a)
        applies = a.get("when") is None or verdict != "ACT" or j(dec) in {j(x) for x in a["when"]}
        against, holds = False, {}
        if applies:
            for n in sorted(set(a.get("commits") or {}) | set(a.get("excludes") or {})):
                st, ans = status[n]
                if st == "settled":
                    v = j(ans[0])
                    if (n in (a.get("commits") or {}) and j(a["commits"][n]) != v) or \
                            v in {j(x) for x in (a.get("excludes") or {}).get(n, [])}:
                        against = True
                    continue
                g = removed(a, n, reach[n])
                if g is None or g:
                    holds[n] = g
        v = "REFUSE" if against else "ASK" if verdict == "ASK" else "HOLD" if holds else "PROCEED"
        out[str(a["id"])] = (v, dec if v == "PROCEED" else None, holds)
    return out, sorted(lost)


def check(cert):
    probs = []
    if cert.get("schema") != "contradish.foreclose_cert/1":
        return ["not a contradish.foreclose_cert/1"]
    if hashlib.sha256(j({k: v for k, v in cert.items() if k != "digest"}).encode("utf-8")).hexdigest() != cert.get("digest"):
        probs.append("the digest does not match the certificate")
    want, lost = expected(cert)
    got = {str(r["action"]): r for r in cert["result"]["results"]}
    if set(got) != set(want):
        return probs + ["the result must cover exactly the pending actions"]
    counts = {}
    for i, (v, dec, holds) in want.items():
        r = got[i]
        counts[v] = counts.get(v, 0) + 1
        if r.get("verdict") != v:
            probs.append(f"{i}: {v}, not {r.get('verdict')}")
            continue
        if v == "PROCEED" and j(r.get("decision")) != j(dec):
            probs.append(f"{i}: the decision is {j(dec)}")
        if v == "HOLD":
            named = {n: q.get("forecloses") for n, q in r["questions"].items() if q.get("status") == "hold"}
            if {n: (None if x is None else [j(y) for y in x]) for n, x in named.items()} != \
                    {n: (None if x is None else [j(y) for y in x]) for n, x in holds.items()}:
                probs.append(f"{i}: it would foreclose {holds}, not what is named")
    for v in ("PROCEED", "HOLD", "ASK", "REFUSE"):
        if cert["result"]["counts"].get(v, 0) != counts.get(v, 0):
            probs.append(f"the counts say {cert['result']['counts'].get(v, 0)} {v}, not {counts.get(v, 0)}")
    if sorted((str(x["action"]), x["question"]) for x in cert["result"]["lost"]) != lost:
        probs.append("what was already lost is not what the executed actions foreclosed")
    return probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python foreclose_check.py CERT.json")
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
          + "; every answer each action would foreclose re-derived")
    return 0


if __name__ == "__main__":
    sys.exit(main())
