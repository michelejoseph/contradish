"""Independent checks of MATH.md P1, P3, P4. Written without reading or importing math_checks.py's logic.
Run: python3 -I verify_math.py"""
import itertools
import random
from fractions import Fraction as F

out = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.append(s)


# ---------------- P1 ----------------
def p1_exhaustive(maxn=7):
    """Model the search as a decision tree: at each node the strategy queries a candidate (possibly one
    already queried, or adaptively chosen). Enumerate all deterministic adaptive strategies for small N
    by brute force over decision trees (on the 'all no so far' path, which is the only path that continues)."""
    for n in range(1, maxn + 1):
        # non-redundant strategies: permutations
        vals = set()
        for perm in itertools.permutations(range(n)):
            vals.add(sum(F(perm.index(t) + 1, n) for t in range(n)))
        assert vals == {F(n + 1, 2)}, (n, vals)
    say(f"P1(a) every non-redundant order has expected cost (N+1)/2, N<=7: OK")
    # redundant strategies (re-query) cost strictly more; enumerate sequences of length <= n+1 over n
    # candidates that cover all candidates, for n<=4
    for n in range(1, 5):
        best = None
        for L in range(n, n + 2):
            for seq in itertools.product(range(n), repeat=L):
                if set(seq) != set(range(n)):
                    continue
                e = sum(F(seq.index(t) + 1, n) for t in range(n))
                best = e if best is None else min(best, e)
                assert e >= F(n + 1, 2)
        assert best == F(n + 1, 2)
    say("P1(b) redundant (re-querying) strategies never beat (N+1)/2 but can cost more (statement 'has' should be 'at least'): OK")
    # Identification without the final confirming query: if the solver may stop when only one candidate is
    # left, expected cost is (N+1)/2 - 1/N.
    for n in range(2, 8):
        e = sum(F(min(i + 1, n - 1), n) for i in range(n))
        assert e == F(n + 1, 2) - F(1, n)
    say("P1(c) if the final candidate need not be queried (identification, not verification), cost is (N+1)/2 - 1/N")
    # Randomized: mixtures of permutations; check a random mixture
    rng = random.Random(7)
    for _ in range(100):
        n = rng.randint(2, 6)
        perms = list(itertools.permutations(range(n)))
        w = [rng.random() for _ in perms]
        tot = sum(w)
        e = sum(wi / tot * sum((p.index(t) + 1) / n for t in range(n)) for wi, p in zip(w, perms))
        assert abs(e - (n + 1) / 2) < 1e-9
    say("P1(d) randomized mixtures independent of target: (N+1)/2: OK")


def p1_consequence_counterexample():
    """The 'Consequence' says statistical dependence between acquired state and later targets is NECESSARY
    for (R1). Counterexample: targets i.i.d. from a FIXED non-uniform p. L_0 = an order fixed in advance (worst
    case: increasing probability). L_1 = order by empirical frequency of the first m targets. L_1 is a function
    of past targets only, hence independent of target m+1 (i.i.d., p fixed). Yet E[cost | L_1] < E[cost | L_0]."""
    p = [F(1, 2), F(1, 4), F(1, 8), F(1, 8)]
    n = len(p)
    L0 = sorted(range(n), key=lambda c: p[c])  # worst order
    cost = lambda order: sum(p[t] * (order.index(t) + 1) for t in range(n))
    c0 = cost(L0)
    # exact expectation of cost under the empirical-frequency order after m=3 i.i.d. observations,
    # ties broken by L0's order reversed (any fixed rule)
    m = 3
    exp_c1 = F(0)
    for hist in itertools.product(range(n), repeat=m):
        ph = F(1)
        for h in hist:
            ph *= p[h]
        counts = [hist.count(c) for c in range(n)]
        order = sorted(range(n), key=lambda c: (-counts[c], c))
        exp_c1 += ph * cost(order)  # next target independent of hist
    say(f"P1-consequence counterexample: E[cost|L0]={c0} ({float(c0):.4f}), E[cost|L1 learned from history]={exp_c1} ({float(exp_c1):.4f}); "
        f"L1 independent of next target, yet cheaper -> 'dependence is necessary' is false as stated")
    assert exp_c1 < c0


# ---------------- P3 ----------------
def p3(b=2, K=12):
    rows = []
    lib_total = b
    cum_ad = cum_fz_code = cum_fz_true_best = cum_fz_true_worst = 0
    first_pos = {}
    for k in range(1, K + 1):
        n = 2 ** k
        m = b + k - 1
        ad = m * m * n + lib_total
        lib_total += n
        shorter_count = sum(b ** l for l in range(1, n))
        fz_code = (shorter_count + 1) * n  # math_checks.py's 'best case'
        shorter_ver = sum(l * b ** l for l in range(1, n))  # each shorter candidate verified at its own length
        fz_true_best = shorter_ver + n  # target is first at its length (true here: w_k = a^(2^k))
        fz_true_worst = shorter_ver + b ** n * n
        cum_ad += ad
        cum_fz_code += fz_code
        cum_fz_true_best += fz_true_best
        cum_fz_true_worst += fz_true_worst
        rows.append((k, m, ad, fz_code, fz_true_best, fz_true_worst,
                     cum_fz_code - cum_ad, cum_fz_true_best - cum_ad, cum_fz_true_worst - cum_ad))
    for name, idx in (("code(overcount)", 6), ("true best (valid lower bound)", 7), ("true worst", 8)):
        fp = next(r[0] for r in rows if r[idx] > 0)
        assert all(r[idx] > 0 for r in rows if r[0] >= fp)
        first_pos[name] = fp
    say("P3 rows k, m, adaptive, frozen_code, frozen_true_best, frozen_true_worst, cumNS_code, cumNS_best, cumNS_worst")
    for r in rows[:5]:
        say("   ", r)
    say("P3 first level with positive cumulative net saving:", first_pos)
    # adaptive marginal rises
    assert all(rows[i][2] < rows[i + 1][2] for i in range(K - 1))
    # ratio adaptive/frozen_true_best falls from k=2 on and -> 0
    rat = [F(r[2], r[4]) for r in rows]
    say("P3 adaptive/frozen_true_best ratios k=1..6:", [float(x) for x in rat[:6]])
    assert all(rat[i] > rat[i + 1] for i in range(1, K - 1))
    # closed form check for the true best
    for k in range(1, K + 1):
        n = 2 ** k
        assert rows[k - 1][4] == (n - 2) * 2 ** n + 2 + n if b == 2 else True
    say("P3 closed form (b=2): frozen_true_best = (n-2)2^n + 2 + n: OK")
    return rows


# ---------------- P4 ----------------
def p4(trials=20000):
    rng = random.Random(2026)
    for _ in range(trials):
        C0 = F(rng.randint(1, 500), rng.randint(1, 7))
        K = rng.randint(1, 80)
        # arbitrary non-increasing sequence with some exact ties and some exact boundary cases
        pts = sorted((F(rng.randint(0, 997)) * C0 / 997 for _ in range(K)), reverse=True)
        c = [C0] + pts
        H = rng.randint(1, 300)
        a = F(rng.randint(1, 4000), rng.randint(1, 9))
        ak = [a + F(rng.randint(0, 50)) for _ in range(K)]
        d = [c[i - 1] - c[i] for i in range(1, K + 1)]
        n1 = sum(1 for x in d if H * x > a)
        assert n1 <= C0 * H / a
        assert (n1 == 0) or n1 < C0 * H / a  # strict when nonempty
        net = sum(H * x - y for x, y in zip(d, ak))
        assert net <= H * C0 - sum(ak)  # sharper than H*C0
        delta = F(rng.randint(1, 100), rng.randint(1, 10))
        n3 = sum(1 for x in d if x >= delta)
        assert n3 <= C0 / delta
    say(f"P4 (1)(2)(3) hold on {trials} random monotone instances (also sharper (2): net <= H*C0 - sum a_k)")
    # Tightness attempt for (1): equal cuts just above a/H
    C0, H, a = F(100), 10, F(7)
    step = a / H + F(1, 1000)
    m = int(C0 / step)
    d = [step] * m
    say(f"P4 (1) near-tight example: {m} worthwhile acquisitions vs bound {float(C0 * H / a):.2f}")
    # Counterexample without monotonicity: oscillating costs
    K = 400
    c = [C0] + [F(0) if i % 2 == 0 else C0 for i in range(K)]
    d = [c[i - 1] - c[i] for i in range(1, K + 1)]
    n1 = sum(1 for x in d if H * x > a)
    n3 = sum(1 for x in d if x >= C0)
    net = sum(H * x - a for x in d)
    say(f"P4 without monotonicity (costs C0,0,C0,0,...; K={K}): #{{H*Delta>a}}={n1} > bound {float(C0 * H / a):.1f}; "
        f"#{{Delta>=C0}}={n3} > C0/delta=1; total net={float(net)} <= H*C0={float(H * C0)} (part 2 survives)")
    assert n1 > C0 * H / a and n3 > 1 and net <= H * C0
    # (3) is independent of H and a: per-problem savings still diminish with H unbounded or a=0
    say("P4 note: (3) does not involve H or a, so removing the finite horizon or a>0 does NOT remove the "
        "per-problem diminishing returns of (3); only (1) becomes vacuous")
    # 'diminishing' is not monotone: a late large saving is allowed
    c = [F(100), F(99), F(98), F(97), F(10)]
    d = [c[i - 1] - c[i] for i in range(1, len(c))]
    say(f"P4 note: savings need not decrease in k, e.g. Delta={[int(x) for x in d]}; P4 gives summability, not monotone decline")


if __name__ == "__main__":
    p1_exhaustive()
    p1_consequence_counterexample()
    p3()
    p4()
    open("verify_math_output.txt", "w").write("\n".join(out) + "\n")
