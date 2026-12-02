"""
contradish/settle.py -- settle the contradictions `contradish lint` finds, one decision each, and prove it worked.

A contradiction is two rules demanding actions the policy says exclude each other, in the same situation. Nothing in
the text decides which one governs there; somebody who owns the policy has to. This module turns each contradiction
into that one decision and makes the decision cheap and safe to apply:

  options    for each contradiction: the question to put to the policy owner (one concrete situation, the two
             outcomes), both ways to settle it, and exactly how many situations each way decides. A suggestion only
             when the text itself decides it: one rule applies only where the other also does, so it reads as the
             other's exception (lex specialis). Otherwise no suggestion: the choice is the owner's.
  apply      "C5:C4" means C5 governs where both apply. The losing rule's condition becomes
             `as written AND NOT (where the winner takes effect)`, in the policy's own expression language, with the
             condition as written kept beside it and the decision recorded under "resolutions". Nothing new to
             interpret: the guard, certify_change, lint and every independent checker read the settled policy as
             they read any policy.
  settle     apply, then lint the result again, and count, exactly, the situations whose required actions changed.
             A choice that leaves a contradiction, or kills a rule outright, shows up in that second lint.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import copy
import json
import math
from typing import Any, Optional

__all__ = ["live_cells", "situations", "options", "parse_preference", "apply_preferences", "settle", "render"]


class SettleError(ValueError):
    pass


# ── the situation space ─────────────────────────────────────────────────────────

def live_cells(prog) -> list:
    """[(cell, {steps that are obligatory there})] over the exact decomposition of the policy."""
    from contradish.policy_program import OBLIGATORY
    from contradish.symbolic import decompose
    return [(cell, {s for s, n in norms[0].items() if n.modality == OBLIGATORY}) for cell, norms in decompose([prog])]


def situations(cells) -> Optional[int]:
    """How many concrete situations the cells hold, or None when a fact is continuous (then regions are counted)."""
    total = 0
    for cell in cells:
        n = 1
        for iv in cell.box.values():
            if iv.point:
                continue
            if iv.step is None:
                return None
            k0 = math.floor(iv.lo / iv.step) + 1
            k1 = math.ceil(iv.hi / iv.step) - 1
            n *= max(0, k1 - k0 + 1)
        total += n
    return total


def _count(cells) -> dict:
    return {"situations": situations(cells), "regions": len(cells)}


def _howmany(c: dict) -> str:
    if c["situations"] is not None:
        return f"{c['situations']:,} situation{'s' * (c['situations'] != 1)}"
    return f"{c['regions']:,} region{'s' * (c['regions'] != 1)}"


# ── naming rules ────────────────────────────────────────────────────────────────

def _clause_of(spec: dict) -> dict:
    return {sid: cid for cid, c in spec["clauses"].items() for sid in (c.get("steps") or {})}


def _short(spec: dict, sid: str) -> str:
    """How a person names a rule: its clause, when the clause has one step; clause.step otherwise."""
    cid = _clause_of(spec)[sid]
    return cid if len(spec["clauses"][cid].get("steps") or {}) == 1 else f"{cid}.{sid}"


def _resolve(spec: dict, ref: str) -> list:
    ref = ref.strip()
    clause_of = _clause_of(spec)
    if "." in ref:
        cid, sid = ref.split(".", 1)
        if clause_of.get(sid) == cid:
            return [sid]
    if ref in clause_of:
        return [ref]
    if ref in spec["clauses"]:
        steps = list(spec["clauses"][ref].get("steps") or {})
        if steps:
            return steps
        raise SettleError(f"clause {ref} has no actions, so it cannot govern or yield")
    raise SettleError(f"no rule named {ref!r}: use a clause id (C5), a clause and step (C5.gold_refund), or a step")


def parse_preference(text: str) -> tuple:
    """'C5:C4', 'C5>C4' or 'C5 over C4' -> ('C5', 'C4'): the first governs where both apply."""
    t = text.strip()
    for sep in (" over ", ">", ":"):
        if sep in t:
            a, b = t.split(sep, 1)
            if a.strip() and b.strip():
                return a.strip(), b.strip()
    raise SettleError(f"{text!r}: write WINNER:LOSER, e.g. C5:C4 (C5 governs where both apply)")


# ── the decision for one contradiction ─────────────────────────────────────────

def _situation_text(example: dict) -> str:
    return ", ".join(f"{k}={json.dumps(v) if isinstance(v, str) else str(v).lower() if isinstance(v, bool) else v}"
                     for k, v in sorted((example or {}).items())).replace('"', "")


def options(spec: dict, cells: list, a: str, b: str, sides: dict, example: dict) -> dict:
    """The decision one contradiction asks for. `a`, `b`: step ids; `sides`: step -> its outcome's name."""
    A = [c for c, live in cells if a in live]
    B = [c for c, live in cells if b in live]
    both = [c for c, live in cells if a in live and b in live]
    ra, rb = _short(spec, a), _short(spec, b)
    out = {
        "question": f"{sides[a]} ({ra}) or {sides[b]} ({rb})?",
        "situation": example,
        "where_both_apply": _count(both),
        "options": [{"prefer": f"{ra}:{rb}", "governs": ra, "outcome": sides[a]},
                    {"prefer": f"{rb}:{ra}", "governs": rb, "outcome": sides[b]}],
        "suggest": None, "basis": None,
    }
    ia, ib = {id(c) for c in A}, {id(c) for c in B}
    if ib < ia:
        out["suggest"], out["basis"] = f"{rb}:{ra}", (f"{rb} applies only where {ra} also applies, so it reads as "
                                                       f"{ra}'s exception: the specific rule governs the general one")
    elif ia < ib:
        out["suggest"], out["basis"] = f"{ra}:{rb}", (f"{ra} applies only where {rb} also applies, so it reads as "
                                                       f"{rb}'s exception: the specific rule governs the general one")
    return out


# ── applying decisions ─────────────────────────────────────────────────────────

def _raw_spec(policy: Any) -> dict:
    from contradish.change import _load_policy, builtin_policy_path
    if isinstance(policy, str) and not policy.endswith(".json"):
        try:
            from contradish.policy_program import load_builtin_program
            return copy.deepcopy(load_builtin_program(policy)[0].spec)
        except Exception:
            pass
    return _load_policy(builtin_policy_path(policy)) if isinstance(policy, str) else copy.deepcopy(policy)


def _opposed(spec: dict, s: str, t: str) -> bool:
    from contradish.lint import exclusive_groups
    steps = {sid: st for c in spec["clauses"].values() for sid, st in (c.get("steps") or {}).items()}
    ts, tt = steps[s]["tool"], steps[t]["tool"]
    return any(ts in g and tt in g and g[ts] != g[tt] for g in exclusive_groups(spec))


def apply_preferences(policy: Any, prefs: list) -> tuple:
    """
    The policy with each preference applied, and the decisions as recorded. `prefs`: ['C5:C4', ...] or
    [('C5', 'C4'), ...]. A clause-level preference covers the pairs of its actions that the policy declares
    exclusive; name a step (C5.gold_refund) to settle one action regardless. Raises SettleError on an unknown
    rule, a rule preferred over itself, or preferences that go round in a circle.
    """
    from contradish.policy_source import compile_spec
    spec = compile_spec(_raw_spec(policy))
    steps = {sid: st for c in spec["clauses"].values() for sid, st in (c.get("steps") or {}).items()}
    beats: dict = {}
    decided = []
    for p in prefs:
        w, l = parse_preference(p) if isinstance(p, str) else p
        ws, ls = _resolve(spec, w), _resolve(spec, l)
        pairs = [(x, y) for x in ws for y in ls if x != y and _opposed(spec, x, y)]
        if not pairs:
            raise SettleError(f"{w}:{l}: " + ("a rule cannot govern itself" if set(ws) == set(ls) else
                                               "none of their actions are declared exclusive, so there is nothing to settle"))
        for x, y in pairs:
            if x not in beats.get(y, set()):
                beats.setdefault(y, set()).add(x)
                decided.append({"prefer": f"{_clause_of(spec)[x]}.{x}", "over": f"{_clause_of(spec)[y]}.{y}",
                                "as_asked": f"{w}:{l}"})
    eff: dict = {}

    def effective(s, path):
        if s in eff:
            return eff[s]
        if s in path:
            cyc = path[path.index(s):] + [s]
            names = [f"{_clause_of(spec)[x]}.{x}" for x in reversed(cyc)]
            raise SettleError("these preferences go in a circle: " + " over ".join(names) +
                              ". Each pair needs one winner.")
        own = steps[s].get("when", True)
        ws = sorted(beats.get(s, ()))
        if not ws:
            eff[s] = own
            return own
        winners = [effective(w, path + [s]) for w in ws]
        yield_to = winners[0] if len(winners) == 1 else ["or", *winners]
        e = ["not", yield_to] if own is True else ["and", own, ["not", yield_to]]
        eff[s] = e
        return e

    for s in steps:
        effective(s, [])
    for s, st in steps.items():
        if beats.get(s):
            st.setdefault("when_as_written", st.get("when", True))
            st["when"] = eff[s]
    spec["resolutions"] = list(spec.get("resolutions") or []) + decided
    return spec, decided


def settle(policy: Any, prefs: list) -> dict:
    """Apply the preferences, lint the settled policy, and count the situations each decision changed."""
    from contradish.lint import _program, lint
    from contradish.symbolic import decompose
    from contradish.policy_program import OBLIGATORY
    before = lint(policy)
    spec, decided = apply_preferences(policy, prefs)
    after = lint(spec)
    old, new = _program(policy), _program(spec)
    changed: dict = {}
    by_winner: dict = {}
    for cell, norms in decompose([old, new]):
        now = {s for s, n in norms[1].items() if n.modality == OBLIGATORY}
        for s in old.step_ids():
            if norms[0][s].modality == OBLIGATORY and s not in now:
                changed.setdefault(s, []).append(cell)
                for d in decided:          # credit the decision whose winner now takes effect here
                    w, l = d["prefer"].split(".", 1)[1], d["over"].split(".", 1)[1]
                    if l == s and w in now:
                        by_winner.setdefault((w, l), []).append(cell)
    clause_of = _clause_of(spec)
    for d in decided:
        w, l = d["prefer"].split(".", 1)[1], d["over"].split(".", 1)[1]
        d["no_longer_required_in"] = _count(by_winner.get((w, l), []))
    stepwise = {f"{clause_of[s]}.{s}": _count(cs) for s, cs in changed.items()}
    return {"schema": "contradish.settle/1", "policy": spec.get("id"), "decisions": decided,
            "yielded": stepwise, "before": before["verdict"], "after": after["verdict"],
            "remaining": after["findings"], "spec": spec, "lint": after}


# ── rendering ──────────────────────────────────────────────────────────────────

def render_options(findings: list, target: str = "POLICY", already: Optional[list] = None) -> str:
    todo = [f for f in findings if f.get("settle")]
    if not todo:
        return ""
    L = ["", f"TO SETTLE  {len(todo)} contradiction{'s' * (len(todo) != 1)}, one decision each for whoever owns "
             f"the policy. The text does not say which rule governs where both apply:"]
    picks = []
    for i, f in enumerate(todo, 1):
        o = f["settle"]
        L.append("")
        L.append(f"  {i}. {o['question']}   e.g. {_situation_text(o['situation'])}")
        for opt in o["options"]:
            L.append(f"       --prefer {opt['prefer']:<16} {opt['governs']} governs: {opt['outcome']} in "
                     f"{_howmany(o['where_both_apply'])}")
        if o["suggest"]:
            L.append(f"       suggested: {o['suggest']}. {o['basis'][0].upper() + o['basis'][1:]}.")
        picks.append(o["suggest"] or o["options"][0]["prefer"])
    L.append("")
    L.append("  Decide each, then settle and re-check in one step (choices below are placeholders, not advice):")
    L.append(f"    contradish lint {target} " + " ".join(f"--prefer {p}" for p in list(already or []) + picks)
             + " --write settled.json")
    return "\n".join(L)


def render(r: dict) -> str:
    L = [f"SETTLED  {r['policy']}: {len(r['decisions'])} decision{'s' * (len(r['decisions']) != 1)} applied"]
    for d in r["decisions"]:
        L.append(f"  {d['prefer']} over {d['over']}: {d['over']} is no longer required in "
                 f"{_howmany(d['no_longer_required_in'])}, where {d['prefer']} governs")
    L.append("")
    L.append("The settled policy, linted again from scratch:")
    from contradish.lint import render as lint_render
    L.append(lint_render(r["lint"]))
    return "\n".join(L)
