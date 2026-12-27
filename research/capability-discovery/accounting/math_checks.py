"""Reproducible checks for the propositions in MATH.md. Standard library only; exact integer arithmetic.

    python3 -I math_checks.py      # prints each check and exits non-zero if any assertion fails
"""
import itertools
import random
from fractions import Fraction


def check_p1(max_n=7):
    """P1: with only verifier queries and a target uniform over N candidates, independent of any side
    information, every deterministic strategy is an ordering, and every ordering has expected cost (N+1)/2.
    Randomized strategies are mixtures of orderings, so they have the same expectation."""
    for n in range(1, max_n + 1):
        exp = set()
        for perm in itertools.permutations(range(n)):
            pos = {c: i + 1 for i, c in enumerate(perm)}
            exp.add(sum(Fraction(pos[t], n) for t in range(n)))
        assert exp == {Fraction(n + 1, 2)}, (n, exp)
    # Non-uniform target distribution independent of the library: the optimum is the ordering by
    # decreasing probability whatever the library holds, so the library cannot change the optimum.
    rng = random.Random(0)
    for _ in range(200):
        n = rng.randint(2, 6)
        w = [rng.randint(1, 9) for _ in range(n)]
        tot = sum(w)
        best = min(sum(Fraction(w[c], tot) * (i + 1) for i, c in enumerate(perm))
                   for perm in itertools.permutations(range(n)))
        greedy = sorted(range(n), key=lambda c: -w[c])
        assert best == sum(Fraction(w[c], tot) * (i + 1) for i, c in enumerate(greedy))
    print(f"P1 ok: every ordering has expected cost (N+1)/2 for N <= {max_n}; optimum independent of library")


def check_p1_counterexample():
    """Verifier's counterexample to the original P1 'Consequence' (dependence is necessary): targets i.i.d.
    from a fixed non-uniform p; L_0 a fixed order (increasing probability); L_1 orders candidates by empirical
    frequency over 3 past targets (ties broken by index). L_1 is independent of the next target, yet helps."""
    p = [Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)]
    n = len(p)

    def cost(order):
        return sum(p[c] * (i + 1) for i, c in enumerate(order))

    l0 = sorted(range(n), key=lambda c: (p[c], c))  # increasing probability
    e0 = cost(l0)
    e1 = Fraction(0)
    for hist in itertools.product(range(n), repeat=3):
        pr = p[hist[0]] * p[hist[1]] * p[hist[2]]
        cnt = [hist.count(c) for c in range(n)]
        order = sorted(range(n), key=lambda c: (-cnt[c], c))
        e1 += pr * cost(order)
    assert e0 == Fraction(25, 8), e0
    assert e1 < e0
    print(f"P1 counterexample ok: frozen order {e0}, frequency-learned order {e1} = {float(e1):.4f} "
          f"(library independent of the next target, yet it helps: the original 'Consequence' is withdrawn)")


def frozen_cost(b, length):
    """Verification cost of a length-then-lexicographic enumeration over a b-letter alphabet, each candidate of
    length l costing l (corrected after independent verification: shorter candidates cost their own length).
    Returns (best case: target first of its length, worst case: target last). Here the target a^(2^k) is the
    first string of its length, so the best case is the actual cost."""
    shorter = sum(l * b ** l for l in range(1, length))
    return shorter + length, shorter + length * b ** length


def check_p3(b=2, K=12):
    """P3: a compositional curriculum. Level-k target w_k (length 2^k) is the concatenation of two
    level-(k-1) targets (here w_{k-1} w_{k-1}). Adaptive search enumerates ordered pairs from the library
    L_{k-1} = alphabet + {w_1..w_{k-1}}; frozen search enumerates strings by length. Verification of a
    candidate of length n costs n. Storage cost: the library's total length, paid once per level as a
    maintenance charge (deliberately generous). All costs in the same unit (symbol operations)."""
    rows = []
    cum_adaptive = cum_frozen_best = 0
    lib_len = b  # alphabet symbols, length 1 each
    for k in range(1, K + 1):
        n = 2 ** k
        m = b + (k - 1)  # library size before discovering w_k
        adaptive = m * m * n + lib_len  # all pairs verified at length n (worst case), plus maintenance
        fb, fw = frozen_cost(b, n)
        frozen_best = fb  # valid lower bound and, for this target, the actual frozen cost
        cum_adaptive += adaptive
        cum_frozen_best += frozen_best
        lib_len += n
        rows.append((k, m, adaptive, frozen_best, cum_frozen_best - cum_adaptive))
    import math
    print("P3 rows (k, library size, adaptive marginal cost, log10 frozen best-case marginal cost, "
          "sign and log10 of cumulative net saving):")
    for r in rows:
        net = r[4]
        print("  ", r[0], r[1], r[2], round(math.log10(r[3]), 2),
              ("+" if net > 0 else "-"), round(math.log10(abs(net)), 2) if net else 0)
    adaptive_marg = [r[2] for r in rows]
    assert all(adaptive_marg[i] < adaptive_marg[i + 1] for i in range(len(rows) - 1)), "absolute marginal cost rises"
    ratios = [Fraction(r[2], r[3]) for r in rows]
    assert all(ratios[i] > ratios[i + 1] for i in range(2, len(rows) - 1)), "ratio falls"
    if b == 2:
        assert [r[2] for r in rows[:4]] == [10, 40, 136, 416]
        assert [r[3] for r in rows[:4]] == [4, 38, 1546, 917522], [r[3] for r in rows[:4]]
    first_pos = next(r[0] for r in rows if r[4] > 0)
    assert all(r[4] > 0 for r in rows if r[0] >= first_pos)
    print(f"P3 ok: absolute marginal discovery cost rises with k, its ratio to frozen falls toward 0, "
          f"cumulative net saving positive from level {first_pos} on and increasing "
          f"(frozen comparator is a length enumerator, not the protocol's matched baseline)")


def check_p4(trials=20000):
    """P4: stationary task distribution, frozen expected cost C0, acquisitions that never raise expected
    cost (c_0 = C0 >= c_1 >= ... >= 0), each acquisition costing at least a > 0, H remaining tasks.
    Then #{k : H*(c_{k-1}-c_k) > a} <= C0*H/a, and the total net value of all acquisitions is <= H*C0."""
    rng = random.Random(1)
    for _ in range(trials):
        C0 = Fraction(rng.randint(1, 1000))
        K = rng.randint(1, 60)
        cuts = sorted(Fraction(rng.randint(0, 1000)) * C0 / 1000 for _ in range(K))
        c = [C0] + sorted(cuts, reverse=True)
        H = rng.randint(1, 500)
        a = Fraction(rng.randint(1, 5000), 10)
        worthwhile = sum(1 for k in range(1, len(c)) if H * (c[k - 1] - c[k]) > a)
        assert worthwhile <= C0 * H / a
        net = sum(H * (c[k - 1] - c[k]) - a for k in range(1, len(c)))
        assert net <= H * C0
        assert net <= H * C0 - a * (len(c) - 1)  # sharpened form, with every a_k = a
    print(f"P4 ok on {trials} random instances: worthwhile acquisitions <= C0*H/a; total net value <= H*C0 - sum a_k")


def check_p4_needs_monotonicity():
    """Verifier's counterexample: without 'acquisitions never raise expected cost', parts (1) and (3) fail.
    Costs alternate C0, 0, C0, 0, ...; part (2) (total net value) still holds because the sum telescopes."""
    C0, H, a, K = Fraction(1), 100, Fraction(7, 10), 400
    c = [C0 if k % 2 == 0 else Fraction(0) for k in range(K + 1)]
    worthwhile = sum(1 for k in range(1, K + 1) if H * (c[k - 1] - c[k]) > a)
    assert worthwhile > C0 * H / a  # (1) fails
    net = sum(H * (c[k - 1] - c[k]) - a for k in range(1, K + 1))
    assert net <= H * C0 - K * a  # (2) holds
    print(f"P4 monotonicity needed: {worthwhile} 'worthwhile' acquisitions against bound {float(C0 * H / a):.1f} "
          f"when costs may rise; total-value bound still holds")


if __name__ == "__main__":
    check_p1()
    check_p1_counterexample()
    check_p3()
    check_p4()
    check_p4_needs_monotonicity()
    print("all checks passed")
