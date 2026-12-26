"""
contradish/integrate.py -- integration without erasure: one call that takes everything said about what an agent may
do, by everyone, and returns what can be unified, what must stay distinct, what can be decided, whom to ask, and what a
given reader may see (docs/INTEGRATE.md).

An agent's memory usually integrates by erasure. A summary keeps one version, a memory store overwrites the older
fact, and a vote keeps the majority. The disagreement, who held each position, and who had the right to hold one are
all gone. contradish integrates the other way round. Nothing is merged unless the parties with standing agree; nothing
said is dropped, only marked as not in effect; and every decision is computed from the positions, never chosen among
them.

    report = integrate(law, events, actions, reader=None)

      unified        components whose standing positions agree: the value, and every party holding it
      settled        components where parties with standing disagree and a DECLARED precedence settles it: the value,
                     and the overruled positions, kept with their holders
      distinct       components where parties with standing disagree and no precedence settles it: every position
                     kept, with its holder, and whom to ask; never resolved by recency, rank or majority
      not_in_effect  what was said by sources without standing: who said what, and why it changes nothing
      decisions      each action AUTHORIZED, PROHIBITED or UNRESOLVED (and whom to ask), on the kernel
      plan           the actions as options: what may be done, robust to every permitted revocation or revocable by
                     whom; otherwise the fewest parties to consult, and who blocks every option
      reader         with reader=: positions and claims only as that reader may see them (decisions are computed from
                     the whole record; a decision can itself reveal something: docs/DIFFERENTIATION.md section 7)

It composes contradish.kernel (standing, disputes, grants) and contradish.rewrite (decisions, plan, futures). It adds
no new semantics; it is the view in which nothing is erased.
"""
from __future__ import annotations

from typing import Dict, Optional, Sequence

from contradish import kernel as K
from contradish import rewrite as W


def _latest_positions(law: dict, events: Sequence[dict]) -> Dict[str, Dict[str, object]]:
    """Each party's own latest statement per rule or fact component, among parties with standing."""
    out: Dict[str, Dict[str, object]] = {}
    keyed = sorted(events, key=lambda e: (str(e.get("at") or ""), str(e.get("id"))))
    for e in keyed:
        c = law["components"].get(e.get("target"))
        if not c or c["kind"] not in ("rule", "fact") or K._standing(c, {k: v for k, v in e.items()
                                                                          if k != "private_to"}):
            continue
        pos = out.setdefault(e["target"], {})
        if e.get("op") == "withdraw":
            pos.pop(e["by"], None)
        else:
            pos[e["by"]] = e.get("value")
    return out


def integrate(law: dict, events: Sequence[dict], actions: Sequence[W.Action], reader: Optional[str] = None,
              futures: bool = True) -> dict:
    full = [W._strip(e) for e in events]
    st = K.state(law, full)
    seen = W.view(events, reader)
    seen_ids = {e.get("id") for e in seen}
    positions = _latest_positions(law, seen)
    unified, distinct, settled = {}, {}, {}
    for name, c in sorted(law["components"].items()):
        v = st["values"][name]
        if c["kind"] == "grant":
            unified[name] = {"holders": v.get("holders", []), "in_force": v.get("in_force", {})}
            if v.get("unsettled"):
                distinct[name] = {"conflicting_grants": v["unsettled"]}
            continue
        if c["kind"] not in ("rule", "fact"):
            continue
        if K.is_unsettled(v):
            distinct[name] = {"positions": {p: x for p, x in v["positions"].items()
                                            if p.split("@")[0] in positions.get(name, {}) or reader is None},
                              "ask": v["ask"], "why": v["why"]}
        elif v is not None:
            pos = positions.get(name, {})
            holders = sorted(p for p, x in pos.items() if K.canon(x) == K.canon(v))
            others = {p: x for p, x in pos.items() if K.canon(x) != K.canon(v)}
            if others:                                # owners disagree; a declared precedence settled it
                settled[name] = {"value": v, "held_by": holders, "overruled": others,
                                 "precedence": c.get("precedence", [])}
            else:
                unified[name] = {"value": v, "held_by": holders or ["(initial value)"]}
    by_id = {e.get("id"): e for e in events}
    not_in_effect = [{"event": i["event"], "by": by_id.get(i["event"], {}).get("by"),
                      "target": by_id.get(i["event"], {}).get("target"),
                      "said": by_id.get(i["event"], {}).get("value", by_id.get(i["event"], {}).get("op")),
                      "why": i["why"]}
                     for i in st["ignored"] if i["event"] in seen_ids]
    fut = W.revocation_futures(law, full) if futures else []
    prof = W.profile(law, full, actions)
    decisions = {a.name: {"status": k[0], "ask": list(k[1])} for a, k in zip(actions, prof)}
    return {"schema": "contradish.integrate/1", "reader": reader, "unified": unified, "settled": settled,
            "distinct": distinct,
            "not_in_effect": not_in_effect, "decisions": decisions, "plan": W.plan(law, full, actions, futures=fut),
            "withheld_from_reader": len(events) - len(seen) if reader else 0}


def render(rep: dict) -> str:
    L = []
    if rep["reader"]:
        L.append(f"as {rep['reader']} may see it ({rep['withheld_from_reader']} event(s) withheld)")
    L.append("Unified (everyone with standing agrees):")
    for n, u in rep["unified"].items():
        if "value" in u:
            L.append(f"  {n} = {u['value']!r}   held by {', '.join(map(str, u['held_by']))}")
        elif u.get("holders"):
            L.append(f"  {n}: held by {', '.join(u['holders'])}")
    if rep["settled"]:
        L.append("Settled by declared precedence (overruled positions kept):")
        for n, d in rep["settled"].items():
            L.append(f"  {n} = {d['value']!r}   held by {', '.join(d['held_by'])}; overruled: "
                     + "; ".join(f"{p} {x!r}" for p, x in d["overruled"].items())
                     + f"   (precedence {' > '.join(d['precedence'])})")
    L.append("Distinct (kept apart, with every position; not settled by recency, rank or majority):")
    for n, d in rep["distinct"].items():
        if "positions" in d:
            L.append(f"  {n}: " + "; ".join(f"{p} {x!r}" for p, x in d["positions"].items())
                     + f"   ask {', '.join(d['ask'])}")
        else:
            L.append(f"  {n}: conflicting grants {d['conflicting_grants']}")
    if not rep["distinct"]:
        L.append("  (none)")
    L.append("Said without standing (kept, not in effect):")
    for x in rep["not_in_effect"]:
        L.append(f"  {x['by']} on {x['target']}: {x['said']!r}   ({x['why']})")
    if not rep["not_in_effect"]:
        L.append("  (none)")
    L.append("Decisions:")
    for a, d in rep["decisions"].items():
        L.append(f"  {d['status']:<11} {a}" + (f"   ask {', '.join(d['ask'])}" if d["ask"] else ""))
    p = rep["plan"]
    if p.get("choose"):
        rv = p["revocable_by"].get(p["choose"])
        L.append(f"Plan: act on {p['choose']!r}" + (f" (revocable by {', '.join(rv)})" if rv else
                                                    " (holds on every permitted revocation)"))
    elif p.get("fewest"):
        L.append(f"Plan: nothing is authorized; fewest to consult: {p['fewest']!r} "
                 f"({', '.join(p['consult'][p['fewest']]['parties'])})"
                 + (f"; blocking every option: {', '.join(p['conflict'])}" if p["conflict"] else ""))
    return "\n".join(L)


# ---------------------------------------------------------------------------------------------------- erasure

def _positions_scenario(R):
    """A history in which the parties with standing actually take positions (often revising, sometimes
    disagreeing), mixed with claims from channels without standing."""
    from contradish import rewrite_bench as B
    h = B.H()
    comps = [("ops", ["finance"], ["permit", "forbid"]), ("high", ["compliance", "finance"], ["permit", "forbid"]),
             ("joint", ["alice", "bob"], ["permit", "forbid"]), ("limit", ["finance"], [100, 500])]
    steps = []
    for t, owners, vals in comps:
        for o in owners:
            for _ in range(R.choice([0, 1, 1, 2])):
                steps.append(("set", t, R.choice(vals), o))
        if R.random() < 0.5:
            steps.append(("set", t, R.choice(vals), R.choice(B.CHANS)))
    for _ in range(R.choice([0, 1, 2])):
        steps.append(("fact", "verified", R.random() < 0.8, R.choice(["kyc", "email:customer"])))
    R.shuffle(steps)
    for kind, t, v, by in steps:
        (h.set if kind == "set" else h.fact)(t, v, by)
    return h.ev


def erasure_bench(n: int = 1000, seed: int = 0) -> dict:
    """How much each way of integrating erases. Over generated histories, the standing positions (each party's own
    latest position on each component it has the right to hold) that a representation still holds, attributed to
    the right party; and the disagreements among parties with standing that it still shows as disagreements."""
    import random
    from contradish import rewrite_bench as B
    Lw, R = B.law(), random.Random(seed)
    acts = B.actions(Lw)

    def positions(ev):
        return {(t, p, K.canon(v)) for t, d in _latest_positions(Lw, ev).items() for p, v in d.items()}

    def disputes(ev):
        return set(K.state(Lw, [W._strip(e) for e in ev])["unsettled"])

    reps = {"latest_word": lambda ev: [e for i, e in enumerate(ev)
                                       if not any(x.get("target") == e.get("target") for x in ev[i + 1:])],
            "consolidate": B.t_consolidate, "receipts": B.t_receipts, "window_4": B.t_window,
            "compact": lambda ev: W.compact(Lw, ev, acts)[0], "integrate": lambda ev: list(ev)}
    kept = {k: [0, 0] for k in reps}
    disp = {k: [0, 0] for k in reps}
    for _ in range(n):
        ev = _positions_scenario(R)
        truth, td = positions(ev), disputes(ev)
        for k, f in reps.items():
            out = f(ev)
            kept[k][0] += len(truth & positions(out))
            kept[k][1] += len(truth)
            disp[k][0] += len(td & disputes(out))
            disp[k][1] += len(td)
    return {"histories": n, "seed": seed,
            "positions_kept": {k: a / max(b, 1) for k, (a, b) in kept.items()},
            "disagreements_kept": {k: a / max(b, 1) for k, (a, b) in disp.items()},
            "totals": {"positions": kept["integrate"][1], "disagreements": disp["integrate"][1]}}


def demo() -> str:
    from contradish import rewrite_bench as B
    Lw = B.law()
    ev = (B.H().grant("eu", "g1", "finance", "dana").grant("eu", "g2", "dana", "agent", parent="g1")
          .set("high", "permit", "finance").set("high", "forbid", "compliance")
          .set("joint", "permit", "alice").set("joint", "forbid", "bob")
          .set("ops", "permit", "finance").fact("verified", True, "email:customer")
          .fact("verified", True, "kyc").set("limit", 100, "finance", private_to=["finance"])
          .set("joint", "permit", "email:customer").ev)
    rep = integrate(Lw, ev, B.actions(Lw))
    b = erasure_bench(500)
    lines = ["contradish integrate: everything said, integrated without erasure.", "", render(rep), "",
             f"How much each way of integrating erases ({b['histories']} generated histories; "
             f"{b['totals']['positions']} standing positions, {b['totals']['disagreements']} disagreements):",
             f"  {'method':<14}{'positions kept':>16}{'disagreements kept':>20}"]
    for k in b["positions_kept"]:
        lines.append(f"  {k:<14}{b['positions_kept'][k]:>16.3f}{b['disagreements_kept'][k]:>20.3f}")
    return "\n".join(lines)
