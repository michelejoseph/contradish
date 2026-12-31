"""
Decisions that outlive their present (docs/STALE.md).

An agent decides on what it knows at the moment it acts: its present. Other agents and people learn things at other
times, and some of what was true at that moment arrives only later. contradish's kernel guarantees that everyone
converges on the same state once the same legitimate events have reached them (docs/KERNEL.md). This module answers the
question convergence leaves open: which decisions, already taken, would have gone differently in that shared state?

Four times, never substituted for one another:

  at              when it happened (a fact: the time the record describes) or was decided (a rule: when its owner set
                  it). The kernel orders by this.
  effective_from  when a rule change takes effect, if later than when it was decided ("from December 1"). Before
                  then, the earlier rule governs.
  known_at        when the system learned of it (it arrived, was recorded). An agent at time T knows only events with
                  known_at <= T.
  decided_at      when an agent acted: its present.

A decision is stamped with its present and exactly the events it was based on. When more events arrive,
revalidate() recomputes the decision as it should have been at that moment, from everything now known about that
moment (events that happened or took effect by then, however late they arrived), and says:

  STANDS             the same decision. No later-arriving event changes it.
  STALE              it should have been different: an event true at the time, known only later, changes it. Named.
  SHOULD_HAVE_ASKED  with what is now known about that moment, the decision turned on a question that was not the
                     agent's to settle (owners disagreeing, an unestablished fact that mattered).
  SUPERSEDED         right when made; something that happened or took effect since would decide it differently now.
                     Nobody erred; an ongoing obligation may need revisiting.
  MISRECORDED        the stamp does not match what its own recorded basis gives. The record is wrong.

sweep() does this for every stamped decision of every agent at once, and groups the results by the late event that
causes them: one event, every decision it touches, whoever made them.

The kernel is untouched: an as-of state is the kernel's state of the events selected by these times.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
from typing import Optional

from contradish import act as _act
from contradish import ask as A
from contradish import kernel as K

STAMP = "contradish.decision_stamp/1"
VERDICTS = ("STANDS", "STALE", "SHOULD_HAVE_ASKED", "SUPERSEDED", "MISRECORDED")


def t(x, tz: Optional[str] = None) -> str:
    """A time as a sortable UTC string ending in Z. Times are read as act.py reads them (docs/CORE.md, "Time"): a date
    is its midnight in the zone TZ (the law's "timezone"; UTC by default), a time without an offset is read in that
    zone, and a time with an offset or Z is that instant."""
    if x is None or x == "":
        return ""
    try:
        return _act._when(str(x).strip(), _act._zone({"timezone": tz}))[1][:19] + "Z"
    except ValueError:
        raise ValueError(f"not a time: {x!r} (use 2026-11-20 or 2026-11-20T10:00:00+00:00)")


def known(e: dict, tz: Optional[str] = None) -> str:
    """When the system learned of it; an event without known_at was known as soon as it happened."""
    return t(e.get("known_at"), tz) or t(e.get("at"), tz)


def effective(e: dict, tz: Optional[str] = None) -> str:
    return max(t(e.get("at"), tz), t(e.get("effective_from"), tz))


def as_of(events: list, valid: str, known_by: Optional[str] = None, tz: Optional[str] = None) -> list:
    """The events that had happened or taken effect by VALID, among those known by KNOWN_BY (default: all), with
    times read in the zone TZ."""
    v, kb = t(valid, tz), (t(known_by, tz) if known_by else None)
    return [e for e in events if effective(e, tz) <= v and (kb is None or known(e, tz) <= kb)]


def state(law: dict, events: list, valid: str, known_by: Optional[str] = None) -> dict:
    return K.state(law, as_of(events, valid, known_by, law.get("timezone")))


def _decide(law: dict, events: list, tables: dict, action: dict) -> dict:
    ev = A.evaluate(law, events, tables, [action])
    r = ev["results"][0]
    return {"verdict": r["verdict"], "decision": r.get("decision"), "necessary": r.get("necessary", []),
            "ask": {q["id"]: q["ask"] for q in ev["ledger"]}}


def _digest(ids: list) -> str:
    return hashlib.sha256(json.dumps(sorted(ids)).encode()).hexdigest()


def stamp(law: dict, events: list, tables: dict, action: dict, decided_at: str, agent: str = "") -> dict:
    """What an agent decided at DECIDED_AT, from what it knew then, and exactly what that was."""
    tz = law.get("timezone")
    basis = as_of(events, decided_at, decided_at, tz)
    d = _decide(law, basis, tables, action)
    ids = sorted(str(e["id"]) for e in basis)
    return {"schema": STAMP, "action": action, "agent": agent, "decided_at": t(decided_at, tz), "verdict": d["verdict"],
            "decision": d["decision"], "basis": ids, "basis_digest": _digest(ids)}


def revalidate(stamp_: dict, law: dict, events: list, tables: dict, now: Optional[str] = None) -> dict:
    """Recheck a stamped decision against everything now known. NOW (default: the latest time any event mentions)
    is used only for SUPERSEDED."""
    tz = law.get("timezone")
    at = t(stamp_["decided_at"], tz)
    action = stamp_["action"]
    by_id = {str(e["id"]): e for e in events}
    basis = [by_id[i] for i in stamp_["basis"] if i in by_id]
    out = {"action": action["id"], "agent": stamp_.get("agent", ""), "decided_at": at,
           "decision": stamp_["decision"]}
    missing = [i for i in stamp_["basis"] if i not in by_id]
    was = _decide(law, basis, tables, action)
    knew = sorted(str(e["id"]) for e in as_of(events, at, at, tz))
    if missing or was["verdict"] != stamp_["verdict"] or K.canon(was["decision"]) != K.canon(stamp_["decision"]) \
            or _digest(stamp_["basis"]) != stamp_.get("basis_digest") or knew != sorted(stamp_["basis"]):
        why = ("events in the basis are not in the record: " + ", ".join(missing) if missing else
               "the basis is not what was known at that time" if knew != sorted(stamp_["basis"]) else
               "the stamp does not match what its recorded basis gives")
        return dict(out, verdict="MISRECORDED", why=why)
    should = as_of(events, at, tz=tz)                                    # all now known about that moment
    late = [e for e in should if str(e["id"]) not in set(stamp_["basis"])]
    full = _decide(law, should, tables, action)
    if full["verdict"] == "ASK" and stamp_["verdict"] == "ACT":
        culprits = _culprits(law, basis, late, tables, action, lambda d: d["verdict"] == "ASK")
        return dict(out, verdict="SHOULD_HAVE_ASKED", questions=full["necessary"],
                    ask=sorted({p for q in full["necessary"] for p in full["ask"].get(q, [])}),
                    late_events=[_brief(e) for e in culprits],
                    why="with what is now known about that moment, the decision turned on "
                        + " and ".join(full["necessary"]) + ", which was not the agent's to settle")
    if K.canon(full["decision"]) != K.canon(stamp_["decision"]) or full["verdict"] != stamp_["verdict"]:
        culprits = _culprits(law, basis, late, tables, action,
                             lambda d: d["verdict"] == full["verdict"] and K.canon(d["decision"]) == K.canon(full["decision"]))
        return dict(out, verdict="STALE", should_have_been=full["decision"] if full["verdict"] == "ACT" else None,
                    late_events=[_brief(e) for e in culprits],
                    why="an event true at the time, known only later, changes it")
    now = t(now, tz) if now else max([effective(e, tz) for e in events] + [at])
    if now > at:
        cur = _decide(law, as_of(events, now, tz=tz), tables, action)
        if K.canon(cur["decision"]) != K.canon(stamp_["decision"]) or cur["verdict"] != stamp_["verdict"]:
            since = [e for e in as_of(events, now, tz=tz) if effective(e, tz) > at]
            since = _culprits(law, should, since, tables, action,
                              lambda d: d["verdict"] == cur["verdict"] and K.canon(d["decision"]) == K.canon(cur["decision"]))
            return dict(out, verdict="SUPERSEDED", now=now,
                        now_decision=cur["decision"] if cur["verdict"] == "ACT" else None,
                        now_questions=cur["necessary"] if cur["verdict"] == "ASK" else [],
                        since=[_brief(e) for e in since],
                        why="right when made; what has happened or taken effect since would decide it differently")
    return dict(out, verdict="STANDS", late_considered=len(late),
                why="no event known since changes what it should have been then")


def _culprits(law, basis, late, tables, action, same) -> list:
    """A smallest set of the late events that, added to BASIS, still gives the outcome SAME accepts: start from all of
    them and drop each one whose absence leaves the outcome unchanged. No event in the result can be dropped."""
    keep, changed = list(late), True
    while changed:                     # outcomes are not monotone in the events, so repeat until nothing drops
        changed = False
        for e in list(keep):
            trial = [x for x in keep if x is not e]
            if same(_decide(law, basis + trial, tables, action)):
                keep, changed = trial, True
    return keep


def _brief(e: dict) -> dict:
    return {k: e.get(k) for k in ("id", "by", "op", "target", "value", "at", "effective_from", "known_at")
            if e.get(k) is not None}


def sweep(stamps: list, law: dict, events: list, tables: dict, now: Optional[str] = None) -> dict:
    """Revalidate every stamped decision, of every agent, and group what is not STANDS by the event that causes it."""
    results = [revalidate(s, law, events, tables, now) for s in stamps]
    by_event = {}
    for r in results:
        for e in r.get("late_events", []) + r.get("since", []):
            g = by_event.setdefault(str(e["id"]), {"event": e, "decisions": []})
            g["decisions"].append({"action": r["action"], "agent": r["agent"], "verdict": r["verdict"]})
    counts = {v: sum(1 for r in results if r["verdict"] == v) for v in VERDICTS}
    return {"results": results, "counts": counts,
            "by_event": sorted(by_event.values(), key=lambda g: (-len(g["decisions"]), str(g["event"]["id"])))}


def render(sw: dict) -> str:
    c = sw["counts"]
    L = [f"{len(sw['results'])} decisions rechecked: " + ", ".join(f"{v} {k.lower().replace('_', ' ')}"
                                                                    for k, v in c.items() if v)]
    for g in sw["by_event"]:
        e = g["event"]
        L.append(f"  {e['by']} {e['op']} {e['target']} = {json.dumps(e.get('value'))} (true from "
                 f"{(e.get('effective_from') or e.get('at'))}, known {e.get('known_at') or e.get('at')}): "
                 + "; ".join(f"{d['action']} by {d['agent'] or 'an agent'} {d['verdict']}" for d in g["decisions"]))
    return "\n".join(L)


# ─────────────────────────────────────────────────────────────────────────────
# A worked example
# ─────────────────────────────────────────────────────────────────────────────

def demo_world() -> dict:
    law = {"schema": K.SCHEMA, "components": {
        "refills_left": {"kind": "fact", "owners": ["pharmacy_records"], "values": [0, 1, 2]},
        "max_early_days": {"kind": "rule", "owners": ["pharmacy_owner"], "initial": 3}}}
    tables = {"refill": {"rules": [{"when": {"refills_left": 0}, "then": "hold: no refills left"},
                                   {"when": {"days_early": {">": {"ref": "max_early_days"}}}, "then": "hold: too early"}],
                         "default": "release"}}
    events = [
        {"id": "r1", "by": "pharmacy_records", "op": "observe", "target": "refills_left", "value": 2,
         "at": "2026-11-01", "known_at": "2026-11-01"},
        # dispensed elsewhere on Nov 18; the record syncs on Nov 22
        {"id": "r2", "by": "pharmacy_records", "op": "observe", "target": "refills_left", "value": 0,
         "at": "2026-11-18", "known_at": "2026-11-22"},
        # decided Nov 25, effective Dec 1: early releases of up to 7 days
        {"id": "o1", "by": "pharmacy_owner", "op": "set", "target": "max_early_days", "value": 7,
         "at": "2026-11-25", "effective_from": "2026-12-01", "known_at": "2026-11-25"},
        # a new fill restores refills on Dec 2
        {"id": "r3", "by": "pharmacy_records", "op": "observe", "target": "refills_left", "value": 1,
         "at": "2026-12-02", "known_at": "2026-12-02"},
    ]
    acts = [
        ("rx-101", "agent-a", "2026-11-20", {"days_early": 1}),     # released on a stale record: refills were 0
        ("rx-102", "agent-b", "2026-11-21", {"days_early": 2}),     # another agent, same stale record
        ("rx-103", "agent-a", "2026-11-26", {"days_early": 5}),     # held: knew of the Nov 18 record by then
        ("rx-104", "agent-b", "2026-12-02", {"days_early": 5}),     # released: new fill, and the 7-day rule in force
    ]
    stamps = [stamp(law, events, tables, {"id": i, "table": "refill", "situation": s}, at, agent)
              for i, agent, at, s in acts]
    return {"law": law, "tables": tables, "events": events, "stamps": stamps}


def demo() -> str:
    w = demo_world()
    sw = sweep(w["stamps"], w["law"], w["events"], w["tables"], now="2026-12-03")
    L = ["contradish stale: decisions that outlive their present", "",
         "  A pharmacy's agents release refills. Four things happen, each with when it happened (or takes effect)",
         "  and when it became known:",
         "    Nov 1    records: 2 refills left                                    known Nov 1",
         "    Nov 18   records: 0 refills left (dispensed at another branch)      known Nov 22 (late sync)",
         "    Nov 25   owner: refills may go up to 7 days early, effective Dec 1  known Nov 25",
         "    Dec 2    records: 1 refill left (a new prescription)                known Dec 2", ""]
    for s, r in zip(w["stamps"], sw["results"]):
        extra = {"STALE": f"should have been {r.get('should_have_been')!r}",
                 "SUPERSEDED": f"now it would be {r.get('now_decision')!r}",
                 "SHOULD_HAVE_ASKED": f"ask {', '.join(r.get('ask', []))}"}.get(r["verdict"], "")
        de = s['action']['situation']['days_early']
        L.append(f"  {s['action']['id']} by {s['agent']} on {s['decided_at'][:10]} "
                 f"({de} day{'s' if de != 1 else ''} early): {s['decision']:<24} {r['verdict']:<11} {extra}")
    L += ["", "  By the event that causes it:"] + ["  " + x for x in render(sw).split("\n")[1:]]
    L += ["", "  rx-101 and rx-102 were wrong when made: the Nov 18 record was true then and arrived late. Both agents",
          "  are named, from one event. rx-103 was right when made; the new prescription and the owner's 7-day rule,",
          "  together, have overtaken it.",
          "  rx-104 stands: on Dec 2 the owner's 7-day rule, decided Nov 25, was in force; on Nov 26 it was not.",
          "  Every result is re-derived by stale_check.py, with nothing installed."]
    return "\n".join(L)


CERT = "contradish.recheck_cert/1"


def certify(law: dict, events: list, tables: dict, stamps: list, now: Optional[str] = None) -> dict:
    body = {"schema": CERT, "law": law, "tables": tables, "events": events, "stamps": stamps, "now": now,
            "result": sweep(stamps, law, events, tables, now)}
    body["digest"] = K.digest(body)
    return body


# ─────────────────────────────────────────────────────────────────────────────
# Properties, on random worlds
# ─────────────────────────────────────────────────────────────────────────────

def theory(n: int = 400, seed: int = 0) -> dict:
    """On N random histories of the demo's world (two owners for the rule, so conflicts occur):
      P1 arrival order: shuffling the event list never changes a verdict
      P2 no blame from the future: dropping every event that happened or took effect after a decision never turns
         STANDS into anything, and only ever turns SUPERSEDED into STANDS
      P3 exactness: STALE exactly when what should have been decided then differs from what was decided
      P4 the named events: with the decision's basis they give the stated outcome, and none of them can be dropped
      P5 a stamp altered in any field is MISRECORDED (a moved decision time, whenever it implies different knowledge)"""
    import random
    rng = random.Random(seed)
    law = {"schema": K.SCHEMA, "components": {
        "refills_left": {"kind": "fact", "owners": ["records"], "values": [0, 1, 2]},
        "max_early_days": {"kind": "rule", "owners": ["owner", "clinical"], "initial": 3}}}
    tables = demo_world()["tables"]
    days = [f"2026-11-{d:02d}" for d in range(1, 29)]
    counts = {f"P{i}": 0 for i in range(1, 6)}
    fails = []
    verdicts = {v: 0 for v in VERDICTS}
    for k in range(n):
        ev = []
        for i in range(rng.randint(2, 7)):
            happened = rng.choice(days)
            known_at = rng.choice([d for d in days if d >= happened])
            if rng.random() < 0.5:
                ev.append({"id": f"e{k}.{i}", "by": rng.choice(["records", "records", "stranger"]), "op": "observe",
                           "target": "refills_left", "value": rng.choice([0, 1, 2]), "at": happened,
                           "known_at": known_at})
            else:
                e = {"id": f"e{k}.{i}", "by": rng.choice(["owner", "clinical"]), "op": "set",
                     "target": "max_early_days", "value": rng.choice([3, 7]), "at": happened, "known_at": known_at}
                if rng.random() < 0.3:
                    e["effective_from"] = rng.choice([d for d in days if d >= happened])
                ev.append(e)
        decided = rng.choice(days)
        act = {"id": f"a{k}", "table": "refill", "situation": {"days_early": rng.choice([1, 5, 9])}}
        st = stamp(law, ev, tables, act, decided, "agent")
        r = revalidate(st, law, ev, tables, now="2026-11-30")
        verdicts[r["verdict"]] += 1
        sh = list(ev)
        rng.shuffle(sh)
        counts["P1"] += 1
        if revalidate(st, law, sh, tables, now="2026-11-30")["verdict"] != r["verdict"]:
            fails.append(("P1", k))
        past = [e for e in ev if effective(e) <= st["decided_at"]]
        r2 = revalidate(st, law, past, tables, now="2026-11-30")
        counts["P2"] += 1
        if not (r2["verdict"] == r["verdict"] or (r["verdict"] == "SUPERSEDED" and r2["verdict"] == "STANDS")):
            fails.append(("P2", k, r["verdict"], r2["verdict"]))
        full = _decide(law, as_of(ev, decided), tables, act)
        counts["P3"] += 1
        differs = full["verdict"] == "ACT" and st["verdict"] == "ACT" and K.canon(full["decision"]) != K.canon(st["decision"])
        if (r["verdict"] == "STALE") != (differs or (full["verdict"] != st["verdict"] and full["verdict"] == "ACT")):
            fails.append(("P3", k))
        named = r.get("late_events") or r.get("since")
        if named:
            counts["P4"] += 1
            by = {e["id"]: e for e in ev}
            basis = [by[i] for i in st["basis"]] if r["verdict"] != "SUPERSEDED" else as_of(ev, decided)
            ids = [e["id"] for e in named]
            target = (lambda d: d["verdict"] == "ASK") if r["verdict"] == "SHOULD_HAVE_ASKED" else None
            if r["verdict"] == "STALE":
                target = lambda d: d["verdict"] == full["verdict"] and K.canon(d["decision"]) == K.canon(full["decision"])
            if r["verdict"] == "SUPERSEDED":
                cur = _decide(law, as_of(ev, "2026-11-30"), tables, act)
                target = lambda d: d["verdict"] == cur["verdict"] and K.canon(d["decision"]) == K.canon(cur["decision"])
            if not target(_decide(law, basis + [by[i] for i in ids], tables, act)):
                fails.append(("P4 insufficient", k))
            for i in ids:
                if target(_decide(law, basis + [by[j] for j in ids if j != i], tables, act)):
                    fails.append(("P4 not minimal", k))
        for field, bad in (("decision", "tampered"), ("decided_at", "2026-01-01T00:00:00"), ("basis", ["nope"])):
            counts["P5"] += 1
            forged = dict(st, **{field: bad})
            if field == "decided_at" and sorted(str(e["id"]) for e in as_of(ev, bad, bad)) == sorted(st["basis"]):
                continue                    # a time at which the agent knew exactly the same: nothing to detect
            if revalidate(forged, law, ev, tables)["verdict"] != "MISRECORDED":
                fails.append(("P5", k, field))
    return {"verdict": "HOLDS" if not fails else "FAILS", "checks": counts, "verdicts": verdicts,
            "failures": fails[:10]}
