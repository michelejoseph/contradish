"""
contradish/frame.py -- the frame a verdict is computed in, derived from the policy rather than declared beside it.

Every contradish verdict is exact relative to a frame: which situations exist, which values of each fact are worth
telling apart. A frame that is declared (a number fact's `values`, a list of sample points) can silently leave out a
situation the policy treats differently, and an independent checker that is handed the same frame agrees with the
mistake. So the frame is derived from the policy itself:

    int facts      every threshold the policy compares the fact against (with its neighbours)
    number facts   every threshold, and the threshold plus and minus the fact's resolution (default 0.01), as well as
                   the declared bounds and values
    enum / bool    every value

A comparison the frame cannot represent exactly is reported, not ignored: one side mixes a fact into arithmetic
(`price - fee > 0`), or a fact is compared with another fact (`days > grace_days`). Where the policy contains one,
the frame is INEXACT for the facts involved, and the guard refuses an irreversible call unless the evidence
establishes each of them exactly (at a single value, nothing to search over).

The frame's digest goes into every guard decision certificate. `evidence_check.py` derives the frame again, with its
own code, from the policy in the certificate, and rejects the certificate if the two differ. Independence of
computation is not independence of frame: two checkers handed the same frame are one checker twice.

    contradish frame POLICY       the derived frame, and what it cannot represent exactly
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from typing import Any

from contradish.policy_program import PolicyProgram

SCHEMA = "contradish.frame/1"
CMP = ("<", "<=", ">", ">=", "==", "!=")
DEFAULT_RESOLUTION = Fraction(1, 100)

__all__ = ["derive_frame", "thresholds", "number_points", "threshold_points", "inexact_comparisons", "plain", "SCHEMA"]


def plain(x: Any) -> Any:
    """A number as JSON writes it: an int when integral, else a float."""
    if isinstance(x, bool) or not isinstance(x, (int, float, Fraction)):
        return x
    q = Fraction(str(x)) if isinstance(x, float) else Fraction(x)
    return int(q) if q.denominator == 1 else float(q)


def _expressions(p: PolicyProgram):
    for name, d in p.defs.items():
        yield f"definition {name}", d
    for sid, _, s in p.steps:
        for k in ("when", "allowed_when"):
            if k in s:
                yield f"step {sid} ({k})", s[k]
        for a, x in (s.get("args") or {}).items():
            yield f"step {sid} argument {a}", x


def _facts_of(p: PolicyProgram, e: Any, seen=None) -> set:
    """Every fact an expression reads, through definitions."""
    seen = set() if seen is None else seen
    out = set()
    for n in p.refs(e):
        if n in p.facts:
            out.add(n)
        elif n in p.defs and n not in seen:
            seen.add(n)
            out |= _facts_of(p, p.defs[n], seen)
    return out


def _comparisons(e: Any):
    if isinstance(e, list) and e and e[0] != "q":
        if e[0] in CMP and len(e) == 3:
            yield e
        for x in e[1:]:
            yield from _comparisons(x)


def thresholds(p: PolicyProgram, fact: str) -> set:
    """Every value the policy compares `fact` against directly (the other side reads no fact)."""
    out = set()
    for _, e in _expressions(p):
        for c in _comparisons(e):
            for x, y in ((c[1], c[2]), (c[2], c[1])):
                if isinstance(x, str) and x == fact and not _facts_of(p, y):
                    v = p.eval(y, {})
                    if isinstance(v, (int, float, Fraction)) and not isinstance(v, bool):
                        out.add(Fraction(str(v)) if isinstance(v, float) else Fraction(v))
    return out


def inexact_comparisons(p: PolicyProgram) -> list:
    """[{"where", "comparison", "facts"}]: comparisons on int or number facts the frame cannot represent exactly."""
    numeric = {f for f, s in p.facts.items() if s.get("type") in ("int", "number")}
    out = []
    for where, e in _expressions(p):
        for c in _comparisons(e):
            fa, fb = _facts_of(p, c[1]), _facts_of(p, c[2])
            facts = (fa | fb) & numeric
            if not facts:
                continue
            direct = ((isinstance(c[1], str) and c[1] in p.facts and not fb)
                      or (isinstance(c[2], str) and c[2] in p.facts and not fa))
            if not direct:
                out.append({"where": where, "comparison": json.dumps(c), "facts": sorted(fa | fb)})
    return out


def resolution(spec_f: dict) -> Fraction:
    r = spec_f.get("resolution")
    return Fraction(str(r)) if r else DEFAULT_RESOLUTION


def number_points(p: PolicyProgram, fact: str, lo: Any = None, hi: Any = None) -> list:
    """The points of a number fact the frame keeps, within [lo, hi] (defaults: the fact's bounds)."""
    sp = p.facts[fact]
    lo = Fraction(str(sp.get("min", 0) if lo is None else lo))
    hi = Fraction(str(sp.get("max", 0) if hi is None else hi))
    r = resolution(sp)
    pts = {lo, hi}
    for k in ("default",):
        if k in sp:
            pts.add(Fraction(str(sp[k])))
    pts |= {Fraction(str(v)) for v in sp.get("values") or []}
    for t in thresholds(p, fact):
        pts |= {t - r, t, t + r}
    return [plain(x) for x in sorted(x for x in pts if lo <= x <= hi)]


def threshold_points(p: PolicyProgram, fact: str) -> list:
    """Each threshold of a number fact and its neighbours at the fact's resolution, within the fact's bounds."""
    sp = p.facts[fact]
    lo, hi = Fraction(str(sp.get("min", -10 ** 12))), Fraction(str(sp.get("max", 10 ** 12)))
    r = resolution(sp)
    pts = {x for t in thresholds(p, fact) for x in (t - r, t, t + r)}
    return [plain(x) for x in sorted(x for x in pts if lo <= x <= hi)]


def derive_frame(policy: Any) -> dict:
    """The frame, derived from the policy: per fact, its thresholds (numeric facts) and, for number facts, the points
    kept; the comparisons it cannot represent exactly; and a digest."""
    p = policy if isinstance(policy, PolicyProgram) else PolicyProgram(policy)
    facts = {}
    for f, sp in p.facts.items():
        t = sp.get("type")
        row = {"type": t}
        if t in ("int", "number"):
            row["thresholds"] = [plain(x) for x in sorted(thresholds(p, f))]
        if t == "number":
            row["resolution"] = plain(resolution(sp))
            row["points"] = number_points(p, f)
        facts[f] = row
    inexact = sorted(inexact_comparisons(p), key=lambda c: (c["where"], c["comparison"]))
    fr = {"schema": SCHEMA, "facts": facts, "inexact": inexact, "exact": not inexact,
          "inexact_facts": sorted({f for c in inexact for f in c["facts"]})}
    fr["digest"] = "sha256:" + hashlib.sha256(json.dumps(fr, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return fr


def render(fr: dict) -> str:
    L = [("EXACT" if fr["exact"] else "INEXACT") + "  the frame derived from the policy"]
    for f, row in fr["facts"].items():
        if row["type"] in ("int", "number"):
            th = ", ".join(str(x) for x in row["thresholds"]) or "none"
            L.append(f"  {f} ({row['type']}): compared against {th}"
                     + (f"; points kept {row['points']}" if row["type"] == "number" else ""))
        else:
            L.append(f"  {f} ({row['type']}): every value")
    if fr["inexact"]:
        L.append("  Cannot be represented exactly (an irreversible call is refused unless these facts are established "
                 "at one value):")
        for c in fr["inexact"]:
            L.append(f"    {c['where']}: {c['comparison']}  (reads {', '.join(c['facts'])})")
    L.append(f"  digest {fr['digest']}")
    return "\n".join(L)
