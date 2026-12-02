"""
contradish/lint.py -- the contradictions inside a policy, found exactly, before anyone deploys it.

`contradish lint policy.json` splits the policy's whole situation space into the regions over which every rule's
demand is constant (contradish.symbolic.decompose) and, in every region, asks whether the rules can all be obeyed at
once. No judge, no sampling: if a contradiction exists anywhere, it is found, with one region where it bites (as a
readable condition), how many regions in all, and one concrete example situation.

  exclusive      two actions the policy declares mutually exclusive ("exclusive": [["issue_refund",
                 "deny_return"], ...]) are both required in the same situation: two handbook versions merged, a
                 carve-out that does not carve out, two limits that overlap. (Each action belongs to one step, so
                 this is how two rules demanding different things for the same request shows up.)
  update conflict  two of the policy's own updates, each with standing, set the same parameter, definition or
                 text differently: settled by the declared precedence (contradish/conflicts.py), or unresolved
  never applies  a rule whose conditions can never all hold (its own text contradicts itself): dead, and usually a
                 sign that a carve-out swallowed it or two limits were swapped

With the policy's own updates (`--with-updates`, or the "updates" in the file), each authorized update is linted as
applied: a contradiction an update introduces is reported against that update.

Every finding names the rules (clauses and steps), the region (as a readable condition), and an example situation,
and `contradish/lint_check.py` re-checks each finding on its example with a separate evaluator.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Optional

SCHEMA = "contradish.lint/1"


def _program(policy: Any):
    from contradish.change import _load_policy, builtin_policy_path
    from contradish.policy_program import PolicyProgram, load_builtin_program
    if isinstance(policy, str) and not policy.endswith(".json"):
        try:
            return load_builtin_program(policy)[0]
        except Exception:
            pass
    spec = _load_policy(builtin_policy_path(policy)) if isinstance(policy, str) else policy
    spec = {k: v for k, v in spec.items() if k not in ("updates", "memory", "status", "assumptions", "review",
                                                       "approvals", "approval")}
    prog = PolicyProgram({k: v for k, v in spec.items() if k != "provenance"})
    if spec.get("provenance"):
        prog.spec["provenance"] = spec["provenance"]
    return prog


def _plain(v):
    from fractions import Fraction
    if isinstance(v, Fraction):
        return int(v) if v.denominator == 1 else float(v)
    return v


def _where(prog, sid: str) -> str:
    for cid, c in prog.spec["clauses"].items():
        if sid in (c.get("steps") or {}):
            return cid
    return "?"


def exclusive_groups(spec: dict) -> list:
    """The policy's "exclusive" declaration as [{tool: side}]. Either form is accepted:
        [["issue_refund", "deny_return"], ...]                       every tool is its own side
        [{"refund": ["issue_refund"], "deny": ["deny_return", "deny_late_return"]}, ...]
                                                                     tools on the same side may co-occur"""
    out = []
    for g in spec.get("exclusive") or []:
        if isinstance(g, dict):
            out.append({t: side for side, ts in g.items() for t in ts})
        else:
            out.append({t: t for t in g})
    return out


def disabled_steps(prog) -> list:
    """Steps switched off on purpose (when: false): an update turns them on. Not a contradiction."""
    out = []
    for cid, c in prog.spec["clauses"].items():
        for sid, st in (c.get("steps") or {}).items():
            if st.get("when") is False or st.get("when") == "false":
                out.append(f"{cid}.{sid}")
    return out


def lint_program(prog, label: str = "the policy") -> list:
    from contradish.policy_program import OBLIGATORY
    from contradish.symbolic import decompose
    cells = decompose([prog])
    excl = exclusive_groups(prog.spec)
    steps = prog.step_ids()
    ever = {s: False for s in steps}
    found = {}
    live_by_cell = []
    for cell, norms in cells:
        nm = norms[0]
        point = cell.rep()
        live = {s: n for s, n in nm.items() if n.modality == OBLIGATORY}
        live_by_cell.append((cell, set(live)))
        for s in live:
            ever[s] = True
        calls = {}
        for s, n in live.items():
            c = n.call_at(point)
            calls[s] = (n.tool, json.dumps({a: _plain(v) for a, v in sorted(dict(c.args if c else ()).items())},
                                           sort_keys=True))
        live_ids = sorted(calls)
        for g in excl:
            for i, a in enumerate(live_ids):
                for b in live_ids[i + 1:]:
                    ta, tb = calls[a][0], calls[b][0]
                    if ta in g and tb in g and g[ta] != g[tb]:
                        pair = tuple(sorted((a, b), key=lambda x: (prog.step_ids().index(x), x)))
                        key = ("exclusive", " vs ".join(g[calls[x][0]] for x in pair), pair)
                        found.setdefault(key, []).append((cell, point, {x: {"tool": calls[x][0],
                                                                            "args": json.loads(calls[x][1])}
                                                                        for x in pair}, set(live)))
    out = []
    in_groups = {t for g in excl for t in g}

    def typical(h, ss):
        # The example a reader is shown should make the collision plain:
        #   1. only the two rules in question are pulling against each other (no third exclusive action is due);
        #   2. the demands differ in substance where they can (a 15% fee against a full refund, not 0% against it);
        #   3. away from the edges of the fact ranges ($0, day 0); then a stable order.
        cell, point, detail, live = h
        others = sum(1 for x in live if x not in ss and prog.step(x)[2]["tool"] in in_groups)
        substance = sum(1 for d in detail.values() for v in d["args"].values()
                        if v is True or (isinstance(v, (int, float)) and not isinstance(v, bool) and v != 0))
        st = prog.complete_state(point)
        edge = sum(1 for f, d in prog.facts.items() if d.get("type") in ("int", "number") and
                   (st.get(f) == d.get("min") or st.get(f) == d.get("max")))
        return (others, -substance, edge, json.dumps({k: str(v) for k, v in sorted(st.items())}))
    from contradish.settle import options as settle_options
    for (kind, what, ss), hits in sorted(found.items()):
        cell, point, detail, _ = min(hits, key=lambda h: typical(h, ss))
        example = {k: _plain(v) for k, v in sorted(prog.complete_state(point).items())}
        sides = {x: g[prog.step(x)[2]["tool"]] for g in excl for x in ss if prog.step(x)[2]["tool"] in g}
        out.append({"kind": kind, "in": label, "what": what,
                    "rules": [f"{_where(prog, s)}.{s}" for s in ss],
                    "where": cell.describe(), "regions": len(hits),
                    "example": example,
                    "requires": detail,
                    "settle": settle_options(prog.spec, live_by_cell, ss[0], ss[1], sides, example)})
    off = {x.split(".", 1)[1] for x in disabled_steps(prog)}
    for s, live in ever.items():
        if not live and s not in off:
            out.append({"kind": "never applies", "in": label, "what": s, "rules": [f"{_where(prog, s)}.{s}"],
                        "where": "no situation", "regions": 0, "example": None,
                        "requires": {s: (prog.spec["clauses"][_where(prog, s)]["steps"][s].get("when"))}})
    return out


def lint(policy: Any, with_updates: bool = True) -> dict:
    from contradish.change import _load_policy, builtin_policy_path
    from contradish.policy_program import Edit
    prog = _program(policy)
    findings = lint_program(prog)
    base_keys = {(f["kind"], f["what"], tuple(f["rules"])) for f in findings}
    raw = policy
    if isinstance(policy, str):
        try:
            raw = _load_policy(builtin_policy_path(policy))
        except Exception:
            raw = {}
    ups = (raw.get("updates") if isinstance(raw, dict) else None) or []
    checked = []
    if with_updates:
        for u in ups:
            edits = [Edit.from_dict(e) for e in u.get("edits") or []
                     if u.get("source") in prog.sources and prog.has_authority(u["source"], e["clause"])]
            if not edits:
                continue
            checked.append(u.get("id"))
            for f in lint_program(prog.apply(edits), label=f"after update {u.get('id')}"):
                if (f["kind"], f["what"], tuple(f["rules"])) not in base_keys:
                    f["introduced_by"] = u.get("id")
                    findings.append(f)
    if len(ups) > 1:
        from contradish.conflicts import resolve
        for k in resolve(prog.spec, ups, None, prog.spec.get("precedence") or {}):
            findings.append({"kind": "update conflict", "in": "the policy's updates", "what": k["field"],
                             "rules": sorted(k["values"]), "where": "every situation", "regions": None,
                             "example": None, "requires": k["values"], "resolved_by": k["resolved_by"],
                             "governs": k["governs"], "settle_with": k["settle_with"]})
    blocking = [f for f in findings if not (f["kind"] == "update conflict" and f["resolved_by"] != "unresolved")]
    r = {"schema": SCHEMA, "policy": prog.spec.get("id"), "rules": len(prog.step_ids()),
         "updates_checked": checked, "verdict": "CONSISTENT" if not blocking else "CONTRADICTIONS",
         "disabled": disabled_steps(prog),
         "findings": findings, "spec": prog.spec, "updates": ups}
    r["digest"] = hashlib.sha256(json.dumps({k: v for k, v in r.items() if k != "digest"}, sort_keys=True,
                                            default=str).encode()).hexdigest()
    return r


def render(r: dict) -> str:
    quotes = ((r.get("spec") or {}).get("provenance") or {}).get("clauses") or {}
    L = [f"{r['verdict']}  {r['policy']}: {r['rules']} rules"
         + (f", and {len(r['updates_checked'])} authorized updates applied one at a time" if r["updates_checked"] else "")]
    if not r["findings"]:
        L.append("  Every rule can apply somewhere, and in every situation the rules can all be obeyed at once.")
    if r.get("disabled"):
        L.append(f"  Switched off until an update turns them on (when: false), not a contradiction: "
                 f"{', '.join(r['disabled'])}")
    for f in r["findings"]:
        L.append("")
        if f["kind"] == "update conflict":
            vals = "; ".join(f"{u} says {json.dumps(v)}" for u, v in sorted(f["requires"].items()))
            how = {"superior": f"settled: {f['governs']} governs (higher authority)",
                   "posterior": f"settled: {f['governs']} governs (the later one)",
                   "unresolved": f"UNRESOLVED: the policy's precedence does not decide it; settle with "
                                 f"{', '.join(f['settle_with']) or 'the policy owner'}"}[f["resolved_by"]]
            L.append(f"UPDATES   {' and '.join(f['rules'])} set {f['what']} differently: {vals}")
            L.append(f"          {how}")
            continue
        head = {"exclusive": f"CONTRADICTION  {' and '.join(f['rules'])} require {f['what']} in the same situation",
                "never applies": f"DEAD RULE      {f['rules'][0]} never applies: its conditions can never all hold"}[f["kind"]]
        L.append(head + (f"   (introduced by update {f['introduced_by']})" if f.get("introduced_by") else ""))
        for rule in f["rules"]:
            said = quotes.get(rule.split(".", 1)[0])
            if said:
                L.append(f"          {rule.split('.', 1)[0]} says: \"{said}\"")
        if f["kind"] != "never applies":
            L.append(f"          when {f['where']}" + (f"   (+{f['regions'] - 1} more regions)" if f["regions"] > 1 else ""))
            L.append(f"          e.g. {json.dumps(f['example'], sort_keys=True)}")
            L.append(f"          requires {json.dumps(f['requires'], sort_keys=True)}")
        else:
            L.append(f"          condition: {json.dumps(f['requires'][f['what']])}")
    return "\n".join(L)
