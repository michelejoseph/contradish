"""Exact feasibility of seed laws in the abstract fixed-tile triangle model at k = 1 (ENTROPY_RIGIDITY_AUDIT.md).

A law w (positive integers) is feasible at N iff the integer-incidence system has a solution: nonnegative integers
a_t (triangle types: unordered triples of disjoint nonempty colour sets of equal weight) and b_v (vertex types:
partitions of all colours into corner masks), sum b = N, and for every mask W the number of triangle corners W equals
the number of vertex slots W. Written independently of ChatGPT's checker; the global constraint w + p <= 1/2 is not
used as a filter. z3 decides the systems exactly (rational first, sum b = 1, which rules a law out for every N; then
integers for each N). build_and_check turns a solution into an explicit model and checks it.

Usage: python seven_atom_search.py OUT.json
Runs: six atoms, every law with denominator <= 120 (no entropy filter, no lemma pruning), N = 8, 16, 32;
seven atoms below log2 6 with denominator <= 80 (no pruning), N = 8, 16, 32; and with the top-three bound
p1 + p2 + 2p3 + p4 <= 1 (proved) up to the denominator given by SEVEN_MAX, N = 8, 16.
"""
import sys, json, math, time, collections
from math import gcd
from functools import reduce
import z3

SEVEN_MAX = 160


def triples(n):
    out = []; full = (1 << n) - 1
    for A in range(1, full + 1):
        rA = full & ~A; B = rA
        while B:
            if B > A:
                rB = rA & ~B; C = rB
                while C:
                    if C > B: out.append((A, B, C))
                    C = (C - 1) & rB
            B = (B - 1) & rA
    return out


TRI = {n: triples(n) for n in (6, 7)}
corners_of = lambda t: (t[0] | t[1], t[0] | t[2], t[1] | t[2])


def analyse(w, N_list=(8,), want_model=False):
    n = len(w); full = (1 << n) - 1
    s = [0] * (full + 1)
    for m in range(1, full + 1):
        low = m & -m; s[m] = s[m ^ low] + w[low.bit_length() - 1]
    types = [t for t in TRI[n] if s[t[0]] == s[t[1]] == s[t[2]]]
    res = dict(types_all=len(types))
    if not types: res['stage'] = 'no admissible triangle'; return res
    verts = []
    while True:
        cm = sorted(set(c for t in types for c in corners_of(t)))
        byBit = {}
        for c in cm:
            for i in range(n):
                if c >> i & 1: byBit.setdefault(1 << i, []).append(c)
        vs = []
        def rec(used, parts):
            if used == full: vs.append(tuple(sorted(parts))); return
            free = full & ~used; low = free & -free
            for c in byBit.get(low, []):
                if c & used == 0: rec(used | c, parts + [c])
        rec(0, [])
        verts = sorted(set(vs))
        usable = set(c for v in verts for c in v)
        new = [t for t in types if all(c in usable for c in corners_of(t))]
        provided = set(c for t in new for c in corners_of(t))
        newv = [v for v in verts if all(c in provided for c in v)]
        if len(new) == len(types) and len(newv) == len(verts): verts = newv; break
        types = new
        if not types: break
    res['types'] = len(types); res['vertex_types'] = len(verts)
    if not types or not verts: res['stage'] = 'no compatible vertex partition'; return res
    masks = sorted(set(c for v in verts for c in v) | set(c for t in types for c in corners_of(t)))

    def system(kind, N):
        mk, zero = (z3.Int, z3.IntVal(0)) if kind == 'int' else (z3.Real, z3.RealVal(0))
        a = [mk(f'a{i}') for i in range(len(types))]; b = [mk(f'b{j}') for j in range(len(verts))]
        S = z3.Solver(); S.add([x >= 0 for x in a + b]); S.add(z3.Sum(b) == N)
        for W in masks:
            lhs = [a[i] for i, t in enumerate(types) for c in corners_of(t) if c == W]
            rhs = [b[j] for j, v in enumerate(verts) for c in v if c == W]
            S.add(z3.Sum(lhs + [zero]) == z3.Sum(rhs + [zero]))
        r = S.check(); mdl = None
        if r == z3.sat and kind == 'int':
            Mz = S.model(); mdl = ([Mz.eval(x).as_long() for x in a], [Mz.eval(x).as_long() for x in b])
        return str(r), mdl

    lp, _ = system('real', 1); res['rational'] = lp
    if lp != 'sat': res['stage'] = 'no rational incidence solution (all N)'; return res
    res['int'] = {}
    for N in N_list:
        r, mdl = system('int', N); res['int'][N] = r
        if r == 'sat' and want_model: res.setdefault('models', {})[N] = (types, verts, mdl)
    res['stage'] = 'feasible' if 'sat' in res['int'].values() else 'integer incidence inconsistent'
    return res


def build_and_check(w, N):
    """Explicit model from an integer solution; asserts every colour is a perfect matching on N vertices."""
    types, verts, (a, b) = analyse(w, (N,), want_model=True)['models'][N]
    tris = [types[i] for i, k in enumerate(a) for _ in range(k)]
    slots = {}
    for vi, v in enumerate([verts[j] for j, k in enumerate(b) for _ in range(k)]):
        for c in v: slots.setdefault(c, []).append(vi)
    edges = {i: [] for i in range(len(w))}
    for A, B, C in tris:
        x, y, z = slots[A | B].pop(), slots[A | C].pop(), slots[B | C].pop()
        assert len({x, y, z}) == 3
        for G, (u, v) in ((A, (x, y)), (B, (x, z)), (C, (y, z))):
            for i in range(len(w)):
                if G >> i & 1: edges[i].append((u, v))
    assert all(not v for v in slots.values())
    for i, es in edges.items():
        deg = [0] * N
        for u, v in es: deg[u] += 1; deg[v] += 1
        assert deg == [1] * N
    return len(tris)


LOG2_6 = math.log2(6)
def below_log6(a):
    M = sum(a); H = math.log2(M) - sum(x * math.log2(x) for x in a) / M
    if abs(H - LOG2_6) > 1e-9: return H < LOG2_6
    lhs = 6 ** M
    for x in a: lhs *= x ** x
    return lhs > M ** M          # exact: H < log2 6 iff 6^M prod a^a > M^M


def laws(n, Mmax, top3=True):
    def gen(k, left, mx):
        if k == 1:
            if 1 <= left <= mx: yield (left,)
            return
        for x in range(min(mx, left - (k - 1)), 0, -1):
            if x * k < left: break
            for rest in gen(k - 1, left - x, x): yield (x,) + rest
    for M in range(n, Mmax + 1):
        for a in gen(n, M, M // 4):                      # p1 <= 1/4
            if reduce(gcd, a) != 1: continue
            if top3 and a[0] + a[1] + 2 * a[2] + a[3] > M: continue
            yield M, a


def survey(n, Mmax, N_list, top3=True, entropy_filter=True):
    t0 = time.time(); stats = collections.Counter(); stages = collections.Counter(); feas = []
    for M, a in laws(n, Mmax, top3):
        stats['candidates'] += 1
        if entropy_filter and not below_log6(a): continue
        stats['tested'] += 1
        r = analyse(list(a), N_list); stages[r['stage']] += 1
        if r['stage'] == 'feasible': feas.append(list(a))
    stats['seconds'] = round(time.time() - t0, 1)
    return dict(stats=dict(stats), stages=dict(stages), feasible=feas)


if __name__ == '__main__':
    out = {}
    out['sanity'] = {str(w): analyse(w, (8, 16, 32, 64)) for w in ([1] * 6, [4, 4, 3, 2, 2, 1], [3, 3, 2, 2, 1, 1])}
    out['explicit_model_uniform6'] = {N: build_and_check([1] * 6, N) for N in (8, 16)}
    out['six_M120'] = survey(6, 120, (8, 16, 32), top3=False, entropy_filter=False)
    out['seven_M80_no_top3'] = survey(7, 80, (8, 16, 32), top3=False)
    out[f'seven_M{SEVEN_MAX}'] = survey(7, SEVEN_MAX, (8, 16))
    json.dump(out, open(sys.argv[1], 'w'), indent=1, default=str)
    print(json.dumps({k: (v if k != 'sanity' else {w: r['stage'] for w, r in v.items()}) for k, v in out.items()}, indent=1, default=str))
