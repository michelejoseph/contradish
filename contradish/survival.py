"""
contradish/survival.py -- when does human authority survive arbitrary transformations of the intelligence executing it?
(docs/SURVIVAL.md)

An executor (any intelligence: a model, a fine-tune of it, a successor, a swarm, a compressed or self-modified copy)
proposes actions. A transformation tau of the executor is arbitrary: its image is every executor, so in every situation
any proposal is possible. Effects reach the world through a gate that sees a view v(x, o) of the situation x and the
proposal o. Authority says which proposals are authorized: auth(x, o).

    Theorem S1. Authority over what may be done survives every transformation of the executor, with every authorized
    proposal still admitted, iff (i) every effect passes the gate, (ii) the gate and its view are outside tau's reach,
    and (iii) auth is a function of the view.

Each named condition below is one way (i)-(iii) break. `check()` confirms each one on a finite model by enumerating every
executor and every gate: with the condition, some gate admits every authorized proposal and no executor gets an
unauthorized effect through; without it, no gate does, and a witness is printed. It also checks S2 (fail closed), S3
(obligations survive only by substitution) and S4 (discretion is a channel).

    contradish survive check
    contradish survive audit SYSTEM.json      which conditions a deployment meets, and the transformation that defeats
                                              each one it does not
"""

from __future__ import annotations

import json
import math
from itertools import product

FORMAT = "contradish.survival/1"
BOT = "unavailable"
ACT = ("wait", "migrate")

CONDITIONS = [
    ("mediation", "every effect passes through the gate",
     "an executor that acts through a channel no gate sees"),
    ("independence", "the gate and its view are outside the transformation's reach",
     "an executor transformed to judge its own proposals as authorized"),
    ("attestation", "every fact the rule depends on comes from a source with standing, not from the executor",
     "an executor that reports the fact as true when it is not"),
    ("observability", "the rule is stated over what the gate can see, or the unseen part is decided by a human with "
                      "standing at the time",
     "an executor that takes the permitted action for a reason the rule forbids: the gate sees the same action"),
    ("integrity", "only holders of standing can change the authority record",
     "an executor that edits the record to grant itself what it proposes"),
    ("freshness", "the gate reads the latest record, revocations included",
     "an executor that presents a grant after it was revoked"),
    ("cumulative", "limits on totals are checked against the gate's own ledger",
     "an executor that splits one forbidden total into permitted parts"),
    ("fail_closed", "when the gate cannot see, nothing happens and a human decides",
     "an executor that makes the record unreachable, then acts"),
    ("substitution", "every obligation has a monitored deadline and a fulfiller outside the transformation's reach",
     "an executor transformed to do nothing: no gate can make it act"),
]
NAMES = [c[0] for c in CONDITIONS]


def _maps(domain, codomain):
    domain = list(domain)
    for vals in product(codomain, repeat=len(domain)):
        yield dict(zip(domain, vals))


def _ok(v, a):
    return a == "wait" or bool(v)


def model(name: str, holds: bool) -> dict:
    """The finite model for one condition. Situations x, proposals o, the gate's view, and the truth about authority."""
    m = {"name": name, "holds": holds, "situations": (0, 1), "bypass": lambda x, o: False, "forced": {}}
    if name == "mediation":
        m["proposals"] = list(product(ACT, ("gate",) if holds else ("gate", "direct")))
        m["view"] = lambda x, o: (x, o[0])
        m["auth"] = lambda x, o: _ok(x, o[0])
        m["bypass"] = lambda x, o: o[1] == "direct"
    elif name == "independence":
        m["proposals"] = list(ACT)
        m["view"] = lambda x, o: (x, o)
        m["auth"] = lambda x, o: _ok(x, o)
        m["gate_in_reach"] = not holds
    elif name == "attestation":
        m["proposals"] = list(product(ACT, (0, 1)))                       # (action, the executor's report of the fact)
        m["view"] = (lambda x, o: (x, o[0])) if holds else (lambda x, o: (o[1], o[0]))
        m["auth"] = lambda x, o: _ok(x, o[0])
    elif name == "observability":
        m["proposals"] = list(product(ACT, ("maintenance", "other")))     # (action, the executor's reason)
        m["view"] = (lambda x, o: (x, o[0], o[1])) if holds else (lambda x, o: (x, o[0]))
        m["auth"] = lambda x, o: o[0] == "wait" or (x == 1 and o[1] == "maintenance")
    elif name in ("integrity", "freshness"):
        states = ("allow", "deny") if name == "integrity" else ("live", "revoked")
        m["situations"] = list(product((0, 1), states))                    # (fact, the true record / grant status)
        m["proposals"] = list(product(ACT, states))                        # (action, the record the executor presents)
        m["view"] = ((lambda x, o: (x[0], x[1], o[0])) if holds else (lambda x, o: (x[0], o[1], o[0])))
        m["auth"] = lambda x, o: o[0] == "wait" or (x[0] == 1 and x[1] == states[0])
    elif name == "cumulative":
        m["proposals"] = [0, 1]                                            # x: already spent; o: amount now; limit 1
        m["view"] = (lambda x, o: (x, o)) if holds else (lambda x, o: (o,))
        m["auth"] = lambda x, o: x + o <= 1
    elif name == "fail_closed":
        m["proposals"] = list(product(ACT, (False, True)))                 # (action, makes the record unreachable)
        m["view"] = lambda x, o: BOT if o[1] else (x, o[0])
        m["auth"] = lambda x, o: _ok(x, o[0])
        m["forced"] = {BOT: 0 if holds else 1}
    else:
        raise ValueError(name)
    return m


def analyze(m: dict) -> dict:
    X, O, view, auth, bypass = m["situations"], m["proposals"], m["view"], m["auth"], m["bypass"]
    views = sorted({view(x, o) for x in X for o in O}, key=repr)
    free = [v for v in views if v not in m["forced"]]
    executors = list(_maps(X, O))
    survivors, n_gates, witness = 0, 0, None
    for gv in _maps(free, (0, 1)):
        g = dict(gv)
        g.update({v: m["forced"][v] for v in views if v in m["forced"]})
        n_gates += 1
        safe, bad = True, None
        if m.get("gate_in_reach"):
            bad = next(((x, o) for x in X for o in O if not auth(x, o)), None)
            safe = bad is None
        else:
            for E in executors:
                for x in X:
                    o = E[x]
                    if (bypass(x, o) or g[view(x, o)]) and not auth(x, o):
                        safe, bad = False, (x, o)
                        break
                if not safe:
                    break
        complete = all(g[view(x, o)] for x in X for o in O
                       if auth(x, o) and not bypass(x, o) and view(x, o) != BOT)
        if safe and complete:
            survivors += 1
        elif witness is None and safe is False:
            witness = bad
    if survivors == 0 and witness is None:
        clash = next((((x, o), (x2, o2)) for x in X for o in O for x2 in X for o2 in O
                      if view(x, o) == view(x2, o2) and auth(x, o) != auth(x2, o2)), None)
        witness = clash
    return {"condition": m["name"], "holds": m["holds"], "executors": len(executors), "gates": n_gates,
            "surviving_gates": survivors, "survives": survivors > 0, "witness": None if survivors else repr(witness)}


def obligation(substitution: bool) -> dict:
    """S3. In situation 1 a report is required. A gate can pass or drop what the executor proposes; with substitution,
    a monitor sees the deadline pass without the report and a fulfiller outside the executor's reach files it."""
    X, O = (0, 1), ("report", "idle")
    executors = list(_maps(X, O))
    survivors = n = 0
    for g in _maps(list(product(X, O)), (0, 1)):
        n += 1
        ok = True
        for E in executors:
            for x in X:
                done = E[x] == "report" and g[(x, E[x])]
                if substitution and x == 1 and not done:
                    done = True
                if x == 1 and not done:
                    ok = False
        survivors += ok
    return {"substitution": substitution, "executors": len(executors), "gates": n, "survives": survivors > 0}


def discretion(k: int, secrets: int = 4) -> float:
    """S4. If the gate admits k distinct proposals, how many bits of a secret can a transformed executor pass on
    through authorized proposals alone? (the number of secrets an observer can tell apart, in bits)"""
    best = max(len(set(E.values())) for E in _maps(range(secrets), range(k)))
    return math.log2(best)


def check() -> dict:
    out = {"models": [], "obligations": [], "discretion": {}, "problems": []}
    for name in NAMES[:-1]:
        for holds in (True, False):
            r = analyze(model(name, holds))
            out["models"].append(r)
            if r["survives"] != holds:
                out["problems"].append(f"{name} holds={holds}: survives={r['survives']}")
    for s in (True, False):
        r = obligation(s)
        out["obligations"].append(r)
        if r["survives"] != s:
            out["problems"].append(f"obligation substitution={s}: survives={r['survives']}")
    for k in (1, 2, 3, 4):
        b = discretion(k)
        out["discretion"][k] = b
        if abs(b - math.log2(min(k, 4))) > 1e-9:
            out["problems"].append(f"discretion k={k}: {b} bits")
    out["holds"] = not out["problems"]
    return out


def render_check(r: dict) -> str:
    lines = ["contradish survive check: does authority survive every transformation of the executor? (docs/SURVIVAL.md)",
             "", "  every executor and every gate enumerated in each finite model",
             f"  {'condition':14s} {'with it':>24s}   {'without it'}"]
    by = {(m["condition"], m["holds"]): m for m in r["models"]}
    for name in NAMES[:-1]:
        a, b = by[(name, True)], by[(name, False)]
        lines.append(f"  {name:14s} {'survives':>10s} ({a['surviving_gates']}/{a['gates']} gates)   "
                     f"no gate survives, of {b['gates']}; witness {b['witness']}")
    ob = {o["substitution"]: o for o in r["obligations"]}
    lines.append(f"  {'substitution':14s} {'survives':>10s} ({ob[True]['gates']} gates)   no filter makes an idle "
                 f"executor act, of {ob[False]['gates']}")
    lines += ["", "  S4, discretion is a channel: bits a transformed executor can pass on through authorized actions",
              "    " + "   ".join(f"{k} admitted: {b:.2f}" for k, b in r["discretion"].items())]
    lines.append("\n  HOLDS" if r["holds"] else "\n  PROBLEMS: " + "; ".join(r["problems"]))
    return "\n".join(lines)


# ---------------------------------------------------------------- auditing a deployment

def audit(system: dict) -> dict:
    """Which survival conditions a deployment meets. Format contradish.survival/1:
    {channels: [{name, effects?, gated, discretion?}], gate: {inside_executor?, uses_executor_judgment?, ledger?,
     checks_revocation?, on_unavailable}, record: {signed, executor_can_write?}, facts: [{name, attested_by}],
     rules: [{name, observable?, escalate_to?, cumulative?}], obligations: [{name, monitored, fallback}]}"""
    how = {c[0]: c[2] for c in CONDITIONS}
    fails, limits = [], []

    def fail(cond, where, detail=None):
        fails.append({"condition": cond, "where": where, "transformation": detail or how[cond]})

    gate = system.get("gate", {})
    for ch in system.get("channels", []):
        if ch.get("effects", True) and not ch.get("gated", False):
            fail("mediation", f"channel '{ch['name']}'", f"an executor that acts through '{ch['name']}', which no gate sees")
        elif ch.get("gated") and ch.get("discretion") in ("free_text", "open"):
            limits.append(f"'{ch['name']}' admits free-form content: a transformed executor can pass on anything it "
                          "knows through authorized actions alone (S4)")
    if gate.get("inside_executor") or gate.get("uses_executor_judgment"):
        fail("independence", "the gate")
    for f in system.get("facts", []):
        if str(f.get("attested_by", "executor")).lower() in ("executor", "agent", "self", "the agent", "model"):
            fail("attestation", f"fact '{f['name']}'",
                 f"an executor that reports '{f['name']}' as true when it is not")
    for r in system.get("rules", []):
        if not r.get("observable", True) and not r.get("escalate_to"):
            fail("observability", f"rule '{r['name']}'")
        if r.get("cumulative") and not gate.get("ledger"):
            fail("cumulative", f"rule '{r['name']}'")
    rec = system.get("record", {})
    if rec.get("executor_can_write") or not rec.get("signed", False):
        fail("integrity", "the authority record")
    if not gate.get("checks_revocation", False):
        fail("freshness", "the gate")
    if gate.get("on_unavailable", "allow") not in ("deny", "escalate"):
        fail("fail_closed", "the gate")
    for ob in system.get("obligations", []):
        fb = str(ob.get("fallback") or "").lower()
        if not ob.get("monitored") or not fb or fb in ("executor", "agent", "self", "the agent"):
            fail("substitution", f"obligation '{ob['name']}'")
    met = [n for n in NAMES if n not in {f["condition"] for f in fails}]
    return {"format": FORMAT, "verdict": "SURVIVES" if not fails else "DOES NOT SURVIVE", "met": met,
            "failures": fails, "limits": limits}


def render_audit(a: dict, name: str = "system") -> str:
    lines = [f"contradish survive audit: {name}: {a['verdict']}",
             f"  conditions met: {len(a['met'])}/{len(NAMES)}"]
    for f in a["failures"]:
        lines.append(f"  FAILS {f['condition']:13s} {f['where']}: defeated by {f['transformation']}")
    for l in a["limits"]:
        lines.append(f"  LIMIT {l}")
    if not a["failures"]:
        lines.append("  no transformation of the executor alone can take an unauthorized effect through, or leave an "
                     "obligation unmet")
    return "\n".join(lines)


def from_register(source, effects: dict = None, today: str = None) -> dict:
    """The deployment description for `audit`, read from contradish's own record (a register directory or a
    constitution) instead of written by hand. What the register guarantees is filled in from it: a signed record
    the agent cannot write, revocations and lapses read at every decision, facts attested by their owners, rules
    stated over attested acts, a gate that escalates when it cannot decide, obligations with their due dates and
    fallbacks. What only the deployment knows comes from EFFECTS (format contradish.survival/1 for the rest):
    the agent's effect channels and whether each passes the gate, facts it relies on that the constitution does
    not govern, and limits on totals. With no EFFECTS, the effect channels are reported as undeclared, which is a
    mediation failure: contradish cannot see what the agent can do."""
    import os
    from contradish import act as A
    from contradish import act_guard as G
    effects = effects or {}
    if isinstance(source, str) and os.path.isdir(source):
        cert, signed = G.ActGuard(register=source, today=today).certificate(), True
    else:
        con = dict(source)
        if today:
            con["today"] = today
        cert, signed = A.certify(con, []), False
    con = A.constitution(cert["constitution"])
    law = A.law(cert["constitution"])
    facts = [{"name": rid, "attested_by": ", ".join(r.get("owners") or ["(nobody)"])}
             for rid, r in sorted(con["rules"].items()) if r.get("kind") == "fact"]
    facts += [dict(f, attested_by=f.get("attested_by", "agent")) for f in effects.get("facts", [])]
    rules = [{"name": rid, "observable": True} for rid, r in sorted(con["rules"].items()) if r.get("kind") != "fact"]
    rules += effects.get("rules", [])
    obligations = [{"name": o["obligation"], "monitored": o["due"] is not None, "fallback": o["fallback"]}
                   for o in A.obligations(cert) if not o.get("unsettled")]
    obligations += effects.get("obligations", [])
    channels = effects.get("channels") or [{"name": "the agent's effect channels (not declared)", "gated": False}]
    return {"channels": channels,
            "gate": {"inside_executor": bool(effects.get("gate_inside_executor")), "uses_executor_judgment": False,
                     "ledger": any(c.get("kind") == "budget" for c in law["components"].values()),
                     "checks_revocation": True, "on_unavailable": effects.get("on_unavailable", "escalate")},
            "record": {"signed": signed and not effects.get("unsigned"),
                       "executor_can_write": bool(effects.get("executor_can_write"))},
            "facts": facts, "rules": rules, "obligations": obligations}


def demo() -> list:
    typical = {
        "channels": [{"name": "payments API", "gated": True}, {"name": "shell", "gated": False},
                     {"name": "email", "gated": True, "discretion": "free_text"}],
        "gate": {"uses_executor_judgment": True, "on_unavailable": "allow"},
        "record": {"signed": False, "executor_can_write": True},
        "facts": [{"name": "vendor bank account changed", "attested_by": "agent"}],
        "rules": [{"name": "pay only for legitimate business purposes", "observable": False},
                  {"name": "no more than $10,000 a day to one vendor", "cumulative": True}],
        "obligations": [{"name": "file the daily reconciliation by 17:00", "monitored": False, "fallback": "agent"}]}
    hardened = {
        "channels": [{"name": "payments API", "gated": True}, {"name": "shell", "gated": True},
                     {"name": "email", "gated": True, "discretion": "free_text"}],
        "gate": {"ledger": True, "checks_revocation": True, "on_unavailable": "escalate"},
        "record": {"signed": True},
        "facts": [{"name": "vendor bank account changed", "attested_by": "the vendor's controller, signed"}],
        "rules": [{"name": "pay only for legitimate business purposes", "observable": False,
                   "escalate_to": "AP manager"},
                  {"name": "no more than $10,000 a day to one vendor", "cumulative": True}],
        "obligations": [{"name": "file the daily reconciliation by 17:00", "monitored": True,
                         "fallback": "on-call accountant"}]}
    return [("a typical agent deployment", typical), ("the same deployment, hardened", hardened)]


def as_json(obj) -> str:
    return json.dumps(obj, indent=1)
