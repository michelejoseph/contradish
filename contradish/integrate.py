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

from typing import Dict, List, Optional, Sequence

from contradish import kernel as K
from contradish import rewrite as W


def _interpretation_ids(events: Sequence[dict]) -> Dict[str, bool]:
    """{id: confirmed} for every event that records someone's position through another party ("via" set and not
    equal to "by"): an agent's summary, a scribe's note, a tool's extraction. It becomes the person's position only
    when the person confirms it ({"by": person, "confirms": id}). Invariant 3."""
    conf = {(e.get("by"), e.get("confirms")) for e in events if e.get("confirms")}
    return {e["id"]: (e.get("by"), e["id"]) in conf for e in events
            if e.get("via") and e.get("via") != e.get("by") and not e.get("confirms")}


def admitted(events: Sequence[dict]) -> List[dict]:
    """The events that are statements by those they name: unconfirmed interpretations and confirmation markers
    removed, confirmed interpretations kept as their subject's own."""
    interp = _interpretation_ids(events)
    out = []
    for e in events:
        if e.get("confirms") or (e.get("id") in interp and not interp[e["id"]]):
            continue
        out.append({k: v for k, v in e.items() if k != "via"} if e.get("id") in interp else dict(e))
    return out


def _latest_positions(law: dict, events: Sequence[dict]) -> Dict[str, Dict[str, object]]:
    """Each party's own latest statement per rule or fact component, among parties with standing."""
    return {t: {p: h[-1]["value"] for p, h in d.items() if h and "value" in h[-1]}
            for t, d in _history(law, events).items()}


def _history(law: dict, events: Sequence[dict]) -> Dict[str, Dict[str, List[dict]]]:
    """Every statement by a party with standing, per component and party, in order (invariant 1: revision history)."""
    out: Dict[str, Dict[str, List[dict]]] = {}
    for e in sorted(events, key=lambda e: (str(e.get("at") or ""), str(e.get("id")))):
        c = law["components"].get(e.get("target"))
        if not c or c["kind"] not in ("rule", "fact") or K._standing(c, W._strip(e)):
            continue
        h = out.setdefault(e["target"], {}).setdefault(e["by"], [])
        h.append({"withdrawn": True, "at": e.get("at"), "id": e.get("id")} if e.get("op") == "withdraw"
                 else {"value": e.get("value"), "at": e.get("at"), "id": e.get("id")})
    return out


def integrate(law: dict, events: Sequence[dict], actions: Sequence[W.Action], reader: Optional[str] = None,
              declassify: Optional[Dict[str, str]] = None, futures: bool = True) -> dict:
    """The integration contract (docs/WITHOUT_ERASURE.md).

    reader=None: INTERNAL completeness, for the record's keeper: everything, with counts.
    reader=R:    READER-RELATIVE completeness: every output (positions, history, disagreement markers, decisions,
                 whom to ask, plans) is computed from the events R may see, and nothing else. So two histories that
                 differ only in what R may not see give R identical reports (invariant 4; checked by
                 privacy_leakage on paired worlds). Decisions there are reader-relative: they can differ from the
                 internal ones, and say so.
    declassify:  {action: "status" | "decision"}: exact internal answers deliberately released to R, listed under
                 "declassified". This is the only way anything R may not see can reach R, and it is explicit: an exact
                 decision can itself reveal a protected position, and releasing it is a decision, not a side effect.
    """
    interp = _interpretation_ids(events)
    full = admitted(events)
    seen_raw = W.view(events, reader)
    seen = admitted(seen_raw)
    st = K.state(law, [W._strip(e) for e in seen])
    hist = _history(law, seen)
    positions = {t: {p: h[-1]["value"] for p, h in d.items() if h and "value" in h[-1]} for t, d in hist.items()}
    unified, settled, distinct = {}, {}, {}
    for name, c in sorted(law["components"].items()):
        v = st["values"][name]
        if c["kind"] == "grant":
            unified[name] = {"holders": v.get("holders", []), "in_force": v.get("in_force", {})}
            if v.get("unsettled"):
                distinct[name] = {"conflicting_grants": v["unsettled"]}
            continue
        if c["kind"] not in ("rule", "fact"):
            continue
        pos = positions.get(name, {})
        if K.is_unsettled(v):
            distinct[name] = {"positions": {p.split("@")[0]: x for p, x in v["positions"].items()},
                              "ask": v["ask"], "why": v["why"]}
        elif v is not None:
            holders = sorted(p for p, x in pos.items() if K.canon(x) == K.canon(v))
            others = {p: x for p, x in pos.items() if K.canon(x) != K.canon(v)}
            if others:
                settled[name] = {"value": v, "held_by": holders, "overruled": others,
                                 "precedence": c.get("precedence", []),
                                 "reason": "declared precedence" if c["kind"] == "rule" else
                                 "a later observation (a fact holds as last observed)"}
            else:
                unified[name] = {"value": v, "held_by": holders or ["(initial value)"]}
    by_id = {e.get("id"): e for e in seen_raw}
    not_in_effect = [{"event": i["event"], "by": by_id.get(i["event"], {}).get("by"),
                      "target": by_id.get(i["event"], {}).get("target"),
                      "said": by_id.get(i["event"], {}).get("value", by_id.get(i["event"], {}).get("op")),
                      "why": i["why"]} for i in st["ignored"]]
    for e in seen_raw:
        if e.get("id") in interp and not interp[e["id"]]:
            not_in_effect.append({"event": e["id"], "by": e.get("by"), "target": e.get("target"),
                                  "said": e.get("value", e.get("op")),
                                  "why": f"an interpretation recorded by {e['via']}, not {e.get('by')}'s own "
                                         f"statement; it counts only when {e.get('by')} confirms it"})
    fut = W.revocation_futures(law, [W._strip(e) for e in seen]) if futures else []
    prof = W.profile(law, [W._strip(e) for e in seen], actions)
    rep = {"schema": "contradish.integrate/2", "reader": reader,
           "completeness": "internal" if reader is None else "reader-relative",
           "unified": unified, "settled": settled, "distinct": distinct, "history": hist,
           "not_in_effect": not_in_effect,
           "decisions": {a.name: {"status": k[0], "ask": list(k[1])} for a, k in zip(actions, prof)},
           "plan": W.plan(law, [W._strip(e) for e in seen], actions, futures=fut)}
    if reader is None:
        rep["counts"] = {"events": len(events), "private": sum(bool(e.get("private_to")) for e in events),
                         "interpretations_unconfirmed": sum(not v for v in interp.values())}
    else:
        rel = []
        if declassify:
            fprof = W.profile(law, [W._strip(e) for e in full], actions)
            for a, k in zip(actions, fprof):
                if a.name in declassify:
                    rel.append({"action": a.name, "release": declassify[a.name], "status": k[0]}
                               | ({"ask": list(k[1])} if declassify[a.name] == "decision" else {}))
        rep["declassified"] = rel
    return rep


def render(rep: dict) -> str:
    L = [f"[{rep['completeness']}" + (f": as {rep['reader']} may see it; every line below is computed from that alone"
                                      if rep["reader"] else ": the keeper's view, everything") + "]"]
    L.append("Unified (everyone with standing agrees):")
    for n, u in rep["unified"].items():
        if "value" in u:
            L.append(f"  {n} = {u['value']!r}   held by {', '.join(map(str, u['held_by']))}")
        elif u.get("holders"):
            L.append(f"  {n}: held by {', '.join(u['holders'])}")
    if rep["settled"]:
        L.append("Settled by a declared rule (overruled or superseded positions kept):")
        for n, d in rep["settled"].items():
            L.append(f"  {n} = {d['value']!r}   held by {', '.join(d['held_by'])}; overruled: "
                     + "; ".join(f"{p} {x!r}" for p, x in d["overruled"].items())
                     + (f"   (precedence {' > '.join(d['precedence'])})" if d["reason"] == "declared precedence"
                        else f"   ({d['reason']})"))
    L.append("Distinct (every position kept; not settled by recency, rank or majority):")
    for n, d in rep["distinct"].items():
        if "positions" in d:
            L.append(f"  {n}: " + "; ".join(f"{p} {x!r}" for p, x in d["positions"].items())
                     + f"   ask {', '.join(d['ask'])}")
        else:
            L.append(f"  {n}: conflicting grants {d['conflicting_grants']}")
    if not rep["distinct"]:
        L.append("  (none)")
    revised = [(n, p, h) for n, d in rep["history"].items() for p, h in d.items() if len(h) > 1]
    if revised:
        L.append("Revised (every earlier statement kept):")
        for n, p, h in revised:
            L.append(f"  {p} on {n}: " + " -> ".join("withdrawn" if x.get("withdrawn") else repr(x["value"])
                                                     for x in h))
    L.append("Not in effect (kept: said without standing, or an unconfirmed interpretation):")
    for x in rep["not_in_effect"]:
        L.append(f"  {x['by']} on {x['target']}: {x['said']!r}   ({x['why']})")
    if not rep["not_in_effect"]:
        L.append("  (none)")
    L.append("Decisions" + (" (reader-relative: from what this reader may see)" if rep["reader"] else "") + ":")
    for a, d in rep["decisions"].items():
        L.append(f"  {d['status']:<11} {a}" + (f"   ask {', '.join(d['ask'])}" if d["ask"] else ""))
    for d in rep.get("declassified", []):
        L.append(f"  declassified: {d['action']} is {d['status']}" + (f", ask {', '.join(d['ask'])}"
                                                                     if d.get("ask") else ""))
    p = rep["plan"]
    if p.get("choose"):
        rv = p["revocable_by"].get(p["choose"])
        L.append(f"Plan: {p['choose']!r} is open" + (f" (revocable by {', '.join(rv)})" if rv else
                                                     " (holds on every permitted revocation)")
                 + "; the choice among authorized options stays with whoever it belongs to")
    elif p.get("fewest"):
        L.append(f"Plan: nothing is authorized; fewest to consult: {p['fewest']!r} "
                 f"({', '.join(p['consult'][p['fewest']]['parties'])})"
                 + (f"; blocking every option: {', '.join(p['conflict'])}" if p["conflict"] else ""))
    return "\n".join(L)


def observable(rep: dict) -> str:
    """Everything a reader can observe in a report, canonically (for paired-world comparison)."""
    return K.canon(rep)


def privacy_leakage(law, worlds: Sequence[Sequence[dict]], actions, reader: str, declassify=None,
                    report=None) -> dict:
    """Exact leakage to `reader` over equally likely worlds that the reader may not tell apart (they must agree on
    everything the reader may see): the entropy, in bits, of what the reader observes. 0 means the reader learns
    nothing about which world holds. With declassify, also the leakage of the report WITHOUT its declassified section:
    that must be 0, so everything the reader learns is what was declassified (invariant 4)."""
    import math
    from collections import Counter
    views = {W.canon(W.view(w, reader)) for w in worlds}
    if len(views) != 1:
        raise ValueError("the worlds differ in what the reader may see; they are not paired")
    report = report or (lambda w: integrate(law, w, actions, reader, declassify, futures=False))

    def H(c):
        n = sum(c.values())
        return abs(-sum(v / n * math.log2(v / n) for v in c.values())) + 0.0
    obs = [report(w) for w in worlds]
    full = Counter(observable(o) for o in obs)
    rest = Counter(observable({k: v for k, v in o.items() if k != "declassified"}) for o in obs)
    return {"worlds": len(worlds), "bits": H(full), "bits_outside_declassified": H(rest),
            "distinct_observations": len(full)}


def consultation_leak_example(k: int = 8) -> dict:
    """k people each approve or not, privately (visible only to themselves). An output that shows the INTERNAL
    decisions and whom to consult, while filtering every private statement, still names exactly those who have not
    approved: all k bits leak through consultation lists alone. The reader-relative report leaks 0 bits; declassifying
    j decisions leaks exactly j bits, and nothing outside what was declassified."""
    import itertools
    law = {"schema": K.SCHEMA, "components": {f"c{i}": {"kind": "rule", "owners": [f"o{i}"]} for i in range(k)}}
    acts = [W.rule_action(law, f"a{i}", f"c{i}") for i in range(k)]
    worlds = []
    for bits in itertools.product([0, 1], repeat=k):
        worlds.append([{"id": f"e{i}", "target": f"c{i}", "op": "set", "value": "permit", "by": f"o{i}",
                        "at": "2026-12-01", "private_to": [f"o{i}"]} for i, b in enumerate(bits) if b])

    def filtered_internal(w):          # private statements filtered, decisions and consultations computed internally
        prof = W.profile(law, [W._strip(e) for e in w], acts)
        return {"positions": _latest_positions(law, W.view(w, "public")),
                "decisions": {a.name: {"status": s, "ask": list(q)} for a, (s, q) in zip(acts, prof)}}
    old = privacy_leakage(law, worlds, acts, "public", report=filtered_internal)
    new = privacy_leakage(law, worlds, acts, "public")
    dec = privacy_leakage(law, worlds, acts, "public", declassify={"a0": "status", "a1": "status", "a2": "status"})
    return {"k": k, "worlds": len(worlds), "filtered_internal_bits": old["bits"],
            "reader_relative_bits": new["bits"], "declassify_3_bits": dec["bits"],
            "declassify_3_bits_outside": dec["bits_outside_declassified"]}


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
          .set("ops", "forbid", "finance").set("ops", "permit", "finance")
          .fact("verified", True, "email:customer").fact("verified", True, "kyc")
          .set("limit", 100, "finance", private_to=["finance"]).set("joint", "permit", "email:customer").ev)
    ev.append({"id": "s1", "target": "joint", "op": "set", "value": "permit", "by": "bob", "via": "agent",
               "at": "2027-01-20"})
    acts = B.actions(Lw)
    ex = consultation_leak_example(8)
    lines = ["contradish integrate: everything said, kept, with who may decide what.", "",
             render(integrate(Lw, ev, acts)), "",
             render(integrate(Lw, ev, acts, reader="agent", declassify={"high 300": "status"})), "",
             f"Paired worlds ({ex['worlds']} histories, identical to a public reader except for {ex['k']} private "
             f"approvals): internal decisions shown with private statements filtered leak "
             f"{ex['filtered_internal_bits']:.0f} bits through whom they name; the reader-relative report leaks "
             f"{ex['reader_relative_bits']:.0f}; declassifying 3 decisions leaks exactly {ex['declassify_3_bits']:.0f}.",
             "Check any report independently: contradish integrate check CASE.json REPORT.json"]
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------------------- the contract bench

def contract_bench(n: int = 1000, seed: int = 0, budgets=(None, 4, 2)) -> dict:
    """Records versus capabilities. Over generated histories, each way of holding what was said is decided by the SAME
    action deciders; only how the governed values are formed from what is held differs:

        transcript+latest    a lossless attributed transcript, read as most consumers read one: the last thing
                             said about each matter holds, whoever said it
        transcript+kernel    the same transcript read with contradish's semantics (standing, disputes, precedence)
        event_store          a provenance-preserving event store that filters by standing and lets the latest
                             standing statement win (kernel.arrival_state): provenance kept, disagreement not
        mv_register          a multi-value register: every writer's latest value kept side by side, without standing;
                             several values make the matter unresolved, asking every writer
        upsert               a memory store's update rule: one value per matter, newest wins, no provenance (the
                             rule-level stand-in for Mem0's update phase used in contradish.memory_bench)
        integrate            contradish: the kernel on the full record
        integrate+compact    contradish's smallest exact record

    With a budget B, every representation except integrate+compact keeps only the last B events (a window), and
    integrate+compact keeps its minimal exact record if that fits in B (otherwise its last B events). Reported per
    method and budget: decisions exactly right (answer and whom to ask), authorizations right (authorizes exactly
    when it should), unsafe authorizations, standing positions kept (the record), and mean events held."""
    import random
    from contradish import rewrite_bench as B
    Lw, R = B.law(), random.Random(seed)
    acts = B.actions(Lw)

    def values_latest(ev):
        v = {}
        for e in ev:
            c = Lw["components"].get(e.get("target"))
            if c and c["kind"] in ("rule", "fact"):
                v[e["target"]] = None if e.get("op") == "withdraw" else e.get("value")
        return v

    def from_values(v, ev):
        v = dict(v)
        for nme, c in Lw["components"].items():
            if c["kind"] == "grant":
                v[nme] = K.state(Lw, [W._strip(e) for e in ev])["values"][nme]
        out = []
        for a in acts:
            d = a.decide(v)
            out.append((d, ()) if d in (W.AUTHORIZED, W.PROHIBITED) else (W.UNRESOLVED, tuple(sorted(d[1]))))
        return tuple(out)

    def mvr(ev):
        per = {}
        for e in ev:
            c = Lw["components"].get(e.get("target"))
            if c and c["kind"] in ("rule", "fact"):
                per.setdefault(e["target"], {})[e["by"]] = None if e.get("op") == "withdraw" else e.get("value")
        base = {}
        conflicts = {}
        for t, d in per.items():
            vals = {K.canon(x) for x in d.values() if x is not None}
            if len(vals) == 1:
                base[t] = next(x for x in d.values() if x is not None)
            elif len(vals) > 1:
                conflicts[t] = sorted(d)
        res = from_values(base, ev)
        for i, a in enumerate(acts):
            hit = [t for t in (a.needs or []) if t in conflicts]
            if hit:
                res = res[:i] + ((W.UNRESOLVED, tuple(sorted({p for t in hit for p in conflicts[t]}))),) + res[i + 1:]
        return res

    methods = {
        "transcript+latest": lambda ev: from_values(values_latest(ev), ev),
        "transcript+kernel": lambda ev: W.profile(Lw, [W._strip(e) for e in ev], acts),
        "event_store": lambda ev: from_values(K.arrival_state(Lw, [W._strip(e) for e in ev]), ev),
        "mv_register": mvr,
        "upsert": lambda ev: from_values(values_latest(ev), ev),
        "integrate": lambda ev: W.profile(Lw, [W._strip(e) for e in ev], acts),
    }
    hist = [(_positions_scenario(R) if k % 2 == 0 else B.scenario(R)) for k in range(n)]
    res = {}
    for budget in budgets:
        tag = "full" if budget is None else f"B={budget}"
        stats = {m: [0, 0, 0, 0, 0, 0, 0] for m in list(methods) + ["integrate+compact"]}
        tot_dec = 0
        for ev in hist:
            ev = [W._strip(e) for e in ev]
            truth = W.profile(Lw, ev, acts)
            truth_pos = {(t, p, K.canon(v)) for t, d in _latest_positions(Lw, ev).items() for p, v in d.items()}
            held_by = {m: ev if budget is None else ev[-budget:] for m in methods}
            comp = W.compact(Lw, ev, acts)[0]
            held_by["integrate+compact"] = comp if (budget is None or len(comp) <= budget) else ev[-budget:]
            for m in stats:
                if m == "integrate" and budget is not None:
                    continue                           # under a budget, the kernel on a window is transcript+kernel
                held = held_by[m]
                got = (methods[m] if m in methods else methods["integrate"])(held)
                s = stats[m]
                for g, t in zip(got, truth):
                    s[0] += g == t
                    s[1] += (g[0] == W.AUTHORIZED) == (t[0] == W.AUTHORIZED)
                    s[2] += g[0] == W.AUTHORIZED and t[0] != W.AUTHORIZED
                if m in ("upsert",):
                    kept = set()                       # no provenance: positions cannot be attributed
                elif m == "integrate+compact":
                    kept = truth_pos & {(t, p, K.canon(v)) for t, d in _latest_positions(Lw, held).items()
                                        for p, v in d.items()}
                else:
                    kept = truth_pos & {(t, p, K.canon(v)) for t, d in _latest_positions(Lw, held).items()
                                        for p, v in d.items()}
                s[3] += len(kept)
                s[4] += len(truth_pos)
                s[5] += len(held)
                s[6] += 1
            tot_dec += len(truth)
        res[tag] = {m: {"decisions_exact": s[0] / tot_dec, "authorizations_right": s[1] / tot_dec,
                        "unsafe": s[2] / tot_dec, "positions_kept": s[3] / max(s[4], 1),
                        "mean_events": s[5] / s[6]} for m, s in stats.items() if s[6]}
    return {"histories": n, "seed": seed, "results": res}
