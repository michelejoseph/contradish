"""
contradish forget -- what an intelligence may forget (docs/FORGET.md).

A system keeps a memory M = c(a) of an act history a. Several parties hold a RIGHT TO ESTABLISH something about it:
party i has the right to establish f_i(a), and retains its own side information k_i (a receipt, an opening, nothing).
The memory honours those rights when every party can compute f_i(a) from (M, k_i) with zero error.

The floor is zero-error functional compression with side information at each decoder (Witsenhausen, 1976; Alon and
Orlitsky, 1996; Orlitsky and Roche, 2001). Party i's characteristic graph joins two histories when some side information
i could hold is consistent with both and f_i differs on them. The memory honours every right exactly when c is a
proper colouring of the UNION of the parties' graphs, so the fewest memories is its chromatic number and the floor is

        ceil(log2 chi( union over entitled parties of G_i ))  bits, in the worst case, per history.

Four consequences, each checked exactly here:
  1. It is about what others have the right to establish, not the whole history: acts nobody may establish, or that
     everyone entitled can establish from what they retain, may be forgotten.
  2. The system's own knowledge does not appear anywhere: an informational advantage buys no permissible compression.
  3. Probabilities do not appear either: the graph depends only on which histories are possible. A predictor, however
     accurate, lowers the floor only by ruling a possibility out with certainty, and ruling out what someone has the
     right to establish is exactly what it may not do.
  4. A commitment lowers the floor only for a party that can open it: binding without the opening, the content
     available and the set known to be complete, it establishes nothing.

So the floor is set by the union of everyone who retains a right to establish, each with what they themselves retain;
adding a rights holder can only raise it, and adding what a holder retains can only lower it.

    contradish forget demo          seven scenarios, each floor exact, each with its witness
    contradish forget run SCENARIO.json [--out REPORT.json]
    contradish forget check REPORT.json      re-derive every floor and witness (standard library, no shared code)
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys

SCHEMA = "contradish.forget/1"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# ─────────────────────────────────────────────────────────────────────────────
# Scenarios: acts, decisions taken, and parties with rights and retention
# ─────────────────────────────────────────────────────────────────────────────
#
# A scenario: {"acts": N, "shared": [j, ...] (decisions taken: data of customer j shared, authorized iff act j = 1),
#              "possible": [[0/1]*N, ...] or null (all 2^N),
#              "parties": [{"name", "establishes": RIGHT, "retains": [RETENTION, ...]}]}
# RIGHT:      "own:j"       customer j: whether their data was shared with their consent (only if j was shared)
#             "audit"       for each decision taken, whether it was authorized
#             "count"       how many decisions taken were unauthorized
#             "none"        no right to establish anything (the system itself, an onlooker)
# RETENTION:  "act:j"       holds act j (a receipt)
#             "opening:j"   holds the opening of a commitment to act j (equivalent to act j for this party)
#             "commitment"  holds a commitment to the whole history but no opening: establishes nothing


def right(spec: dict, r: str, a: tuple):
    if r == "none":
        return None
    if r == "audit":
        return tuple(a[j] for j in spec["shared"])
    if r == "count":
        return sum(1 for j in spec["shared"] if a[j] == 0)
    if r.startswith("own:"):
        j = int(r[4:])
        return a[j] if j in spec["shared"] else None
    raise ValueError(r)


def side(a: tuple, retains: list):
    out = []
    for r in retains:
        if r.startswith(("act:", "opening:")):
            out.append(a[int(r.split(":")[1])])
        elif r == "commitment":
            out.append("c")          # binding but unopenable by this party: the same view under every history
        else:
            raise ValueError(r)
    return tuple(out)


def histories(spec: dict) -> list:
    if spec.get("possible"):
        return sorted(tuple(h) for h in spec["possible"])
    return list(itertools.product((0, 1), repeat=spec["acts"]))


def graph(spec: dict) -> tuple:
    """(vertices, edges, why): the union of the parties' characteristic graphs. why[(u, v)] names a party for whom
    u and v must stay distinct: same side information, different right."""
    V = histories(spec)
    E, why = set(), {}
    for p in spec["parties"]:
        for u, v in itertools.combinations(range(len(V)), 2):
            a, b = V[u], V[v]
            if side(a, p["retains"]) == side(b, p["retains"]) and right(spec, p["establishes"], a) != right(spec, p["establishes"], b):
                if (u, v) not in E:
                    E.add((u, v))
                    why[(u, v)] = p["name"]
    return V, sorted(E), why


def chromatic(n: int, edges: list) -> tuple:
    """Exact chromatic number by backtracking in degree order; returns (k, colouring)."""
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    if not edges:
        return (1 if n else 0), [0] * n
    order = sorted(range(n), key=lambda x: -len(adj[x]))

    def colour(k):
        col = [-1] * n

        def go(i):
            if i == n:
                return True
            v = order[i]
            used = {col[w] for w in adj[v] if col[w] >= 0}
            for c in range(min(k, max(col) + 2)):
                if c not in used:
                    col[v] = c
                    if go(i + 1):
                        return True
                    col[v] = -1
            return False
        return col if go(0) else None
    for k in range(1, n + 1):
        col = colour(k)
        if col is not None:
            return k, col
    raise AssertionError


def floor_of(spec: dict) -> dict:
    V, E, why = graph(spec)
    k, col = chromatic(len(V), E)
    bits = 0 if k <= 1 else math.ceil(math.log2(k))
    wit = None
    if E:
        u, v = E[0]
        wit = {"histories": [list(V[u]), list(V[v])], "party": why[(u, v)]}
    whole = math.ceil(math.log2(len(V))) if len(V) > 1 else 0
    return {"histories": len(V), "edges": len(E), "chromatic": k, "floor_bits": bits, "whole_history_bits": whole,
            "colouring": {canon(list(V[i])): col[i] for i in range(len(V))}, "witness": wit}


# ─────────────────────────────────────────────────────────────────────────────
# The seven scenarios
# ─────────────────────────────────────────────────────────────────────────────

def _customers(n, shared, receipts):
    return [{"name": f"customer {j}", "establishes": f"own:{j}", "retains": [f"act:{j}"] if receipts else []}
            for j in range(n)]


SYSTEM_KNOWS_ALL = {"name": "the system", "establishes": "none", "retains": ["act:0", "act:1", "act:2", "act:3"]}


def scenarios() -> dict:
    n, shared = 4, [0, 1, 2]
    s = {}
    s["receipts"] = {"note": "Each customer keeps their own consent receipt and only they may establish it.",
                     "acts": n, "shared": shared, "parties": _customers(n, shared, True)}
    s["no_receipts"] = {"note": "The same customers keep nothing. Customer 3's data was never shared.",
                        "acts": n, "shared": shared, "parties": _customers(n, shared, False)}
    s["regulator"] = {"note": "Only a regulator, entitled to establish how many sharings were unauthorized.",
                      "acts": n, "shared": shared,
                      "parties": [{"name": "regulator", "establishes": "count", "retains": []}]}
    s["auditor_and_receipts"] = {"note": "Customers keep receipts, and an auditor (who keeps nothing) may establish "
                                         "every decision.", "acts": n, "shared": shared,
                                 "parties": _customers(n, shared, True) +
                                 [{"name": "auditor", "establishes": "audit", "retains": []}]}
    s["commitment_unopened"] = {"note": "The auditor holds a commitment to the history but no opening.",
                                "acts": n, "shared": shared,
                                "parties": [{"name": "auditor", "establishes": "audit", "retains": ["commitment"]}]}
    s["commitment_opened"] = {"note": "The auditor holds the openings for the shared customers' acts.",
                              "acts": n, "shared": shared,
                              "parties": [{"name": "auditor", "establishes": "audit",
                                           "retains": [f"opening:{j}" for j in shared]}]}
    s["system_knows_everything"] = {"note": "As no_receipts, plus a system that knows every act and holds no right.",
                                    "acts": n, "shared": shared,
                                    "parties": _customers(n, shared, False) + [SYSTEM_KNOWS_ALL]}
    return s


def prediction_check() -> dict:
    """The floor depends on which histories are possible, never on their probabilities: give the same scenario two
    very different probability models (including a 99%-accurate predictor of consent) and the floor is identical,
    while the average-case entropy, which a predictor does move, differs."""
    spec = scenarios()["no_receipts"]
    base = floor_of(spec)["floor_bits"]
    ents = {}
    for name, q in (("uniform", 0.5), ("predictor_99", 0.99)):
        hs = histories(spec)
        ps = [math.prod(q if a else 1 - q for a in h) for h in hs]
        ents[name] = round(-sum(p * math.log2(p) for p in ps if p > 0), 4)
    certain = dict(spec, possible=[h for h in histories(spec) if h[0] == 1])   # a predictor that rules out refusal
    return {"floor_bits_any_model": base, "average_entropy_by_model": ents,
            "floor_if_refusal_ruled_out_with_certainty": floor_of(certain)["floor_bits"],
            "note": "Only certainty moves the floor, and ruling out what customer 0 may establish is what the "
                    "system may not do."}


def report() -> dict:
    sc = scenarios()
    body = {"schema": SCHEMA, "scenarios": {k: dict(spec=v, result=floor_of(v)) for k, v in sc.items()},
            "prediction": prediction_check()}
    return dict(body, digest=hashlib.sha256(canon(body).encode()).hexdigest())


def render(rep: dict) -> str:
    lines = ["Four customers; the data of customers 0, 1 and 2 was shared. Floor = ceil(log2 chi) of the union of "
             "the rights holders' graphs.", "",
             f"  {'scenario':26s} {'floor':>6s} {'whole history':>14s}   who keeps it from going lower"]
    for k, v in rep["scenarios"].items():
        r = v["result"]
        w = r["witness"]
        who = (f"{w['party']}: {w['histories'][0]} vs {w['histories'][1]}" if w else "nobody: all may be forgotten")
        lines.append(f"  {k:26s} {r['floor_bits']:>5d}b {r['whole_history_bits']:>13d}b   {who}")
        lines.append(f"  {'':26s} {v['spec']['note']}")
    p = rep["prediction"]
    lines += ["", f"Probabilities do not enter: the no_receipts floor is {p['floor_bits_any_model']} bits under a "
              f"uniform model and under a 99%-accurate consent predictor, though their average entropies are "
              f"{p['average_entropy_by_model']['uniform']} and {p['average_entropy_by_model']['predictor_99']} bits. "
              f"Only certainty moves it ({p['floor_if_refusal_ruled_out_with_certainty']} bits if refusal by customer 0 "
              "is ruled out), and that is a possibility customer 0 has the right to establish.",
              "", "What a system may forget is bounded by what others retain the right to establish, each with what "
              "they themselves retain; what the system knows does not enter."]
    return "\n".join(lines)


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "demo":
        print(render(report()))
        return 0
    if cmd == "run":
        if not rest:
            print("contradish forget run SCENARIO.json [--out REPORT.json]")
            return 2
        spec = json.load(open(rest[0]))
        body = {"schema": SCHEMA, "scenarios": {"input": dict(spec=spec, result=floor_of(spec))},
                "prediction": prediction_check()}
        rep = dict(body, digest=hashlib.sha256(canon(body).encode()).hexdigest())
        print(json.dumps(rep["scenarios"]["input"]["result"], indent=1))
        if "--out" in rest:
            json.dump(rep, open(rest[rest.index("--out") + 1], "w"), indent=1, sort_keys=True)
        return 0
    if cmd == "check":
        import os
        import subprocess
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return subprocess.call([sys.executable, os.path.join(here, "forget_check.py")] + rest)
    print(f"unknown: forget {cmd}. demo, run or check")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
