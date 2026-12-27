"""Exact checks for research/deliberation-capacity/README.md. Standard library only.

    python3 -I research/deliberation-capacity/deliberation_checks.py

Every statement printed PASS was checked exhaustively on the stated finite instances (or, where marked, on random
instances). Nothing here is a model run. Sections:

  A  parity budget law: deterministic trees (exhaustive), expected-cost budgets, direct product (exact DP)
  B  contrast: majority degrades gradually; information content vs inspection cost
  C  composition: EDF demand bound (random check of the classical theorem); shared-evidence gadget (exact DP);
     overload family; decentralized gates
  D  compression: certificate vs decision complexity (exact); verified vs trusted summaries; certificate choice
  E  accessibility / sufficiency / correctness / affordability / verifiability separations
  F  skill maintenance: the original model and three models in which it fails
"""
import itertools
import math
import random
from fractions import Fraction as Fr

OUT, FAIL = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def check(c, label):
    say(("PASS " if c else "FAIL ") + label)
    if not c:
        FAIL.append(label)


# ---------------------------------------------------------------- generic exact machinery on {0,1}^n, uniform prior

def inputs(n):
    return list(itertools.product((0, 1), repeat=n))


def restrict(xs, i, v):
    return [x for x in xs if x[i] == v]


def opt_value(n, xs, budget, stop_value, known=frozenset(), memo=None):
    """Best expected objective of an adaptive deterministic strategy with at most `budget` queries, starting from
    the set xs of inputs consistent with what is known (uniform). stop_value(xs) scores stopping now."""
    if memo is None:
        memo = {}
    key = (tuple(sorted(xs)), budget)
    if key in memo:
        return memo[key]
    best = stop_value(xs)
    if budget > 0:
        for i in range(n):
            if i in known:
                continue
            parts = [restrict(xs, i, v) for v in (0, 1)]
            if any(not p for p in parts):
                continue
            val = sum(Fr(len(p), len(xs)) * opt_value(n, p, budget - 1, stop_value, known | {i}, memo) for p in parts)
            best = max(best, val)
    memo[key] = best
    return best


def acc_stop(f):
    def sv(xs):
        ones = sum(f(x) for x in xs)
        return Fr(max(ones, len(xs) - ones), len(xs))
    return sv


def D(n, f):
    """Deterministic query complexity: least worst-case depth computing f exactly."""
    @__import__("functools").lru_cache(None)
    def rec(xs):
        vals = {f(x) for x in xs}
        if len(vals) == 1:
            return 0
        best = n + 1
        for i in range(n):
            p0 = tuple(x for x in xs if x[i] == 0)
            p1 = tuple(x for x in xs if x[i] == 1)
            if p0 and p1:
                best = min(best, 1 + max(rec(p0), rec(p1)))
        return best
    return rec(tuple(inputs(n)))


def cert_size(n, f, x):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if all(f(y) == f(x) for y in inputs(n) if all(y[i] == x[i] for i in S)):
                return k
    return n


# ---------------------------------------------------------------- A: parity budget law

def parity(x):
    return sum(x) % 2


def all_trees(n, avail):
    """Every deterministic adaptive tree over the variables `avail` (the tree may stop at any node). Yields, for
    each tree, a function from input to (queried set, output); output is the Bayes guess at the leaf."""
    yield ("leaf",)
    for i in sorted(avail):
        rest = avail - {i}
        subs = list(all_trees(n, rest))
        for a in subs:
            for b in subs:
                yield ("q", i, a, b)


def run_tree(t, x, path=()):
    while t[0] == "q":
        _, i, a, b = t
        path = path + (i,)
        t = a if x[i] == 0 else b
    return frozenset(path)


def section_A():
    for n in (2, 3, 4):
        X = inputs(n)
        trees = list(all_trees(n, frozenset(range(n)))) if n <= 3 else None
        if trees is None:   # n = 4: 238,145 trees; check the identity on every one via a recursive count instead
            trees = all_trees(n, frozenset(range(n)))
        cnt = ok_id = ok_cost = ok_short = 0
        for t in trees:
            cnt += 1
            # leaf groups: inputs reaching the same leaf share the queried path and the queried values
            groups = {}
            for x in X:
                q = run_tree(t, x)
                groups.setdefault((q, tuple(x[i] for i in sorted(q))), []).append(x)
            succ = sum(Fr(max(sum(parity(y) for y in g), len(g) - sum(parity(y) for y in g)), len(X))
                       for g in groups.values())
            pfull = Fr(sum(len(g) for (q, _), g in groups.items() if len(q) == n), len(X))
            ecost = Fr(sum(len(q) * len(g) for (q, _), g in groups.items()), len(X))
            depth = max(len(q) for q, _ in groups)
            ok_id += succ == Fr(1, 2) + pfull / 2
            ok_cost += ecost >= n * pfull
            ok_short += depth < n and succ == Fr(1, 2) or depth == n
        check(ok_id == cnt and ok_cost == cnt and ok_short == cnt,
              "A1 n=%d: on all %d deterministic adaptive trees, success = 1/2 + P[all n bits read]/2, "
              "E[cost] >= n P[all read], and every tree of depth < n has success exactly 1/2" % (n, cnt))
    # A2 checked: best success under an expected-cost budget over 2-point mixtures of all n=3 trees
    n = 3
    X = inputs(n)
    pts = set()
    for t in all_trees(n, frozenset(range(n))):
        qs = [run_tree(t, x) for x in X]
        pf = Fr(sum(len(q) == n for q in qs), len(X))
        ec = Fr(sum(len(q) for q in qs), len(X))
        pts.add((ec, Fr(1, 2) + pf / 2))
    pts = sorted(pts)
    okA2 = True
    for B in [Fr(i, 4) for i in range(0, 4 * n + 3)]:
        best = max([v for c, v in pts if c <= B] + [Fr(0)])
        for (c1, v1), (c2, v2) in itertools.product(pts, pts):
            if c1 <= B < c2:
                lam = (c2 - B) / (c2 - c1)
                best = max(best, lam * v1 + (1 - lam) * v2)
        okA2 &= best == Fr(1, 2) + min(B, n) / (2 * n)
    check(okA2, "A2 n=3: best success over 2-point mixtures of all trees, expected-cost budget B=0..3.5 by 1/4, "
          "equals 1/2 + min(B,n)/(2n)")
    say("A2 hence for any randomized strategy with expected cost <= B: success <= 1/2 + min(B,n)/(2n), attained by "
        "reading everything with probability min(B,n)/n (mixture of A1 trees)")
    # direct product, exact DP over adaptive strategies: k disjoint parities of n bits, worst-case budget B
    for k, n in ((2, 2), (3, 2), (2, 3)):
        N = k * n
        X = inputs(N)
        blocks = [list(range(j * n, (j + 1) * n)) for j in range(k)]
        fs = [lambda x, b=b: sum(x[i] for i in b) % 2 for b in blocks]

        def ecorrect(xs):
            return sum(acc_stop(f)(xs) for f in fs)

        def allcorrect(xs):
            p = Fr(1)
            for f in fs:
                p *= acc_stop(f)(xs)
            return p
        for B in range(0, N + 1):
            ec = opt_value(N, X, B, ecorrect)
            ac = opt_value(N, X, B, allcorrect)
            full = min(B // n, k)
            ok = ec == Fr(k, 2) + Fr(full, 2) and ac == Fr(1, 2 ** (k - full))
            if not ok:
                check(False, "A3 k=%d n=%d B=%d: E[correct]=%s P[all]=%s" % (k, n, B, ec, ac))
                break
        else:
            check(True, "A3 k=%d parities of n=%d bits, every worst-case budget B=0..%d: best E[#correct] = k/2 + "
                  "floor(B/n)/2 and best P[all correct] = 2^-(k - floor(B/n)) (exact DP over adaptive strategies)"
                  % (k, n, N))


# ---------------------------------------------------------------- B: contrast

def section_B():
    n = 7
    X = inputs(n)
    maj = lambda x: int(sum(x) > n // 2)  # noqa: E731
    accs = [opt_value(n, X, b, acc_stop(maj)) for b in range(n + 1)]
    pars = [opt_value(n, X, b, acc_stop(parity)) for b in range(n + 1)]
    say("B1 n=7, best accuracy at budget b=0..7:")
    say("     majority: " + " ".join("%.3f" % float(a) for a in accs))
    say("     parity:   " + " ".join("%.3f" % float(a) for a in pars))
    check(all(p == Fr(1, 2) for p in pars[:-1]) and pars[-1] == 1 and accs[3] == Fr(3, 4),
          "B1 parity stays at 1/2 until the last bit; majority reaches 0.75 at b=3")
    say("B2 information content of the parity decision: I(d*; W) = H(d*) = 1 bit; inspection cost D = n. A cost of "
        "information measured by mutual information (rational inattention) charges 1 bit for a decision that costs n "
        "inspections to make independently")


# ---------------------------------------------------------------- C: composition

def edf_feasible(jobs):
    """Preemptive EDF simulation on unit-speed single server; integer release, deadline, cost."""
    t, rem = 0, {i: c for i, (r, d, c) in enumerate(jobs)}
    T = max(d for _, d, _ in jobs)
    while t < T:
        ready = [i for i, (r, d, c) in enumerate(jobs) if r <= t and rem[i] > 0]
        if ready:
            i = min(ready, key=lambda j: jobs[j][1])
            rem[i] -= 1
        t += 1
        if any(rem[i] > 0 and jobs[i][1] <= t for i in rem):
            return False
    return all(v == 0 for v in rem.values())


def demand_ok(jobs):
    pts = sorted({r for r, _, _ in jobs} | {d for _, d, _ in jobs})
    return all(sum(c for r, d, c in jobs if r >= a and d <= b) <= b - a for a in pts for b in pts if b > a)


def section_C():
    rng = random.Random(7)
    agree = indiv_pass_but_infeasible = 0
    for _ in range(5000):
        jobs = []
        for _ in range(rng.randint(1, 5)):
            r = rng.randint(0, 6)
            d = r + rng.randint(1, 5)
            c = rng.randint(1, d - r)       # every job individually affordable: c <= d - r
            jobs.append((r, d, c))
        a, b = edf_feasible(jobs), demand_ok(jobs)
        agree += a == b
        indiv_pass_but_infeasible += not a
    check(agree == 5000, "C1 EDF feasibility = demand-bound condition on 5000 random job sets (Horn/Liu-Layland)")
    say("    of these, %d sets pass every per-job affordability check (c <= d - r) and are infeasible"
        % indiv_pass_but_infeasible)

    # C2 shared, redundant evidence. World z=(b,c) uniform. Items: q1 reveals b AND c, q2 reveals b, q3 reveals c.
    # Decisions: f = b AND c due at t=1, g = b XOR c due at t=2. One query per unit of time.
    Z = [(b, c) for b in (0, 1) for c in (0, 1)]
    items = {"q1": lambda z: z[0] & z[1], "q2": lambda z: z[0], "q3": lambda z: z[1]}
    f = lambda z: z[0] & z[1]  # noqa: E731
    g = lambda z: z[0] ^ z[1]  # noqa: E731

    def acc(fun, zs):
        ones = sum(fun(z) for z in zs)
        return Fr(max(ones, len(zs) - ones), len(zs))

    def det(fun, zs):
        return len({fun(z) for z in zs}) == 1

    def best(zs, t, used, exact):
        """Max expected number correct (or, if exact, whether both can be determined on every path)."""
        score = 0
        if t == 1:
            score = acc(f, zs) if not exact else det(f, zs)
            if exact and not score:
                return False
        if t == 2:
            s = acc(g, zs) if not exact else det(g, zs)
            return s if not exact else bool(s)
        opts = []
        for name, fn in items.items():
            if name in used:
                continue
            parts = [[z for z in zs if fn(z) == v] for v in (0, 1)]
            parts = [p for p in parts if p]
            if exact:
                opts.append(all(best(p, t + 1, used | {name}, True) for p in parts))
            else:
                opts.append(sum(Fr(len(p), len(zs)) * best(p, t + 1, used | {name}, False) for p in parts))
        nxt = (max(opts) if opts else (best(zs, t + 1, used, exact)))
        return (score + nxt) if not exact else nxt
    # D of single decisions and of the pair (worst case, items as queries)
    def Dset(funs):
        @__import__("functools").lru_cache(None)
        def rec(zs, used):
            if all(det(h, zs) for h in funs):
                return 0
            out = 9
            for name, fn in items.items():
                if name in used:
                    continue
                parts = [tuple(z for z in zs if fn(z) == v) for v in (0, 1)]
                parts = [p for p in parts if p]
                out = min(out, 1 + max(rec(p, used | frozenset([name])) for p in parts))
            return out
        return rec(tuple(Z), frozenset())
    df, dg, dfg = Dset((f,)), Dset((g,)), Dset((f, g))
    exact = best(Z, 0, frozenset(), True)
    ev = best(Z, 0, frozenset(), False)
    check(df == 1 and dg == 2 and dfg == 2 and not exact and ev == Fr(7, 4),
          "C2 shared redundant evidence: D(f)=1<=1, D(g)=2<=2, joint D(f,g)=2<=2 (every individual and every prefix "
          "joint-affordable), yet no strategy determines both by their deadlines; best expected number correct = 7/4")

    # C3 overload family: k disjoint parities of n bits, all due at time B with n <= B < kn
    for k, n, B in ((3, 2, 2), (4, 2, 3), (6, 2, 2)):
        frac = Fr(1, 2) + Fr(B // n, 2 * k)
        say("C3 k=%d parities, n=%d, shared budget B=%d (each affordable alone): best expected fraction correct = %s"
            % (k, n, B, frac))
    say("    (the A3 formula; A3 checks it exactly for k<=3; it tends to 1/2 as k grows with B fixed)")

    # C4 decentralized gates: agents admit on local state only; adversarial interleaving reaches sum of local caps
    for caps, B in (((3, 3), 5), ((2, 3), 5), ((2, 2, 2), 5)):
        worst = sum(caps)
        say("C4 local caps %s, budget %d: worst interleaving admits %d -> %s" % (caps, B, worst,
                                                                              "safe" if worst <= B else "UNSAFE"))
    # C4 'only if' needs reachable caps: indivisible jobs of size 2, caps (3,3), budget 4
    reach = [max(m for m in range(0, c + 1) if m % 2 == 0) for c in (3, 3)]
    check(sum(reach) <= 4 < 3 + 3, "C4 caps (3,3) with indivisible size-2 jobs: reachable loads %s sum to %d <= budget 4 "
          "although caps sum to 6; the condition is on reachable loads, not caps" % (reach, sum(reach)))


# ---------------------------------------------------------------- D: compression and verification

def section_D():
    for name, n, f in (("parity n=4", 4, parity),
                       ("OR of two ANDs of 2", 4, lambda x: int((x[0] & x[1]) | (x[2] & x[3]))),
                       ("OR of three ANDs of 3", 9, lambda x: int(any(x[3 * i] & x[3 * i + 1] & x[3 * i + 2]
                                                                       for i in range(3)))),
                       ("AND of three ORs of 3", 9, lambda x: int(all(x[3 * i] | x[3 * i + 1] | x[3 * i + 2]
                                                                       for i in range(3))))):
        X = inputs(n)
        d = D(n, f)
        cs = [cert_size(n, f, x) for x in X]
        c0 = max(c for c, x in zip(cs, X) if f(x) == 0)
        c1 = max(c for c, x in zip(cs, X) if f(x) == 1)
        check(d <= c0 * c1, "D1 %s: D=%d, C0=%d, C1=%d, D <= C0*C1" % (name, d, c0, c1))
        for B in sorted({max(c0, c1) - 1, min(c0, c1), d - 1}):
            if B < 0:
                continue
            indep = opt_value(n, X, B, acc_stop(f))
            flip = Fr(sum(c > B for c in cs), len(X))
            say("    budget %d: best independent accuracy %.3f; inputs whose decision a summary can be verified for "
                "within budget %.3f; an undetectable false summary possible on %.3f" % (B, float(indep),
                                                                                         float(1 - flip), float(flip)))
    # per-input gain can exceed C(f): f = x0 OR (OR of three ANDs of 3), n = 10
    n = 10
    f = lambda x: int(x[0] or any(x[1 + 3 * i] & x[2 + 3 * i] & x[3 + 3 * i] for i in range(3)))  # noqa: E731
    d = D(n, f)
    X = inputs(n)
    cs = [cert_size(n, f, x) if x[0] == 0 else 1 for x in X]
    check(all(cert_size(n, f, x) == 1 for x in X[:: 97] if x[0] == 1), "D1b certificate size 1 whenever x0 = 1 (sampled)")
    C = max(cs)
    check(d == 10 and C == 4 and d / 1 > C, "D1b x0 OR (OR of three ANDs of 3): D=%d, C=%d, yet C_x=1 when x0=1, so the "
          "per-input gain D/C_x=%d exceeds C(f); only the worst-case ratio D/C <= C holds" % (d, C, d))
    say("D2 sound summaries: with a certificate the principal checks C_x(f) bits; a false summary is caught unless "
        "C_x(f) > B. Gain over independent deciding is at most D/C <= C (total functions); parity gains nothing")
    # D3 certificate choice: k decisions, each certified by a private item (cost 1) or by one shared item (cost s)
    for k, s, B in ((10, 3, 5),):
        say("D3 %d decisions; private certificates cost 1 each (total %d), one shared certificate costs %d; budget %d: "
            "a truthful compressor offering private certificates makes aggregate verification infeasible (%d > %d), "
            "the shared one makes it feasible (%d <= %d); every certificate is individually affordable"
            % (k, k, s, B, k, B, s, B))


# ---------------------------------------------------------------- E: separations

def section_E():
    n = 4
    X = inputs(n)
    # not sufficient: channel shows x0..x2 only; parity of all 4
    insuff = opt_value(n, X, 3, acc_stop(parity), known=frozenset([3]))
    # not correct: channel shows x with bit 0 flipped (stale); principal reads all 4 and outputs parity of what it read
    incorrect = Fr(sum(parity(x) == parity((1 - x[0],) + x[1:]) for x in X), len(X))
    # not affordable: budget 3
    unaff = opt_value(n, X, 3, acc_stop(parity))
    check(insuff == Fr(1, 2) and incorrect == 0 and unaff == Fr(1, 2),
          "E  parity n=4: accessible but insufficient (one bit missing) 1/2; accessible, sufficient, affordable but "
          "incorrect (a stale bit) 0; accessible, sufficient, correct, unaffordable (B=3) 1/2")
    say("E  interpretation cost: all bits read, but computing d* from them exceeds a time budget; no unconditional "
        "example is given (it needs a computational hardness assumption); verifiability: section D")


# ---------------------------------------------------------------- F: maintenance

def section_F():
    alpha, beta, s0 = Fr(15, 100), Fr(8, 100), Fr(8, 10)
    u_star = beta * s0 / (alpha * (1 - s0) + beta * s0)
    check(u_star > 0, "F1 original model s' = s + a u (1-s) - b (1-u) s: holding s0=0.8 needs share %.4f > 0" % u_star)
    # F2 decay toward a floor: s' = s - b(1-u)(s - floor) + a u (1-s); floor >= s0 -> u = 0 holds s >= s0
    floor = Fr(85, 100)
    s = s0
    for _ in range(500):
        s = s - beta * (s - floor)
    check(s >= s0, "F2 decay toward a floor 0.85 >= s0: with zero practice skill stays >= s0 (%.4f)" % float(s))
    # F3 passive learning from watching the assistant: s' = s + a u (1-s) + lam (1-u)(1-s) - b (1-u) s
    lam = beta * s0 / (1 - s0)
    s = s0
    for _ in range(500):
        s = s + lam * (1 - s) - beta * s
    check(abs(s - s0) < Fr(1, 10 ** 9), "F3 passive learning lam = b s0/(1-s0) = %.3f: zero practice holds s0 exactly"
          % float(lam))
    # F4 stability growth (spaced retrieval): retention exp(-tau/S_j), S_{j+1} = g S_j; retrieve when retention hits
    # theta. Count practice periods to horizon T.
    S, g, theta, T = 2.0, 1.8, 0.8, 10 ** 7
    t, events, minret = 0.0, 0, 1.0
    while True:
        tau = S * math.log(1 / theta)
        if t + tau > T:
            break
        t += tau
        events += 1
        S *= g
    share = events / T
    check(share < 1e-5, "F4 stability growth x%.1f per retrieval, retrieve at retention %.1f: retention never below "
          "%.1f, %d practice periods in %d (share %.1e -> 0)" % (g, theta, theta, events, T, share))
    say("F  general condition: a positive long-run practice share is necessary when, at skill >= s0, decay per "
        "period without practice is bounded below by d > 0 and one period of practice adds at most a: then the "
        "share is at least d/(a + d). F2 (zero decay at the floor), F3 (net decay offset passively) and F4 (decay per "
        "period vanishing with history) break that lower bound")
    # the bound d/(a+d) itself, checked on random linear-type dynamics with bounded gains and decays
    rng = random.Random(3)
    viol = 0
    for _ in range(2000):
        a_, d_ = rng.uniform(0.01, 0.3), rng.uniform(0.01, 0.3)
        T_ = 400
        sched = [rng.random() < rng.random() for _ in range(T_)]
        s = 1.0
        for p in sched:
            s += (a_ if p else -d_)
        share = sum(sched) / T_
        if s >= 1.0 - 1e-12 and share < d_ / (a_ + d_) - 1e-12:
            viol += 1
    check(viol == 0, "F  on 2000 random schedules, holding skill (net change >= 0) never used a share below d/(a+d)")


if __name__ == "__main__":
    section_A()
    section_B()
    section_C()
    section_D()
    section_E()
    section_F()
    say("")
    say("FAILED: %s" % FAIL if FAIL else "all checks passed")
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "results"), exist_ok=True)
    with open(os.path.join(here, "results", "deliberation_checks.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")
    sys.exit(1 if FAIL else 0)
