"""Denominator-independent enumeration of equality spaces at k = 1 (EQUALITY_SPACES.md). Written independently of
ChatGPT's package.

For a law p on n colours, a triangle type (A, B, C) is admissible when p(A) = p(B) = p(C). Each type gives two linear
equations; an equality space is an intersection of such solution spaces. Every n-atom vertex of the polytope
P_T = {p >= 0, sum p = 1, equations of T} (T the types of a feasible law) is a ray of this arrangement, so every
seven-atom counterexample yields one at a ray (EQUALITY_SPACES.md, section 1). Rays are found by breadth-first
search from R^n, adding one type at a time; a space is kept only if it meets the cone of necessary conditions at the
final ray: x1 >= ... >= xn >= 1 (sorted, positive), 4 x1 <= sum x, x1 + x2 + 2 x3 + x4 <= sum x. Optionally a space is
also dropped when the entropy of every point of it in that cone is at least log2 6 (entropy is concave, so the
minimum over the polytope V cap cone cap simplex is at one of its vertices, which are enumerated exactly).
Each ray is then decided: entropy exactly against log2 6, and feasibility for every N = 2^d with robust_balls.

Usage: python equality_spaces.py n OUT.json [--entropy-prune]
"""
import sys, os, json, math, time, itertools, collections
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import linprog
import z3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seven_atom_search as S


def rref(M):
    M = [[Fr(x) for x in r] for r in M]
    if not M: return []
    rows, cols = len(M), len(M[0]); piv = 0
    for c in range(cols):
        pr = next((r for r in range(piv, rows) if M[r][c] != 0), None)
        if pr is None: continue
        M[piv], M[pr] = M[pr], M[piv]
        inv = 1 / M[piv][c]; M[piv] = [x * inv for x in M[piv]]
        for r in range(rows):
            if r != piv and M[r][c] != 0:
                f = M[r][c]; M[r] = [a - f * b for a, b in zip(M[r], M[piv])]
        piv += 1
        if piv == rows: break
    return M[:piv]


def int_basis_from_rref(R, n):
    pivots = [next(i for i, x in enumerate(r) if x != 0) for r in R]
    out = []
    for f in [j for j in range(n) if j not in pivots]:
        v = [Fr(0)] * n; v[f] = Fr(1)
        for r, p in zip(R, pivots): v[p] = -r[f]
        L = 1
        for x in v: L = L * x.denominator // math.gcd(L, x.denominator)
        w = [int(x * L) for x in v]; g = 0
        for x in w: g = math.gcd(g, abs(x))
        out.append([x // g for x in w])
    return out


def canon_subspace(basis):
    """canonical key of span(basis) (row space RREF)"""
    return tuple(tuple(r) for r in rref(basis))


def cone_rows(n):
    rows = []                                          # each row a: a . x >= c
    for i in range(n - 1): rows.append(([1 if j == i else -1 if j == i + 1 else 0 for j in range(n)], 0))
    rows.append(([1 if j == n - 1 else 0 for j in range(n)], 1))
    rows.append(([1 - 4 * (j == 0) for j in range(n)], 0))                     # sum - 4 x1 >= 0
    if n >= 4: rows.append(([1 - (j in (0, 1, 3)) - 2 * (j == 2) for j in range(n)], 0))
    return rows


def cone_ok(basis, n, rows):
    B = np.array(basis, dtype=float).T; k = B.shape[1]
    A = np.array([-(np.array(a) @ B) for a, c in rows]); b = np.array([-c for a, c in rows], dtype=float)
    r = linprog(np.zeros(k), A_ub=A, b_ub=b, bounds=[(None, None)] * k, method='highs')
    if r.status == 0: return True
    # Farkas: {y : G y >= h} is empty iff some lam >= 0 has G^T lam = 0 and h . lam = 1. Find one numerically, then
    # solve exactly on its support and check it; fall back to z3 if that fails.
    G = [[sum(a[i] * basis[j][i] for i in range(n)) for j in range(k)] for a, c in rows]; h = [c for a, c in rows]
    m = len(rows)
    d = linprog(np.zeros(m), A_eq=np.vstack([np.array(G, dtype=float).T, np.array(h, dtype=float)[None, :]]),
                b_eq=np.r_[np.zeros(k), 1.0], bounds=[(0, None)] * m, method='highs')
    if d.status == 0:
        sup = [i for i in range(m) if d.x[i] > 1e-9]
        R = rref([[G[i][j] for i in sup] + [0] for j in range(k)] + [[h[i] for i in sup] + [1]])
        piv = [next(c for c, v in enumerate(row) if v != 0) for row in R]
        if all(c < len(sup) for c in piv):
            lam = [Fr(0)] * len(sup)
            for row, c in zip(R, piv): lam[c] = row[-1]
            if all(v >= 0 for v in lam) and all(sum(lam[t] * G[i][j] for t, i in enumerate(sup)) == 0 for j in range(k)) \
                    and sum(lam[t] * h[i] for t, i in enumerate(sup)) == 1:
                return False
    y = [z3.Real(f'y{j}') for j in range(k)]
    x = [z3.Sum([int(basis[j][i]) * y[j] for j in range(k)]) for i in range(n)]
    So = z3.Solver(); So.add([z3.Sum([a[i] * x[i] for i in range(n) if a[i]]) >= c for a, c in rows])
    return So.check() == z3.sat                       # LP said infeasible: confirm exactly


def min_entropy_vertex(basis, n, rows):
    """exact vertices of {x in span(basis), cone rows, sum x = 1}; returns min entropy (float) and the vertex"""
    k = len(basis)
    cons = [([sum(a[i] * basis[j][i] for i in range(n)) for j in range(k)], c) for a, c in rows]
    norm = [sum(basis[j]) for j in range(k)]
    # homogeneous: drop the x_n >= 1 normalisation and use sum x = 1 with x_n >= 0
    cons = [(a, 0) for a, c in cons]
    best = (float('inf'), None)
    for sub in itertools.combinations(range(len(cons)), k - 1):
        M = [cons[i][0] for i in sub] + [norm]
        R = rref([row + [0] for row in M[:-1]] + [norm + [1]])
        if len(R) < k or any(next(i for i, v in enumerate(row) if v != 0) >= k for row in R): continue
        y = [R[i][-1] for i in range(k)]
        x = [sum(y[j] * basis[j][i] for j in range(k)) for i in range(n)]
        if any(sum(a[j] * y[j] for j in range(k)) < 0 for a, c in cons): continue
        if any(v < 0 for v in x): continue
        H = -sum(float(v) * math.log2(float(v)) for v in x if v > 0)
        if H < best[0]: best = (H, x)
    return best


def enumerate_spaces(n, entropy_prune=False, time_limit=36000):
    T = S.TRI[n] if n in S.TRI else S.triples(n)
    E = [[[((A >> i) & 1) - ((B >> i) & 1) for i in range(n)], [((B >> i) & 1) - ((C >> i) & 1) for i in range(n)]]
         for A, B, C in T]
    E1 = np.array([e[0] for e in E], dtype=np.int64); E2 = np.array([e[1] for e in E], dtype=np.int64)
    rows = cone_rows(n); LOG6 = math.log2(6)
    t0 = time.time()
    full = [[int(i == j) for j in range(n)] for i in range(n)]
    seen = {canon_subspace(full): True}; spaces = {}; level = [full]; stats = []; pruned_entropy = 0
    while level:
        nxt = []; tested = 0
        for B in level:
            k = len(B); Bm = np.array(B, dtype=np.int64).T
            r1 = E1 @ Bm; r2 = E2 @ Bm
            local = set()
            for t in np.nonzero(np.any(r1 != 0, axis=1) | np.any(r2 != 0, axis=1))[0]:
                local.add(canon_subspace([list(map(int, r1[t])), list(map(int, r2[t]))]))
            for eq in local:                      # equations in the coordinates of B
                R = rref([list(r) for r in eq]); yb = int_basis_from_rref(R, k)
                if not yb: continue
                B2 = [[sum(y[j] * B[j][i] for j in range(k)) for i in range(n)] for y in yb]
                g2 = []
                for v in B2:
                    g = 0
                    for x in v: g = math.gcd(g, abs(x))
                    g2.append([x // g for x in v])
                key = canon_subspace(g2)
                if key in seen: continue
                tested += 1
                ok = cone_ok(g2, n, rows)
                if ok and entropy_prune and len(g2) > 1:
                    h, _ = min_entropy_vertex(g2, n, rows)
                    if h >= LOG6 + 1e-12: ok = False; pruned_entropy += 1
                seen[key] = ok
                if ok:
                    spaces[key] = g2
                    if len(g2) > 1: nxt.append(g2)
        dims = collections.Counter(len(v) for v in spaces.values())
        stats.append(dict(parents=len(level), tested=tested, spaces=len(spaces), by_dim=dict(sorted(dims.items())),
                          entropy_pruned=pruned_entropy, seconds=round(time.time() - t0, 1)))
        print(stats[-1]); sys.stdout.flush()
        level = nxt
        if time.time() - t0 > time_limit: stats.append('time limit'); break
    rays = sorted(tuple(v[0]) if v[0][0] > 0 else tuple(-x for x in v[0]) for v in spaces.values() if len(v) == 1)
    return stats, spaces, rays


def child_space(B, e1, e2, n):
    """basis of span(B) cap {e1 . x = 0, e2 . x = 0}, primitive integer rows, and its canonical key"""
    k = len(B)
    r1 = [sum(e1[i] * B[j][i] for i in range(n)) for j in range(k)]
    r2 = [sum(e2[i] * B[j][i] for i in range(n)) for j in range(k)]
    if not any(r1) and not any(r2): return B, canon_subspace(B)
    yb = int_basis_from_rref(rref([r1, r2]), k)
    out = []
    for y in yb:
        v = [sum(y[j] * B[j][i] for j in range(k)) for i in range(n)]; g = 0
        for x in v: g = math.gcd(g, abs(x))
        out.append([x // g for x in v])
    return out, (canon_subspace(out) if out else None)


def enumerate_seeded(n, entropy_prune=False, time_limit=36000):
    """As enumerate_spaces, but start from the equations of one vertex: at any vertex of the tile the colours are
    partitioned into corners, each the union of two groups of a used type. Every feasible ray r satisfies the equations
    of some such vertex configuration, so starting the search from the spaces of all vertex configurations (phase 1)
    and then adding arbitrary types (phase 2) still reaches every feasible ray."""
    T = S.TRI[n] if n in S.TRI else S.triples(n)
    full = (1 << n) - 1
    vec = lambda m: [(m >> i) & 1 for i in range(n)]
    eqs = [([a - b for a, b in zip(vec(A), vec(B))], [a - b for a, b in zip(vec(B), vec(C))]) for A, B, C in T]
    corners = [(t, A | B) for t, (A, B, C) in enumerate(T)] + [(t, A | C) for t, (A, B, C) in enumerate(T)] + \
              [(t, B | C) for t, (A, B, C) in enumerate(T)]
    rows = cone_rows(n); LOG6 = math.log2(6); t0 = time.time()
    I = [[int(i == j) for j in range(n)] for i in range(n)]
    states = {(canon_subspace(I), 0): I}; starts = {}; ph1 = []; flat_ok = {}; entropy_pruned1 = [0]
    while states:
        nxt = {}; tested = 0
        for (key, cov), B in states.items():
            low = (full & ~cov) & -(full & ~cov)
            for t, c in corners:
                if not (c & low) or (c & cov): continue
                B2, k2 = child_space(B, eqs[t][0], eqs[t][1], n)
                if not B2: continue
                c2 = cov | c
                if (k2, c2) in nxt or k2 in starts and c2 == full: continue
                if k2 not in flat_ok:
                    tested += 1; flat_ok[k2] = cone_ok(B2, n, rows)
                    if flat_ok[k2] and entropy_prune and min_entropy_vertex(B2, n, rows)[0] >= LOG6 + 1e-12:
                        flat_ok[k2] = False; entropy_pruned1[0] += 1
                if not flat_ok[k2]: continue
                if c2 == full: starts[k2] = B2
                else: nxt[(k2, c2)] = B2
        ph1.append(dict(states=len(states), cone_tests=tested, start_spaces=len(starts), entropy_pruned=entropy_pruned1[0],
                        seconds=round(time.time() - t0, 1)))
        print('phase 1', ph1[-1]); sys.stdout.flush()
        states = nxt
    # phase 2
    spaces = dict(starts); level = [B for B in starts.values() if len(B) > 1]; seen = set(flat_ok); ph2 = []
    E1 = np.array([e[0] for e in eqs], dtype=np.int64); E2 = np.array([e[1] for e in eqs], dtype=np.int64)
    pruned = 0
    while level:
        nxt = []; tested = 0
        for B in level:
            k = len(B); Bm = np.array(B, dtype=np.int64).T; r1 = E1 @ Bm; r2 = E2 @ Bm
            local = set()
            for t in np.nonzero(np.any(r1 != 0, axis=1) | np.any(r2 != 0, axis=1))[0]:
                local.add(canon_subspace([list(map(int, r1[t])), list(map(int, r2[t]))]))
            for eq in local:
                yb = int_basis_from_rref(rref([list(r) for r in eq]), k)
                if not yb: continue
                B2 = []
                for y in yb:
                    v = [sum(y[j] * B[j][i] for j in range(k)) for i in range(n)]; g = 0
                    for x in v: g = math.gcd(g, abs(x))
                    B2.append([x // g for x in v])
                key = canon_subspace(B2)
                if key in seen: continue
                seen.add(key); tested += 1
                ok = cone_ok(B2, n, rows)
                if ok and entropy_prune and len(B2) > 1 and min_entropy_vertex(B2, n, rows)[0] >= LOG6 + 1e-12:
                    ok = False; pruned += 1
                if ok:
                    spaces[key] = B2
                    if len(B2) > 1: nxt.append(B2)
        ph2.append(dict(parents=len(level), tested=tested, spaces=len(spaces), entropy_pruned=pruned,
                        seconds=round(time.time() - t0, 1)))
        print('phase 2', ph2[-1]); sys.stdout.flush()
        level = nxt
    by_dim = collections.Counter(len(v) for v in spaces.values())
    rays = sorted(set(tuple(v[0]) if v[0][0] > 0 else tuple(-x for x in v[0]) for v in spaces.values() if len(v) == 1))
    return dict(phase1=ph1, phase2=ph2, start_spaces=len(starts),
                start_by_dim=dict(collections.Counter(len(v) for v in starts.values())),
                spaces=len(spaces), by_dim=dict(sorted(by_dim.items()))), spaces, rays


def decide_ray(r):
    import robust_balls as RB
    M = sum(r); below = S.below_log6(list(r))
    b = RB.check_ball(list(r))
    return dict(law=list(r), M=M, H=round(math.log2(M) - sum(x * math.log2(x) for x in r) / M, 8), below_log2_6=below,
                infeasible_all_powers_of_two=b['all_powers_of_two_excluded'], why=b['why'], G=b.get('G'),
                int_feasible=b.get('int_feasible'))


if __name__ == '__main__':
    n = int(sys.argv[1]); prune = '--entropy-prune' in sys.argv
    st, spaces, rays = (enumerate_seeded if '--seeded' in sys.argv else enumerate_spaces)(n, prune)
    dec = [decide_ray(r) for r in rays]
    out = dict(n=n, entropy_prune=prune, stats=st, n_spaces=len(spaces),
               spaces_by_dim=dict(collections.Counter(len(v) for v in spaces.values())), n_rays=len(rays),
               rays_below_log2_6=[d for d in dec if d['below_log2_6']],
               feasible_rays=[d for d in dec if not d['infeasible_all_powers_of_two']], all_rays=dec)
    json.dump(out, open(sys.argv[2], 'w'), indent=1, default=str)
    print(json.dumps({k: v for k, v in out.items() if k not in ('all_rays',)}, indent=1, default=str))
