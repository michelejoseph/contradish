"""Experiment 6: (a) is the authors' 'relaxed' nested solver (per-layer shortest-path closure BEFORE building chain
costs) the same as the exact nested model (raw per-layer costs, closure over valid chains)? Only matters where a
layer cost is not a metric (non-modular). (b) hill-climbing for a gap in modular matroids."""
import sys, time, random, itertools
D = '/mnt/user-data/outputs/pkg2/research/closure-caching/hierarchy/referee_stack'
sys.path.insert(0, D)
import numpy as np, reflib as R

out = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); out.append(s)

def comp_graphic(nv):
    edges = list(itertools.combinations(range(nv), 2))
    def parts(s):
        if not s:
            yield []; return
        f, rest = s[0], s[1:]
        for P in parts(rest):
            for i in range(len(P)):
                yield P[:i] + [[f] + P[i]] + P[i + 1:]
            yield [[f]] + P
    fl = []
    for P in parts(list(range(nv))):
        blk = {v: i for i, b in enumerate(P) for v in b}
        fl.append((sum(1 << i for i, (a, b) in enumerate(edges) if blk[a] == blk[b]), nv - len(P)))
    return dict(n=len(edges), flats=fl, name=f'M(K{nv})')

mats = {'U(4,6)+p': R.Matroid([R.comp_uniform(4, 6), R.comp_coloop()]),
        'M(K5)': R.Matroid([comp_graphic(5)]),
        'M(K4)+p': R.Matroid([comp_graphic(4), R.comp_coloop()]),
        'U(3,5)+p': R.Matroid([R.comp_uniform(3, 5), R.comp_coloop()])}
for nm, M in mats.items():
    for k in range(1, M.r):
        for cost in ['meet', 'join']:
            LD = R.layer_data(M, k, cost)
            if not LD['metric']:
                bad = int((LD['closed'] < LD['raw']).sum())
                log(f'(a) {nm} rank-{k} layer, cost={cost}: raw cost is NOT triangle-closed ({bad} ordered pairs shortened)')

rng = random.Random(21)
for nm, ks, cost in [('U(4,6)+p', (3, 4), 'meet'), ('U(4,6)+p', (2, 4), 'meet'), ('U(4,6)+p', (2, 3, 4), 'meet')]:
    M = mats[nm]
    LDs = [R.layer_data(M, k, cost) for k in ks]
    NDx = R.nested_data(LDs, [1] * len(ks), relaxed=False)
    NDr = R.nested_data(LDs, [1] * len(ks), relaxed=True)
    diffC = int((NDr['C'] < NDx['C'] - 1e-9).sum())
    N = 3000; differ = 0; gap_x = 0; gap_r = 0; gap_only_x = 0
    for _ in range(N):
        init = R.random_nested_chain(M, LDs, rng); seq = [rng.randrange(M.n) for _ in range(rng.randint(4, 11))]
        nx = R.nested_opt(NDx, seq, init); nr = R.nested_opt(NDr, seq, init)
        s = sum(R.single_opt(LD, seq, w) for LD, w in zip(LDs, init))
        differ += abs(nx - nr) > 1e-9; gx = nx - s > 1e-9; gr = nr - s > 1e-9
        gap_x += gx; gap_r += gr; gap_only_x += gx and not gr
    log(f'(a) {nm} ranks {ks} cost={cost}: chain pairs where relaxed cost < exact cost: {diffC}; over {N} random fixed-start '
        f'instances: nested optimum differs {differ}, gap (exact model) {gap_x}, gap (relaxed model) {gap_r}, '
        f'gap only visible in exact model {gap_only_x}')

# (b) hill-climbing for a gap in modular matroids, fixed random start, weights (1,1)
def hill(M, ks, restarts, steps, L, seed):
    rng = random.Random(seed)
    LDs = [R.layer_data(M, k) for k in ks]
    chs = R.build_chains(LDs)
    ND = dict(chains=chs, cpos={c: i for i, c in enumerate(chs)}, LDs=LDs, cs=[1] * len(ks))
    C = np.zeros((len(chs), len(chs)))
    for l, LD in enumerate(LDs):
        a = np.array([c[l] for c in chs]); C += LD['raw'][np.ix_(a, a)]
    ND['C'] = C
    best = -1; evals = 0
    for _ in range(restarts):
        init = R.random_nested_chain(M, LDs, rng)
        pool = rng.sample(range(M.n), rng.randint(3, 8))
        seq = [rng.choice(pool) for _ in range(L)]
        def score(s):
            n = R.nested_opt(ND, s, init); o = sum(R.single_opt(LD, s, w) for LD, w in zip(LDs, init))
            # secondary score: how 'tight' the instance is (number of distinct optimal values ~ cost), to drift
            return n - o, n
        g = score(seq); evals += 1
        for _ in range(steps):
            s2 = list(seq); s2[rng.randrange(L)] = rng.choice(pool if rng.random() < 0.7 else range(M.n))
            g2 = score(s2); evals += 1
            if g2 >= g:
                seq, g = s2, g2
        best = max(best, g[0])
    return best, evals

for nm, mk, ks in [('NFPlane9+coloop', lambda: R.Matroid([R.comp_nearfield_plane9(check=False)[0], R.comp_coloop()]), (2, 3)),
                   ('F7+PG(2,3)', lambda: R.Matroid([R.comp_pg(3, 2), R.comp_pg(3, 3)]), (2, 3)),
                   ('PG(2,2)+PG(1,3)', lambda: R.Matroid([R.comp_pg(3, 2), R.comp_pg(2, 3)]), (2, 3, 4))]:
    t = time.time()
    b, ev = hill(mk(), ks, restarts=12, steps=60, L=12, seed=7)
    log(f'(b) hill-climb for a gap, {nm} ranks {ks}: {ev} exact evaluations, largest gap found {b} ({time.time()-t:.0f}s)')
open(D + '/out_06_solver_model_and_hillclimb.txt', 'w').write('\n'.join(out))
