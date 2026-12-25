"""Exact checks for COINCIDENCE.md. numpy only, offline.

Two-layer hierarchical closure caching on a finite lattice L. Layer i holds elements of height k_i; the states are
nested (W1 <= W2); a request x is served when x <= W1. A move A -> B in layer i costs cost_i(A, B), closed under
shortest paths, and nested moves keep nesting at every step. gap = nested OPT - (OPT_1 + OPT_2); gap >= 0 always.

Part 1, cost = height increment h(B) - h(A ^ B) (cost and capacity coincide):
        distributive lattices (down-sets of four posets) and subgroup lattices of five abelian p-groups.
Part 2, coincidence broken:
        (a) weighted valuation on a Boolean lattice (cost != capacity);
        (b) strictly concave function of the height distance on a Boolean lattice (bottom layer) and on GF(2)^5
            (top layer).
"""
import itertools, math, random, csv, sys
import numpy as np
INF = 1e18

def close(D):
    D = D.copy()
    for k in range(len(D)):
        D = np.minimum(D, D[:, [k]] + D[[k], :])
    return D

class SetLattice:
    def __init__(self, elems, height):
        self.E = list(elems); self.idx = {e: i for i, e in enumerate(self.E)}
        self.h = [height(e) for e in self.E]
    def level(self, k): return [e for e in self.E if self.h[self.idx[e]] == k]
    def height(self, e): return self.h[self.idx[e]]

class Instance:
    def __init__(self, L, ks, costs, members):
        self.S = [L.level(k) for k in ks]
        self.D = [close(np.array([[c(a, b) for b in S] for a in S], float)) for S, c in zip(self.S, costs)]
        self.pairs = [(i, j) for i, a in enumerate(self.S[0]) for j, b in enumerate(self.S[1]) if a <= b]
        self.P = close(np.array([[self.D[0][p[0], q[0]] + self.D[1][p[1], q[1]] for q in self.pairs] for p in self.pairs]))
        self.ok = [{x: np.array([members(x, a) for a in S]) for x in self.reqs(L, members)} for S in self.S]
        self.okp = {x: np.array([self.ok[0][x][p[0]] for p in self.pairs]) for x in self.ok[0]}
    @staticmethod
    def reqs(L, members): return Instance._reqs
    def dp(self, D, ok, s0, seq):
        V = np.full(len(D), INF); V[s0] = 0
        for x in seq:
            V = (V[:, None] + D).min(0); V[~ok[x]] = INF
        return V.min()
    def gap(self, seq, start):
        s1, s2 = start; sp = self.pairs.index((s1, s2))
        return (self.dp(self.P, self.okp, sp, seq) - self.dp(self.D[0], self.ok[0], s1, seq)
                - self.dp(self.D[1], self.ok[1], s2, seq))

def make(L, ks, costs, reqs, members):
    Instance._reqs = reqs
    return Instance(L, ks, costs, members)

def random_worst(inst, reqs, N, ln, rng):
    starts = inst.pairs; worst = 0.0
    for _ in range(N):
        seq = tuple(rng.choice(reqs) for _ in range(ln))
        worst = max(worst, inst.gap(seq, rng.choice(starts)))
    return worst

rows = []
rng = random.Random(20261225)
hcost = lambda L: (lambda a, b: L.height(b) - L.height(a & b))

# ---------- Part 1: coincident costs ----------
def downsets(n, rel):
    pred = {b: {a for (a, c) in rel if c == b} for b in range(n)}
    for _ in range(n):
        for b in range(n):
            for a in list(pred[b]): pred[b] |= pred[a]
    D = [frozenset(s) for r in range(n + 1) for s in itertools.combinations(range(n), r)
         if all(pred[x] <= set(s) for x in s)]
    return SetLattice(D, len)
posets = {'two chains 3+3': (6, {(0, 1), (1, 2), (3, 4), (4, 5)}),
          'V plus chain': (6, {(0, 1), (0, 2), (3, 4)}),
          'crown': (6, {(0, 3), (1, 3), (1, 4), (2, 4), (2, 5), (0, 5)}),
          'seven elements': (7, {(0, 2), (1, 2), (2, 5), (3, 5), (4, 6), (1, 6)})}
for name, (n, rel) in posets.items():
    L = downsets(n, rel); reqs = list(range(n))
    for ks in [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4)]:
        if not L.level(ks[0]) or not L.level(ks[1]): continue
        inst = make(L, ks, [hcost(L), hcost(L)], reqs, lambda x, a: x in a)
        rows.append(('distributive: ' + name, ks, 'height', random_worst(inst, reqs, 800, 10, rng)))

def subgroup_lattice(mods):
    G = list(itertools.product(*[range(m) for m in mods]))
    add = lambda x, y: tuple((a + b) % m for a, b, m in zip(x, y, mods))
    def gen(gs):
        S = {tuple(0 for _ in mods)}; fr = list(S)
        while fr:
            nf = []
            for s in fr:
                for g in gs:
                    t = add(s, g)
                    if t not in S: S.add(t); nf.append(t)
            fr = nf
        return frozenset(S)
    subs = {gen(gs) for r in range(3) for gs in itertools.combinations(G, r)}
    changed = True
    while changed:
        changed = False
        for A, B in itertools.combinations(list(subs), 2):
            C = gen(list(A | B))
            if C not in subs: subs.add(C); changed = True
    return G, subs
for mods, p in [((4, 4), 2), ((4, 2, 2), 2), ((8, 2), 2), ((9, 3), 3), ((4, 4, 2), 2)]:
    G, subs = subgroup_lattice(mods)
    L = SetLattice(subs, lambda H, p=p: int(round(math.log(len(H), p))))
    reqs = [g for g in G if any(g)]; top = int(round(math.log(len(G), p)))
    for ks in [(1, 2), (1, 3), (2, 3)]:
        if ks[1] >= top: continue
        inst = make(L, ks, [hcost(L), hcost(L)], reqs, lambda x, H: x in H)
        rows.append((f'abelian group Z{mods} ({len(subs)} subgroups)', ks, 'height', random_worst(inst, reqs, 600, 10, rng)))

# ---------- Part 2: coincidence broken ----------
def boolean(n): return SetLattice([frozenset(s) for r in range(n + 1) for s in itertools.combinations(range(n), r)], len)
def phi(s, p2): return 0 if s == 0 else (1 if s == 1 else p2 + (s - 2) * (p2 - 1))
B4, B6 = boolean(4), boolean(6)
w = (1, 2, 3, 4)
wc = lambda a, b: sum(w[e] for e in b - a)
inst = make(B4, (2, 3), [wc, wc], list(range(4)), lambda x, a: x in a)
st = (inst.S[0].index(frozenset({0, 1})), inst.S[1].index(frozenset({0, 1, 2})))
rows.append(('Boolean 4, weighted valuation w = (1,2,3,4)', (2, 3), 'requests 3,2,0,1,2', inst.gap((3, 2, 0, 1, 2), st)))
for p2 in (1.0, 1.25, 1.5, 1.75, 2.0):
    inst = make(B6, (2, 3), [lambda a, b, p2=p2: phi(len(b - a), p2), lambda a, b: len(b - a)], list(range(6)), lambda x, a: x in a)
    st = (inst.S[0].index(frozenset({0, 1})), inst.S[1].index(frozenset({0, 1, 2})))
    rows.append((f'Boolean 6, bottom cost phi(2) = {p2}', (2, 3), 'requests 2,3,4,5,0,1', inst.gap((2, 3, 4, 5, 0, 1), st)))
def span(vs):
    s = {0}
    for v in vs: s |= {x ^ v for x in s}
    return frozenset(s)
subs5 = {span(g) for r in range(6) for g in itertools.combinations(range(1, 32), r) if len(span(g)) == 2 ** r}
G5 = SetLattice(subs5, lambda S: int(round(math.log2(len(S)))))
reqs5 = list(range(1, 32))
inst = make(G5, (2, 3), [hcost(G5), lambda a, b: phi(G5.height(b) - G5.height(a & b), 1.5)], reqs5, lambda x, S: x in S)
worst = 0.0
for _ in range(600):
    seq = tuple(rng.choice(reqs5) for _ in range(9)); worst = max(worst, inst.gap(seq, rng.choice(inst.pairs)))
rows.append(('GF(2)^5, top cost phi(2) = 1.5', (2, 3), 'random, 600 sequences', worst))

for r in rows: print(r)
if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['lattice', 'ranks', 'costs or sequence', 'largest gap']); wr.writerows(rows)
