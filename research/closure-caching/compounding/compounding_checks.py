"""Exact checks of the new claims in COMPOUNDING.md. Self-contained (numpy only).

Part A: the guessing lemmas (G1-G4) on random finite joint distributions.
Part B: Corollary C2 (price of non-nesting batching is at most k_L * rho(s_max)), via recency-greedy,
        against exact single-layer optima in GF(2)^n.
"""
import itertools, math, csv, sys
import numpy as np

rng = np.random.default_rng(20261225)

# ---------- Part A ----------
def arikan(P):            # P[s, y] joint; H_{1/2}(S|Y) = log2 sum_y (sum_s sqrt P)^2
    return math.log2(((np.sqrt(P).sum(0)) ** 2).sum())

def opt_guess(P):         # exact min E[G] with knowledge of y: guess s in decreasing P(s,y)
    tot = 0.0
    for y in range(P.shape[1]):
        col = np.sort(P[:, y])[::-1]
        tot += (col * np.arange(1, len(col) + 1)).sum()
    return tot

rowsA = []; worst = dict(cond=-1e9, state=-1e9, up=-1e9, low=-1e9, ident=0.0)
for trial in range(2000):
    M, Y, Z = rng.integers(2, 9), rng.integers(1, 6), rng.integers(1, 5)
    P = rng.dirichlet(np.full(M * Y * Z, rng.choice([0.2, 1.0, 5.0]))).reshape(M, Y, Z)
    PSY = P.sum(2); PS = PSY.sum(1, keepdims=True)
    PSYZ = P.reshape(M, Y * Z)
    H_s, H_sy, H_syz = arikan(PS), arikan(PSY), arikan(PSYZ)
    worst['cond'] = max(worst['cond'], H_syz - H_sy, H_sy - H_s)            # must be <= 0
    worst['state'] = max(worst['state'], (H_s - math.log2(Y)) - H_sy)        # must be <= 0
    g = opt_guess(PSY); HM = sum(1 / i for i in range(1, M + 1))
    worst['up'] = max(worst['up'], g - 2 ** H_sy)                            # must be <= 0
    worst['low'] = max(worst['low'], 2 ** H_sy / (1 + math.log(M)) - g)      # must be <= 0
    p = PS[:, 0]; order = rng.permutation(M); G = np.empty(M); G[order] = np.arange(1, M + 1)
    Q = (1 / G) / HM
    lhs = (p * np.log2(G)).sum()
    rhs = -(p * np.log2(p)).sum() + (p * np.log2(p / Q)).sum() - math.log2(HM)
    worst['ident'] = max(worst['ident'], abs(lhs - rhs))
print('Part A worst violations (all must be <= ~0; ident is |error|):', worst)

# ---------- Part B ----------
def span(vs):
    s = {0}
    for v in vs:
        s |= {x ^ v for x in s}
    return frozenset(s)

def rank(vs):
    return int(round(math.log2(len(span(vs)))))

def subspaces(n, k):
    seen = set(); out = []
    for g in itertools.combinations(range(1, 2 ** n), k):
        S = span(g)
        if len(S) == 2 ** k and S not in seen:
            seen.add(S); out.append(S)
    return out

def gauss(m): return 2 ** m - 1

class Layer:
    def __init__(self, n, k):
        self.k = k; self.S = subspaces(n, k); self.idx = {S: i for i, S in enumerate(self.S)}
        inter = np.array([[len(a & b) for b in self.S] for a in self.S])
        dim = np.rint(np.log2(inter)).astype(int)
        self.acq = (k - dim).astype(np.int64)
        self.rew = np.array([[gauss(k) - gauss(int(d)) for d in row] for row in dim], dtype=np.int64)
        self.smax = min(k, n - k)
        self.mem = {}
    def member(self, x):
        if x not in self.mem: self.mem[x] = np.array([x in S for S in self.S], bool)
        return self.mem[x]
    def dp(self, start, seq, C):
        INF = 10 ** 15; V = np.full(len(self.S), INF, dtype=np.int64); V[self.idx[start]] = 0
        for x in seq:
            V = (V[:, None] + C).min(0); V[~self.member(x)] = INF
        return int(V.min())

def rho(s): return s * 0.5 / (1 - 2.0 ** (-s))     # q = 2

def recency_greedy(init_list, ks, seq):
    lst = list(init_list)
    def flats():
        chosen = []
        for e in lst:
            if rank(chosen + [e]) > len(chosen):
                chosen.append(e)
                if len(chosen) == max(ks): break
        return [span(chosen[:k]) for k in ks]
    W = flats(); acq = [0] * len(ks); moves = [[] for _ in ks]
    for x in seq:
        lst = [x] + [e for e in lst if e != x]
        new = flats()
        for i, k in enumerate(ks):
            s = k - int(round(math.log2(len(W[i] & new[i])))); acq[i] += s
            if s: moves[i].append(s)
        assert all(new[i] <= new[i + 1] for i in range(len(ks) - 1)) and x in new[0]
        W = new
    return acq, moves

rowsB = []
for n, ks, L in [(4, (1, 2), 10), (4, (2, 3), 10), (5, (2, 3), 8), (5, (1, 3), 8)]:
    layers = [Layer(n, k) for k in ks]
    for trial in range(300 if n == 4 else 120):
        basis = [1 << j for j in range(n)]; perm = list(rng.permutation(basis))
        init = [int(v) for v in perm]
        seq = [int(x) for x in rng.integers(1, 2 ** n, size=L)]
        acq, moves = recency_greedy(init, ks, seq)
        starts = [span(init[:k]) for k in ks]
        Astar = [ly.dp(st, seq, ly.acq) for ly, st in zip(layers, starts)]
        Rstar = [ly.dp(st, seq, ly.rew) for ly, st in zip(layers, starts)]
        rg_rew = [2 ** (k - 1) * a for k, a in zip(ks, acq)]
        unit = all(set(m) <= {1} for m in moves)
        c1 = all(a <= k * (A + 1) for a, k, A in zip(acq, ks, Astar))               # Theorem 6
        c2 = all(R >= 2 ** (k - 1) * A / rho(ly.smax) - 1e-9 for R, k, A, ly in zip(Rstar, ks, Astar, layers))  # B1(a)
        kL = max(ks); rmax = max(rho(ly.smax) for ly in layers)
        bound = kL * rmax * sum(Rstar) + sum(k * 2 ** (k - 1) for k in ks)
        c3 = sum(rg_rew) <= bound + 1e-9
        rowsB.append(dict(n=n, ranks=str(ks), trial=trial, unit_moves=unit, thm6=c1, b1=c2, corollary=c3,
                          rg_rewrite=sum(rg_rew), sum_Rstar=sum(Rstar), bound=round(bound, 3),
                          ratio=round(sum(rg_rew) / max(1, sum(Rstar)), 3)))
ok = all(r['unit_moves'] and r['thm6'] and r['b1'] and r['corollary'] for r in rowsB)
print('Part B instances:', len(rowsB), 'all checks pass:', ok)
for key in sorted({(r['n'], r['ranks']) for r in rowsB}):
    sub = [r for r in rowsB if (r['n'], r['ranks']) == key]
    print(key, 'max RG/sum R* ratio', max(r['ratio'] for r in sub), 'bound factor k_L*rho', round(max(int(c) for c in key[1].strip('()').split(',')) * max(rho(min(int(c), key[0] - int(c))) for c in key[1].strip('()').split(',')), 3))
if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rowsB[0])); w.writeheader(); w.writerows(rowsB)
