"""Exact checks for OBSERVATION.md. Pure Python, offline.

Part 1: point-image observations of a target in a permutation group G (uniform or not), followed by equality search.
        (a) uniform target: every observation sequence leaves a coset of a pointwise stabilizer, so the optimal
            adaptive policy equals the best fixed point sequence; for S_n the cost after k images is ((n-k)!+1)/2;
        (b) nonuniform target: optimal adaptive policies can beat every fixed sequence;
        (c) the interlaced bound with the observation transcript: E[G | k images] >= E[ceil(G0 / n^k)].
Part 2: log2|<S>| on generator sets is neither submodular nor supermodular.
"""
import itertools, math, random
from functools import lru_cache

def compose(p, q):               # (p o q)(x) = p(q(x))
    return tuple(p[q[i]] for i in range(len(q)))

def generate(gens, n):
    e = tuple(range(n)); G = {e}; frontier = [e]
    while frontier:
        new = []
        for g in frontier:
            for s in gens:
                h = compose(s, g)
                if h not in G:
                    G.add(h); new.append(h)
        frontier = new
    return sorted(G)

def guess_cost(probs):           # optimal expected equality tests on a candidate set (unnormalized probs)
    q = sorted(probs, reverse=True); Z = sum(q)
    return sum(p * (i + 1) for i, p in enumerate(q)) / Z if Z > 0 else 0.0

def optimal_adaptive(G, P, n, c_obs, c_eq):
    idx = {g: i for i, g in enumerate(G)}
    @lru_cache(maxsize=None)
    def V(cand, observed):
        probs = [P[idx[g]] for g in cand]
        best = c_eq * guess_cost(probs)
        Z = sum(probs)
        for x in range(n):
            if x in observed:
                continue
            groups = {}
            for g in cand:
                groups.setdefault(g[x], []).append(g)
            if len(groups) == 1:
                continue
            val = c_obs
            for ys in groups.values():
                w = sum(P[idx[g]] for g in ys) / Z
                val += w * V(tuple(ys), observed | frozenset([x]))
            best = min(best, val)
        return best
    return V(tuple(G), frozenset())

def best_fixed_sequence(G, P, n, c_obs, c_eq):
    idx = {g: i for i, g in enumerate(G)}; Ztot = sum(P)
    best = c_eq * guess_cost(P)
    for k in range(1, n):
        for xs in itertools.permutations(range(n), k):
            classes = {}
            for g in G:
                classes.setdefault(tuple(g[x] for x in xs), []).append(P[idx[g]])
            val = c_obs * k + c_eq * sum(sum(v) / Ztot * guess_cost(v) for v in classes.values())
            best = min(best, val)
    return best

S = lambda n: [tuple([1, 0] + list(range(2, n))), tuple(list(range(1, n)) + [0])]
groups = {
    'S4': (generate(S(4), 4), 4),
    'S5': (generate(S(5), 5), 5),
    'C6 regular': (generate([tuple(list(range(1, 6)) + [0])], 6), 6),
    'D6 on hexagon': (generate([tuple(list(range(1, 6)) + [0]), (0, 5, 4, 3, 2, 1)], 6), 6),
    'S3 wr S2 on 6': (generate([(1, 0, 2, 3, 4, 5), (1, 2, 0, 3, 4, 5), (3, 4, 5, 0, 1, 2)], 6), 6),
}
print('Part 1a: uniform targets')
for name, (G, n) in groups.items():
    P = [1.0] * len(G)
    for c_obs, c_eq in [(1, 1), (5, 1), (1, 5)]:
        a = optimal_adaptive(G, P, n, c_obs, c_eq); f = best_fixed_sequence(G, P, n, c_obs, c_eq)
        assert abs(a - f) < 1e-9, (name, c_obs, c_eq, a, f)
    mins = []
    for k in range(n):
        m = min(len([g for g in G if all(g[x] == x for x in xs)]) for xs in itertools.permutations(range(n), k))
        mins.append(m)
    print(f'  {name}: |G|={len(G)}; min pointwise-stabilizer order after k=0..{n-1} images: {mins}; adaptive = best fixed sequence at all three cost ratios')
for n in (4, 5):
    G, _ = groups[f'S{n}']
    for k in range(n):
        xs = tuple(range(k)); classes = {}
        for g in G:
            classes.setdefault(tuple(g[x] for x in xs), []).append(1.0)
        exp = sum(len(v) / len(G) * guess_cost(v) for v in classes.values())
        assert abs(exp - (math.factorial(n - k) + 1) / 2) < 1e-12
print('  S4, S5: expected equality cost after k images equals ((n-k)!+1)/2 for every k (checked)')

print('Part 1b: nonuniform targets on S4 (Dirichlet weights), c_obs = c_eq = 1')
rng = random.Random(7); G, n = groups['S4']; wins = 0; gaps = []
for t in range(200):
    P = [rng.gammavariate(0.3, 1.0) for _ in G]
    a = optimal_adaptive(G, P, n, 1, 1); f = best_fixed_sequence(G, P, n, 1, 1)
    assert a <= f + 1e-9
    if a < f - 1e-9:
        wins += 1; gaps.append(f - a)
print(f'  adaptive strictly better than every fixed point sequence in {wins} of 200 instances; largest gap {max(gaps) if gaps else 0:.3f} tests')

print('Part 1c: interlaced bound with the observation transcript (S5, uniform)')
G, n = groups['S5']; N = len(G)
for k in range(n):
    lower = sum(math.ceil(i / n ** k) for i in range(1, N + 1)) / N
    actual = (math.factorial(n - k) + 1) / 2
    assert actual + 1e-12 >= lower
    print(f'  k={k}: actual {actual:.2f} >= bound {lower:.2f}')

print('Part 2: log2|<S>| on generator sets')
F = lambda gens, n: math.log2(len(generate(gens, n))) if gens else 0.0
a, b, c = (1, 0, 2), (0, 2, 1), (2, 1, 0)            # (12), (23), (13) on {0,1,2}
A, B = [a, b], [c]
lhs, rhs = F(A + B, 3) + F([], 3), F(A, 3) + F(B, 3)
print(f'  supermodularity fails: F(A u B) + F(A n B) = {lhs:.3f} < F(A) + F(B) = {rhs:.3f}')
lhs2, rhs2 = F([a, b], 3) + F([], 3), F([a], 3) + F([b], 3)
print(f'  submodularity fails:  F({{(12),(23)}}) + F(empty) = {lhs2:.3f} > F({{(12)}}) + F({{(23)}}) = {rhs2:.3f}')
