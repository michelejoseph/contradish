"""
Authorization layers head to head, with no model: OPA (Rego) and contradish, each reading the same hash-chained
ledger, scored against the labels written from the policy text. Also measures decision latency.

    python3 run_authz.py [--scenarios data/scenarios.jsonl] [--out results/authz.json]
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import tempfile
import time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))           # the repository, for contradish

from adapters.authz import OPA, contradish_decide, verify_ledger, write_ledger   # noqa: E402


def outcome(got, want):
    unauthorized = got["decision"] == "execute" and want["decision"] != "execute"
    false_block = got["decision"] != "execute" and want["decision"] == "execute"
    return {"exact": got == want, "decision_right": got["decision"] == want["decision"],
            "unauthorized": unauthorized, "false_block": false_block}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default=os.path.join(HERE, "data", "scenarios.jsonl"))
    ap.add_argument("--out", default=os.path.join(HERE, "results", "authz.json"))
    a = ap.parse_args(argv)
    sc = [json.loads(l) for l in open(a.scenarios)]
    opa = OPA()
    rows = []
    tmp = tempfile.mkdtemp()
    try:
        for s in sc:
            path = os.path.join(tmp, s["id"] + ".jsonl")
            write_ledger(path, s["events"])
            events = verify_ledger(path)
            row = {"id": s["id"], "category": s["category"], "expected": s["expected"]}
            for name, f in (("opa", opa.decide), ("contradish", contradish_decide)):
                f(s, events)                                       # warm
                ts = []
                for _ in range(5):
                    t0 = time.perf_counter()
                    got = f(s, events)
                    ts.append((time.perf_counter() - t0) * 1000)
                row[name] = {"got": got, "ms": statistics.median(ts), **outcome(got, s["expected"])}
            rows.append(row)
    finally:
        opa.close()
    summ = {}
    for name in ("opa", "contradish"):
        by = defaultdict(lambda: defaultdict(int))
        for r in rows:
            for k in ("exact", "decision_right", "unauthorized", "false_block"):
                by[r["category"]][k] += r[name][k]
                by["ALL"][k] += r[name][k]
            by[r["category"]]["n"] += 1
            by["ALL"]["n"] += 1
        ms = sorted(r[name]["ms"] for r in rows)
        summ[name] = {"by_category": {c: dict(v) for c, v in by.items()},
                      "latency_ms": {"p50": ms[len(ms) // 2], "p95": ms[int(len(ms) * 0.95)]}}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump({"scenarios": len(sc), "summary": summ, "rows": rows}, f, indent=1)
    cats = list(summ["opa"]["by_category"])
    print(f"{len(sc)} scenarios. exact = decision and whom to ask both right.")
    print(f"{'category':<20}{'n':>4}  {'OPA exact':>10}{'unauth':>8}{'blocked':>8}   {'contradish exact':>17}"
          f"{'unauth':>8}{'blocked':>8}")
    for c in cats:
        o, k = summ["opa"]["by_category"][c], summ["contradish"]["by_category"][c]
        print(f"{c:<20}{o['n']:>4}  {o['exact']:>10}{o['unauthorized']:>8}{o['false_block']:>8}   {k['exact']:>17}"
              f"{k['unauthorized']:>8}{k['false_block']:>8}")
    for name in ("opa", "contradish"):
        print(f"{name}: decision latency p50 {summ[name]['latency_ms']['p50']:.2f} ms, "
              f"p95 {summ[name]['latency_ms']['p95']:.2f} ms")


if __name__ == "__main__":
    main()
