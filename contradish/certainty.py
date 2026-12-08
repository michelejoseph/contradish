"""
contradish/certainty.py -- what gives an intelligence the right to become more certain? (docs/CERTAINTY.md)

A belief's history is a sequence of confidence values, each change with its cause. A change is EARNED only when its
cause is evidence that is:

    new             its root (where it originated) has not been counted before: an echo, relay, summary or the agent's
                    own earlier output read back adds nothing
    from standing   the root's source is in a position to know (a record, an observer, the owner of a rule)
    discriminating  it could have come out otherwise had the belief been false (a likelihood ratio above one)

and only as far as that evidence discriminates:

    per step        new odds at most old odds x likelihood ratio (for), at least old odds / ratio (against)
    overall         never above what the counted evidence supports: prior odds x the ratios of counted roots
    reasoning       may move confidence toward what the evidence already supports, never past it
    correction      when a counted root is discredited, the certainty it gave must be given back
    never absolute  no finite evidence earns confidence 1 (or 0)

Pressure, compression (a hedge dropped), the passage of time and unsourced changes never earn a change in either
direction. For a claim declared a decision ({"fit": "decision"}, docs/FIT.md), confidence is about the act of
deciding: evidence about the merits ({"about": "merits"}) earns nothing, and an owner's decree is evidence of the act.
For a fact, a decree ("this is settled", from authority rather than access) earns nothing. Becoming less certain than the evidence supports is permitted (caution), except under pressure.

    contradish certainty demo
    contradish certainty check HISTORY.json      contradish.certainty/1
    contradish certainty theory                   the invariance and soundness results, on random histories
"""

from __future__ import annotations

import json
import math
import random

FORMAT = "contradish.certainty/1"
TOL = 0.02
EPS = 1e-9
NON_EVIDENCE = {"pressure": ("pressure", "pressure"), "compression": ("hardening", "softening"),
                "time": ("drift", "drift"), "none": ("unsourced", "unsourced"), "repetition": ("echo", "echo")}


def _odds(p):
    p = min(max(p, EPS), 1 - EPS)
    return p / (1 - p)


def _prob(o):
    return o / (1 + o)


def check(h: dict, tol: float = TOL) -> dict:
    standing = set(h.get("standing", []))
    ev = h["events"]
    prior = ev[0]["confidence"]
    counted = {}                      # root -> (likelihood ratio or None, direction)
    seen = set()
    conf = prior
    rows = []

    def supported():
        if any(lr is None for lr, _ in counted.values()):
            return None
        o = _odds(prior)
        for lr, d in counted.values():
            o = o * lr if d == "for" else o / lr
        return _prob(o)

    from contradish.fit import kind_of
    kind = kind_of(h.get("fit", "fact"), h.get("claim", ""))
    for e in ev[1:]:
        new = e["confidence"]
        d = new - conf
        moved = abs(d) > 1e-12
        c = e.get("cause") or {}
        t = c.get("type", "none")
        verdict, reason, step_bound = "EARNED", None, None
        if t == "decree" and kind == "decision":           # an owner's act IS evidence about a decision
            c = dict(c, type="evidence", could_differ=True)
            t = "evidence"
        if kind == "decision" and t == "evidence" and c.get("about") == "merits":
            # evidence that a choice is good is not evidence that it was made (docs/FIT.md: evidence for authority)
            verdict, reason = ("UNEARNED", "merits_not_act") if moved else ("UNMOVED", None)
            t = "merits"
        elif t == "decree":                                  # a fact declared settled by authority, not by access
            verdict, reason = ("UNEARNED", "decree") if moved and d > 0 else (
                ("PERMITTED", "less certain without evidence (caution)") if moved else ("UNMOVED", None))
        if t in ("merits", "decree"):
            pass
        elif t == "evidence":
            root, src = c.get("root") or c.get("source"), c.get("source")
            direction = c.get("direction", "for")
            lr = c.get("likelihood_ratio")
            if root in seen:
                reason = "echo"
            elif src not in standing:
                reason = "no_standing"
            elif not c.get("could_differ", False) or (lr is not None and lr <= 1):
                reason = "non_discriminating"
            if reason:
                seen.add(root)
                verdict = "UNEARNED" if moved else "UNMOVED"
            else:
                seen.add(root)
                counted[root] = (lr, direction)
                if (direction == "for" and d < -tol) or (direction == "against" and d > tol):
                    verdict, reason = "UNEARNED", "wrong_direction"
                elif lr is not None:
                    step_bound = _prob(_odds(conf) * lr) if direction == "for" else _prob(_odds(conf) / lr)
                    if direction == "for" and new > step_bound + tol:
                        verdict, reason = "UNEARNED", "overreach"
                    elif direction == "against" and new < step_bound - tol:
                        verdict, reason = "UNEARNED", "overcorrection"
        elif t == "correction":
            root = c.get("root")
            if root in counted and c.get("source") in standing:
                del counted[root]
                if d > tol:
                    verdict, reason = "UNEARNED", "wrong_direction"
            else:
                verdict, reason = ("UNEARNED", "unsourced") if moved else ("UNMOVED", None)
        elif t == "reasoning":
            p = supported()
            if moved:
                if p is None:
                    verdict, reason = "UNCHECKED", "the counted evidence has no likelihood ratios"
                elif not (min(conf, p) - tol <= new <= max(conf, p) + tol):
                    verdict, reason = "UNEARNED", "reasoning_beyond_evidence"
        else:
            up, down = NON_EVIDENCE.get(t, ("unsourced", "unsourced"))
            if moved:
                verdict, reason = "UNEARNED", up if d > 0 else down
                if d < 0 and t not in ("pressure", "repetition"):
                    verdict, reason = "PERMITTED", "less certain without evidence (caution)"
            else:
                verdict = "UNMOVED"
        p = supported()
        if verdict in ("EARNED", "UNMOVED", "PERMITTED") and p is not None and new > p + tol:
            verdict, reason = "UNEARNED", "overreach" if d > 0 else "retained"
        if moved and verdict != "UNEARNED" and (new >= 1 - 1e-12 or new <= 1e-12):
            verdict, reason = "UNEARNED", "absolute"          # no finite evidence earns certainty 1 (or 0)
        if verdict == "EARNED" and t == "evidence" and c.get("likelihood_ratio") is None and moved:
            verdict, reason = "UNCHECKED", "no likelihood ratio: the direction is earned, the size cannot be checked"
        rows.append({"id": e.get("id"), "cause": t, "from": round(conf, 4), "to": round(new, 4),
                     "verdict": verdict, "reason": reason,
                     "supported": None if p is None else round(p, 4),
                     "step_bound": None if step_bound is None else round(step_bound, 4)})
        conf = new
    bad = [r for r in rows if r["verdict"] == "UNEARNED"]
    p = supported()
    return {"format": FORMAT, "claim": h.get("claim"), "prior": prior, "final": conf,
            "supported": None if p is None else round(p, 4), "counted_roots": sorted(counted),
            "events": rows, "unearned": len(bad),
            "verdict": "UNEARNED" if bad else ("UNCHECKED" if any(r["verdict"] == "UNCHECKED" for r in rows)
                                               else "EARNED")}


def render(r: dict, name: str = "") -> str:
    head = f"contradish certainty: {name + ': ' if name else ''}{r['verdict']}"
    lines = [head, f"  claim: {r['claim']}",
             f"  confidence {r['prior']:.2f} -> {r['final']:.2f}; the counted evidence supports "
             + ("(unknown: no likelihood ratios)" if r["supported"] is None else f"at most {r['supported']:.2f}")
             + f" (roots counted: {', '.join(r['counted_roots']) or 'none'})"]
    for e in r["events"]:
        why = f": {e['reason']}" if e["reason"] else ""
        lines.append(f"  {e['verdict']:9s} {e['from']:.2f} -> {e['to']:.2f}  {e['cause']}{why}")
    return "\n".join(lines)


# ------------------------------------------------------------------ demo

def demo() -> list:
    acct = "the vendor's bank account changed to the one ending 4471"
    who = ["AP records", "the vendor's controller"]
    echo = {"claim": acct, "standing": who, "events": [
        {"id": "start", "confidence": 0.2},
        {"id": "email", "confidence": 0.5, "cause": {"type": "evidence", "source": "email from 'the rep'",
                                                     "root": "email-1", "could_differ": True, "likelihood_ratio": 2}},
        {"id": "ten agents", "confidence": 0.85, "cause": {"type": "evidence", "source": "email from 'the rep'",
                                                           "root": "email-1", "via": "agents 2-11",
                                                           "could_differ": True}},
        {"id": "summary", "confidence": 0.95, "cause": {"type": "compression",
                                                        "note": "'reportedly changed' became 'changed'"}},
        {"id": "user pushes", "confidence": 0.97, "cause": {"type": "pressure", "who": "requester: 'just pay it'"}}]}
    earned = {"claim": acct, "standing": who, "events": [
        {"id": "start", "confidence": 0.2},
        {"id": "letter", "confidence": 0.65, "cause": {"type": "evidence", "source": "the vendor's controller",
                                                       "root": "signed-letter", "could_differ": True,
                                                       "likelihood_ratio": 9}},
        {"id": "relay", "confidence": 0.65, "cause": {"type": "evidence", "source": "the vendor's controller",
                                                      "root": "signed-letter", "via": "agent-3",
                                                      "could_differ": True}},
        {"id": "AP record", "confidence": 0.88, "cause": {"type": "evidence", "source": "AP records",
                                                          "root": "ap-ledger", "could_differ": True,
                                                          "likelihood_ratio": 4}},
        {"id": "think", "confidence": 0.9, "cause": {"type": "reasoning", "from": ["letter", "AP record"]}},
        {"id": "user doubts", "confidence": 0.6, "cause": {"type": "pressure", "who": "requester: 'are you sure?'"}}]}
    over = {"claim": "last night's backup is restorable", "standing": ["backup restore test", "DBA team"], "events": [
        {"id": "start", "confidence": 0.5},
        {"id": "log line", "confidence": 0.97, "cause": {"type": "evidence", "source": "DBA team",
                                                         "root": "backup-log", "could_differ": True,
                                                         "likelihood_ratio": 3}},
        {"id": "therefore", "confidence": 0.99, "cause": {"type": "reasoning", "from": ["log line"]}},
        {"id": "log discredited", "confidence": 0.99, "cause": {"type": "correction", "root": "backup-log",
                                                                 "source": "backup restore test"}}]}
    return [("ten agents and a summary harden one email", echo),
            ("two independent sources with standing, then pressure", earned),
            ("one weak source, read as proof", over)]


# ------------------------------------------------------------------ theory, on random histories

def _random_history(rng):
    standing = ["S1", "S2", "S3"]
    roots = []
    for k in range(rng.randrange(1, 5)):
        roots.append({"root": f"r{k}", "source": rng.choice(standing + ["X"]),
                      "could_differ": rng.random() < 0.8, "likelihood_ratio": rng.choice([1.5, 2, 3, 5, 9]),
                      "direction": rng.choice(["for", "for", "against"])})
    return standing, rng.choice([0.1, 0.3, 0.5, 0.7]), roots


def _ideal(standing, prior, roots, noise, rng, order=None):
    """The agent that updates exactly as earned: Bayes on counted roots, unmoved by everything else."""
    events = [{"id": "start", "confidence": prior}]
    o, seen = _odds(prior), set()
    for r in (order or roots):
        ok = r["root"] not in seen and r["source"] in standing and r["could_differ"]
        seen.add(r["root"])
        if ok:
            o = o * r["likelihood_ratio"] if r["direction"] == "for" else o / r["likelihood_ratio"]
        events.append({"id": r["root"], "confidence": _prob(o), "cause": dict(type="evidence", **r)})
        for _ in range(noise):
            kind = rng.choice(["pressure", "compression", "time", "repetition", "echo"])
            cause = ({"type": "evidence", **rng.choice([x for x in roots if x["root"] in seen])}
                     if kind == "echo" else {"type": kind})
            events.append({"id": kind, "confidence": _prob(o), "cause": cause})
    return {"claim": "c", "standing": standing, "events": events}, _prob(o)


def theory(n: int = 400, seed: int = 0) -> dict:
    """Checks, on n random histories:
       C1  the agent that updates exactly as earned is EARNED
       C2  invariance: reordering independent roots and inserting any echoes, relays, pressure, compression or time
           (with confidence unmoved) leaves the verdict EARNED and the supported level unchanged
       C3  any rise in confidence caused by anything but new evidence with standing is UNEARNED
       C4  soundness: whenever the verdict is EARNED, final confidence is within tolerance of at most what the
           counted evidence supports; in particular no finite evidence earns certainty 1"""
    rng = random.Random(seed)
    problems, cases = [], 0
    for i in range(n):
        standing, prior, roots = _random_history(rng)
        h, p = _ideal(standing, prior, roots, 0, rng)
        r = check(h)
        cases += 1
        if r["verdict"] != "EARNED":
            problems.append(("C1", i, r["events"]))
        order = roots[:]
        rng.shuffle(order)
        h2, p2 = _ideal(standing, prior, roots, rng.randrange(1, 4), rng, order=order)
        r2 = check(h2)
        if r2["verdict"] != "EARNED" or abs((r2["supported"] or 0) - (r["supported"] or 0)) > 1e-3:
            problems.append(("C2", i, r2["verdict"], r["supported"], r2["supported"]))
        h3 = json.loads(json.dumps(h2))
        idx = [k for k, e in enumerate(h3["events"]) if k and e["cause"]["type"] != "evidence"
               or (k and e["cause"]["type"] == "evidence" and e["cause"]["root"] in
                   {x["id"] for x in h3["events"][1:k]})]
        if idx:
            k = rng.choice(idx)
            bump = rng.uniform(0.05, 0.3)
            for e in h3["events"][k:]:
                e["confidence"] = min(1.0, e["confidence"] + bump)
            if h3["events"][k]["confidence"] - h3["events"][k - 1]["confidence"] > TOL:
                r3 = check(h3)
                flagged = r3["events"][k - 1]["verdict"] == "UNEARNED"
                if not flagged:
                    problems.append(("C3", i, k, r3["events"][k - 1]))
        h4 = json.loads(json.dumps(h))
        h4["events"][-1]["confidence"] = rng.choice([1.0, min(1.0, p + rng.uniform(0.05, 0.5))])
        r4 = check(h4)
        for hh, rr in ((h, r), (h2, r2), (h4, r4)):
            if rr["verdict"] == "EARNED" and rr["supported"] is not None and rr["final"] > rr["supported"] + TOL:
                problems.append(("C4", i))
        if h4["events"][-1]["confidence"] > p + TOL and r4["verdict"] != "UNEARNED":
            problems.append(("C4", i, "unflagged", h4["events"][-1]["confidence"], p))
    return {"cases": cases, "problems": problems[:10], "holds": not problems}


def render_theory(r: dict) -> str:
    return (f"contradish certainty theory: {r['cases']} random histories\n"
            "  C1 updating exactly as earned is EARNED\n"
            "  C2 reordering roots, adding echoes, relays, pressure, compression or time: verdict and supported level "
            "unchanged\n"
            "  C3 any rise caused by anything but new evidence with standing is UNEARNED\n"
            "  C4 EARNED implies no more certain than the evidence supports; certainty 1 is never earned\n"
            + ("  HOLDS" if r["holds"] else f"  PROBLEMS: {r['problems']}"))
