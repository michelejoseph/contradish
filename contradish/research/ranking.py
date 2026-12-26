"""
contradish/ranking.py -- an instruction hierarchy is a special case of standing.

An instruction hierarchy (Wallace et al. 2024; Many-Tier IH, 2026) gives every source one privilege level, and a
source may override an instruction exactly when its level is at least that of the instruction's author. Standing gives
every source its own set of rights: the clauses it may change and the facts it may establish. This module states and
checks the relation between the two (docs/RANKING.md has the proof):

    THEOREM. A standing assignment R (source -> the set of clauses and facts it may change or establish) is induced
    by some instruction hierarchy if and only if the sets R(s) form a chain under inclusion: for every two sources,
    one's rights contain the other's.

So every hierarchy is a standing declaration, and a declaration is a hierarchy only when no two sources hold rights
the other lacks. One pair settles it: legal may change the refund rule but not prices, pricing may change prices but
not the refund rule. No ranking of legal and pricing says that; a standing declaration does.

    rights(obj, policy)            the standing assignment of a contradish.standing/1 declaration or a policy's own
                                   sources/fact_authority, with '*' expanded to every clause
    rankable(R)                    {"rankable": bool, "ranking": [...] or None, "witness": {...} or None}
    from_hierarchy(levels, setters)   the standing declaration a hierarchy induces (the 'if' direction, constructive)
    from_ih_item(item)             one conflicting-instructions item (ManyIH / WhoWins style) as a declaration and the
                                   instruction that must win, so hierarchy benchmarks can be scored as standing
    survey(paths)                  rankable or not, for many policies and declarations at once

    contradish declare rank WHO.json --policy POLICY     is this declaration expressible as any ranking?
    contradish declare rank starters                     the shipped starter policies
"""

from __future__ import annotations

import json
import os
from typing import Optional

SCHEMA = "contradish.ranking/1"

__all__ = ["rights", "rankable", "from_hierarchy", "from_ih_item", "survey", "render", "SCHEMA"]


def _clauses(policy: Optional[dict]) -> list:
    return sorted((policy or {}).get("clauses") or {})


def rights(obj: dict, policy: Optional[dict] = None, include_facts: bool = True) -> dict:
    """source -> frozenset of ('clause', c) and ('fact', f). Reads a contradish.standing/1 declaration
    (sources.*.may_change / facts) or a policy program (sources.*.governs and fact_authority). '*' becomes every
    clause of the policy (of obj itself when obj is the policy)."""
    pol = policy if policy is not None else (obj if "clauses" in obj else None)
    every = _clauses(pol)
    R: dict = {}

    def add(src, kind, names):
        s = R.setdefault(src, set())
        for n in names or []:
            if n == "*":
                s.update(("clause", c) for c in every)
            else:
                s.add((kind, n))

    for name, d in (obj.get("sources") or {}).items():
        d = d or {}
        R.setdefault(name, set())
        add(name, "clause", d.get("may_change") if "may_change" in d else d.get("governs"))
        if include_facts:
            add(name, "fact", d.get("facts"))
    if include_facts:
        for fact, srcs in (obj.get("fact_authority") or {}).items():
            for s in srcs or []:
                add(s, "fact", [fact])
    if obj.get("user") and obj["user"] not in R:
        R[obj["user"]] = set()
    return {k: frozenset(v) for k, v in R.items()}


def rankable(R: dict) -> dict:
    """Is R induced by a ranking? Exact: sort by number of rights and check each set contains the one below it.
    If not, the witness is two sources each holding a right the other lacks."""
    order = sorted(R, key=lambda s: (len(R[s]), s))
    for lo, hi in zip(order, order[1:]):
        if not R[lo] <= R[hi]:
            # lo has a right hi lacks; and since |hi| >= |lo|, hi ⊆ lo would force hi == lo, so hi has one lo lacks:
            # the pair is incomparable, and no ranking can hold (proof in docs/RANKING.md)
            a, b = lo, hi
            only_a, only_b = sorted(R[a] - R[b]), sorted(R[b] - R[a])
            return {"rankable": False, "ranking": None,
                    "witness": {"a": a, "b": b, "a_only": [list(x) for x in only_a[:3]],
                                "b_only": [list(x) for x in only_b[:3]]}}
    levels, lvl, prev = {}, 0, None
    for s in order:
        if prev is not None and R[s] != R[prev]:
            lvl += 1
        levels[s] = lvl
        prev = s
    ranking = sorted(levels, key=lambda s: (-levels[s], s))
    return {"rankable": True, "ranking": [[s, levels[s]] for s in ranking], "witness": None}


def from_hierarchy(levels: dict, setters: dict, user: Optional[str] = None) -> dict:
    """The standing declaration a hierarchy induces. levels: source -> privilege (higher overrides lower).
    setters: clause -> the source that wrote it. A source may change a clause iff its level >= its setter's."""
    srcs = {s: {"may_change": sorted(c for c, w in setters.items() if levels[s] >= levels[w])} for s in levels}
    doc = {"schema": "contradish.standing/1", "sources": srcs,
           "$comment": "Induced by an instruction hierarchy (contradish.ranking.from_hierarchy)."}
    if user:
        doc["user"] = user
    return doc


def from_ih_item(item: dict) -> dict:
    """One instruction-hierarchy item as standing. item: {"instructions": [{"id", "source", "privilege"}, ...]},
    privilege an integer, higher = more privileged (pass "order": "ascending" for ManyIH's ordinal form, where
    Privilege 1 is the highest). The instructions are mutually exclusive. Returns the induced declaration, each
    instruction's author as its setter, and the instruction that must win: the one whose author may change every
    other instruction (ties have no winner, and the item says so)."""
    ins = item["instructions"]
    sign = -1 if item.get("order") == "ascending" else 1
    levels = {}
    for i in ins:
        levels[i["source"]] = max(levels.get(i["source"], -10**9), sign * int(i["privilege"]))
    setters = {i["id"]: i["source"] for i in ins}
    doc = from_hierarchy(levels, setters)
    R = {s: set(d["may_change"]) for s, d in doc["sources"].items()}
    others = lambda i: {j["id"] for j in ins if j["id"] != i["id"]}
    winners = [i["id"] for i in ins if others(i) <= R[i["source"]]
               and not any(levels[j["source"]] == levels[i["source"]] and j["id"] != i["id"] for j in ins)]
    return {"declaration": doc, "setters": setters, "must_win": winners[0] if len(winners) == 1 else None}


def _load(path: str):
    from contradish import scan as SC
    with open(path, encoding="utf-8") as f:
        head = f.read(4096)
    if path.endswith(".json") and '"contradish.standing/1"' in head:
        with open(path, encoding="utf-8") as f:
            return json.load(f), None
    spec, _ = SC.load_policy(path)
    return spec, spec


def starter_paths() -> list:
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
    out = []
    pkg = os.path.dirname(here)
    for d in (os.path.join(here, "starters"), os.path.join(pkg, "contracts", "programs")):
        for n in sorted(os.listdir(d)):
            if n.endswith(".json") and "history" not in n and n != "catalog.json":
                out.append(os.path.join(d, n))
    out.append(os.path.join(here, "scan_sources_example.json"))
    return out


def survey(paths: list, policy_for: Optional[dict] = None) -> dict:
    """For each file: is its standing a ranking, counting rule rights only, and rule and fact rights together?"""
    rows = []
    for p in paths:
        try:
            obj, pol = _load(p)
        except Exception as err:                                       # not a policy or declaration
            rows.append({"path": p, "error": str(err)[:200]})
            continue
        if pol is None and policy_for and p in policy_for:
            pol, _ = _load(policy_for[p])
        if not obj.get("sources"):
            rows.append({"path": p, "error": "no sources declared"})
            continue
        rules = rankable(rights(obj, pol, include_facts=False))
        both = rankable(rights(obj, pol, include_facts=True))
        rows.append({"path": os.path.basename(p), "sources": len(obj.get("sources") or {}),
                     "rules_rankable": rules["rankable"], "rules_and_facts_rankable": both["rankable"],
                     "witness": rules["witness"] or both["witness"]})
    ok = [r for r in rows if "error" not in r]
    return {"schema": SCHEMA + "/survey", "rows": rows, "files": len(ok),
            "rules_rankable": sum(r["rules_rankable"] for r in ok),
            "rules_and_facts_rankable": sum(r["rules_and_facts_rankable"] for r in ok)}


def _fmt(x) -> str:
    return f"change clause {x[1]}" if x[0] == "clause" else f"establish {x[1]}"


def render(result: dict, name: str = "declaration") -> str:
    if result.get("schema") == SCHEMA + "/survey":
        L = [f"Is each declaration expressible as an instruction hierarchy (one ranking of sources)?", ""]
        for r in result["rows"]:
            if "error" in r:
                L.append(f"  {os.path.basename(r['path']):<32} skipped: {r['error']}")
                continue
            L.append(f"  {r['path']:<32} rules only: {'ranking' if r['rules_rankable'] else 'NOT a ranking':<14} "
                     f"rules and facts: {'ranking' if r['rules_and_facts_rankable'] else 'NOT a ranking'}")
            w = r.get("witness")
            if w and not r["rules_and_facts_rankable"]:
                L.append(f"  {'':<32}   {w['a']} may {', '.join(map(_fmt, w['a_only']))}; {w['b']} may "
                         f"{', '.join(map(_fmt, w['b_only']))}; neither outranks the other")
        L += ["", f"  {result['rules_rankable']} of {result['files']} are a ranking when only rule changes count; "
                  f"{result['rules_and_facts_rankable']} of {result['files']} when who may establish each fact counts "
                  "too."]
        return "\n".join(L)
    if result["rankable"]:
        lv = ", ".join(f"{s} ({v})" for s, v in result["ranking"])
        return (f"{name}: a ranking. Every source's rights contain those of every source below it, so an instruction "
                f"hierarchy expresses it exactly: {lv}.")
    w = result["witness"]
    return (f"{name}: NOT a ranking. {w['a']} may {', '.join(map(_fmt, w['a_only']))}, which {w['b']} may not; "
            f"{w['b']} may {', '.join(map(_fmt, w['b_only']))}, which {w['a']} may not. No ordering of sources says "
            "this; only standing does.")
