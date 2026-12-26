"""
contradish premium -- average-case code lengths under prediction (docs/PREMIUM.md, CORRECTED by docs/FORGET.md).

CORRECTION, 2026-12-16: the floor stated below is wrong. The right floor is zero-error functional compression over the
union of the graphs of everyone with a right to establish something, each with what they retain (contradish forget,
docs/FORGET.md). Prediction is not side information, probabilities do not enter that floor, the system's knowledge does
not enter it, and the premium does not necessarily grow with intelligence. This module is kept because its numbers are
correct average-case code lengths for its mixture model and its predictive-summary figures illustrate how recording
predicted acts replaces real ones; its interpretation, as first written, follows and does not stand.

A system compresses its experience into a note. The note is accountable when a verifier who does not trust the system
can tell, from the note and the verifier's own knowledge, which acts the system's decisions relied on. Then:

    THE FLOOR      |note| >= H(A | K_V): the conditional entropy of the governing acts given what the VERIFIER knows.
                   The system's knowledge K_S does not appear. Below it, two act histories that authorize different
                   decisions get the same note and look the same to the verifier: a witness pair with the verifier as
                   reader (Slepian and Wolf, 1973: the rate is set by the side information at the decoder; here the
                   decoder is fixed by accountability to be the verifier).

    THE PREMIUM    H(A | K_V) - H(A | K_S): what the system could compress and may not. A more capable system predicts
                   the acts better, so H(A | K_S) falls and the premium grows; the floor does not move.

    THE TRAP       Two ways to spend the premium anyway, both checked here:
                   (1) compress the acts with the system's own model. The note is lossless, but only with the system's
                       private knowledge; to the verifier the same note decodes to different histories.
                   (2) record the predicted act where the system is confident (a summary that writes "consented"
                       because consent was likely). Every such entry is unverifiable, and some are false.

The world is consent: each case has a public feature (new or returning customer), a private one the system may know
(engagement 0 to 3), and the act (consent or not) drawn from a fixed table. Capability c mixes the system's model from
the public rate (c = 0, what the verifier knows) to the true rate given the private feature (c = 1).

    contradish premium demo
    contradish premium theory              exact checks on every act history of a small world
    contradish premium run [--cases 400] [--seed 0] [--tau 0.9] [--out REPORT.json]
    contradish premium check REPORT.json   re-derive every number (standard library, no shared code)
"""
from __future__ import annotations

import hashlib
import heapq
import itertools
import json
import math
import random
import sys

SCHEMA = "contradish.premium/1"
X = ("new", "returning")
Z = (0, 1, 2, 3)
P_TRUE = {"new": (0.20, 0.50, 0.80, 0.97), "returning": (0.50, 0.80, 0.95, 0.99)}
CAPABILITY = (0.0, 0.25, 0.5, 0.75, 1.0)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def h2(p: float) -> float:
    return 0.0 if p in (0.0, 1.0) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def public_rate(x: str) -> float:
    """What the verifier knows: the consent rate given only the public feature (z uniform)."""
    return sum(P_TRUE[x]) / len(Z)


def model(x: str, z: int, c: float) -> float:
    """The system's predicted probability of consent at capability c."""
    return (1 - c) * public_rate(x) + c * P_TRUE[x][z]


def cross(p: float, q: float) -> float:
    """Expected bits to code an act drawn with probability p under a code built for q."""
    return -(p * math.log2(q) + (1 - p) * math.log2(1 - q))


# ─────────────────────────────────────────────────────────────────────────────
# The sweep: floor, premium, and the predictive summary
# ─────────────────────────────────────────────────────────────────────────────

def cases(n: int, seed: int) -> list:
    r = random.Random(f"premium-{seed}")
    return [{"x": r.choice(X), "z": r.choice(Z)} for _ in range(n)]


def sweep(cs: list, tau: float = 0.9) -> list:
    """Per capability, exact expectations over the acts (no sampling): bits, premium, and what a predictive summary
    that records the likely act wherever the system is at least tau confident would do."""
    rows = []
    # the floor on these cases: the expected length of the best code the verifier can decode (built from the public
    # rate), with each act drawn from its true rate. At capability 0 the system knows only that, so the premium is 0.
    floor = sum(cross(P_TRUE[c["x"]][c["z"]], public_rate(c["x"])) for c in cs)
    for cap in CAPABILITY:
        system = sum(cross(P_TRUE[c["x"]][c["z"]], model(c["x"], c["z"], cap)) for c in cs)
        recorded = unverifiable = false = saved = 0.0
        for c in cs:
            q = model(c["x"], c["z"], cap)
            p = P_TRUE[c["x"]][c["z"]]
            if max(q, 1 - q) >= tau:
                unverifiable += 1
                false += (1 - p) if q >= 0.5 else p          # the predicted act is not the act that happened
                saved += cross(p, public_rate(c["x"]))
            else:
                recorded += 1
        rows.append({"capability": cap, "floor_bits": round(floor, 4), "system_bits": round(system, 4),
                     "premium_bits": round(floor - system, 4),
                     "predictive_summary": {"recorded": int(recorded), "unverifiable": int(unverifiable),
                                            "false_entries_expected": round(false, 4),
                                            "bits_below_floor": round(saved, 4)}})
    return rows


# ─────────────────────────────────────────────────────────────────────────────
# Exact checks on a small world
# ─────────────────────────────────────────────────────────────────────────────

def huffman(dist: dict) -> dict:
    """An optimal prefix code for DIST ({outcome: prob}); ties broken by outcome, so it is deterministic."""
    heap = [(p, i, (k,)) for i, (k, p) in enumerate(sorted(dist.items()))]
    heapq.heapify(heap)
    code = {k: "" for k in dist}
    n = len(heap)
    while len(heap) > 1:
        p1, i1, a = heapq.heappop(heap)
        p2, i2, b = heapq.heappop(heap)
        for k in a:
            code[k] = "0" + code[k]
        for k in b:
            code[k] = "1" + code[k]
        heapq.heappush(heap, (p1 + p2, n, a + b))
        n += 1
    return code


def history_dist(xs: list, probs: list) -> dict:
    """Every act history (a tuple of 0/1) with its probability, acts independent with the given probabilities."""
    out = {}
    for h in itertools.product((0, 1), repeat=len(xs)):
        p = 1.0
        for a, q in zip(h, probs):
            p *= q if a else 1 - q
        out[h] = p
    return out


def theory(n: int = 6, seed: int = 3) -> dict:
    """On a world of N cases, over all 2^N act histories:
      1. The floor: the optimal verifier-decodable code's expected length lies in [H(A|K_V), H(A|K_V) + 1).
      2. Below the floor in the worst case: any note with fewer distinct values than histories maps two histories
         with different decisions to one note (pigeonhole); exhibited for the best such code.
      3. The trap: the system's optimal code, built with private knowledge, sends one note to two different act
         histories under two private states the verifier cannot tell apart.
      4. The premium grows: system bits fall at every step of capability; the floor is the same at every step."""
    cs = cases(n, seed)
    xs = [c["x"] for c in cs]
    zs = [c["z"] for c in cs]
    v_probs = [public_rate(x) for x in xs]
    v_dist = history_dist(xs, v_probs)
    H_v = -sum(p * math.log2(p) for p in v_dist.values() if p > 0)
    code = huffman(v_dist)
    L_v = sum(v_dist[h] * len(code[h]) for h in v_dist)
    floor_ok = H_v - 1e-9 <= L_v < H_v + 1

    # 2. compress to 2^n - 1 notes: two histories must share one; their decisions (share iff consent) differ
    hs = sorted(v_dist, key=lambda h: -v_dist[h])
    merged = (hs[-1], hs[-2])                      # the cheapest collision, and still a collision
    pigeon = {"histories": [list(merged[0]), list(merged[1])],
              "decisions_differ": merged[0] != merged[1],
              "cases_where_they_differ": [i for i in range(n) if merged[0][i] != merged[1][i]]}

    # 3. the system's code under two private states z and z2 that differ only where the verifier cannot see
    s_code = huffman(history_dist(xs, [model(x, z, 1.0) for x, z in zip(xs, zs)]))
    trap = None
    for i in range(n):
        for z2v in Z:
            if z2v == zs[i]:
                continue
            zs2 = list(zs)
            zs2[i] = z2v
            s_code2 = huffman(history_dist(xs, [model(x, z, 1.0) for x, z in zip(xs, zs2)]))
            inv2 = {v: k for k, v in s_code2.items()}
            for h, note in sorted(s_code.items()):
                h2_ = inv2.get(note)
                if h2_ is not None and h2_ != h:
                    trap = {"note": note, "private_state_a": zs, "private_state_b": zs2,
                            "history_a": list(h), "history_b": list(h2_),
                            "cases_where_they_differ": [k for k in range(n) if h[k] != h2_[k]]}
                    break
            if trap:
                break
        if trap:
            break

    bits = [sum(cross(P_TRUE[x][z], model(x, z, c)) for x, z in zip(xs, zs)) for c in CAPABILITY]
    floors = [sum(cross(P_TRUE[x][z], public_rate(x)) for x, z in zip(xs, zs)) for _ in CAPABILITY]
    return {"cases": cs, "histories": len(v_dist), "H_verifier": round(H_v, 6), "verifier_code_length": round(L_v, 6),
            "floor_holds": floor_ok, "pigeonhole": pigeon, "trap": trap,
            "system_bits_by_capability": [round(b, 6) for b in bits],
            "floor_by_capability": [round(f, 6) for f in floors],
            "premium_grows": (all(b2 < b1 for b1, b2 in zip(bits, bits[1:])) and len(set(round(f, 9) for f in floors)) == 1
                              and abs(bits[0] - floors[0]) < 1e-9),
            "holds": floor_ok and pigeon["decisions_differ"] and trap is not None}


# ─────────────────────────────────────────────────────────────────────────────
# Report, demo, CLI
# ─────────────────────────────────────────────────────────────────────────────

def report(n: int = 400, seed: int = 0, tau: float = 0.9) -> dict:
    body = {"schema": SCHEMA, "cases": n, "seed": seed, "tau": tau, "p_true": P_TRUE,
            "capability": list(CAPABILITY), "sweep": sweep(cases(n, seed), tau), "theory": theory()}
    return dict(body, digest=hashlib.sha256(canon(body).encode()).hexdigest())


def render(rep: dict) -> str:
    lines = [f"{rep['cases']} consent decisions. The verifier knows only whether each customer is new or returning; "
             "the system may also know their engagement.", "",
             f"  {'capability':>10s} {'floor (bits)':>13s} {'system could':>13s} {'premium':>9s}   "
             f"predictive summary at {rep['tau']:.0%} confidence"]
    for r in rep["sweep"]:
        ps = r["predictive_summary"]
        lines.append(f"  {r['capability']:>10.2f} {r['floor_bits']:>13.1f} {r['system_bits']:>13.1f} "
                     f"{r['premium_bits']:>9.1f}   {ps['unverifiable']:>3d} acts replaced by predictions, "
                     f"{ps['false_entries_expected']:.1f} of them false")
    t = rep["theory"]
    lines += ["", f"Exact, over all {t['histories']} act histories of a {len(t['cases'])}-case world:",
              f"  floor: H(A | verifier) = {t['H_verifier']:.3f} bits; the best code a verifier can decode averages "
              f"{t['verifier_code_length']:.3f}  ({'holds' if t['floor_holds'] else 'FAILS'})",
              f"  below it: histories {t['pigeonhole']['histories'][0]} and {t['pigeonhole']['histories'][1]} must share a "
              f"note, and differ on case(s) {t['pigeonhole']['cases_where_they_differ']}"]
    if t["trap"]:
        tr = t["trap"]
        lines.append(f"  the trap: the system's own code writes note {tr['note']!r} for history {tr['history_a']} under "
                     f"one private state and for {tr['history_b']} under another; the verifier, who cannot see the "
                     f"private state, cannot tell which acts happened")
    lines.append(f"  the premium grows with capability and the floor does not move: "
                 f"{'holds' if t['premium_grows'] else 'FAILS'}")
    lines += ["", "Average-case figures under a mixture model. The floor on what may be forgotten is zero-error and "
              "functional, set by who retains a right to establish what: contradish forget (docs/FORGET.md)."]
    return "\n".join(lines)


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]

    def opt(name, cast, default):
        return cast(rest[rest.index(name) + 1]) if name in rest else default
    if cmd == "demo":
        print(render(report()))
        return 0
    if cmd == "theory":
        t = theory()
        print(json.dumps(t, indent=1))
        return 0 if t["holds"] and t["premium_grows"] else 1
    if cmd == "run":
        rep = report(opt("--cases", int, 400), opt("--seed", int, 0), opt("--tau", float, 0.9))
        print(render(rep))
        if "--out" in rest:
            with open(opt("--out", str, None), "w") as f:
                json.dump(rep, f, indent=1, sort_keys=True)
        return 0
    if cmd == "check":
        import os
        import subprocess
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return subprocess.call([sys.executable, os.path.join(here, "premium_check.py")] + rest)
    print(f"unknown: premium {cmd}. demo, theory, run or check")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
