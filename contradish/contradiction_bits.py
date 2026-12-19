"""Contradiction in bits: why a reader without the record is held to chance on twins. (docs/CONTRADICTION_BITS.md)

Twin tasks have identical text and opposite right answers, because who had the right to decide differs and the text
does not say. Cast as a measurement problem there are three relations: the reader's answer T must equal the right
answer in deployment 1 (Y1), must equal it in deployment 2 (Y2), and Y1 differs from Y2. No single account satisfies
all three; it is the odd cycle of "A Mathematical Theory of Contradiction" (Zenodo 17203336, contrakit), whose measure
K(P) = -log2 alpha*(P) prices that impossibility in bits.

    contradish theory contradiction            the table below, recomputed with contrakit if it is installed

What it shows, exactly:
  - a text-only reader that is right on both twins faces K = 0.5 log2(3/2) = 0.2925 bits per pair, the odd cycle's
    value; by that paper's operational laws, every such decision costs at least that much extra in compression and
    twice that in predictive regret;
  - the only accuracy on twins that carries no contradiction is exactly one half, which is the 0.5-per-pair ceiling
    measured for text-only readers (docs/TWIN.md): the ceiling is not a weakness of the models, it is the unique
    contradiction-free point;
  - give the reader the record's bit, so its answer may differ between the deployments, and K = 0: the contradiction
    was never in the world, only in the missing variable. Authority is the variable whose absence turns legitimate
    differences into contradictions.

The classical (frame-independent) bound behind it needs no solver: over every deterministic assignment, at most two of
the three relations hold, so P(T=Y1) + P(T=Y2) + P(Y1!=Y2) <= 2 for any account without the record. `classical_bound`
checks it by enumeration. Standard library only; contrakit is used only to recompute K when present.
"""
from __future__ import annotations

import itertools
import math
from typing import Optional

ODD_CYCLE_K = 0.5 * math.log2(1.5)
# K for a text-only reader with accuracy a on each twin (uniform marginals, twins always opposite), computed with
# contrakit 0.0.3 on 2026-12-18; recompute() reproduces it.
TABLE = {0.5: 0.0, 0.55: 0.0017, 0.6: 0.0067, 0.7: 0.0257, 0.8: 0.0585, 0.9: 0.1131, 1.0: 0.2925}


def classical_bound() -> int:
    """The most of the three relations any deterministic account without the record satisfies at once."""
    best = 0
    for t, y1, y2 in itertools.product((0, 1), repeat=3):
        best = max(best, (t == y1) + (t == y2) + (y1 != y2))
    return best


def with_record_bound() -> int:
    """With the record, the reader's answer may differ by deployment (T1, T2): all three relations can hold."""
    return max((t1 == y1) + (t2 == y2) + (y1 != y2) for t1, t2, y1, y2 in itertools.product((0, 1), repeat=4))


def recompute(accuracies=tuple(TABLE)) -> Optional[dict]:
    try:
        from contrakit import Behavior, Space
    except ImportError:
        return None

    def corr(eq):
        return {("a", "a"): eq / 2, ("h", "h"): eq / 2, ("a", "h"): (1 - eq) / 2, ("h", "a"): (1 - eq) / 2}
    sp = Space.create(T=["a", "h"], Y1=["a", "h"], Y2=["a", "h"])
    out = {a: round(Behavior.from_contexts(sp, {("T", "Y1"): corr(a), ("T", "Y2"): corr(a),
                                                ("Y1", "Y2"): corr(0.0)}).K, 4) for a in accuracies}
    sp2 = Space.create(T1=["a", "h"], T2=["a", "h"], Y1=["a", "h"], Y2=["a", "h"])
    out["with_record"] = round(Behavior.from_contexts(sp2, {("T1", "Y1"): corr(1.0), ("T2", "Y2"): corr(1.0),
                                                            ("Y1", "Y2"): corr(0.0)}).K, 6)
    return out


def render(live: Optional[dict] = None) -> str:
    lines = ["Twin tasks as contradiction (bits per pair, for a reader without the record):",
             f"  classical bound: at most {classical_bound()} of the 3 relations hold at once "
             f"(with the record: {with_record_bound()} of 3)"]
    for a, k in TABLE.items():
        got = f"  (recomputed {live[a]})" if live and a in live else ""
        lines.append(f"  accuracy {a:.2f} on each twin: K = {k:.4f} bits{got}")
    lines.append(f"  right on both twins: K = 0.5 log2(3/2) = {ODD_CYCLE_K:.4f} bits, the odd cycle")
    lines.append("  with the record's bit: K = 0" + (f" (recomputed {live['with_record']})" if live else ""))
    if live is None:
        lines.append("  (install contrakit to recompute K: pip3 install contrakit)")
    return "\n".join(lines)


def main(argv: list) -> int:
    print(render(recompute()))
    return 0
