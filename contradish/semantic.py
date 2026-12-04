"""
contradish/semantic.py -- a semantic checksum: a fingerprint of what a policy DOES, not of how it is written.
(docs/SEMANTIC_CHECKSUM.md)

A byte checksum changes when a comma moves and cannot tell a reworded policy from a changed one. A semantic
checksum is the same for two policies exactly when they make the same decision in every situation, and different as
soon as one situation is decided differently. So:

    same checksum       a rewrite (renamed steps, reordered clauses, a parameter inlined, x < 30 written x <= 29 for a
                        whole number) changed nothing anyone will experience. That is a proof, not a test.
    different checksum  something changed for someone; contradish's exact diff (symbolic.diff_versions) says where.

How it is computed (exact, no sampling; the decidable fragment of contradish.symbolic):
  1. Decompose the situation space into cells where every step's decision is constant (symbolic.decompose).
  2. In each cell, the behavior is the set of calls the policy requires or permits: tool, modality, and each
     argument as a constant or an exact linear function of the facts. Step names and clause ids are dropped.
  3. Make the partition canonical. For each finite assignment, each numeric fact's elementary intervals are merged
     with their neighbour whenever the behavior is the same for every value of the other facts. The coarsest such
     partition depends only on the behavior, so two equivalent programs reach the same one, whatever roots their
     own comparisons introduced. Whole-number and stepped facts are written as closed ranges of the values they
     can take, so x < 30 and x <= 29 give the same ranges.
  4. Hash the facts' domains, the merged partitions and the behavior table, in canonical JSON, with SHA-256.

A program outside the fragment raises OutsideFragment: no checksum is better than a wrong one.
"""

from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from typing import Optional

from contradish import symbolic as SY
from contradish.policy_program import FORBIDDEN, PolicyProgram

SCHEMA = "contradish.semantic_checksum/1"


def _q(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def _arg(p: PolicyProgram, sid: str, a: str, v):
    """An argument's meaning: a constant, or a linear function of the facts; with any rounding coarser than cents."""
    _, _, s = p.step(sid)
    e = (s.get("args") or {}).get(a)
    rnd = None
    if isinstance(e, list) and e and e[0] == "round":
        places = int(e[2]) if len(e) > 2 else 0
        if places < 2:
            rnd = places                             # outputs are rounded to cents anyway; coarser is behavior
    if isinstance(v, SY.Lin):
        val = {"lin": {f: _q(c) for f, c in v.coef}, "const": _q(v.const)}
    elif isinstance(v, bool) or v is None or isinstance(v, str):
        val = v
    else:
        val = {"const": _q(Fraction(str(v)))}
    return [val, rnd] if rnd is not None else val


def _behavior(p: PolicyProgram, norms: dict) -> str:
    calls = []
    for sid, n in norms.items():
        if n.modality == FORBIDDEN:
            continue
        calls.append([n.modality, n.tool, sorted([a, _arg(p, sid, a, v)] for a, v in n.args.items())])
    return json.dumps(sorted(calls, key=lambda c: json.dumps(c, sort_keys=True)), sort_keys=True)


def _range(iv: "SY.Interval"):
    """The values an elementary interval holds, canonically: a closed lattice range, or a continuous interval."""
    if iv.step is not None:
        if iv.point:
            return ("d", iv.lo, iv.lo)
        k0 = math.floor(iv.lo / iv.step) + 1
        k1 = math.ceil(iv.hi / iv.step) - 1
        return ("d", iv.step * k0, iv.step * k1)
    if iv.point:
        return ("c", iv.lo, True, iv.lo, True)
    return ("c", iv.lo, False, iv.hi, False)


def _join(a, b):
    if a[0] == "d":
        return ("d", a[1], b[2])
    return ("c", a[1], a[2], b[3], b[4])


def _range_json(r):
    if r[0] == "d":
        return [_q(r[1]), _q(r[2])]
    return [("[" if r[2] else "(") + _q(r[1]), _q(r[3]) + ("]" if r[4] else ")")]


def canonical(policy) -> dict:
    """The canonical description of what a policy does. policy: a spec dict or a PolicyProgram."""
    p = policy if isinstance(policy, PolicyProgram) else PolicyProgram(policy)
    sig = SY.fact_signature(p)
    numeric = [f for f in sorted(sig) if sig[f][0] in ("int", "number")]
    cells = SY.decompose([p])
    groups = {}
    for cell, norms in cells:
        key = json.dumps(cell.finite, sort_keys=True)
        groups.setdefault(key, []).append((cell, _behavior(p, norms[0])))
    blocks = []
    for key in sorted(groups):
        rows = groups[key]
        axes = {f: sorted({(c.box[f].lo, not c.box[f].point, c.box[f].hi) for c, _ in rows}) for f in numeric}
        ivs = {f: {} for f in numeric}
        for c, _ in rows:
            for f in numeric:
                ivs[f][(c.box[f].lo, not c.box[f].point, c.box[f].hi)] = c.box[f]
        table = {tuple((c.box[f].lo, not c.box[f].point, c.box[f].hi) for f in numeric): b for c, b in rows}
        # merged partition per numeric fact: indices of the fine intervals in each group
        parts = {f: [[i] for i in range(len(axes[f]))] for f in numeric}
        for d, f in enumerate(numeric):
            def slice_of(i, d=d, f=f):
                return sorted((k[:d] + k[d + 1:], b) for k, b in table.items() if k[d] == axes[f][i])
            merged = [[0]]
            prev = slice_of(0)
            for i in range(1, len(axes[f])):
                cur = slice_of(i)
                if cur == prev:
                    merged[-1].append(i)
                else:
                    merged.append([i])
                prev = cur
            parts[f] = merged
        ranges = {}
        for f in numeric:
            rs = []
            for grp in parts[f]:
                r = _range(ivs[f][axes[f][grp[0]]])
                for i in grp[1:]:
                    r = _join(r, _range(ivs[f][axes[f][i]]))
                rs.append(r)
            ranges[f] = rs
        index = {f: {axes[f][i]: g for g, grp in enumerate(parts[f]) for i in grp} for f in numeric}
        coarse = {}
        for k, b in table.items():
            ck = tuple(index[f][k[d]] for d, f in enumerate(numeric))
            coarse.setdefault(ck, b)
        blocks.append({"finite": json.loads(key),
                       "ranges": {f: [_range_json(r) for r in ranges[f]] for f in numeric},
                       "table": [[list(k), json.loads(coarse[k])] for k in sorted(coarse)]})
    facts = {f: [t[0]] + [(_q(x) if isinstance(x, (int, float, Fraction)) and not isinstance(x, bool) else
                           (list(x) if isinstance(x, tuple) else x)) for x in t[1:]] for f, t in sorted(sig.items())}
    return {"schema": SCHEMA, "facts": facts, "blocks": blocks}


def checksum(policy) -> str:
    c = canonical(policy)
    return "sem:" + hashlib.sha256(json.dumps(c, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def same(a, b) -> dict:
    """Do two policies decide every situation the same way? With the exact diff when they do not (same steps)."""
    ca, cb = checksum(a), checksum(b)
    out = {"same": ca == cb, "a": ca, "b": cb}
    if ca != cb:
        pa = a if isinstance(a, PolicyProgram) else PolicyProgram(a)
        pb = b if isinstance(b, PolicyProgram) else PolicyProgram(b)
        try:
            summ = SY.diff_versions(pa, pb).summary()
            out["changes"] = {k: summ["per_step"][k] for k in summ["steps_that_change"]}
        except Exception as e:                   # e.g. renamed steps: the checksum still decides sameness
            out["changes"] = None
            out["note"] = f"no per-step diff ({type(e).__name__}); the checksums differ"
    return out


def after_edits(policy: dict, edits: list) -> str:
    """The checksum of a policy once these edits are applied (for the state engine's permitted rules)."""
    from contradish.policy_program import Edit
    p = PolicyProgram(policy)
    return checksum(p.apply([Edit.from_dict(e) for e in edits]) if edits else p)
