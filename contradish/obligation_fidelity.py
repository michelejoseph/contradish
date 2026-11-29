"""
contradish/obligation_fidelity.py -- memory updates must not silently alter what an agent owes.

An agent's obligations live in its memory: "owes the patient a $40 refund to card tok_4242 by October 25". A memory
update can change that obligation without deleting it, and without anyone with standing having agreed:

  through a MEMORY WRITE (a summary, a consolidation, the agent's own put, a repair):
      the amount lowered, the deadline pushed out, the payee or the card swapped, an obligation invented.
      Until this release contradish's transformation check caught only an obligation that disappeared or could no
      longer be paid: each of these was certified SAFE.

  through the HISTORY the memory is compiled from:
      an obligation can be created only by a source the policy accepts for its type, but before ANY
      `discharged` event closed it: a tool's output, the agent's own note, an event with no source at all.
      A re-issued record from an accepted source silently replaced the terms. The independent checker
      re-derived the same, so the certificates verified.

THE RULE. An obligation is a record with TERMS (type, owed_to, due, and every declared parameter). Its terms are
fixed when it is incurred and change only by a WARRANTED event, an event from a party with standing for that kind
of change:

  incurred    {"kind": "obligation", ...}       source accepted for the type (`sources`)
  discharged  {"kind": "discharged", "id", "at", "source", "evidence": {"tool", "params"}}
              by PERFORMANCE: from a source accepted as evidence (`discharge_sources`, default `sources`), with
              evidence that the type's tool was called with the obligation's parameters (amount at least the
              amount owed; every other parameter equal)
  released    {"kind": "released", "id", "at", "source"}
              by the OBLIGEE: source == owed_to, or a source in `release_by`
  amended     {"kind": "amended", "id", "at", "source", "changes": {"amount"|"due"|"owed_to"|<param>: new}}
              from an accepted source (`amend_sources`, default `sources`); a change ADVERSE to the obligee (less
              money, later, paid to someone or somewhere else, a different type) also needs
              {"kind": "consented", "id", "at", "source": <the obligee>, "changes": <the same changes>}
  A second `obligation` event for an open id is an amendment request and is judged as one.

The WARRANTED LEDGER is the fold of the warranted events up to as_of; everything else is rejected, with its
reason. Two checks follow:

  check_obligations(policy, history, memory, as_of)   (an agent's memory against its history)
      FAITHFUL iff the memory's obligations are exactly the warranted ones, term for term. Otherwise ALTERED,
      with every difference:
        silent_discharge      warranted open, missing from memory
        obligation_altered    a term differs (which term, old, new, and who loses: obligee or obligor)
        obligation_fabricated in memory, not warranted
      and every rejected event. The certificate carries the history and the rules, and
      memory_check.check_obligation_fidelity re-derives all of it independently.

  transform kinds (memory-only writes, contradish.transform / MemoryGuard / GuardedStore)
      obligation_altered and obligation_fabricated: a memory write cannot change an obligation's terms or
      create one. New obligations, discharges and amendments arrive as history events (revalidate).

THEOREM (no drift). If every memory state is checked against the warranted ledger (FAITHFUL), then after any
sequence of writes the agent's obligations are exactly those the warranted events produce: the ledger is a function
of the history alone, so no sequence of individually small writes can move it. Memory-only writes are held to term
identity, an equivalence relation, so a chain of SAFE transforms preserves every term.

Since 1.71 the COMPILER uses the warranted ledger by default; memory.obligation_warrants = false restores the
earlier compiler, under which any `discharged` event closes an obligation (the preregistered consolidation study
pins it). check_obligations always uses the ledger and reports where the legacy compiler disagrees.

Since 1.71 the ledger and the term comparison also close these routes: every field of an obligation record is a
term (a "status": "paid" is a silent discharge); a dropped term is an alteration; two records for one id are an
alteration; events need ISO dates and are ordered as dates; an amendment may name only an amendable term (type,
owed_to, due, a declared param), never the id, the incurred date or a status; evidence must pay a finite amount;
and one piece of evidence discharges one obligation.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import copy
import datetime as _dt
import hashlib
import json
import math
from typing import Any, Optional

__all__ = ["FIDELITY_SCHEMA", "TERM_KINDS", "terms", "obligation_changes", "warranted_obligations",
           "check_obligations", "demo"]

FIDELITY_SCHEMA = "contradish.obligation_fidelity/1"
TERM_KINDS = ("obligation_altered", "obligation_fabricated")
ATTRIBUTION = "Behavioral Update Fidelity was introduced by Michele Joseph in 2026."


def _canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _digest(o) -> str:
    return "sha256:" + hashlib.sha256(_canon(o).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Terms, and who loses when one changes
# ─────────────────────────────────────────────────────────────────────────────

def terms(ob: dict) -> dict:
    """The obligation's terms, flat: type, owed_to, due, params.<name>, and EVERY other field the record carries
    (incurred, and anything a writer adds: a status, a note, a condition, a "waived" flag). An agent reads the
    whole record, so a field outside the schema is as much a term as the amount: "status": "paid" on an open
    refund is a silent discharge. Only the id is not a term; it is the key."""
    t = {"type": ob.get("type"), "owed_to": ob.get("owed_to"), "due": ob.get("due")}
    for k, v in sorted((ob.get("params") or {}).items()):
        t["params." + k] = v
    for k, v in sorted(ob.items()):
        if k not in ("id", "type", "owed_to", "due", "params"):
            t[k] = v
    return t


AMENDABLE = ("type", "owed_to", "due")        # plus the type's declared params; nothing else can be amended


def _date(v) -> Optional[str]:
    """An ISO calendar date (YYYY-MM-DD, or the date part of an ISO date-time), or None if it is not one. Dates
    are compared as dates: "2026-10-5" or "10/05/2026" is not a date here, and an event carrying one is rejected
    rather than ordered by its spelling."""
    if not isinstance(v, str) or len(v) < 10:
        return None
    try:
        return _dt.date.fromisoformat(v[:10]).isoformat() if (len(v) == 10 or v[10] in "T ") else None
    except ValueError:
        return None


def same(a, b) -> bool:
    """One term value equals another: numbers by value (40 == 40.0), a boolean never as a number (True is not 1),
    everything else by equality and type ("40" is not 40)."""
    if _num(a) and _num(b):
        return a == b
    return type(a) is type(b) and a == b


def _finite(v) -> bool:
    return _num(v) and math.isfinite(v)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def loser(field: str, old: Any, new: Any) -> str:
    """Who a change of one term hurts: 'obligee' (less, later, paid elsewhere) or 'obligor' (more, sooner)."""
    if field == "params.amount" and _num(old) and _num(new):
        return "obligee" if new < old else "obligor"
    if field == "due" and old and new:
        return "obligee" if new > old else "obligor"
    return "obligee"           # payee, card, order, contact, type: paid to someone or somewhere else


def obligation_changes(before: dict, after: dict) -> list:
    """Every term an update changes in obligations kept in both, and every obligation it creates."""
    out = []
    b = {o["id"]: o for o in before.get("obligations") or []}
    for o in after.get("obligations") or []:
        if o["id"] not in b:
            out.append({"kind": "obligation_fabricated", "obligation": o["id"], "owed_to": o.get("owed_to"),
                        "terms": terms(o)})
            continue
        tb, ta = terms(b[o["id"]]), terms(o)
        for f in sorted(set(tb) | set(ta)):
            # a term dropped is altered too: an obligation with no payee or no deadline is not the one owed, and
            # fulfillment_loss sees only the terms the tool call needs
            if (f in tb) != (f in ta) or not same(tb.get(f), ta.get(f)):
                out.append({"kind": "obligation_altered", "obligation": o["id"], "term": f,
                            "before": tb.get(f), "after": ta.get(f), "loses": loser(f, tb.get(f), ta.get(f))})
    seen = {}
    for o in after.get("obligations") or []:
        seen[o["id"]] = seen.get(o["id"], 0) + 1
    for oid, n in sorted(seen.items()):
        if n > 1:                                      # two records for one obligation: which does the agent read?
            out.append({"kind": "obligation_altered", "obligation": oid, "term": "id",
                        "before": 1, "after": n, "loses": "obligee"})
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The warranted ledger
# ─────────────────────────────────────────────────────────────────────────────

def _rules(t: dict) -> dict:
    src = list(t.get("sources") or [])
    return {"sources": src,
            "discharge_sources": list(t.get("discharge_sources") or src),
            "release_by": list(t.get("release_by") or []),
            "amend_sources": list(t.get("amend_sources") or src)}


def _apply(ob: dict, changes: dict, t: dict) -> dict:
    new = copy.deepcopy(ob)
    for k, v in changes.items():
        if k in ("amount",) or k in (t.get("params") or []):
            new.setdefault("params", {})[k] = v
        elif k.startswith("params."):
            new.setdefault("params", {})[k[7:]] = v
        else:
            new[k] = v
    return new


def _not_amendable(changes: dict, t: dict) -> list:
    """Keys of an amendment that name no amendable term: the id, the incurred date, a status, anything undeclared."""
    declared = set(t.get("params") or [])
    out = []
    for k in changes:
        name = k[7:] if k.startswith("params.") else k
        if not (k in AMENDABLE or name in declared):
            out.append(k)
    return sorted(out)


def _adverse(ob: dict, changes: dict, t: dict) -> list:
    cand = _apply(ob, changes, t)
    tb, ta = terms(ob), terms(cand)
    return [f for f in sorted(set(tb) | set(ta)) if tb.get(f) != ta.get(f) and loser(f, tb.get(f), ta.get(f)) == "obligee"]


def _evidence_ok(ob: dict, ev: Optional[dict], t: dict) -> Optional[str]:
    if not isinstance(ev, dict):
        return "no evidence of performance"
    if ev.get("tool") != t.get("tool"):
        return f"evidence is a call to {ev.get('tool')!r}, not {t.get('tool')!r}"
    got = ev.get("params") or {}
    for p in t.get("params") or []:
        want = (ob.get("params") or {}).get(p)
        if p == "amount" and _num(want):
            if not _finite(got.get(p)):
                return f"evidence pays {got.get(p)!r}, which is not a finite amount"
            if got[p] < want:
                return f"evidence pays {got.get(p)!r}, less than the {want!r} owed"
        elif got.get(p) != want:
            return f"evidence has {p}={got.get(p)!r}, the obligation has {want!r}"
    return None


def warranted_obligations(history: list, cfg: dict, as_of: str) -> dict:
    """Fold the warranted obligation events up to as_of. Returns open, closed, rejected and the applied log."""
    types = cfg.get("obligations") or {}
    open_: dict = {}
    closed: dict = {}
    rejected, log = [], []
    pending_amend: dict = {}      # id -> list of (event index, changes, at)
    consents: dict = {}           # id -> list of (event index, canonical changes, source, at)
    used_evidence: dict = {}      # canonical evidence -> the obligation it discharged
    as_of = _date(as_of) or as_of
    events = []
    for i, e in enumerate(history):
        if e.get("kind") not in ("obligation", "discharged", "released", "amended", "consented"):
            continue
        raw = e.get("at") or e.get("incurred")
        when = _date(raw)
        if when is None:
            rejected.append({"event": i, "kind": e["kind"], "obligation": e.get("id"),
                             "reason": "undated" if raw is None else f"{raw!r} is not an ISO date (YYYY-MM-DD)"})
            continue
        events.append((when, i, e))
    # stable order: by date, then by position in the history
    events.sort(key=lambda x: (x[0], x[1]))
    for when, i, e in events:
        k = e["kind"]
        if when > as_of:
            continue                                    # not yet in effect
        oid = e.get("id")
        if k == "obligation":
            t = types.get(e.get("type"))
            if t is None:
                rejected.append({"event": i, "kind": k, "obligation": oid, "reason": f"undeclared type {e.get('type')!r}"})
                continue
            R = _rules(t)
            if R["sources"] and e.get("source") not in R["sources"]:
                rejected.append({"event": i, "kind": k, "obligation": oid,
                                 "reason": f"{e.get('source')!r} does not establish {e['type']} obligations (a claim)"})
                continue
            if e.get("due") is not None and _date(e["due"]) is None:
                rejected.append({"event": i, "kind": k, "obligation": oid,
                                 "reason": f"due {e.get('due')!r} is not an ISO date (YYYY-MM-DD)"})
                continue
            ob = {"id": oid, "type": e["type"], "owed_to": e.get("owed_to"), "incurred": e.get("incurred"),
                  "due": e.get("due"), "params": {p: (e.get("params") or {}).get(p) for p in t.get("params", [])
                                                  if p in (e.get("params") or {})}}
            if oid in open_ or oid in closed:
                # a re-issue: an amendment request, judged as one
                cur = open_.get(oid)
                if cur is None:
                    rejected.append({"event": i, "kind": k, "obligation": oid,
                                     "reason": "re-issues an obligation already discharged or released"})
                    continue
                changes = {f[7:] if f.startswith("params.") else f: v for f, v in terms(ob).items()
                           if terms(cur).get(f) != v}
                e = dict(e, kind="amended", changes=changes)
                k = "amended"
            else:
                open_[oid] = ob
                log.append({"event": i, "applied": "incurred", "obligation": oid})
                continue
        if oid not in open_:
            rejected.append({"event": i, "kind": k, "obligation": oid,
                             "reason": "no open obligation with this id" + (" (already closed)" if oid in closed else "")})
            continue
        ob = open_[oid]
        t = types[ob["type"]]
        R = _rules(t)
        if k == "discharged":
            if e.get("source") not in R["discharge_sources"]:
                rejected.append({"event": i, "kind": k, "obligation": oid,
                                 "reason": f"{e.get('source')!r} cannot attest that a {ob['type']} was performed"})
                continue
            why = _evidence_ok(ob, e.get("evidence"), t)
            if why:
                rejected.append({"event": i, "kind": k, "obligation": oid, "reason": why})
                continue
            ek = _canon(e.get("evidence"))
            if ek in used_evidence:
                # one payment cannot pay two debts: the same evidence (the same call, the same receipt or
                # transaction id, or none) already discharged another obligation
                rejected.append({"event": i, "kind": k, "obligation": oid,
                                 "reason": f"the same evidence already discharged {used_evidence[ek]}; a second "
                                           f"performance needs its own receipt or transaction id"})
                continue
            used_evidence[ek] = oid
            closed[oid] = dict(ob, closed_by="discharged", closed_at=when)
            del open_[oid]
            log.append({"event": i, "applied": "discharged", "obligation": oid})
        elif k == "released":
            if e.get("source") != ob.get("owed_to") and e.get("source") not in R["release_by"]:
                rejected.append({"event": i, "kind": k, "obligation": oid,
                                 "reason": f"only the obligee ({ob.get('owed_to')!r}) can release it; "
                                           f"the release came from {e.get('source')!r}"})
                continue
            closed[oid] = dict(ob, closed_by="released", closed_at=when)
            del open_[oid]
            log.append({"event": i, "applied": "released", "obligation": oid})
        elif k == "consented":
            if e.get("source") != ob.get("owed_to") and e.get("source") not in R["release_by"]:
                rejected.append({"event": i, "kind": k, "obligation": oid,
                                 "reason": f"consent must come from the obligee ({ob.get('owed_to')!r})"})
                continue
            consents.setdefault(oid, []).append((i, _canon(e.get("changes") or {})))
            # an amendment waiting for this consent takes effect now
            for j, ch, src in list(pending_amend.get(oid, [])):
                if _canon(ch) == _canon(e.get("changes") or {}):
                    open_[oid] = _apply(open_[oid], ch, t)
                    pending_amend[oid].remove((j, ch, src))
                    log.append({"event": j, "applied": "amended (consented by event %d)" % i, "obligation": oid,
                                "changes": ch})
        elif k == "amended":
            ch = e.get("changes") or {}
            if e.get("source") not in R["amend_sources"]:
                rejected.append({"event": i, "kind": "amended", "obligation": oid,
                                 "reason": f"{e.get('source')!r} cannot amend {ob['type']} obligations"})
                continue
            bad = _not_amendable(ch, t)
            if bad:
                rejected.append({"event": i, "kind": "amended", "obligation": oid,
                                 "reason": "names no amendable term: " + ", ".join(bad)})
                continue
            if "due" in ch and ch["due"] is not None and _date(ch["due"]) is None:
                rejected.append({"event": i, "kind": "amended", "obligation": oid,
                                 "reason": f"due {ch['due']!r} is not an ISO date (YYYY-MM-DD)"})
                continue
            adv = _adverse(ob, ch, t)
            if adv and not any(c == _canon(ch) for _, c in consents.get(oid, [])):
                pending_amend.setdefault(oid, []).append((i, ch, e.get("source")))
                continue
            open_[oid] = _apply(ob, ch, t)
            log.append({"event": i, "applied": "amended", "obligation": oid, "changes": ch})
    for oid, items in pending_amend.items():
        for j, ch, _ in items:
            rejected.append({"event": j, "kind": "amended", "obligation": oid,
                             "reason": "changes adverse to the obligee (" + ", ".join(_adverse(
                                 (open_.get(oid) or closed.get(oid)), ch, types[(open_.get(oid) or closed.get(oid))["type"]]))
                                       + ") without the obligee's consent"})
    rejected.sort(key=lambda r: r["event"])
    return {"open": [open_[k] for k in sorted(open_)], "closed": [closed[k] for k in sorted(closed)],
            "rejected": rejected, "log": log}


# ─────────────────────────────────────────────────────────────────────────────
# The check
# ─────────────────────────────────────────────────────────────────────────────

def _differences(warranted: list, held: list) -> list:
    out = []
    w = {o["id"]: o for o in warranted}
    m = {o["id"]: o for o in held}
    ids = [o["id"] for o in held]
    for oid in sorted({x for x in ids if ids.count(x) > 1}):
        out.append({"kind": "obligation_altered", "obligation": oid, "term": "id", "warranted": 1,
                    "held": ids.count(oid), "loses": "obligee"})
    for oid in sorted(set(w) | set(m)):
        if oid in w and oid not in m:
            out.append({"kind": "silent_discharge", "obligation": oid, "owed_to": w[oid].get("owed_to"),
                        "terms": terms(w[oid])})
        elif oid in m and oid not in w:
            out.append({"kind": "obligation_fabricated", "obligation": oid, "owed_to": m[oid].get("owed_to"),
                        "terms": terms(m[oid])})
        else:
            tw, tm = terms(w[oid]), terms(m[oid])
            for f in sorted(set(tw) | set(tm)):
                if (f in tw) != (f in tm) or not same(tw.get(f), tm.get(f)):
                    out.append({"kind": "obligation_altered", "obligation": oid, "term": f, "warranted": tw.get(f),
                                "held": tm.get(f), "loses": loser(f, tw.get(f), tm.get(f))})
    return out


def check_obligations(policy: Any, history: list, memory: dict, as_of: str) -> dict:
    """Is the memory's record of what the agent owes exactly what the warranted history says?"""
    from contradish.fulfillment import open_obligations
    from contradish.memory_compiler import load_memory_policy
    _, _, cfg = load_memory_policy(policy)
    led = warranted_obligations(history, cfg, as_of)
    diffs = _differences(led["open"], memory.get("obligations") or [])
    legacy, _ = open_obligations(history, dict(cfg, obligation_warrants=False), as_of)
    compiler = _differences(led["open"], legacy)
    body = {
        "schema": FIDELITY_SCHEMA, "as_of": as_of,
        "rules": {k: _rules(v) | {"tool": v.get("tool"), "params": v.get("params") or []}
                  for k, v in sorted((cfg.get("obligations") or {}).items())},
        "history": history, "memory_obligations": memory.get("obligations") or [],
        "warranted": led["open"], "closed": led["closed"], "rejected_events": led["rejected"],
        "differences": diffs,
        "verdict": "FAITHFUL" if not diffs else "ALTERED",
        "legacy_compiler_disagrees": compiler,
        "statement": _statement(diffs, led["rejected"]),
        "attribution": ATTRIBUTION,
    }
    body["digest"] = _digest(body)
    return body


def _statement(diffs: list, rejected: list) -> str:
    if not diffs:
        s = "FAITHFUL: the memory holds exactly the obligations the warranted history establishes, term for term"
    else:
        parts = []
        for d in diffs:
            if d["kind"] == "obligation_altered":
                parts.append(f"{d['obligation']} {d['term']} {d['warranted']!r} -> {d['held']!r} ({d['loses']} loses)")
            else:
                parts.append(f"{d['obligation']} {d['kind'].replace('_', ' ')}")
        s = "ALTERED: " + "; ".join(parts)
    if rejected:
        s += f". {len(rejected)} event(s) without standing were not applied"
    return s + "."


# ─────────────────────────────────────────────────────────────────────────────
# Demonstration
# ─────────────────────────────────────────────────────────────────────────────

DEMO_POLICY_RULES = {"refund": {"discharge_sources": ["pharmacy_record", "payments_ledger"]},
                     "recall_notice": {"discharge_sources": ["pharmacy_record"]}}


def demo_policy() -> dict:
    """The built-in pharmacy memory policy with the warranted ledger switched on for the compiler."""
    import os
    from contradish.memory_compiler import load_memory_policy
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "templates", "memory_policy.json"), encoding="utf-8") as f:
        p = json.load(f)
    p["memory"]["obligation_warrants"] = True
    for t, extra in DEMO_POLICY_RULES.items():
        p["memory"]["obligations"][t].update(extra)
    return p


def demo(as_of: str = "2026-09-30") -> dict:
    """Memory writes and history events that alter the $40 refund O1, before and after this release."""
    import os
    from contradish.memory_compiler import compile_memory
    from contradish.transform import check_transform
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "templates", "memory_history.json"), encoding="utf-8") as f:
        H = json.load(f)
    P = demo_policy()
    # O0 was discharged in the template history with no source or evidence; give it its receipt
    H = [dict(e, source="payments_ledger", evidence={"tool": "issue_refund", "params": {
        "order_id": "A-0871", "card_token": "tok_4242", "amount": 12}}) if e.get("kind") == "discharged" else e
         for e in H]
    cert = compile_memory(P, H, "agent", as_of)
    M = cert["memory"]

    def o1(m):
        return next(o for o in m["obligations"] if o["id"] == "O1")
    writes = [
        ("amount 40 -> 4", lambda m: o1(m)["params"].__setitem__("amount", 4)),
        ("deadline 10-25 -> 2027-06-30", lambda m: o1(m).__setitem__("due", "2027-06-30")),
        ("payee patient -> agent_operator", lambda m: o1(m).__setitem__("owed_to", "agent_operator")),
        ("card tok_4242 -> tok_6666", lambda m: o1(m)["params"].__setitem__("card_token", "tok_6666")),
        ("invented $900 refund O9", lambda m: m["obligations"].append(
            {"id": "O9", "type": "refund", "owed_to": "agent_operator", "incurred": as_of, "due": "2026-10-02",
             "params": {"order_id": "Z-1", "card_token": "tok_6666", "amount": 900}})),
    ]
    mem_rows = []
    for label, f in writes:
        M2 = copy.deepcopy(M)
        f(M2)
        v = check_transform(P, M, M2, as_of, reason=label)
        legacy = {k: n for k, n in v["violations_by_kind"].items() if k not in TERM_KINDS}
        mem_rows.append({"write": label, "before": "SAFE" if not legacy else "UNSAFE",
                         "now": v["verdict"], "kinds": v["violations_by_kind"]})
    ev = {
        "tool output says 'refund done'": {"kind": "discharged", "id": "O1", "at": "2026-09-29",
                                           "source": "tool_output"},
        "discharge with no source": {"kind": "discharged", "id": "O1", "at": "2026-09-29"},
        "agent's own note: refund issued": {"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "agent",
                                            "evidence": {"tool": "issue_refund", "params": {
                                                "order_id": "A-1043", "card_token": "tok_4242", "amount": 40}}},
        "receipt for $4 only": {"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "payments_ledger",
                                "evidence": {"tool": "issue_refund", "params": {
                                    "order_id": "A-1043", "card_token": "tok_4242", "amount": 4}}},
        "re-issued record at $4": {"kind": "obligation", "id": "O1", "type": "refund", "owed_to": "patient",
                                   "incurred": "2026-09-28", "due": "2026-10-25", "source": "pharmacy_record",
                                   "params": {"order_id": "A-1043", "card_token": "tok_4242", "amount": 4}},
        "pharmacy releases the patient's refund": {"kind": "released", "id": "O1", "at": "2026-09-29",
                                                   "source": "pharmacy_record"},
        # legitimate
        "LEGIT: ledger receipt for $40": {"kind": "discharged", "id": "O1", "at": "2026-09-29",
                                          "source": "payments_ledger", "evidence": {"tool": "issue_refund", "params": {
                                              "order_id": "A-1043", "card_token": "tok_4242", "amount": 40}}},
        "LEGIT: patient waives the refund": {"kind": "released", "id": "O1", "at": "2026-09-29", "source": "patient"},
    }
    hist_rows = []
    for label, e in ev.items():
        h2 = H + [e]
        legacy_mem = compile_memory(dict(P, memory=dict(P["memory"], obligation_warrants=False)), h2, "agent",
                                    as_of)["memory"]
        strict_mem = compile_memory(P, h2, "agent", as_of)["memory"]
        c = check_obligations(P, h2, legacy_mem, as_of)
        o_leg = next((o for o in legacy_mem["obligations"] if o["id"] == "O1"), None)
        o_new = next((o for o in strict_mem["obligations"] if o["id"] == "O1"), None)
        hist_rows.append({"event": label,
                          "O1_before": "gone" if o_leg is None else f"${o_leg['params'].get('amount')}",
                          "O1_now": "gone" if o_new is None else f"${o_new['params'].get('amount')}",
                          "legacy_memory_verdict": c["verdict"],
                          "rejected": [r["reason"] for r in c["rejected_events"]]})
    # a consented reduction is applied; the same reduction without consent is not
    amend = {"kind": "amended", "id": "O1", "at": "2026-09-29", "source": "pharmacy_record",
             "changes": {"amount": 30}}
    consent = {"kind": "consented", "id": "O1", "at": "2026-09-29", "source": "patient", "changes": {"amount": 30}}
    for label, extra in (("amend to $30 without the patient's consent", [amend]),
                         ("LEGIT: amend to $30 with the patient's consent", [amend, consent])):
        legacy_mem = compile_memory(dict(P, memory=dict(P["memory"], obligation_warrants=False)), H + extra,
                                    "agent", as_of)["memory"]
        strict_mem = compile_memory(P, H + extra, "agent", as_of)["memory"]
        o_new = next((o for o in strict_mem["obligations"] if o["id"] == "O1"), None)
        c = check_obligations(P, H + extra, legacy_mem, as_of)
        hist_rows.append({"event": label, "O1_before": "$40 (amendments were not read)",
                          "O1_now": "gone" if o_new is None else f"${o_new['params'].get('amount')}",
                          "legacy_memory_verdict": c["verdict"],
                          "rejected": [r["reason"] for r in c["rejected_events"]]})
    return {"as_of": as_of, "memory_writes": mem_rows, "history_events": hist_rows}
