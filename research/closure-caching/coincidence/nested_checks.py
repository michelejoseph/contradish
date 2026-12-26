"""Exact checks for NESTED.md. numpy and scipy only, offline. Uses the lattice definitions of hidden_checks.py.

A  The two-layer construction W2 = U + <e+b>, W1 = <e+b+u> (b in E, u in U): exact adaptive residual frontier
   against max{1, C(B-t), B+C-1-t}; exact non-adaptive reconstruction size (minimum identifying query set, by ILP)
   against BC-1.
B  The depth-h prefix construction: exact adaptive complexity against sum(a_i - 1), exact non-adaptive size against
   prod(a_i) - 1, and the adaptive frontier against the greedy closed form.
C  Mixed queries. For nested flag cells (depth 2 and 3, q = 2 and 3, asymmetric profiles), the exact residual
   frontier with ALL membership queries against the exact frontier when only UNMIXED queries are allowed: a query to
   layer l is unmixed in a consistent set S if v lies in every outer layer for every state of S. A difference would
   mean that partially recovered outer rows enable mixed queries that beat every dependency-respecting strategy.
"""
import os, sys, csv, math, itertools, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'hidden_checks.py')).read().split('# ---------------- A: fiber sizes')[0]
ns = {}; exec(src, ns)
all_subspaces, std_flag, profile, dim, make_space = ns['all_subspaces'], ns['std_flag'], ns['profile'], ns['dim'], ns['make_space']
rows = []

def point_reps(V, q):
    return [i for i, v in enumerate(V) if any(v) and next(c for c in v if c) == 1]

class Timeout(Exception): pass
def frontier(N, layer_masks, outer_of, T, unmixed_only=False, limit_s=300):
    """layer_masks[l] = list of (v_index, mask over states of 'v in layer l').
    outer_of[l] = list of outer layers m > l.  Returns R[0..T] (worst-case residual #states)."""
    full = (1 << N) - 1
    # for unmixed test: for each (layer, v) we need masks of 'v in W_m' for outer m
    vin = {}
    for l, lst in layer_masks.items():
        for vi, m in lst: vin[(l, vi)] = m
    memo = {}
    t0 = time.time()
    def queries(S):
        out = set()
        for l, lst in layer_masks.items():
            for vi, m in lst:
                if unmixed_only and any((vin[(o, vi)] & S) != S for o in outer_of[l]): continue
                a = S & m
                if a and a != S: out.add(a)
        return out
    def R(S, t):
        key = (S, t)
        if key in memo: return memo[key]
        if time.time() - t0 > limit_s: raise Timeout
        best = bin(S).count('1')
        if t > 0 and best > 1:
            seen = set()
            for a in sorted(queries(S), key=lambda a: abs(bin(a).count('1') * 2 - best)):
                if a in seen: continue
                b = S & ~a; seen.add(a); seen.add(b)
                v = R(a, t - 1)
                if v >= best: continue
                v = max(v, R(b, t - 1))
                if v < best:
                    best = v
                    if best == 1: break
        memo[key] = best; return best
    return [R(full, t) for t in range(T + 1)]

def min_identifying(N, masks):
    """minimum number of masks whose answer vectors separate all states (non-adaptive), by integer programming."""
    from scipy.optimize import milp, LinearConstraint, Bounds
    masks = sorted(set(m for m in masks if m and m != (1 << N) - 1))
    A = []
    for s, t in itertools.combinations(range(N), 2):
        A.append([1 if ((m >> s) & 1) != ((m >> t) & 1) else 0 for m in masks])
    A = np.array(A)
    r = milp(c=np.ones(len(masks)), constraints=LinearConstraint(A, lb=1, ub=np.inf), integrality=np.ones(len(masks)),
             bounds=Bounds(0, 1))
    return int(round(r.fun))

# ---------------- A and B: prefix constructions ----------------
def prefix_construction(q, dims):
    """V = <e> + E_1 + ... + E_h, dim E_i = dims[i]. Layer i (1..h) is W_i = <e + x_1 + .. + x_i> + E_{i+1} + .. + E_h.
    Returns states (tuples x), and for each layer the membership masks of all points."""
    n = 1 + sum(dims)
    V, idx, span = make_space(n, q)
    offs = [1]
    for d in dims: offs.append(offs[-1] + d)
    def unit(c): return tuple(1 if t == c else 0 for t in range(n))
    blocks = [list(itertools.product(range(q), repeat=d)) for d in dims]
    states = list(itertools.product(*blocks))
    def vec(x_prefix):
        v = [0] * n; v[0] = 1
        for i, xi in enumerate(x_prefix):
            for c, val in enumerate(xi): v[offs[i] + c] = val
        return tuple(v)
    h = len(dims)
    layers = {}
    for i in range(1, h + 1):
        Ws = []
        for x in states:
            gens = [vec(x[:i])] + [unit(c) for c in range(offs[i], n)]
            Ws.append(span(gens))
        layers[i] = Ws
    reps = point_reps(V, q)
    lm = {i: [(vi, sum(1 << s for s, W in enumerate(layers[i]) if vi in W)) for vi in reps] for i in layers}
    # nesting check: W_h <= ... <= W_1
    nested = all(layers[i + 1][s] <= layers[i][s] for i in range(1, h) for s in range(len(states)))
    return states, lm, nested
def greedy_tree(a, t):
    L = math.prod(a); rem = t
    for i, ai in enumerate(a):
        below = math.prod(a[i + 1:])
        if rem <= ai - 1: return max(1, below * (ai - rem))
        rem -= ai - 1
    return 1
for q, dims in [(2, (1, 1)), (2, (2, 1)), (2, (1, 2)), (3, (1, 1)), (2, (2, 2)), (2, (1, 1, 1)), (2, (1, 1, 1, 1)), (3, (1, 1, 1)), (2, (2, 1, 1))]:
    states, lm, nested = prefix_construction(q, dims)
    a = [q ** d for d in dims]
    N = len(states)
    outer = {i: [] for i in lm}  # prefix queries are always constructible; no outer constraint needed here
    Tq = sum(x - 1 for x in a)
    R = frontier(N, lm, outer, Tq)
    Qad = next(t for t, r in enumerate(R) if r == 1)
    G = [greedy_tree(a, t) for t in range(Tq + 1)]
    two = [max(1, a[1] * (a[0] - t), a[0] + a[1] - 1 - t) for t in range(Tq + 1)] if len(a) == 2 else None
    nonad = min_identifying(N, [m for l in lm for _, m in lm[l]])
    rows.append(('A/B', f'prefix construction q={q}, block dims {dims}, alphabets {a}, nested {nested}',
                 f'adaptive Q {Qad} (sum(a_i-1) = {Tq}); frontier {R}; closed form {G}; two-layer formula {two}',
                 f'non-adaptive minimum {nonad} (prod a_i - 1 = {math.prod(a) - 1})'))
    print(rows[-1], flush=True)

# ---------------- C: mixed versus unmixed queries on nested flag cells ----------------
def chain_case(n, q, profs, limit_s=200):
    """profs = (J_out, ..., J_in), strictly nested profiles; states are chains W_in < ... < W_out with these profiles."""
    V, idx, span, levels = all_subspaces(n, q)
    F = std_flag(n, q, span)
    h = lambda S: dim(S, q)
    cells = [[W for W in levels[len(J)] if profile(W, F, h) == J] for J in profs]
    chains = [(W,) for W in cells[0]]
    for c in cells[1:]:
        chains = [ch + (W,) for ch in chains for W in c if W <= ch[-1]]
    N = len(chains)
    reps = point_reps(V, q)
    L = len(profs)
    lm = {l: [(vi, sum(1 << s for s, ch in enumerate(chains) if vi in ch[l])) for vi in reps] for l in range(L)}
    outer = {l: list(range(l)) for l in range(L)}    # layer 0 is outermost
    T = int(math.ceil(math.log2(N))) * 4
    t0 = time.time()
    try:
        Rf = frontier(N, lm, outer, T, False, limit_s)
        Q = next((t for t, r in enumerate(Rf) if r == 1), None)
        Rf = Rf[:(Q or T) + 1]
        Ru = frontier(N, lm, outer, len(Rf) - 1, True, limit_s)
    except Timeout:
        rows.append(('C', f'F_{q}^{n}, chain profiles {profs}, {N} states', 'unfinished', '')); print(rows[-1], flush=True); return
    rows.append(('C', f'F_{q}^{n}, chain profiles {profs}, {N} states',
                 f'all queries {Rf}; unmixed only {Ru}', f'mixed queries help: {Rf != Ru}; {round(time.time() - t0, 1)} s'))
    print(rows[-1], flush=True)
CASES = [
    (4, 2, ((2, 4), (4,))), (5, 2, ((2, 4, 5), (4,))), (4, 2, ((3, 4), (4,))), (3, 3, ((2, 3), (3,))),
    (4, 2, ((2, 3, 4), (3, 4), (4,))), (4, 2, ((2, 3, 4), (2, 4), (4,))),
]   # minimax is slow; the systematic sweep is frontier_certificates.py
for n, q, profs in CASES:
    chain_case(n, q, profs)

if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['part', 'setting', 'result', 'result 2']); w.writerows(rows)
