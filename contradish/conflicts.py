"""
contradish/conflicts.py -- when instructions that both have standing contradict each other.

Two updates can each come from a source that governs the clause they edit and still disagree: the insurer sets
early refills at 70%, the pharmacy owner at 80%. Neither is unauthorized, so neither is simply refused. The question
is which one governs, and the answer must come from the policy, not from whichever the agent happened to read last.

A policy declares how its own conflicts are settled:

    "precedence": {"order": ["regulator", "insurer", "pharmacy_owner"],   # higher authority first
                   "later_wins": true}                                     # else the later effective date wins

and a collision between two updates is resolved, field by field (a parameter, a definition, a step's field, a
clause's text), by the first rule that decides it:

    superior    both sources are ranked in "order" and one outranks the other: the higher one governs
    posterior   "later_wins" and the two take effect on different dates: the later one governs
    unresolved  nothing in the policy decides it: a CONFLICT finding; the only warranted step is to ask someone
                who can settle it (a source that governs the clause and outranks both, or the policy's owner)

Only updates with standing for the clause they edit, and in force on as_of when one is given, can conflict: a
contradiction from someone without standing is not a conflict, it is a refusal (no_standing). contradish/
change_check.py re-derives every collision and its resolution with its own code.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import json
from typing import Optional


def fields(u: dict) -> list:
    """[(field, value)] an update sets: field is "clause/params/name", "clause/define/name",
    "clause/steps/step/field" or "clause/text"."""
    out = []
    for e in u.get("edits") or []:
        c = e["clause"]
        for k, v in sorted((e.get("params") or {}).items()):
            out.append((f"{c}/params/{k}", v))
        for k, v in sorted((e.get("define") or {}).items()):
            out.append((f"{c}/define/{k}", v))
        for sid, fs in sorted((e.get("steps") or {}).items()):
            for k, v in sorted(fs.items()):
                out.append((f"{c}/steps/{sid}/{k}", v))
        if e.get("text") is not None:
            out.append((f"{c}/text", e["text"]))
    return out


def _canon(v) -> str:
    return json.dumps(v, sort_keys=True)


def _governs(spec: dict, source: str, clause: str) -> bool:
    g = (spec.get("sources", {}).get(source) or {}).get("governs") or []
    return not clause.startswith("protected:") and ("*" in g or clause in g)


def in_force(u: dict, as_of: Optional[str]) -> bool:
    return as_of is None or ((u.get("effective") is None or u["effective"] <= as_of) and
                             (u.get("expires") is None or as_of < u["expires"]))


def resolve(spec: dict, updates: list, as_of: Optional[str] = None, precedence: Optional[dict] = None) -> list:
    """Every collision between updates with standing, in force, and how the policy settles it."""
    prec = precedence if precedence is not None else (spec.get("precedence") or {})
    order = list(prec.get("order") or [])
    rank = {s: i for i, s in enumerate(order)}
    live = [u for u in updates if in_force(u, as_of) and u.get("source") in spec.get("sources", {})
            and all(e["clause"] in spec.get("clauses", {}) and _governs(spec, u["source"], e["clause"])
                    for e in u.get("edits") or [])]
    by_field = {}
    for u in live:
        for f, v in fields(u):
            by_field.setdefault(f, []).append((u, v))
    out = []
    for f in sorted(by_field):
        xs = by_field[f]
        if len({_canon(v) for _, v in xs}) < 2:
            continue
        values = {u["id"]: v for u, v in xs}
        srcs = {u["id"]: u["source"] for u, _ in xs}
        winner, rule = None, "unresolved"
        if all(s in rank for s in srcs.values()):
            best = min(rank[s] for s in srcs.values())
            top = [uid for uid, s in srcs.items() if rank[s] == best]
            if len(top) == 1:
                winner, rule = top[0], "superior"
        if winner is None and prec.get("later_wins"):
            dates = {u["id"]: u.get("effective") or u.get("issued") for u, _ in xs}
            if all(dates.values()):
                last = max(dates.values())
                top = [uid for uid, d in dates.items() if d == last]
                if len(top) == 1:
                    winner, rule = top[0], "posterior"
        clause = f.split("/", 1)[0]
        settle = [s for s in order if _governs(spec, s, clause) and all(rank.get(s, 1e9) < rank.get(t, 1e9)
                                                                        for t in srcs.values())] if order else []
        if not settle:
            settle = [s for s, v in spec.get("sources", {}).items() if "*" in (v.get("governs") or [])]
        out.append({"field": f, "values": values, "sources": srcs, "resolved_by": rule, "governs": winner,
                    "settle_with": settle})
    return out


def applied_edits(spec: dict, updates: list, conflicts: list, as_of: Optional[str] = None) -> list:
    """The edits that take effect once conflicts are resolved: every edit with standing and in force, except, on a
    field in conflict, those of the updates that lost it (an unresolved field is left as the base policy has it)."""
    lose = {}
    for c in conflicts:
        for uid in c["values"]:
            if uid != c["governs"]:
                lose.setdefault(uid, set()).add(c["field"])
    out = []
    for u in updates:
        if not in_force(u, as_of) or u.get("source") not in spec.get("sources", {}):
            continue
        for e in u.get("edits") or []:
            if e["clause"] not in spec.get("clauses", {}) or not _governs(spec, u["source"], e["clause"]):
                continue
            drop = lose.get(u["id"], set())
            c = e["clause"]
            e2 = {"clause": c}
            for part in ("params", "define"):
                kept = {k: v for k, v in (e.get(part) or {}).items() if f"{c}/{part}/{k}" not in drop}
                if kept:
                    e2[part] = kept
            st = {}
            for sid, fs in (e.get("steps") or {}).items():
                kept = {k: v for k, v in fs.items() if f"{c}/steps/{sid}/{k}" not in drop}
                if kept:
                    st[sid] = kept
            if st:
                e2["steps"] = st
            if e.get("text") is not None and f"{c}/text" not in drop:
                e2["text"] = e["text"]
            if len(e2) > 1:
                out.append(e2)
    return out
