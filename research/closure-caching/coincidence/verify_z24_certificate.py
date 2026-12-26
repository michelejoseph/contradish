"""Independent check of ChatGPT's exact certificate for the Z/24 Cayley pair (INVARIANT.md, Proposition 6).

G1 = Cay(Z24, +-{1,3,10,11}), G2 = Cay(Z24, +-{1,2,3,11}), size cap s = 5, degree Delta = 8.
Checks, all in exact arithmetic unless stated:
 1. all C(24,5) = 42504 five-sets: maximum induced edge count of each graph, and the shapes of the extremal ones;
 2. the tangent bound: F concave and 1-homogeneous gives F(p) <= max_i grad_i F(w) for any w > 0, with
    grad_i = log2 prod_{j~i} (1 + w_j/w_i). For the two 8-edge shapes and ChatGPT's weights, each product a/b
    is checked against a^3 <= 2^10 b^3 with integers (so the bound is 10/3);
 3. the lower bound 18/5 for K5 minus an edge at the uniform law, and the resulting floors 7/12 and 11/20;
 4. identical characteristic polynomials (exact integer computation), clique number 4, independence number 6
    (exhaustive over 7-sets), a partition into six 4-cliques, hence Lovasz theta = 6 by the sandwich theorem;
 5. Korner graph entropy: uniform law (both = 2 bits for G, log2 6 for the complement) and, as a test of the caveat,
    random nonuniform laws (numerical, Frank-Wolfe over maximal independent sets).
Usage: python verify_z24_certificate.py outdir
"""
import sys, os, json, itertools, math, random
from fractions import Fraction
import numpy as np
out = sys.argv[1]
N = 24
def cay(S):
    S = {s % N for s in S} | {(-s) % N for s in S}
    return [[(j - i) % N in S for j in range(N)] for i in range(N)]
G = {'G1': cay([1, 3, 10, 11]), 'G2': cay([1, 2, 3, 11])}
rep = {}
for name, A in G.items():
    assert all(sum(r) == 8 for r in A)
# 1. five-sets
for name, A in G.items():
    best = 0; shapes = {}
    for S in itertools.combinations(range(N), 5):
        e = sum(A[a][b] for a, b in itertools.combinations(S, 2))
        if e > best: best = e; shapes = {}
        if e == best:
            miss = [(a, b) for a, b in itertools.combinations(S, 2) if not A[a][b]]
            if len(miss) == 2:
                key = 'incident' if set(miss[0]) & set(miss[1]) else 'disjoint'
            else: key = f'{len(miss)} missing'
            shapes[key] = shapes.get(key, 0) + 1
    rep[name] = dict(max_induced_edges_on_5=best, extremal_shapes=shapes)
# 2. tangent bound
def K5_minus(missing):
    adj = [[i != j for j in range(5)] for i in range(5)]
    for a, b in missing: adj[a][b] = adj[b][a] = False
    return adj
cert = {}
for label, missing, w in (('two incident missing', [(2, 4), (3, 4)], [17, 17, 14, 14, 8]),
                          ('two disjoint missing', [(1, 2), (3, 4)], [4, 3, 3, 3, 3])):
    adj = K5_minus(missing); prods = []; ok = True; mx = 0.0
    for i in range(5):
        num, den = 1, 1
        for j in range(5):
            if adj[i][j]: num *= w[i] + w[j]; den *= w[i]
        g = math.gcd(num, den); num //= g; den //= g
        ok &= num ** 3 <= 2 ** 10 * den ** 3; prods.append(f'{num}/{den}'); mx = max(mx, math.log2(num / den))
    cert[label] = dict(products=prods, all_a3_le_2pow10_b3=ok, max_log2_float=mx)
rep['tangent_certificate'] = cert
# concavity/homogeneity sanity: F(p) <= grad(w).p on random p for each shape
def F(adj, p):
    s = 0.0
    for i, j in itertools.combinations(range(5), 2):
        if adj[i][j] and p[i] + p[j] > 0:
            a, b = p[i], p[j]; t = a + b
            s += t * math.log2(t) - (a * math.log2(a) if a else 0) - (b * math.log2(b) if b else 0)
    return s
rng = np.random.default_rng(0); viol = 0
for label, missing, w in (('i', [(2, 4), (3, 4)], [17, 17, 14, 14, 8]), ('d', [(1, 2), (3, 4)], [4, 3, 3, 3, 3])):
    adj = K5_minus(missing)
    grad = [sum(math.log2((w[i] + w[j]) / w[i]) for j in range(5) if adj[i][j]) for i in range(5)]
    for _ in range(20000):
        p = rng.dirichlet(np.ones(5) * rng.choice([0.2, 1, 5]))
        if F(adj, p) > float(np.dot(grad, p)) + 1e-12: viol += 1
rep['tangent_inequality_random_violations'] = viol
# 3. lower bound and floors
low = 9 * Fraction(2, 5)  # nine edges, f(1/5,1/5) = 2/5 exactly
rep['K5_minus_edge_uniform_F'] = str(low)
rep['floor_G1_at_least'] = str(1 - Fraction(10, 3) / 8)
rep['floor_G2_at_most'] = str(1 - low / 8)
# 4. spectra, omega, alpha, clique partitions
def charpoly(M):  # Faddeev-LeVerrier in exact integers via Fractions
    n = len(M); Mf = [[Fraction(int(x)) for x in r] for r in M]
    c = [Fraction(1)]; Mk = [[Fraction(0)] * n for _ in range(n)]
    I = [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        AM = [[sum(Mf[i][t] * Mk[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        Mk = [[AM[i][j] + c[-1] * I[i][j] for j in range(n)] for i in range(n)]
        AM = [[sum(Mf[i][t] * Mk[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        c.append(-sum(AM[i][i] for i in range(n)) / k)
    return [int(x) for x in c]
cp = {name: charpoly(A) for name, A in G.items()}
rep['charpoly_equal'] = cp['G1'] == cp['G2']
for name, A in G.items():
    has4 = any(all(A[a][b] for a, b in itertools.combinations(S, 2)) for S in itertools.combinations(range(N), 4))
    has5 = rep[name]['max_induced_edges_on_5'] == 10
    ind6 = any(not any(A[a][b] for a, b in itertools.combinations(S, 2)) for S in itertools.combinations(range(N), 6))
    ind7 = any(not any(A[a][b] for a, b in itertools.combinations(S, 2)) for S in itertools.combinations(range(N), 7))
    cl4 = [S for S in itertools.combinations(range(N), 4) if all(A[a][b] for a, b in itertools.combinations(S, 2))]
    # exact cover of 24 vertices by six 4-cliques
    def cover(rem, chosen):
        if not rem: return chosen
        v = min(rem)
        for S in cl4:
            if v in S and set(S) <= rem:
                r = cover(rem - set(S), chosen + [S])
                if r: return r
        return None
    part = cover(set(range(N)), [])
    rep[name].update(omega=4 if has4 and not has5 else None, alpha=6 if ind6 and not ind7 else None,
                     n_4cliques=len(cl4), partition_into_six_4cliques=part, theta_by_sandwich=6 if (part and ind6 and not ind7) else None)
# 5. Korner entropy H(G,P) = min_{a in VP(G)} -sum P log a, VP = hull of independent-set indicators (Korner's convention)
def maximal_indep(A):
    res = []
    def rec(R, P, X):
        if not P and not X: res.append(R); return
        for v in list(P):
            nb = {u for u in range(N) if A[v][u]}
            rec(R | {v}, P - nb - {v}, X - nb - {v}); P = P - {v}; X = X | {v}
    rec(frozenset(), set(range(N)), set()); return res
def korner(A, P, iters=4000):
    sets = maximal_indep(A); M = np.array([[1.0 if v in S else 0.0 for v in range(N)] for S in sets])
    a = M.mean(axis=0)
    for t in range(iters):
        g = -P / a; k = int(np.argmin(M @ g)); step = 2 / (t + 3)
        a = (1 - step) * a + step * M[k]
    val = float(-(P * np.log2(a)).sum())
    # dual gap of the convex program (Frank-Wolfe): lower bound = val + min_k (M_k - a).g / ln2-scaled
    g = -P / a / math.log(2); gap = float(-(M @ g).min() + a @ g)
    return val, gap, len(sets)
comp = {name: [[(not A[i][j]) and i != j for j in range(N)] for i in range(N)] for name, A in G.items()}
U = np.ones(N) / N; kres = {}
for name in G:
    kres[name] = dict(H_G_uniform=korner(G[name], U), H_complement_uniform=korner(comp[name], U))
rnd = []
r2 = np.random.default_rng(1)
for _ in range(6):
    P = r2.dirichlet(np.ones(N))
    h1 = korner(G['G1'], P)[0]; h2 = korner(G['G2'], P)[0]
    rnd.append(dict(H_G1=h1, H_G2=h2, diff=h1 - h2))
kres['random_nonuniform'] = rnd
rep['korner'] = kres
print(json.dumps(rep, indent=1, default=str))
json.dump(rep, open(os.path.join(out, 'verify_z24_certificate.json'), 'w'), indent=1, default=str)
