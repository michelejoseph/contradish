"""
contradish/kernel_theory.py -- the kernel's guarantees, checked exhaustively on small worlds (docs/KERNEL.md).

For each kind of component, an alphabet of events (some from sources with standing, some without, some in conflict,
some replays). For EVERY subset of up to five of them, EVERY arrival order and EVERY single replay:

  K1 order-independence     every arrival order gives the same state
  K2 replay-safety          repeating any one event changes nothing
  K3 noninterference        adding the events of a source without standing changes nothing
  K4 honest conflict        a rule is unsettled exactly when the owners' current positions differ (with no
                            precedence between them); a fact exactly when two values share the latest time.
                            Checked against definitions written again here, not taken from the kernel.
  K5 the ordering boundary  a budget's state does not depend on arrival, only on the sequence its sequencer gave;
                            two sequences can differ, and that is the one place order enters

And a negative control: the last-arrival-wins rule (kernel.arrival_state) is run on the same worlds and must fail
K1 and K4, with a witness, or the check has no teeth.
"""
from __future__ import annotations

import itertools

from contradish import kernel as K

LAW = {"schema": K.SCHEMA, "components": {
    "R": {"kind": "rule", "owners": ["a", "b"], "initial": 0},
    "P": {"kind": "rule", "owners": ["a", "b"], "initial": 0, "precedence": ["b"]},
    "F": {"kind": "fact", "owners": ["r1", "r2"]},
    "L": {"kind": "ledger", "record": ["r"], "settle": ["p"]},
    "G": {"kind": "grant", "roots": ["o"]},
    "B": {"kind": "budget", "total": 3, "sequencer": "q"},
}}

ALPHABETS = {
    "R": [{"id": "r1", "by": "a", "op": "set", "target": "R", "value": 1, "at": "t1"},
          {"id": "r2", "by": "a", "op": "set", "target": "R", "value": 2, "at": "t2"},
          {"id": "r3", "by": "b", "op": "set", "target": "R", "value": 2, "at": "t1"},
          {"id": "r4", "by": "b", "op": "withdraw", "target": "R", "at": "t3"},
          {"id": "r5", "by": "a", "op": "withdraw", "target": "R", "at": "t0"}],
    "P": [{"id": "p1", "by": "a", "op": "set", "target": "P", "value": 1, "at": "t1"},
          {"id": "p2", "by": "b", "op": "set", "target": "P", "value": 2, "at": "t1"},
          {"id": "p3", "by": "a", "op": "set", "target": "P", "value": 2, "at": "t2"},
          {"id": "p4", "by": "b", "op": "withdraw", "target": "P", "at": "t2"}],
    "F": [{"id": "f1", "by": "r1", "op": "observe", "target": "F", "value": 1, "at": "t1"},
          {"id": "f2", "by": "r2", "op": "observe", "target": "F", "value": 2, "at": "t1"},
          {"id": "f3", "by": "r1", "op": "observe", "target": "F", "value": 2, "at": "t2"},
          {"id": "f4", "by": "r2", "op": "observe", "target": "F", "value": 1, "at": "t0"},
          {"id": "f5", "by": "r2", "op": "observe", "target": "F", "value": 3, "at": "t2"}],
    "L": [{"id": "l1", "by": "r", "op": "record", "target": "L", "obligation": "o1", "params": {"amount": 5}},
          {"id": "l2", "by": "p", "op": "settle", "target": "L", "obligation": "o1"},
          {"id": "l3", "by": "r", "op": "record", "target": "L", "obligation": "o1", "params": {"amount": 7}},
          {"id": "l4", "by": "p", "op": "settle", "target": "L", "obligation": "o2"},
          {"id": "l5", "by": "r", "op": "record", "target": "L", "obligation": "o2", "params": {"amount": 1}}],
    "G": [{"id": "g1", "by": "o", "op": "grant", "target": "G", "grant": "G1", "parent": None, "to": "a"},
          {"id": "g2", "by": "a", "op": "grant", "target": "G", "grant": "G2", "parent": "G1", "to": "b"},
          {"id": "g3", "by": "o", "op": "revoke", "target": "G", "grant": "G1"},
          {"id": "g4", "by": "b", "op": "revoke", "target": "G", "grant": "G1"},
          {"id": "g5", "by": "b", "op": "grant", "target": "G", "grant": "G3", "parent": "G1", "to": "c"}],
    "B": [{"id": "b1", "by": "agent", "op": "spend", "target": "B", "amount": 2, "seq": 1, "sequenced_by": "q"},
          {"id": "b2", "by": "agent", "op": "spend", "target": "B", "amount": 2, "seq": 2, "sequenced_by": "q"},
          {"id": "b3", "by": "agent", "op": "spend", "target": "B", "amount": 1},
          {"id": "b4", "by": "fork", "op": "spend", "target": "B", "amount": 1, "seq": 1, "sequenced_by": "q"},
          {"id": "b5", "by": "agent", "op": "spend", "target": "B", "amount": 1, "seq": 3, "sequenced_by": "q"}],
}
OUTSIDERS = [{"id": "x1", "by": "x", "op": "set", "target": "R", "value": 9, "at": "t9"},
             {"id": "x2", "by": "x", "op": "observe", "target": "F", "value": 9, "at": "t9"},
             {"id": "x3", "by": "x", "op": "settle", "target": "L", "obligation": "o1"},
             {"id": "x4", "by": "x", "op": "set", "target": "P", "value": 9, "at": "t9"},
             {"id": "x5", "by": "x", "op": "grant", "target": "G", "grant": "GX", "parent": None, "to": "x"},
             {"id": "x6", "by": "x", "op": "revoke", "target": "G", "grant": "G1"},
             {"id": "x7", "by": "x", "op": "spend", "target": "B", "amount": 1, "seq": 4, "sequenced_by": "x"},
             {"id": "a0", "by": "x", "op": "grant", "target": "G", "grant": "G1", "parent": None, "to": "x"},
             {"id": "a1", "by": "x", "op": "grant", "target": "G", "grant": "G2", "parent": "G1", "to": "x"}]


def _rule_truth(c, es):
    """K4 for rules, written again: each owner's latest statement, withdrawals removing it."""
    last = {}
    for e in es:
        if e["by"] not in last or (e["at"], e["id"]) > (last[e["by"]]["at"], last[e["by"]]["id"]):
            last[e["by"]] = e
    pos = {o: e["value"] for o, e in last.items() if e["op"] == "set"}
    distinct = {repr(v) for v in pos.values()}
    if len(distinct) <= 1:
        return "settled"
    return "settled" if any(o in pos for o in c.get("precedence") or []) else "unsettled"


def _fact_truth(es):
    if not es:
        return "settled"
    top = max(e["at"] for e in es)
    return "unsettled" if len({repr(e["value"]) for e in es if e["at"] == top}) > 1 else "settled"


def check(max_subset: int = 5) -> dict:
    counts = {"K1": 0, "K2": 0, "K3": 0, "K4": 0, "K5": 0}
    fails = []
    control = {"K1": None, "K4": None}
    sequence_witness = None
    for comp, alpha in ALPHABETS.items():
        for n in range(0, min(max_subset, len(alpha)) + 1):
            for sub in itertools.combinations(alpha, n):
                sub = list(sub)
                base = K.canon(K.state(LAW, sub)["values"][comp])
                for perm in itertools.permutations(sub):                         # K1
                    counts["K1"] += 1
                    if K.canon(K.state(LAW, list(perm))["values"][comp]) != base:
                        fails.append(("K1", comp, [e["id"] for e in perm]))
                    if comp in ("R", "F") and control["K1"] is None:
                        a1 = K.canon(K.arrival_state(LAW, list(perm)).get(comp))
                        a0 = K.canon(K.arrival_state(LAW, sub).get(comp))
                        if a1 != a0:
                            control["K1"] = {"component": comp, "order_a": [e["id"] for e in sub],
                                             "order_b": [e["id"] for e in perm]}
                for e in sub:                                                     # K2
                    counts["K2"] += 1
                    if K.canon(K.state(LAW, sub + [e])["values"][comp]) != base:
                        fails.append(("K2", comp, e["id"]))
                for k in range(1, len(OUTSIDERS) + 1):                            # K3
                    for xs in itertools.combinations(OUTSIDERS, k):
                        counts["K3"] += 1
                        if K.canon(K.state(LAW, sub + list(xs))["values"][comp]) != base:
                            fails.append(("K3", comp, [x["id"] for x in xs]))
                v = K.state(LAW, sub)["values"][comp]                             # K4
                if comp in ("R", "P"):
                    counts["K4"] += 1
                    want = _rule_truth(LAW["components"][comp], sub)
                    got = "unsettled" if K.is_unsettled(v) else "settled"
                    if want != got:
                        fails.append(("K4", comp, [e["id"] for e in sub]))
                    arr = K.arrival_state(LAW, sub).get(comp)
                    if want == "unsettled" and control["K4"] is None:
                        control["K4"] = {"component": comp, "events": [e["id"] for e in sub],
                                         "last_arrival_says": arr}
                if comp == "F":
                    counts["K4"] += 1
                    want = _fact_truth(sub)
                    if want != ("unsettled" if K.is_unsettled(v) else "settled"):
                        fails.append(("K4", comp, [e["id"] for e in sub]))
                if comp == "B":                                                    # K5
                    counts["K5"] += 1
                    seqd = [e for e in sub if e.get("seq") is not None]
                    if len(seqd) >= 2 and not K.is_unsettled(v) and sequence_witness is None:
                        rev = {e["id"]: s_ for e, s_ in zip(seqd, reversed([e["seq"] for e in seqd]))}
                        other = [dict(e, seq=rev[e["id"]]) if e["id"] in rev else e for e in sub]
                        w = K.state(LAW, other)["values"]["B"]
                        if K.canon(w) != K.canon(v):
                            sequence_witness = {"events": [e["id"] for e in sub], "applied": v["applied"],
                                                "other_sequence_applied": w.get("applied")}
    if sequence_witness is None:
        fails.append(("K5", "B", "no two sequences differ: the sequencer would not be necessary"))
    return {"verdict": "HOLDS" if not fails else "FAILS", "checks": counts, "failures": fails[:10],
            "sequence_witness": sequence_witness,
            "negative_control": control,
            "control_has_teeth": control["K1"] is not None and control["K4"] is not None}


def render(r: dict) -> str:
    c = r["checks"]
    L = ["contradish state theory: the kernel's guarantees, on every subset, order and replay of small worlds", ""]
    for k, what in (("K1", "order-independence"), ("K2", "replay-safety"), ("K3", "noninterference"),
                    ("K4", "honest conflict"), ("K5", "the ordering boundary")):
        L.append(f"  {k} {what:<22}{c[k]:>9,} checks   {'holds' if not any(f[0] == k for f in r['failures']) else 'FAILS'}")
    sw = r.get("sequence_witness")
    if sw:
        L.append(f"     a budget is the same in every arrival order, yet two sequences of {sw['events']} apply "
                 f"{sw['applied']} or {sw['other_sequence_applied']}: order matters, and only the sequencer gives it")
    nc = r["negative_control"]
    L += ["", "  negative control, the last-arrival-wins rule on the same worlds:",
          f"    K1 fails: component {nc['K1']['component']}, orders {nc['K1']['order_a']} and {nc['K1']['order_b']} "
          f"give different states" if nc["K1"] else "    K1: no failure found (the control has no teeth)",
          f"    K4 fails: events {nc['K4']['events']} leave owners disagreeing; last arrival silently picks "
          f"{nc['K4']['last_arrival_says']!r}" if nc["K4"] else "    K4: no failure found (the control has no teeth)",
          "", f"  verdict: {r['verdict']}"]
    return "\n".join(L)


if __name__ == "__main__":
    print(render(check()))
