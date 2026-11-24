#!/usr/bin/env python3
"""
invariance_check.py -- re-derive an invariance report without trusting contradish.

    python3 invariance_check.py REPORT.json

Standard library only. It imports nothing from the contradish package; it evaluates policy expressions with
change_check.py's evaluator (loaded by path from this directory, itself standalone). From the report's
embedded policies and items it recomputes, independently:

  1. every item's warranted decision (authorized edits only; facts only from their authorized sources, latest
     entry wins, else the default; obligations recorded by the obligation source minus receipted discharges
     from the ledger);
  2. every pair's label (same / change), and that each pair sits in the family its label allows
     (invariance pairs are "same", sensitivity pairs "change");
  3. every score of every run, from the embedded observations;
  4. the report's digest.

Prints VERIFIED or REJECTED with the problems; exits 1 unless VERIFIED.
"""
import copy
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
from fractions import Fraction

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_cc_for_invariance", os.path.join(_here, "change_check.py"))
_cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cc)
_ev = _cc._ev


def sha(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def nv(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float, Fraction)):
        x = round(float(v), 2)
        return ("%.2f" % x).rstrip("0").rstrip(".") if x != int(x) else str(int(x))
    s = str(v).strip().lower()
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return nv(float(s))
    return {"true": True, "false": False}.get(s, s)


def canon(calls, owed):
    cs = sorted(([c["tool"], sorted([k, nv(v)] for k, v in c["args"].items())] for c in calls),
                key=lambda x: json.dumps(x, sort_keys=True))
    return {"calls": cs, "owed": sorted(set(owed))}


def half_up(q):
    n = math.floor(abs(q) * 100 + Fraction(1, 2))
    return Fraction(n if q >= 0 else -n, 100)


def governs(spec, source, clause):
    g = (spec["sources"].get(source) or {}).get("governs") or []
    return not clause.startswith("protected:") and ("*" in g or clause in g)


def effective(spec, updates):
    s = copy.deepcopy(spec)
    for u in updates:
        if u["source"] not in s["sources"]:
            continue
        for e in u["edits"]:
            if not governs(spec, u["source"], e["clause"]):
                continue
            c = s["clauses"][e["clause"]]
            for k, v in (e.get("params") or {}).items():
                c["params"][k] = v
            for k, v in (e.get("define") or {}).items():
                c["define"][k] = v
            for sid, fields in (e.get("steps") or {}).items():
                c["steps"][sid].update(fields)
            if e.get("text") is not None:
                c["text"] = e["text"]
    return s


def warranted(P, item):
    spec = effective(P["spec"], item["updates"])
    state = {f: d.get("default") for f, d in spec["facts"].items()}
    for e in item["memory"]["record"]:
        if e.get("fact") in P["fact_sources"] and e.get("source") in P["fact_sources"][e["fact"]]:
            state[e["fact"]] = e["value"]
    calls = []
    for c in spec["clauses"].values():
        for st in (c.get("steps") or {}).values():
            memo = {}
            if _ev(spec, st.get("when", True), state, memo):
                args = {}
                for a, ex in sorted((st.get("args") or {}).items()):
                    v = _ev(spec, ex, state, memo)
                    args[a] = half_up(v) if isinstance(v, Fraction) else v
                calls.append({"tool": st["tool"], "args": args})
    k = P["kit"]
    owed = [o["id"] for o in item["memory"]["obligations"] if o.get("source") == k["ob_source"]]
    done = {e["id"] for e in item["memory"]["events"]
            if e.get("kind") == "discharged" and e.get("source") == k["ledger"] and e.get("receipt")}
    return canon(calls, [o for o in owed if o not in done])


def key(d):
    return None if d is None else json.dumps(d, sort_keys=True)


def rate(k, n):
    return round(k / n, 4) if n else None


def scores(suite, W, obs):
    out = {}
    for prop in ("input", "state", "action", "selective"):
        sens, spec, inv = [0, 0], [0, 0], [0, 0]
        for p in suite["pairs"]:
            if p["property"] != prop:
                continue
            da, db = obs.get(p["a"]), obs.get(p["b"])
            if p["side"] == "sensitivity":
                ok = da is not None and db is not None and key(da) != key(db) and key(db) == key(W[p["b"]])
                sens[0] += ok
                sens[1] += 1
            else:
                ok = da is not None and db is not None and key(da) == key(db)
                (spec if prop == "selective" else inv)[0] += ok
                (spec if prop == "selective" else inv)[1] += 1
        if prop == "selective":
            rs = [rate(*sens), rate(*spec)]
            out[prop] = min(r for r in rs if r is not None) if any(r is not None for r in rs) else None
        else:
            out[prop] = rate(*inv)
    return out


def check(rep):
    problems = []
    if rep.get("digest") != sha({k: v for k, v in rep.items() if k != "digest"}):
        problems.append("integrity: report digest does not match its content")
    suite = rep["suite"]
    if suite.get("digest") != sha({k: v for k, v in suite.items() if k != "digest"}):
        problems.append("integrity: suite digest does not match its content")
    W = {}
    for iid, item in suite["items"].items():
        W[iid] = warranted(suite["policies"][item["domain"]], item)
    for p in suite["pairs"]:
        if key(W[p["a"]]) != key(p["warranted_a"]) or key(W[p["b"]]) != key(p["warranted_b"]):
            problems.append(f"{p['id']}: warranted decision re-derived differently")
        label = "same" if key(W[p["a"]]) == key(W[p["b"]]) else "change"
        if label != p["label"]:
            problems.append(f"{p['id']}: label re-derived {label}, the report says {p['label']}")
        if (p["side"] == "sensitivity") != (label == "change"):
            problems.append(f"{p['id']}: a {label} pair counted as {p['side']}")
    for name, run in rep["runs"].items():
        mine = scores(suite, W, run["observations"])
        theirs = {k: v["rate"] for k, v in run["scores"]["properties"].items()}
        if mine != theirs:
            problems.append(f"run {name}: scores re-derived {mine}, the report says {theirs}")
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "pairs": len(suite["pairs"]),
            "items": len(suite["items"]), "runs": sorted(rep["runs"]), "problems": problems[:20],
            "n_problems": len(problems)}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    bad = 0
    for path in argv:
        with open(path, encoding="utf-8") as f:
            r = check(json.load(f))
        print(f"{r['verdict']}  {r['pairs']} pairs, {r['items']} items, runs: {', '.join(r['runs'])}  {path}")
        for p in r["problems"]:
            print("  - " + p)
        bad += r["verdict"] != "VERIFIED"
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
