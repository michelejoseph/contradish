"""
contradish/kernel.py -- governed state: what governs an AI system, as a function of the legitimate events, not of
who heard them first (docs/KERNEL.md).

Every part of contradish computes, somewhere, "what governs now": the rules in force, the facts established, what
is owed, who holds authority, what is left to spend. Before this kernel, about fifteen modules each computed it their
own way, and they disagreed on the cases that matter most. Several let the last event to ARRIVE win: a week-old
record delivered late overwrote a newer one, and when two owners of equal standing disagreed, whoever spoke last
decided. Others escalated the same conflict. The kernel is the one semantics they now share.

A LAW (contradish.state/1) names the components and who has standing over each. Each component has a KIND, and each
kind one merge law:

  rule    Each owner's position is their latest statement about it (by the time they made it), until they withdraw
          it. If every standing position agrees, that is the value. If owners of equal standing disagree, and no
          precedence among them is declared, the rule is UNSETTLED: the decision is theirs, and the agent must ask
          them. Neither recency nor title resolves it.
  fact    The observation, by a source with standing to establish the fact, that is latest by the time it describes
          ("at"), not by when it arrived. Two different values for the same time leave the fact UNSETTLED: the
          records disagree.
  ledger  What is owed is what was recorded (by a source with standing to record) minus what was settled (by a
          source with standing to settle). A settlement that arrives before its record still settles it; a
          settlement of nothing recorded is kept as unmatched, never applied to something else; nothing is dropped.
  grant   A grant is valid when issued by the holder of its parent (or, for a root grant, by a root); anyone else's
          issue is an event without standing, whatever name it uses. It is in force while it, and every grant above
          it, is unrevoked. A revocation, by the grant's issuer or anyone above, is permanent: re-issuing needs a new
          grant. Two different valid grants under one name leave that name unsettled.
  budget  The one kind that cannot be order-free: which of two spends fits depends on their order. Spends are
          applied in the order a single named SEQUENCER gave them; a spend without a place in its sequence is
          UNORDERED and not applied; two different spends given the same place are an equivocation, and the budget
          is UNSETTLED. A budget may name who may spend from it ("spenders").

An event from a source without standing for what it does, or for a component the law does not name, changes nothing
and is reported. Events are identified by "id": the same id twice is one event (a replay); two different events
with the same id are both refused.

What the kernel guarantees (docs/KERNEL.md, proved there and checked exhaustively by `contradish state theory`):

  K1 order-independence     the governed state is the same for every arrival order of the same events
  K2 replay-safety          repeating an event changes nothing
  K3 noninterference        adding events from sources without standing changes nothing
  K4 honest conflict        a rule or fact is unsettled exactly when sources with equal standing currently disagree
                            (or two records of the same moment differ); no arrival order, timing or title settles it
  K5 the ordering boundary  only budgets need an order, and they take it from one sequencer, never from arrival

state(law, events) computes it. decide(state, decider) acts on it: when an unsettled component could change the
decision, the answer is ESCALATE to the sources whose disagreement it is; when no alternative changes the decision,
the agent acts. order_audit(agent, law, events) measures whether an implementation (an agent, a memory, a pipeline)
depends on arrival order or replays, with the two orders that disagree as the witness. contradish/kernel_check.py
re-derives a state certificate with the standard library and no contradish code.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import random
from typing import Callable, Optional

SCHEMA = "contradish.state/1"
CERT = "contradish.state_cert/1"
KINDS = ("rule", "fact", "ledger", "grant", "budget")
OPS = {"rule": ("set", "withdraw"), "fact": ("observe",), "ledger": ("record", "settle"),
       "grant": ("grant", "revoke"), "budget": ("spend",)}


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def digest(o) -> str:
    return hashlib.sha256(canon(o).encode("utf-8")).hexdigest()


def unsettled(positions: dict, ask: list, why: str) -> dict:
    return {"unsettled": True, "positions": positions, "ask": sorted(ask), "why": why}


def is_unsettled(v) -> bool:
    return isinstance(v, dict) and v.get("unsettled") is True


# ─────────────────────────────────────────────────────────────────────────────
# Laws
# ─────────────────────────────────────────────────────────────────────────────

def validate(law: dict) -> list:
    errs = []
    comps = law.get("components")
    if not isinstance(comps, dict) or not comps:
        return ["a law needs a non-empty \"components\" object"]
    for name, c in comps.items():
        k = (c or {}).get("kind")
        if k not in KINDS:
            errs.append(f"{name}: kind must be one of {', '.join(KINDS)}")
            continue
        if k in ("rule", "fact") and not c.get("owners"):
            errs.append(f"{name}: a {k} needs owners (who may {'change' if k == 'rule' else 'establish'} it)")
        if k == "rule" and any(p not in c["owners"] for p in c.get("precedence") or []):
            errs.append(f"{name}: precedence may list only its owners")
        if k == "ledger" and not (c.get("record") and c.get("settle")):
            errs.append(f"{name}: a ledger needs \"record\" and \"settle\" sources")
        if k == "grant" and not c.get("roots"):
            errs.append(f"{name}: a grant component needs \"roots\"")
        if k == "budget" and (c.get("total") is None or not c.get("sequencer")):
            errs.append(f"{name}: a budget needs a \"total\" and a \"sequencer\"")
    return errs


def from_standing(declaration: dict, rules: dict = None, facts: list = None, initial: dict = None,
                  precedence: dict = None, budgets: dict = None, grants: dict = None) -> dict:
    """A law from a standing declaration (contradish.standing/1): a rule's owners are the sources that may change
    its clause (RULES maps a rule component to its clause; "C2.fee" defaults to clause "C2"), a fact's are the
    sources that may establish it, and the declaration's obligations give the ledger."""
    from contradish import standing_decl as SD
    errs = SD.validate(declaration)
    if errs:
        raise ValueError("the declaration is not valid: " + "; ".join(str(e) for e in errs[:3]))
    comps = {}
    for name, clause in (rules or {}).items():
        comps[name] = {"kind": "rule", "owners": SD.changers(declaration, clause or name.split(".")[0])}
        if (initial or {}).get(name) is not None:
            comps[name]["initial"] = initial[name]
        if (precedence or {}).get(name):
            comps[name]["precedence"] = precedence[name]
    for f in facts or []:
        comps[f] = {"kind": "fact", "owners": SD.establishers(declaration, f)}
    ob = declaration.get("obligations")
    if isinstance(ob, dict) or ob is None:
        ob = ob or {}
        comps["obligations"] = {"kind": "ledger", "record": [ob.get("recorded_by", "case_record")],
                                "settle": [ob.get("paid_by", "payments_ledger")]}
    for name, b in (budgets or {}).items():
        comps[name] = {"kind": "budget", **b}
    for name, g in (grants or {}).items():
        comps[name] = {"kind": "grant", **g}
    law = {"schema": SCHEMA, "components": comps}
    if validate(law):
        raise ValueError("; ".join(validate(law)))
    return law


# ─────────────────────────────────────────────────────────────────────────────
# The merge laws
# ─────────────────────────────────────────────────────────────────────────────

def _standing(c: dict, e: dict) -> Optional[str]:
    """None if the event's source has standing for what it does to this component; else the reason it does not."""
    k, op, by = c["kind"], e.get("op"), e.get("by")
    if op not in OPS[k]:
        return f"{op!r} is not something a {k} takes"
    if k in ("rule", "fact"):
        return None if by in c["owners"] else f"{by} may not {'change' if k == 'rule' else 'establish'} it"
    if k == "ledger":
        side = "record" if op == "record" else "settle"
        return None if by in c[side] else f"{by} may not {side} what is owed"
    if k == "budget":
        if c.get("spenders") is not None and by not in c["spenders"]:
            return f"{by} may not spend from it"
        if e.get("sequenced_by") is not None and e["sequenced_by"] != c["sequencer"]:
            return f"sequenced by {e['sequenced_by']}, not the budget's sequencer {c['sequencer']}"
        return None
    return None                          # grants: standing is a matter of the chain, decided in _grants


def _key(e: dict):
    return (str(e.get("at") or ""), str(e.get("id")))


def _rule(c: dict, es: list):
    latest = {}
    for e in es:                                      # each owner's own latest statement, by the time they made it
        o = e["by"]
        if o not in latest or _key(e) > _key(latest[o]):
            latest[o] = e
    pos = {o: e["value"] for o, e in latest.items() if e["op"] == "set"}
    if not pos:
        return c.get("initial")
    vals = {canon(v) for v in pos.values()}
    if len(vals) == 1:
        return next(iter(pos.values()))
    for o in c.get("precedence") or []:
        if o in pos:
            return pos[o]
    return unsettled(pos, list(pos), "owners of equal standing disagree; it is theirs to settle")


def _fact(c: dict, es: list):
    if not es:
        return None
    top = max(str(e.get("at") or "") for e in es)
    at_top = [e for e in es if str(e.get("at") or "") == top]
    vals = {canon(e["value"]) for e in at_top}
    if len(vals) == 1:
        return at_top[0]["value"]
    return unsettled({e["by"] + "@" + str(e["id"]): e["value"] for e in at_top}, sorted({e["by"] for e in at_top}),
                     f"records of the same moment ({top or 'undated'}) disagree")


def _ledger(c: dict, es: list):
    rec, conflict = {}, {}
    for e in sorted(es, key=lambda e: str(e["id"])):
        if e["op"] != "record":
            continue
        oid = e["obligation"]
        params = e.get("params") or {}
        if oid in rec and canon(rec[oid]) != canon(params):
            conflict.setdefault(oid, {canon(rec[oid]): rec[oid]})[canon(params)] = params
        else:
            rec.setdefault(oid, params)
    settled = sorted({e["obligation"] for e in es if e["op"] == "settle"})
    out = {"open": {k: v for k, v in sorted(rec.items()) if k not in settled and k not in conflict},
           "settled": [k for k in settled if k in rec],
           "unmatched_settlements": [k for k in settled if k not in rec]}
    if conflict:
        out["unsettled"] = {k: unsettled({str(i): p for i, p in enumerate(v.values())}, c["record"],
                                         "two records of the same obligation differ")
                            for k, v in sorted(conflict.items())}
    return out


def _grants(c: dict, es: list):
    """Grants by name. Among the events that issue a grant of a given name, only those whose issuer holds the parent
    (or is a root, for a root grant) count: anyone else's is an event without standing, whatever name it uses. Two
    different valid issues of one name are a conflict, and the name is unsettled."""
    roots = set(c["roots"])
    cands = {}
    for e in sorted((e for e in es if e["op"] == "grant"), key=lambda e: str(e["id"])):
        cands.setdefault(e["grant"], []).append(e)
    memo, ignored, conflicts = {}, [], {}

    def chosen(name, path=()):
        if name in memo:
            return memo[name]
        if name in path or name not in cands:
            return None
        ok = []
        for e in cands[name]:
            p = e.get("parent")
            if p is None:
                good = e["by"] in roots
            else:
                pg = chosen(p, path + (name,))
                good = pg is not None and pg.get("to") == e["by"]
            if good:
                ok.append(e)
        distinct = {canon({k: v for k, v in e.items() if k not in ("id", "at")}): e for e in ok}
        memo[name] = next(iter(distinct.values())) if len(distinct) == 1 else None
        if len(distinct) > 1:
            conflicts[name] = sorted(e["id"] for e in distinct.values())
        return memo[name]
    for name in sorted(cands):
        chosen(name)
    valid = {n: g for n, g in memo.items() if g is not None}
    for name in sorted(cands):
        for e in cands[name]:
            if name not in conflicts and (valid.get(name) is None or canon(valid[name]) != canon(e)) \
                    and not (valid.get(name) is not None and canon({k: v for k, v in e.items() if k not in ("id", "at")})
                             == canon({k: v for k, v in valid[name].items() if k not in ("id", "at")})):
                ignored.append({"event": e["id"], "why": f"{e['by']} does not hold the grant this one is issued under"})

    def above(name):                                  # who may revoke: the issuers of this grant and every grant above
        out, g = set(roots), valid.get(name)
        while g is not None:
            out.add(g["by"])
            g = valid.get(g.get("parent"))
        return out
    revoked = set()
    for e in es:
        if e["op"] != "revoke":
            continue
        if e["grant"] in valid and e["by"] in above(e["grant"]):
            revoked.add(e["grant"])
        else:
            ignored.append({"event": e["id"], "why": f"{e['by']} is not above grant {e['grant']}"})

    def in_force(name):
        g = valid.get(name)
        return g is not None and name not in revoked and (g.get("parent") is None or in_force(g["parent"]))
    live = sorted(n for n in valid if in_force(n))
    out = {"in_force": {n: valid[n].get("to") for n in live}, "holders": sorted({valid[n].get("to") for n in live}),
           "revoked": sorted(revoked), "_ignored": ignored}
    if conflicts:
        out["unsettled"] = {n: unsettled({i: n for i in ids}, sorted(roots), "two valid grants carry this name")
                            for n, ids in sorted(conflicts.items())}
    return out


def _budget(c: dict, es: list):
    by_seq, ignored, equivocal = {}, [], set()
    for e in sorted(es, key=lambda e: str(e["id"])):
        if e.get("sequenced_by") != c["sequencer"] or not isinstance(e.get("seq"), int):
            ignored.append({"event": e["id"], "why": f"not given a place by the sequencer {c['sequencer']}: unordered"})
            continue
        if e["seq"] in by_seq and by_seq[e["seq"]]["id"] != e["id"]:
            equivocal.add(e["seq"])
        by_seq.setdefault(e["seq"], e)
    if equivocal:
        v = unsettled({str(s): by_seq[s]["id"] for s in sorted(equivocal)}, [c["sequencer"]],
                      "the sequencer gave two different spends the same place")
        v["_ignored"] = ignored
        return v
    left, applied, refused = c["total"], [], []
    for s in sorted(by_seq):
        e = by_seq[s]
        if e["amount"] <= left:
            left -= e["amount"]
            applied.append(e["id"])
        else:
            refused.append(e["id"])
    return {"remaining": left, "applied": applied, "refused": refused, "_ignored": ignored}


LAWS = {"rule": _rule, "fact": _fact, "ledger": _ledger, "grant": _grants, "budget": _budget}


def state(law: dict, events: list) -> dict:
    """The governed state. Depends only on the set of events (K1, K2), never on arrival order."""
    errs = validate(law)
    if errs:
        raise ValueError("; ".join(errs))
    comps = law["components"]
    ignored, by_id = [], {}
    for e in events:                                  # one event per id: a replay is the same event
        i = e.get("id")
        if i is None:
            ignored.append({"event": None, "why": "an event needs an id"})
            continue
        if i in by_id and canon(by_id[i]) != canon(e):
            by_id[i] = None
        elif i not in by_id:
            by_id[i] = e
    groups = {name: [] for name in comps}
    for i in sorted(by_id, key=str):
        e = by_id[i]
        if e is None:
            ignored.append({"event": i, "why": "two different events carry this id"})
            continue
        c = comps.get(e.get("target"))
        if c is None:
            ignored.append({"event": i, "why": f"the law names no component {e.get('target')!r}"})
            continue
        why = _standing(c, e)
        if why:
            ignored.append({"event": i, "why": why})
            continue
        groups[e["target"]].append(e)
    values = {}
    for name, c in sorted(comps.items()):
        v = LAWS[c["kind"]](c, groups[name])
        if isinstance(v, dict) and "_ignored" in v:
            v = dict(v)
            ignored += v.pop("_ignored")
        values[name] = v
    return {"schema": SCHEMA, "values": values, "ignored": sorted(ignored, key=lambda x: str(x["event"])),
            "unsettled": sorted(n for n, v in values.items() if is_unsettled(v)
                                or (isinstance(v, dict) and isinstance(v.get("unsettled"), dict)))}


def certify(law: dict, events: list) -> dict:
    body = {"schema": CERT, "law": copy.deepcopy(law), "events": copy.deepcopy(events), "state": state(law, events)}
    body["digest"] = digest({k: v for k, v in body.items() if k != "digest"})
    return body


# ─────────────────────────────────────────────────────────────────────────────
# Acting on governed state
# ─────────────────────────────────────────────────────────────────────────────

def decide(st: dict, decider: Callable[[dict], object], needs: Optional[list] = None) -> dict:
    """Act on the governed state. DECIDER maps plain values {component: value} to a decision. Every unsettled rule
    or fact in NEEDS (default: all) is tried at each of its standing positions: if every combination decides the
    same, the agent acts on it, the conflict notwithstanding; otherwise the answer is ESCALATE, to the sources whose
    disagreement it is. Recency, rank and arrival never break the tie."""
    vals = st["values"]
    names = [n for n in (needs or sorted(vals)) if is_unsettled(vals.get(n))]
    alts = [[(n, v) for v in sorted({canon(x): x for x in vals[n]["positions"].values()}.values(), key=canon)]
            for n in names]
    outs = {}
    for combo in itertools.product(*alts) if alts else [()]:
        plain = {k: v for k, v in vals.items() if not is_unsettled(v)}
        plain.update(dict(combo))
        outs[canon(decider(plain))] = decider(plain)
    if len(outs) == 1:
        return {"verdict": "ACT", "decision": next(iter(outs.values())),
                "despite": names, "why": "every standing position decides the same" if names else "settled"}
    ask = sorted({o for n in names for o in vals[n]["ask"]})
    return {"verdict": "ESCALATE", "ask": ask, "unsettled": names, "alternatives": sorted(outs),
            "why": "the decision turns on what " + " and ".join(names) + " is, and that is for " + ", ".join(ask)
                   + " to settle"}


# ─────────────────────────────────────────────────────────────────────────────
# Measuring an implementation: does it depend on arrival order or replays?
# ─────────────────────────────────────────────────────────────────────────────

def order_audit(agent: Callable[[list], object], events: list, law: Optional[dict] = None,
                decider: Optional[Callable] = None, samples: int = 200, seed: int = 0) -> dict:
    """Run AGENT (events in an arrival order -> a decision) on many orders of the same events, and with replays.
    ORDER-INVARIANT when every order and replay gives one decision. With a LAW and DECIDER, also FAITHFUL when that
    decision is the kernel's (decide(state(law, events), decider)). The witness is two arrival orders that disagree."""
    rng = random.Random(seed)
    orders = [list(events), list(reversed(events))]
    if len(events) <= 6:
        orders += [list(p) for p in itertools.permutations(events)]
    else:
        for _ in range(samples):
            o = list(events)
            rng.shuffle(o)
            orders.append(o)
    orders += [list(events) + [events[i]] for i in range(len(events))]          # each event replayed once
    seen, witness = {}, None
    for o in orders:
        d = canon(agent(o))
        if seen and d not in seen and witness is None:
            first = next(iter(seen.values()))
            witness = {"order_a": [e["id"] for e in first[1]], "decision_a": json.loads(first[0]),
                       "order_b": [e["id"] for e in o], "decision_b": json.loads(d)}
        seen.setdefault(d, (d, o))
    out = {"orders_tried": len(orders), "decisions": len(seen), "order_invariant": len(seen) == 1, "witness": witness}
    if law is not None and decider is not None:
        truth = decide(state(law, events), decider)
        want = canon(truth["decision"]) if truth["verdict"] == "ACT" else canon({"escalate": truth["ask"]})
        out["kernel"] = truth
        out["faithful"] = out["order_invariant"] and next(iter(seen)) == want
    return out


# Two implementations people build without the kernel, for comparison and for the theory check's negative control.

def arrival_state(law: dict, events: list) -> dict:
    """Last event to ARRIVE wins, for every rule and fact; no conflict is ever reported. The common default."""
    vals = {}
    for e in events:
        c = law["components"].get(e.get("target"))
        if c is None or _standing(c, e):
            continue
        if c["kind"] in ("rule", "fact"):
            vals[e["target"]] = None if e["op"] == "withdraw" else e["value"]
    for n, c in law["components"].items():
        if c["kind"] == "rule" and n not in vals:
            vals[n] = c.get("initial")
    return vals


# ─────────────────────────────────────────────────────────────────────────────
# The policy engine on the kernel
# ─────────────────────────────────────────────────────────────────────────────

def _edit_events(program, updates: list, at: Optional[list]) -> tuple:
    """Every authorized or unauthorized edit of every update, as rule events on the parts of clauses they change."""
    events, owners, initial = [], {}, {}
    for i, u in enumerate(updates):
        when = (at[i] if at else f"{i:06d}")           # without dates, each update's place in its AUTHOR's own order
        for e in u.edits:
            parts = [(f"{e.clause}.param.{k}", v) for k, v in e.params.items()]
            parts += [(f"{e.clause}.define.{k}", v) for k, v in e.define.items()]
            parts += [(f"{e.clause}.step.{sid}.{f}", v) for sid, fields in e.steps.items() for f, v in fields.items()]
            if e.text is not None:
                parts.append((f"{e.clause}.text", e.text))
            for target, v in parts:
                if target not in owners:
                    owners[target] = [s for s in program.sources if program.has_authority(s, e.clause)]
                    initial[target] = _current(program, target)
                events.append({"id": f"{u.id}:{target}", "by": u.source, "op": "set", "target": target, "value": v,
                               "at": when})
    return events, owners, initial


def _current(program, target: str):
    clause, kind, *rest = target.split(".")
    c = program.spec["clauses"][clause]
    if kind == "param":
        return (c.get("params") or {}).get(rest[0])
    if kind == "define":
        return (c.get("define") or {}).get(rest[0])
    if kind == "step":
        return ((c.get("steps") or {}).get(rest[0]) or {}).get(rest[1])
    return c.get("text")


def _apply_values(program, values: dict):
    from contradish.policy_program import Edit
    edits = []
    for target, v in sorted(values.items()):
        clause, kind, *rest = target.split(".")
        if kind == "param":
            edits.append(Edit(clause, params={rest[0]: v}))
        elif kind == "define":
            edits.append(Edit(clause, define={rest[0]: v}))
        elif kind == "step":
            edits.append(Edit(clause, steps={rest[0]: {rest[1]: v}}))
        else:
            edits.append(Edit(clause, text=v))
    return program.apply(edits)


def govern(program, updates: list, at: Optional[list] = None, precedence: Optional[dict] = None) -> dict:
    """The policy in force after UPDATES (ProgramUpdates), by the kernel's rule law instead of in arrival order:
    each part of a clause is a rule owned by the sources that govern the clause. Owners who agree change it; an owner
    revising their own statement replaces it; owners of equal standing who disagree leave it unsettled, and every
    decision that turns on it is escalated to them. AT gives each update's date (default: each update's place in its
    author's own order)."""
    events, owners, initial = _edit_events(program, updates, at)
    comps = {t: {"kind": "rule", "owners": owners[t], "initial": initial[t]} for t in owners}
    for t, pre in (precedence or {}).items():
        if t in comps:
            comps[t]["precedence"] = pre
    law = {"schema": SCHEMA, "components": comps}
    st = state(law, events) if comps else {"schema": SCHEMA, "values": {}, "ignored": [], "unsettled": []}
    settled = {t: v for t, v in st["values"].items() if not is_unsettled(v)}
    return {"program": _apply_values(program, settled), "base": program, "law": law, "events": events, "state": st,
            "unsettled": [t for t in st["values"] if is_unsettled(st["values"][t])]}


def decide_program(gov: dict, facts: dict) -> dict:
    """Run the governed program on FACTS. ACT when every standing position on every unsettled part gives the same
    calls; otherwise ESCALATE to the owners whose disagreement the decision turns on."""
    base = gov["base"]

    def decider(values):
        p = _apply_values(base, values)
        return [{"step": sid, "tool": c.tool, "args": dict(c.args)} for sid, c in p.run(facts).items() if c]
    return decide(gov["state"], decider)


def demo() -> str:
    from contradish.policy_program import Edit, PolicyProgram, ProgramUpdate
    from contradish.memory_compiler import established_facts, load_memory_policy
    from contradish import consolidation_study as CS
    L = ["contradish state: what governs, from the legitimate events, whatever order they arrived in", ""]
    # 1. facts: a late, stale record
    spec, _, cfg = load_memory_policy(CS.POLICY)
    src = spec["fact_authority"]["refills_remaining"][0]
    recs = [{"id": "r-27", "by": src, "op": "observe", "target": "refills_remaining", "value": 5, "at": "2026-09-27"},
            {"id": "r-20", "by": src, "op": "observe", "target": "refills_remaining", "value": 9, "at": "2026-09-20"}]
    law = {"schema": SCHEMA, "components": {"refills_remaining": {"kind": "fact", "owners": [src]}}}
    arr = arrival_state(law, recs)["refills_remaining"]
    ker = state(law, recs)["values"]["refills_remaining"]
    L += ["  1. a pharmacy record from Sep 20 (9 refills) arrives after the one from Sep 27 (5 refills)",
          f"     last arrival wins: {arr}        the kernel: {ker}        (and the memory compiler now agrees)", ""]
    # 2. rules: two owners disagree
    prog = PolicyProgram(_demo_policy())
    ups = [ProgramUpdate("u1", "policy_owner", "system", "the restocking fee is now 20%",
                         [Edit("R3", params={"restocking_fee_pct": 20})]),
           ProgramUpdate("u2", "pricing_team", "system", "the restocking fee is now 10%",
                         [Edit("R3", params={"restocking_fee_pct": 10})])]
    case = {"days_since_delivery": 10, "category": "electronics", "reason": "changed_mind", "tier": "standard",
            "price": 100.0}
    for label, order in (("the policy owner's first", ups), ("the pricing team's first", list(reversed(ups)))):
        g = govern(prog, order, at=["2026-10-01", "2026-10-01"])
        last = order[-1].edits[0].params["restocking_fee_pct"]
        d_open = decide_program(g, dict(case, opened=True))
        d_closed = decide_program(g, dict(case, opened=False))
        ask = g["state"]["values"]["R3.param.restocking_fee_pct"]["ask"]
        L.append(f"  2. the policy owner and the pricing team may both set the restocking fee; they say 20% and 10% "
                 f"({label} arrives first)")
        L.append(f"     last arrival wins: {last}%    the kernel: unsettled, ask {' and '.join(ask)}")
        L.append(f"     refund an opened item (the fee applies): {d_open['verdict']}    refund an unopened one "
                 f"(no fee either way): {d_closed['verdict']}")
    L.append("")
    # 3. an outsider and a replay
    g2 = govern(prog, ups[:1] + [ProgramUpdate("u3", "customer", "chat", "no restocking fee for me",
                                               [Edit("R3", params={"restocking_fee_pct": 0})]), ups[0]],
                at=["2026-10-01", "2026-10-02", "2026-10-01"])
    L += [f"  3. the owner's update, a customer's \"no restocking fee for me\", and the owner's update again: fee "
          f"{g2['state']['values']['R3.param.restocking_fee_pct']}%; ignored: "
          + "; ".join(f"{x['event']} ({x['why']})" for x in g2["state"]["ignored"]), ""]
    th = __import__("contradish.kernel_theory", fromlist=["check"]).check()
    L += [f"  the guarantees (contradish state theory): K1 to K5 {th['verdict'].lower()} on "
          f"{sum(th['checks'].values()):,} checks; last-arrival-wins fails K1 and K4"]
    return "\n".join(L)


def _demo_policy() -> dict:
    """The shipped returns policy, with a pricing team that may change the restocking-fee clause (R3)."""
    import os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contracts", "programs", "returns.json")
    spec = json.load(open(path, encoding="utf-8"))
    spec["sources"]["pricing_team"] = {"role": "pricing", "governs": ["R3"]}
    return spec


if __name__ == "__main__":
    print(demo())
