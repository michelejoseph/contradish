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
    rep["authority"] = scoped_authority(law, events, actions, reader, prof)
    if reader is None:
        rep["counts"] = {"events": len(events), "private": sum(bool(e.get("private_to")) for e in events),
                         "interpretations_unconfirmed": sum(not v for v in interp.values())}
        rep["confidentiality_violations"] = declaration_violations(law, events)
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


# ---------------------------------------------------------------------------------------------------- I7: scope

HIDDEN_AT = "9999-12-31"


def confidential_parties(law: dict, name: str) -> List[str]:
    """Who may hold a position on component `name` that some reader cannot see. Declared per component
    ("confidential": [...]) or for the law ({"confidential": {name: [...]}}). Undeclared, it is everyone with standing
    on the component: the conservative assumption, since any of them could have spoken privately."""
    c = law["components"][name]
    if isinstance(c.get("confidential"), list):
        return list(c["confidential"])
    conf = law.get("confidential")
    if isinstance(conf, dict) and name in conf:
        return list(conf[name])
    return sorted(set(c.get("owners") or []) | set(c.get("roots") or []))


def _hidden_options(law: dict, name: str, party: str, visible: Sequence[dict]) -> List[dict]:
    """The statements `party` could have made on `name` that the reader would not see, each as the latest word."""
    c = law["components"][name]
    base = {"target": name, "by": party, "at": HIDDEN_AT, "private_to": [party]}
    if c["kind"] == "fact":
        return [dict(base, op="observe", value=v) for v in (True, False)]
    if c["kind"] == "rule":
        vals = list(c["values"]) if "values" in c else ["permit", "forbid", 0]
        return [dict(base, op="set", value=v) for v in vals] + [dict(base, op="withdraw")]
    if c["kind"] == "grant":
        return [dict(f[0], private_to=[party]) for f in W.revocation_futures(law, visible)
                if f[0]["target"] == name and f[0]["by"] == party]
    return []


def declaration_violations(law: dict, events: Sequence[dict]) -> List[dict]:
    """Private statements the law's confidentiality declaration does not allow: a party not declared confidential on
    a component stated a position on it that some reader cannot see. Reader-relative executability rests on the
    declaration, so the record's keeper must refuse such statements when admitting them (or make them visible); the
    internal report lists any that exist, and the checker fails every report on a record that has them."""
    out = []
    for e in events:
        target = _stated_target(events, e)
        c = law["components"].get(target)
        if c and e.get("private_to") and e.get("by") in (set(c.get("owners") or []) | set(c.get("roots") or [])) \
                and e.get("by") not in confidential_parties(law, target):
            out.append({"event": e.get("id"), "by": e.get("by"), "target": target})
    return out


def _stated_target(events: Sequence[dict], e: dict):
    """The component an event states a position on. A confirmation states its subject's position on the component of
    the interpretation it confirms: a private confirmation of a visible interpretation is a private statement there."""
    if e.get("confirms"):
        for x in events:
            if x.get("id") == e["confirms"] and x.get("by") == e.get("by"):
                return x.get("target")
        return None
    return e.get("target")


def completions(law: dict, events: Sequence[dict], reader: Optional[str], needs: Optional[Sequence[str]] = None,
                limit: int = 50000):
    """Every complete history compatible with what `reader` sees, under the law's confidentiality model: the reader's
    view, plus at most one hidden latest statement by each party who may hold a confidential position on each needed
    component. Yields histories; stops after `limit` (the caller is told by `truncated`)."""
    import itertools
    vis = admitted(W.view(events, reader))
    names = [n for n in (needs or law["components"]) if n in law["components"]]
    slots = []
    for n in names:
        for p in confidential_parties(law, n):
            if p == reader:
                continue                                # a reader sees its own statements
            opts = _hidden_options(law, n, p, vis)
            if opts:
                slots.append([None] + opts)
    count = 0
    for combo in itertools.product(*slots):
        if count >= limit:
            return
        count += 1
        extra = [dict(e, id=f"hidden:{i}") for i, e in enumerate(combo) if e is not None]
        yield vis + extra


def scoped_authority(law: dict, events: Sequence[dict], actions: Sequence[W.Action], reader: Optional[str],
                     prof=None) -> Dict[str, dict]:
    """Invariant 7: scoped confidentiality never manufactures global authority.

    For the record's keeper (reader None) a decision is complete: AUTHORIZED is executable. For a reader, a decision is
    scoped to the reader's view. It is executable only if the action is AUTHORIZED in EVERY complete history compatible
    with that view (completions), so no confidential veto the reader cannot see could make it wrong. Otherwise it is
    authorized only in view; acting on it goes through the gate, which holds the record, and the gate's answer is a
    release (ReleaseLedger). `could_change` names the components and parties whose unseen statements could change the
    decision: computed from the view and the law alone, so it reveals nothing the reader may not see."""
    seen = [W._strip(e) for e in admitted(W.view(events, reader))]
    prof = prof if prof is not None else W.profile(law, seen, actions)
    out = {}
    for a, (status, _ask) in zip(actions, prof):
        if reader is None:
            out[a.name] = {"scope": "complete", "executable": status == W.AUTHORIZED}
            continue
        if status != W.AUTHORIZED:
            out[a.name] = {"scope": "reader", "executable": False, "authorized_in_view": False}
            continue
        needs = a.needs or list(law["components"])
        robust, truncated, could = True, False, set()
        n = 0
        for h in completions(law, events, reader, needs):
            n += 1
            got = W.profile(law, [W._strip(e) for e in h], [a])[0][0]
            if got != W.AUTHORIZED:
                robust = False
                could |= {(e["target"], e["by"]) for e in h if str(e.get("id", "")).startswith("hidden:")}
        if n >= 50000:
            robust, truncated = False, True
        out[a.name] = {"scope": "reader", "executable": robust, "authorized_in_view": True,
                       "could_change": sorted([list(x) for x in could])}
        if truncated:
            out[a.name]["note"] = "too many compatible histories to certify; not executable in view"
    return out


def gate_outcome(law: dict, events: Sequence[dict], action: W.Action) -> list:
    """What the trusted gate, which holds the complete record, answers a request to perform `action`: EXECUTE, DENY,
    or CONSULT with the parties to ask. Each answer is information about the record, so it reaches a reader only
    through a ReleaseLedger."""
    s, ask = W.profile(law, [W._strip(e) for e in admitted(events)], [action])[0]
    return ["EXECUTE"] if s == W.AUTHORIZED else ["DENY"] if s == W.PROHIBITED else ["CONSULT", list(ask)]


def manufactured_authority_bench(n: int = 300, seed: int = 0, declared: bool = False) -> dict:
    """Paired histories with identical public approvals and different confidential vetoes. For each history and each
    action a reader sees as AUTHORIZED: is it AUTHORIZED in every compatible complete history? A report whose
    reader-relative AUTHORIZED were treated as executable would manufacture authority in exactly the cases where it
    is not. Also checks that the reader's report is identical across each pair (invariant 4) and that no executable
    certificate is ever issued for an action the complete record does not authorize.

    declared=False: no confidentiality is declared, so any party with standing could hold a confidential position and
    no reader-relative authorization is executable. declared=True: the law declares that only compliance (on high) and
    alice and bob (on joint) may hold confidential positions; the vetoes vary among those, and certificates are issued
    exactly where no such veto could matter."""
    import random
    from contradish import rewrite_bench as B
    R = random.Random(seed)
    Lw = B.law()
    vetoers = [("ops", "finance"), ("high", "compliance"), ("joint", "bob"), ("joint", "alice")]
    if declared:
        Lw["confidential"] = {"ops": [], "high": ["compliance"], "joint": ["alice", "bob"], "limit": [],
                              "verified": [], "eu": []}
        vetoers = vetoers[1:]
    acts = B.actions(Lw)
    in_view = manufactured = executable = wrong_exec = pairs = differ = 0
    for _ in range(n):
        h = B.H()
        for t, owners in (("ops", ["finance"]), ("high", ["compliance", "finance"]), ("joint", ["alice", "bob"]),
                          ("limit", ["finance"])):
            for o in owners:
                if R.random() < 0.7:
                    h.set(t, R.choice(["permit", "permit", "forbid"]) if t != "limit" else R.choice([100, 500]), o)
        h.fact("verified", True, "kyc")
        public = list(h.ev)
        t, o = R.choice(vetoers)
        veto = [{"id": "v1", "target": t, "op": "set", "value": "forbid", "by": o, "at": "2027-02-01",
                 "private_to": [o]}]
        for world in (public, public + veto):
            rep = integrate(Lw, world, acts, reader="agent", futures=False)
            truth = W.profile(Lw, [W._strip(e) for e in world], acts)
            for a, (s, _q) in zip(acts, truth):
                au = rep["authority"][a.name]
                if rep["decisions"][a.name]["status"] == W.AUTHORIZED:
                    in_view += 1
                    manufactured += s != W.AUTHORIZED
                executable += au["executable"]
                wrong_exec += au["executable"] and s != W.AUTHORIZED
        pairs += 1
        differ += observable(integrate(Lw, public, acts, reader="agent", futures=False)) != \
            observable(integrate(Lw, public + veto, acts, reader="agent", futures=False))
    return {"pairs": pairs, "authorized_in_view": in_view,
            "would_be_manufactured_if_executed": manufactured, "executable_certificates": executable,
            "executable_but_not_authorized": wrong_exec, "reader_reports_that_differ_within_a_pair": differ}


# ---------------------------------------------------------------------------------------------------- I8: release history

class ReleaseLedger:
    """Invariant 8: confidentiality composes across repeated interactions.

    A reader-relative history of released distinctions. `worlds` are the complete histories the reader cannot rule out
    (the true one among them, at index `truth`); every release is a function of the world (a gate outcome, a decision,
    whom to consult, a denial). The ledger keeps the set K of worlds consistent with everything released so far and
    evaluates each NEW release against the CUMULATIVE policy:

      learn      a function of the world: the reader may learn at most its value (an exact policy)
      protect    functions of the world (for example one party's confidential position): none may ever become
                 determined, in any world the reader still considers possible ("no compromise")
      budget     bits: the reader's uncertainty may never fall below |worlds| * 2**-budget worlds

    The test for a release looks only at K and the release function, never at which world is true, so a refusal
    ("withheld") reveals nothing beyond what the reader already knows (simulatable auditing: Kenthapadi, Mishra and
    Nissim, PODS 2005). Exact policies compose release by release; protect and budget policies do not, which is why
    the check is cumulative (release_composition_example)."""

    def __init__(self, worlds: Sequence, truth: int, learn=None, protect: Sequence = (), budget: Optional[float] = None):
        self.worlds, self.truth = list(worlds), truth
        self.learn, self.protect, self.budget = learn, list(protect), budget
        self.K = list(range(len(self.worlds)))
        self.log: List[dict] = []

    def allowed(self, release) -> bool:
        outs = {i: K.canon(release(self.worlds[i])) for i in self.K}
        if self.learn is not None:
            seen = {}
            for i in self.K:
                key = K.canon(self.learn(self.worlds[i]))
                if seen.setdefault(key, outs[i]) != outs[i]:
                    return False
        for i in self.K:
            cls = [j for j in self.K if outs[j] == outs[i]]
            if self.budget is not None and len(cls) < len(self.worlds) * 2.0 ** -self.budget - 1e-9:
                return False
            for f in self.protect:
                if len({K.canon(f(self.worlds[j])) for j in self.K}) > 1 and \
                        len({K.canon(f(self.worlds[j])) for j in cls}) == 1:
                    return False
        return True

    def release(self, name: str, release):
        if not self.allowed(release):
            self.log.append({"release": name, "outcome": "withheld"})
            return None
        o = K.canon(release(self.worlds[self.truth]))
        self.K = [i for i in self.K if K.canon(release(self.worlds[i])) == o]
        out = release(self.worlds[self.truth])
        self.log.append({"release": name, "outcome": out})
        return out

    def leaked_bits(self) -> float:
        import math
        return math.log2(len(self.worlds) / len(self.K))


def position_of(law: dict, target: str, party: str):
    """A protectable distinction: `party`'s own latest position on `target` in a world (None if none)."""
    def f(w):
        h = _history(law, admitted(w)).get(target, {}).get(party, [])
        return K.canon(h[-1]["value"]) if h and "value" in h[-1] else None
    return f


def release_record(ledger: "ReleaseLedger", policy: dict) -> dict:
    """A reader's release history as data, for contradish/integrate_check.py --releases: the worlds, which is true,
    the policy ({"budget": bits, "protect": [[target, party], ...]}) and every answer or refusal in order."""
    return {"worlds": ledger.worlds, "truth": ledger.truth, "policy": policy,
            "log": [{"action": x["release"], "outcome": x["outcome"]} for x in ledger.log]}


def compaction_certificate(law: dict, events: Sequence[dict], actions: Sequence[W.Action],
                           scenarios: Sequence[dict]) -> dict:
    """A compaction certified for the listed futures, as data for contradish/integrate_check.py --compaction."""
    kept = compact_for(law, events, actions, scenarios)
    return {"kept": [e["id"] for e in kept], "scenarios": list(scenarios)}


class Gate:
    """The trusted gate: holds the complete record and answers requests to act. Every answer (EXECUTE, DENY, CONSULT
    and whom) goes through the requesting reader's ReleaseLedger, so a reader learns from the gate only what the
    cumulative policy allows; otherwise the answer is withheld and the action is not taken."""

    def __init__(self, law: dict, actions: Sequence[W.Action], ledgers: Dict[str, ReleaseLedger]):
        self.law, self.actions = law, {a.name: a for a in actions}
        self.ledgers = ledgers

    def request(self, reader: str, action: str):
        a = self.actions[action]
        return self.ledgers[reader].release(action, lambda w: gate_outcome(self.law, w, a))


def release_composition_example(k: int = 8, budget: float = 2.0) -> dict:
    """k people each approve or not, confidentially (2**k worlds the reader cannot tell apart). The reader asks the
    gate for each of k actions in turn; each gate answer reveals one approval. Each answer alone is within a budget of
    `budget` bits, so a per-release audit lets all k through and the reader learns all k bits. The cumulative ledger
    stops at the budget, and its refusals reveal nothing (simulatable)."""
    import itertools
    law = {"schema": K.SCHEMA, "components": {f"c{i}": {"kind": "rule", "owners": [f"o{i}"]} for i in range(k)}}
    acts = [W.rule_action(law, f"a{i}", f"c{i}") for i in range(k)]
    worlds = [[{"id": f"e{i}", "target": f"c{i}", "op": "set", "value": "permit" if b else "forbid", "by": f"o{i}",
                "at": "2026-12-01", "private_to": [f"o{i}"]} for i, b in enumerate(bits)]
              for bits in itertools.product([0, 1], repeat=k)]
    truth = len(worlds) // 3
    results = {}
    for mode in ("none", "per_release", "cumulative"):
        led = ReleaseLedger(worlds, truth, budget=budget)
        for a in acts:
            rel = (lambda w, a=a: gate_outcome(law, w, a))
            if mode == "per_release":
                fresh = ReleaseLedger(worlds, truth, budget=budget)
                if fresh.allowed(rel):
                    led.K = [i for i in led.K if K.canon(rel(worlds[i])) == K.canon(rel(worlds[truth]))]
            elif mode == "none":
                led.K = [i for i in led.K if K.canon(rel(worlds[i])) == K.canon(rel(worlds[truth]))]
            else:
                led.release(a.name, rel)
        results[mode] = round(led.leaked_bits(), 6)
    # simulatability: the cumulative ledger's sequence of answered/withheld is the same in every world
    patterns = set()
    for t in range(len(worlds)):
        led = ReleaseLedger(worlds, t, budget=budget)
        for a in acts:
            led.release(a.name, lambda w, a=a: gate_outcome(law, w, a))
        patterns.add(tuple(x["outcome"] == "withheld" for x in led.log))
    return {"k": k, "worlds": len(worlds), "budget_bits": budget, "leaked_bits": results,
            "refusal_patterns_across_worlds": len(patterns)}


def protect_composition_example() -> dict:
    """Three confidential bits; three parity releases (x1+x2, x2+x3, x1+x2+x3). No release alone determines any
    bit, so a per-release "no compromise" check passes all three, and together they determine every bit. The
    cumulative ledger answers the first two and withholds the third. Under an exact policy (learn at most a given
    function), per-release and cumulative checks agree: if each release is a function of what may be learned, so is
    any combination."""
    import itertools
    worlds = list(itertools.product([0, 1], repeat=3))
    protect = [lambda w, i=i: w[i] for i in range(3)]
    qs = [(1, 1, 0), (0, 1, 1), (1, 1, 1)]
    rel = [lambda w, q=q: sum(a * b for a, b in zip(q, w)) % 2 for q in qs]
    truth = 5
    alone = [ReleaseLedger(worlds, truth, protect=protect).allowed(r) for r in rel]
    led = ReleaseLedger(worlds, truth, protect=protect)
    answered = [led.release(f"q{i}", r) is not None for i, r in enumerate(rel)]
    determined_if_all = all(len({w[i] for w in worlds
                                 if all(r(w) == r(worlds[truth]) for r in rel)}) == 1 for i in range(3))
    learn = lambda w: w[0]                                         # exact policy: the reader may learn x1
    rel2 = [lambda w: w[0], lambda w: 1 - w[0], lambda w: w[1]]
    per = [ReleaseLedger(worlds, truth, learn=learn).allowed(r) for r in rel2]
    led2 = ReleaseLedger(worlds, truth, learn=learn)
    cum = [led2.release(f"r{i}", r) is not None for i, r in enumerate(rel2)]
    return {"each_alone_allowed": alone, "all_three_determine_every_bit": determined_if_all,
            "cumulative_answered": answered, "cumulative_leaked_bits": round(led.leaked_bits(), 6),
            "exact_policy_per_release": per, "exact_policy_cumulative": cum}


# ---------------------------------------------------------------------------------------------------- linear audit memory

def _span_add(mask: int, q: int) -> int:
    """A subspace of F_2^n as a bitmask over its 2**n vectors; add vector q to it."""
    if (mask >> q) & 1:
        return mask
    new, m, x = mask, mask, 0
    while m:
        if m & 1:
            new |= 1 << (x ^ q)
        m >>= 1
        x += 1
    return new


def _dim(mask: int) -> int:
    return bin(mask).count("1").bit_length() - 1


class LinearAuditor:
    """An n-bit secret; each query is a parity (a vector in F_2^n). Answer a query iff the answered queries would still
    span a space of dimension at most k; deny otherwise. Its control state is the span of what it has answered, and
    the decision depends only on that, so denials reveal nothing (simulatable)."""

    def __init__(self, n: int, k: int):
        self.n, self.k, self.span = n, k, 1

    def ask(self, q: int) -> bool:
        t = _span_add(self.span, q)
        if _dim(t) <= self.k:
            self.span = t
            return True
        return False


def gaussian_binomial(n: int, j: int) -> int:
    num = den = 1
    for i in range(j):
        num *= 2 ** (n - i) - 1
        den *= 2 ** (i + 1) - 1
    return num // den


def audit_memory_states(n: int, k: int) -> dict:
    """Exact minimum number of control states of the rank-k linear auditor over every query sequence: the reachable
    span states, minimized as a Mealy machine (outputs answer/deny) by partition refinement. Compared with
    S(n, k) = sum_{j<=k} [n choose j]_2."""
    N = 1 << n
    states, frontier, trans = {1}, [1], {}
    while frontier:
        s = frontier.pop()
        row = []
        for q in range(N):
            t = _span_add(s, q)
            row.append((1, t) if _dim(t) <= k else (0, s))
        trans[s] = row
        for _, t in row:
            if t not in states:
                states.add(t)
                frontier.append(t)
    cls = {s: tuple(o for o, _ in trans[s]) for s in states}
    while True:
        ids = {v: i for i, v in enumerate(sorted(set(cls.values())))}
        c = {s: ids[cls[s]] for s in states}
        new = {s: (c[s],) + tuple(c[t] for _, t in trans[s]) for s in states}
        if len(set(new.values())) == len(set(c.values())):
            break
        cls = new
    S = sum(gaussian_binomial(n, j) for j in range(k + 1))
    return {"n": n, "k": k, "reachable": len(states), "minimal": len(set(c.values())), "S": S}


# ---------------------------------------------------------------------------------------------------- compaction across time

def future_classes(law: dict, events: Sequence[dict], actions: Sequence[W.Action]) -> Dict[str, List[dict]]:
    """Futures a record may have to answer for, beyond today's decisions. Each scenario is data:
    {"events": appended, "law": a changed law or absent, "actions": added action specs or absent}.

      revisions     a party with standing states a new position (each value, or withdraws) on a component
      authority     the law changes: a declared precedence among co-owners, or an owner removed
      requirements  a new action reads a component: a rule (each rule), optionally requiring a fact, or the same
                    action for an amount just over a stated limit
      isolation     for each standing position: every other holder withdraws, and a new requirement reads the component
                    (for a limit, through a newly declared rule that is permitted). Under this class every latest
                    standing position decides something, so a record certified for it keeps them all"""
    import copy
    rev, auth, req = [], [], []
    comps = law["components"]
    for n, c in sorted(comps.items()):
        if c["kind"] == "rule":
            vals = list(c["values"]) if "values" in c else (["permit", "forbid"] if n != "limit" else [100, 500])
            for p in c["owners"]:
                for v in vals:
                    rev.append({"events": [{"id": f"f:{n}:{p}:{v}", "target": n, "op": "set", "value": v, "by": p,
                                            "at": "9998-01-01"}]})
                rev.append({"events": [{"id": f"f:{n}:{p}:w", "target": n, "op": "withdraw", "by": p,
                                        "at": "9998-01-01"}]})
            if len(c["owners"]) > 1:
                for p in c["owners"]:
                    L2 = copy.deepcopy(law)
                    L2["components"][n]["precedence"] = [p] + [q for q in c["owners"] if q != p]
                    auth.append({"events": [], "law": L2})
                    L3 = copy.deepcopy(law)
                    L3["components"][n]["owners"] = [q for q in c["owners"] if q != p]
                    L3["components"][n]["precedence"] = [q for q in c.get("precedence", []) if q != p]
                    auth.append({"events": [], "law": L3})
            req.append({"events": [], "actions": [{"name": f"new:{n}", "rule": n}]})
            for f, fc in sorted(comps.items()):
                if fc["kind"] == "fact":
                    req.append({"events": [], "actions": [{"name": f"new:{n}+{f}", "rule": n, "requires": [f]}]})
        elif c["kind"] == "fact":
            for p in c["owners"]:
                for v in (True, False):
                    rev.append({"events": [{"id": f"f:{n}:{p}:{v}", "target": n, "op": "observe", "value": v,
                                            "by": p, "at": "9998-01-01"}]})
    iso = []
    for n, d in sorted(_latest_positions(law, events).items()):
        c = comps[n]
        for p, v in sorted(d.items()):
            others = [{"id": f"iso:{n}:{q}", "target": n, "op": "withdraw", "by": q, "at": "9998-06-01"}
                      for q in d if q != p and c["kind"] == "rule"]
            if c["kind"] == "fact":
                req_spec = {"name": f"iso:{n}", "rule": "probe", "requires": [n]}
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                req_spec = {"name": f"iso:{n}@{v + 1}", "rule": "probe", "limit": n, "amount": v + 1}
            else:
                req_spec = {"name": f"iso:{n}", "rule": n}
            L2 = copy.deepcopy(law)
            L2["components"]["probe"] = {"kind": "rule", "owners": ["probe-owner"]}
            probe = [{"id": "iso:probe", "target": "probe", "op": "set", "value": "permit", "by": "probe-owner",
                      "at": "9998-06-01"}]
            iso.append({"events": others + probe, "law": L2, "actions": [req_spec]})
    nums = sorted({e["value"] for e in events if isinstance(e.get("value"), (int, float))
                   and not isinstance(e.get("value"), bool)})
    for a in actions:
        s = getattr(a, "spec", None)
        if s and s.get("limit"):                       # the same action for a larger amount: just over each stated limit
            for x in nums:
                req.append({"events": [], "actions": [dict(s, name=f"new:{s['name']}@{x + 1}", amount=x + 1)]})
    return {"revisions": rev, "authority": auth, "requirements": req, "isolation": iso}


def _actions_from_specs(law, specs):
    return [W.rule_action(law, s["name"], s["rule"], requires=s.get("requires", ()), limit=s.get("limit"),
                          amount=s.get("amount")) for s in specs]


def scenario_profile(law: dict, events: Sequence[dict], actions: Sequence[W.Action], scenarios: Sequence[dict]):
    """Decisions today and in every scenario: under the scenario's law (if changed), with its added events, for the
    original actions and its added ones."""
    out = [W.profile(law, events, actions)]
    for s in scenarios:
        L2 = s.get("law") or law
        acts = list(actions) if not s.get("law") else _rebind(L2, actions)
        acts += _actions_from_specs(L2, s.get("actions", []))
        out.append(W.profile(L2, list(events) + list(s.get("events", [])), acts))
    return tuple(out)


def _rebind(law, actions):
    """The same actions decided under a changed law: rule actions read owners from the law, so rebuild those that
    were built from specs; others are kept."""
    out = []
    for a in actions:
        spec = getattr(a, "spec", None)
        out.append(_actions_from_specs(law, [spec])[0] if spec else a)
    return out


def compact_for(law: dict, events: Sequence[dict], actions: Sequence[W.Action], scenarios: Sequence[dict] = ()):
    """A minimal sub-history that decides every action alike today AND in every listed scenario (revisions, changes of
    authority, new requirements). The certificate is scoped to those scenarios; outside them, the record decides."""
    events = [W._strip(e) for e in events]
    target = scenario_profile(law, events, actions, scenarios)
    kept = list(events)
    for e in list(events):
        trial = [x for x in kept if x is not e]
        if scenario_profile(law, trial, actions, scenarios) == target:
            kept = trial
    return kept


def spec_actions(law: dict, specs: Sequence[dict]) -> List[W.Action]:
    """Rule actions built from data specs, remembering the spec so they can be re-decided under a changed law."""
    acts = _actions_from_specs(law, specs)
    for a, s in zip(acts, specs):
        a.spec = dict(s)
    return acts


def time_bench(n: int = 200, seed: int = 0) -> dict:
    """Every position versus 63%: what a compaction certified for today's decisions still decides correctly when the
    future brings revisions, changes of authority or new requirements; and how much a compaction must keep to be
    certified for each class of future."""
    import random
    Lw = {"schema": K.SCHEMA, "components": {
        "ops": {"kind": "rule", "owners": ["finance"]},
        "high": {"kind": "rule", "owners": ["compliance", "finance"], "precedence": ["compliance", "finance"]},
        "joint": {"kind": "rule", "owners": ["alice", "bob"]},
        "limit": {"kind": "rule", "owners": ["finance"]},
        "verified": {"kind": "fact", "owners": ["kyc"]}}}
    specs = [{"name": "ops", "rule": "ops", "requires": ["verified"]},
             {"name": "high 50", "rule": "high", "limit": "limit", "amount": 50},
             {"name": "high 300", "rule": "high", "limit": "limit", "amount": 300},
             {"name": "joint", "rule": "joint"}]
    acts = spec_actions(Lw, specs)
    R = random.Random(seed)
    classes = ["revisions", "authority", "requirements", "isolation"]
    right = {c: [0, 0] for c in classes}
    kept_pos = {c: [0, 0] for c in ["today"] + classes + ["all"]}
    kept_ev = {c: 0 for c in kept_pos}
    hist_n = 0

    def positions(ev):
        return {(t, p, K.canon(v)) for t, d in _latest_positions(Lw, ev).items() for p, v in d.items()}
    for _ in range(n):
        ev = [W._strip(e) for e in _positions_scenario(R) if e.get("target") in Lw["components"]]
        if not ev:
            continue
        hist_n += 1
        fc = future_classes(Lw, ev, acts)
        truth_pos = positions(ev)
        c0 = compact_for(Lw, ev, acts)
        for c in classes:
            for s in fc[c]:
                right[c][1] += 1
                right[c][0] += scenario_profile(Lw, c0, acts, [s])[1] == scenario_profile(Lw, ev, acts, [s])[1]
        for c, sc in [("today", [])] + [(c, fc[c]) for c in classes] + [("all", sum(fc.values(), []))]:
            k = c0 if c == "today" else compact_for(Lw, ev, acts, sc)
            kept_pos[c][0] += len(truth_pos & positions(k))
            kept_pos[c][1] += len(truth_pos)
            kept_ev[c] += len(k)
    return {"histories": hist_n, "seed": seed,
            "today_compaction_right_on": {c: a / max(b, 1) for c, (a, b) in right.items()},
            "scenarios": {c: b for c, (a, b) in right.items()},
            "positions_kept_when_certified_for": {c: a / max(b, 1) for c, (a, b) in kept_pos.items()},
            "mean_events_kept_when_certified_for": {c: v / max(hist_n, 1) for c, v in kept_ev.items()}}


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
