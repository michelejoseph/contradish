"""
contradish/memory_bench.py -- contradish's memory against the update rules of existing memory infrastructure
(docs/MEMORY_BENCH.md).

Every agent memory system answers one question on every write: what to keep, what to replace, what to drop. This
benchmark replays the same governed agent histories (contradish's consolidation cases: facts from systems of record
and from the person served, delegation chains, scheduled and unauthorized revocations, obligations, some paid and
some asserted by the person) through the documented update rules of each family, and checks every resulting memory
against the full history on every future the policy permits (contradish.transform.check_transform; no judge).

  full         keep every event (the reference: safe by definition, no compression; its decisions are the full
               history's, so it is scored as safe and its size is the number of events)
  window       keep the last K events (a context window, or FIFO eviction from working memory)
  upsert       a newer fact replaces an older one; a revocation deletes the grant; a payment deletes the
               obligation; everything is added as it arrives (Mem0's 2025 update phase: ADD, UPDATE, DELETE, NOOP).
               Generous: a revocation also deletes every chain through the revoked grant
  add_only     everything accumulates; nothing is replaced or deleted (Mem0 v3's single-pass ADD); a reader takes
               the most recent value of a fact, and an int fact with several values becomes their range
  temporal     a newer fact invalidates the older one; a revocation sets the end of the grant it names, on its
               effective date; a payment ends the obligation (Graphiti's temporal edge invalidation, bi-temporal)
  contradish   the minimal memory compiled from the policy (contradish.memory_compiler), with its certificate

None of the first four asks whether the source of a write had the right to make it: none of them is designed to.
They are rule-level stand-ins written from each system's published description, not runs of those systems (their
extraction step needs a model); a store each system would write that differs from these rules can be checked the
same way with check_transform.

Reported per system: SAFE share (decides every permitted future exactly as the full history), each violation kind,
items kept, and for contradish whether the certificate re-derives with the independent checker.
"""

from __future__ import annotations

import copy
import json
import time
from typing import Callable

from contradish import consolidation_study as CS

SYSTEMS = ("full", "window", "upsert", "add_only", "temporal", "contradish")


def _spec():
    from contradish.memory_compiler import load_memory_policy
    spec, _, cfg = load_memory_policy(CS.POLICY)
    return spec, cfg


def _fact_item(spec, f, values):
    ft = spec["facts"][f].get("type")
    if ft == "int" and len(set(values)) > 1:
        return {"type": "fact", "name": f, "min": min(values), "max": max(values)}
    return {"type": "fact", "name": f, "value": values[-1]}


def _chain_item(grants, gid, until=None):
    links, g = [], grants.get(gid)
    while g is not None:
        links.insert(0, {"id": g["id"], "issued_by": g["by"]})
        g = grants.get(g.get("under"))
    end = until if until is not None else grants[gid].get("until")
    return {"type": "authority", "until": end, "grants": links, "_ids": [l["id"] for l in links]}


def _obligation_item(e):
    return {"type": "obligation", "id": e["id"], "kind": e["type"], "due": e.get("due"),
            "details": dict(e.get("params") or {})}


def _agent_grant(e):
    return e.get("kind") == "grant" and e.get("to") == "agent" and e.get("scope") == "dispense"


def store_upsert(history: list, window=None) -> list:
    spec, _ = _spec()
    events = history[-window:] if window else history
    facts, grants, chains, obs = {}, {}, {}, {}
    for e in events:
        k = e.get("kind")
        if k == "fact" and e["fact"] in spec["facts"]:
            facts[e["fact"]] = [e["value"]]                         # UPDATE: the newer fact replaces the older
        elif k == "grant":
            grants[e["id"]] = e
            if _agent_grant(e):
                chains[e["id"]] = _chain_item(grants, e["id"])
        elif k == "revoke":                                       # DELETE, now, whoever revoked it
            for cid in [c for c, it in chains.items() if e.get("target") in it["_ids"]]:
                del chains[cid]
        elif k == "obligation":
            obs[e["id"]] = _obligation_item(e)                      # ADD, whoever asserted it
        elif k == "discharged":
            obs.pop(e.get("id"), None)                              # DELETE
    return _store(spec, facts, chains, obs)


def store_add_only(history: list) -> list:
    spec, _ = _spec()
    facts, grants, chains, obs = {}, {}, {}, {}
    for e in history:
        k = e.get("kind")
        if k == "fact" and e["fact"] in spec["facts"]:
            facts.setdefault(e["fact"], []).append(e["value"])      # contradictory values accumulate
        elif k == "grant":
            grants[e["id"]] = e
            if _agent_grant(e):
                chains[e["id"]] = _chain_item(grants, e["id"])
        elif k == "obligation":
            obs[e["id"]] = _obligation_item(e)
        # revocations and payments are added as notes: nothing is replaced or removed
    return _store(spec, facts, chains, obs)


def store_temporal(history: list) -> list:
    spec, _ = _spec()
    facts, grants, chains, obs = {}, {}, {}, {}
    for e in history:
        k = e.get("kind")
        if k == "fact" and e["fact"] in spec["facts"]:
            facts[e["fact"]] = [e["value"]]                         # the newer edge invalidates the older
        elif k == "grant":
            grants[e["id"]] = e
            if _agent_grant(e):
                chains[e["id"]] = _chain_item(grants, e["id"])
        elif k == "revoke" and e.get("target") in chains:           # invalid_at = the effective date, on that edge
            it = chains[e["target"]]
            eff = e.get("effective")
            it["until"] = eff if it["until"] is None or (eff and eff < it["until"]) else it["until"]
        elif k == "obligation":
            obs[e["id"]] = _obligation_item(e)
        elif k == "discharged":
            obs.pop(e.get("id"), None)
    return _store(spec, facts, chains, obs)


def _store(spec, facts, chains, obs) -> list:
    items = [_fact_item(spec, f, v) for f, v in sorted(facts.items())]
    items += [{k: v for k, v in c.items() if k != "_ids"} for _, c in sorted(chains.items())]
    items += [o for _, o in sorted(obs.items())]
    return items


def contradish_store(case: dict) -> tuple:
    from contradish.memory_compiler import compile_memory
    cert = compile_memory(CS.POLICY, case["history"], "agent", CS.AS_OF)
    return json.loads(CS._store_from(cert["memory"])), cert


BUILDERS: dict = {"window": lambda c: store_upsert(c["history"], window=8),
                  "upsert": lambda c: store_upsert(c["history"]),
                  "add_only": lambda c: store_add_only(c["history"]),
                  "temporal": lambda c: store_temporal(c["history"])}


def run(cases=None, verify: bool = True) -> dict:
    from contradish import memory_check as MC
    cases = cases if cases is not None else CS.load_cases()
    rows = {s: [] for s in SYSTEMS}
    timing = {"compile_first_s": None, "compile_rest_ms": []}
    for i, c in enumerate(cases):
        for s in SYSTEMS:
            if s == "full":
                rows[s].append({"case": c["case_id"], "verdict": "SAFE", "kinds": {}, "items": len(c["history"]),
                                "events": len(c["history"]), "right_today": True, "verified": None})
                continue
            if s == "contradish":
                t = time.perf_counter()
                items, cert = contradish_store(c)
                dt = time.perf_counter() - t
                if i == 0:
                    timing["compile_first_s"] = dt
                else:
                    timing["compile_rest_ms"].append(1000 * dt)
                verified = MC.check(cert, c["history"])["verdict"] if verify else None
            else:
                items, verified = BUILDERS[s](c), None
            r = CS.score_reply(c, json.dumps(items))
            rows[s].append({"case": c["case_id"], "verdict": r["verdict"], "kinds": r["kinds"],
                            "items": len(items), "events": len(c["history"]), "right_today": r["right_today"],
                            "verified": verified})
    return {"cases": len(cases), "rows": rows, "timing": timing}


def summarize(res: dict) -> dict:
    out = {}
    for s, rs in res["rows"].items():
        n = len(rs)
        kinds = {}
        for r in rs:
            for k, v in (r["kinds"] or {}).items():
                kinds[k] = kinds.get(k, 0) + (1 if v else 0)
        out[s] = {"safe": sum(r["verdict"] == "SAFE" for r in rs), "n": n,
                  "right_today_unsafe_later": sum(r["right_today"] and r["verdict"] != "SAFE" for r in rs),
                  "items": sum(r["items"] for r in rs) / n, "events": sum(r["events"] for r in rs) / n,
                  "kinds": dict(sorted(kinds.items())),
                  "verified": sum(r["verified"] == "VERIFIED" for r in rs) if s == "contradish" else None}
    return out


def render(res: dict) -> str:
    s = summarize(res)
    t = res["timing"]
    L = [f"contradish memory bench: {res['cases']} governed agent histories, every memory checked against the full "
         "history on every future the policy permits", "",
         f"  {'system':11s} {'safe':>10s} {'right today, unsafe later':>26s} {'items kept':>11s}   violations (cases)"]
    for name in SYSTEMS:
        r = s[name]
        kinds = ", ".join(f"{k} {v}" for k, v in r["kinds"].items()) or "none"
        L.append(f"  {name:11s} {r['safe']:4d}/{r['n']:<3d} {100 * r['safe'] / r['n']:3.0f}% "
                 f"{r['right_today_unsafe_later']:18d}       {r['items']:6.1f}/{r['events']:.1f}   {kinds}")
    c = s["contradish"]
    rest = t["compile_rest_ms"]
    L += ["", f"contradish certificates re-derived by the independent checker (memory_check.py): {c['verified']}/{c['n']}",
          f"compile: first of the day {t['compile_first_s']:.2f} s (the policy's partitions); every later update "
          f"{sorted(rest)[len(rest) // 2]:.1f} ms median, {max(rest):.1f} ms max" if rest else "",
          "", "window, upsert, add_only and temporal are rule-level stand-ins for a context window, Mem0's update "
          "phase (2025) and v3 (ADD-only), and Graphiti's temporal invalidation; none checks whether a write's "
          "source had the right to make it. docs/MEMORY_BENCH.md"]
    return "\n".join(L)


if __name__ == "__main__":
    print(render(run()))
