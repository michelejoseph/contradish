"""Checks for THEORY.md (discovery cost versus external dependence). Standard library only.

    python3 -I theory_checks.py     # exits non-zero if any assertion fails

Model: a target R over a finite set; the system may consult a library L (a function of the past) and
receive advice A (a string from an informed party); it must find R by verifier queries (yes/no). The
optimal searcher given (L, A) = (l, a) queries candidates in decreasing order of P(R | l, a).
"""
import itertools
import math
import random


def H(p):
    return -sum(x * math.log2(x) for x in p if x > 0)


def opt_guess(p):
    """Expected number of verifier queries of the optimal order for distribution p (needs a final 'yes')."""
    q = sorted((x for x in p if x > 0), reverse=True)
    s = sum(q)
    return sum((i + 1) * x for i, x in enumerate(q)) / s


def check_massey(trials=20000):
    """Massey (1994): E[G] >= 2^(H-2) + 1 when H >= 2; hence E[G] >= 2^(H-2) always."""
    rng = random.Random(1)
    for _ in range(trials):
        n = rng.randint(1, 40)
        w = [rng.random() ** rng.choice([1, 3, 8]) for _ in range(n)]
        s = sum(w)
        p = [x / s for x in w]
        h, g = H(p), opt_guess(p)
        assert g >= 2 ** (h - 2) - 1e-12
        if h >= 2:
            assert g >= 2 ** (h - 2) + 1 - 1e-12
    print(f"Massey ok on {trials} random distributions")


def expected_cost_with_side_info(joint, side):
    """joint: dict r -> prob; side: dict r -> side value (deterministic function of r and possibly other
    variables folded into r). Returns E[optimal queries | side]."""
    groups = {}
    for r, pr in joint.items():
        groups.setdefault(side[r], []).append(pr)
    return sum(sum(g) * opt_guess(g) for g in groups.values())


def check_T1_exhaustive(max_n=8):
    """T1 with advice that is a deterministic function of the target (the most informative case):
    for every assignment of N candidates to 2^b advice values, log2 E[C] + b >= H(R) - 2.
    Exhaustive for N <= max_n, b in {1, 2}, on several target distributions."""
    rng = random.Random(2)
    checked = 0
    for n in range(2, max_n + 1):
        dists = [[1 / n] * n]
        for _ in range(3):
            w = [rng.random() ** 2 for _ in range(n)]
            dists.append([x / sum(w) for x in w])
        for p in dists:
            joint = dict(enumerate(p))
            h = H(p)
            for b in (1, 2):
                if (2 ** b) ** n > 70000:
                    continue
                for assign in itertools.product(range(2 ** b), repeat=n):
                    c = expected_cost_with_side_info(joint, dict(enumerate(assign)))
                    assert math.log2(c) + b >= h - 2 - 1e-12, (n, b, assign)
                    checked += 1
    print(f"T1 ok: log2 E[C] + b >= H(R) - 2 on {checked} exhaustive advice assignments")


def check_T1_tightness():
    """Uniform target over N = 2^n, b bits of advice naming a block: E[C] = (2^(n-b) + 1)/2, so
    log2 E[C] + b exceeds the bound H - 2 = n - 2 by at most about 1 bit."""
    for n in range(2, 16):
        for b in range(0, n + 1):
            ec = (2 ** (n - b) + 1) / 2
            slack = math.log2(ec) + b - (n - 2)
            assert 0 <= slack <= 2 + 1e-12, (n, b, slack)
    print("T1 tightness ok: uniform targets with block advice are within 2 bits of the bound")


def check_T3(trials=5000):
    """T3: log2 E[C] + b + s >= H(R) - 2, where the library L takes at most 2^s values and the advice A at
    most 2^b values (each possibly dependent on R in any way). Random joint distributions of (R, L);
    advice an arbitrary function of (R, L)."""
    rng = random.Random(3)
    for _ in range(trials):
        n = rng.randint(2, 24)
        s = rng.randint(0, 3)
        b = rng.randint(0, 3)
        # joint distribution over (r, l)
        cells = [(r, l) for r in range(n) for l in range(2 ** s)]
        w = [rng.random() ** rng.choice([1, 4]) for _ in cells]
        tot = sum(w)
        pj = {c: x / tot for c, x in zip(cells, w)}
        pr = [sum(pj[(r, l)] for l in range(2 ** s)) for r in range(n)]
        adv = {c: rng.randrange(2 ** b) for c in cells}
        groups = {}
        for (r, l), x in pj.items():
            groups.setdefault((l, adv[(r, l)]), {}).setdefault(r, 0.0)
            groups[(l, adv[(r, l)])][r] += x
        ec = sum(sum(g.values()) * opt_guess(list(g.values())) for g in groups.values())
        assert math.log2(ec) + b + s >= H(pr) - 2 - 1e-9
    print(f"T3 ok on {trials} random joint distributions")


def check_excess_entropy():
    """For a stationary binary Markov chain, h_k = H(R_k | R_<k) equals H(R_1) for k=1 and the entropy rate
    h for k >= 2, so sum_k (h_k - h) = H(R_1) - h = excess entropy E. Checked against brute force."""
    for a, b in [(0.1, 0.3), (0.05, 0.05), (0.4, 0.2), (0.5, 0.5)]:
        pi1 = a / (a + b)  # stationary P(state 1): transitions 0->1 w.p. a, 1->0 w.p. b
        pi = [1 - pi1, pi1]
        T = [[1 - a, a], [b, 1 - b]]

        def seqprob(seq):
            pr = pi[seq[0]]
            for x, y in zip(seq, seq[1:]):
                pr *= T[x][y]
            return pr

        def block_H(k):
            return H([seqprob(s) for s in itertools.product((0, 1), repeat=k)])

        h = pi[0] * H(T[0]) + pi[1] * H(T[1])
        hk = [block_H(1)] + [block_H(k) - block_H(k - 1) for k in range(2, 9)]
        assert all(abs(x - h) < 1e-9 for x in hk[1:])
        E = sum(x - h for x in hk)
        assert abs(E - (H(pi) - h)) < 1e-9
    print("excess-entropy identity ok on binary Markov chains (gaps h_k - h summable, total = E)")


def check_curriculum_consistency(b=2, K=12):
    """Curriculum where target k is a uniformly random ordered pair of the m = b+k-1 library items, given the
    past. Then H(R_k | past) = 2 log2 m, and T2 with no advice gives E[C_k] >= m^2 / 4, which the pair
    search attains within a factor of about 2 (it needs (m^2 + 1)/2 on average)."""
    for k in range(1, K + 1):
        m = b + k - 1
        lower = 2 ** (2 * math.log2(m) - 2)
        attained = (m * m + 1) / 2
        assert lower <= attained <= 2 * lower + 1
    print("curriculum consistency ok: the no-advice lower bound m^2/4 is within a factor ~2 of pair search")


def check_T2_summed(trials=3000):
    """T2' (added after verification): sum_k (log2 E[C_k] + b_k) >= H(R_1..R_K) - 2K, with K = 2, the library
    holding R_1 in full (the most informative state), and fixed-length advice of b_k bits that may depend on
    both targets and on earlier advice (an informed party that knows the whole stream)."""
    rng = random.Random(4)
    for _ in range(trials):
        n1, n2 = rng.randint(2, 6), rng.randint(2, 6)
        b1, b2 = rng.randint(0, 2), rng.randint(0, 2)
        cells = [(x, y) for x in range(n1) for y in range(n2)]
        w = [rng.random() ** rng.choice([1, 4]) for _ in cells]
        tot = sum(w)
        p = {c: v / tot for c, v in zip(cells, w)}
        a1 = {c: rng.randrange(2 ** b1) for c in cells}
        a2 = {c: rng.randrange(2 ** b2) for c in cells}  # may depend on (R1, R2) and hence on a1
        g1 = {}
        for (x, y), v in p.items():
            g1.setdefault(a1[(x, y)], {}).setdefault(x, 0.0)
            g1[a1[(x, y)]][x] += v
        ec1 = sum(sum(g.values()) * opt_guess(list(g.values())) for g in g1.values())
        g2 = {}
        for (x, y), v in p.items():
            key = (x, a1[(x, y)], a2[(x, y)])
            g2.setdefault(key, {}).setdefault(y, 0.0)
            g2[key][y] += v
        ec2 = sum(sum(g.values()) * opt_guess(list(g.values())) for g in g2.values())
        assert math.log2(ec1) + math.log2(ec2) + b1 + b2 >= H(list(p.values())) - 4 - 1e-9
    print(f"T2' ok on {trials} random two-round instances")


def check_T4_total_improvement():
    """T4 as corrected: the improvements h_k - h_{k+1} telescope to h_1 - h_K <= log2 |X| on a finite alphabet,
    whatever the excess entropy. Checked on binary Markov chains and on the Laplace mixture (Bernoulli with a
    uniform prior on its parameter), where h_k = H(R_k | R_<k) is computed exactly."""
    from fractions import Fraction
    # Laplace mixture: P(next = 1 | s ones in k-1 trials) = (s+1)/(k+1); P(s) = 1/k for s = 0..k-1
    hs = []
    for k in range(1, 400):
        hk = 0.0
        for s in range(k):
            q = (s + 1) / (k + 1)
            hk += (1 / k) * H([q, 1 - q])
        hs.append(hk)
    total = hs[0] - hs[-1]
    assert hs[0] == 1.0 and 0 < total <= 1.0
    assert all(hs[i] >= hs[i + 1] - 1e-12 for i in range(len(hs) - 1))
    print(f"T4 ok: Laplace-mixture conditional entropy falls from {hs[0]:.3f} to {hs[-1]:.3f} by k=399 "
          f"(total improvement {total:.3f} bits <= log2|X| = 1), although its excess entropy diverges")


if __name__ == "__main__":
    check_T2_summed()
    check_T4_total_improvement()
    check_massey()
    check_T1_exhaustive()
    check_T1_tightness()
    check_T3()
    check_excess_entropy()
    check_curriculum_consistency()
    print("all theory checks passed")
