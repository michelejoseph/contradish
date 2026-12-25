"""Reproduce every table in research/closure-caching/foundations/ (confidential, 2026-12-24).
Run from this folder:  python3 reproduce.py  [outdir]   (needs numpy, pandas, scipy; offline; about 2 minutes).
Loads found_lib.py and found_value.py from the same folder."""
import os, sys, time, itertools, random
import numpy as np, pandas as pd
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'results')
os.makedirs(OUT, exist_ok=True)
exec(open(os.path.join(HERE, 'found_lib.py')).read())
exec(open(os.path.join(HERE, 'found_value.py')).read())
t0 = time.time(); KEY = {}

# F0: learners against exhaustive rank comparison
rng = random.Random(1); rows = []
for trial in range(40):
    kind = trial % 4
    M, name = [(lambda: (rand_binary(10, 4, rng), 'binary n10 r4')), (lambda: (rand_graphic(5, 8, rng), 'graphic n8 r4')),
               (lambda: (rand_ternary(9, 4, rng), 'ternary n9 r4')), (lambda: (rand_binary(9, 5, rng), 'binary n9 r5'))][kind]()
    O = Oracle(M); B, mB = learn_basis(O, M.n); supp = learn_supports(O, M.n, B, mB); cb = O.calls
    bin_ok = same_matroid(binary_model(M.n, B, mB, supp), M)
    val, cs, mc = learn_signs(O, M.n, B, mB, supp); ter_ok = same_matroid(ternary_model(M.n, B, mB, supp, val), M)
    rho = len(B); rows.append(dict(family=name, n=M.n, rho=rho, calls_binary=cb, n_plus_rho_nullity=M.n + rho * (M.n - rho),
                                   binary_model_exact=bin_ok, sign_calls=cs, ternary_model_exact=ter_ok, max_cycle_rows=mc))
F0 = pd.DataFrame(rows); F0.to_csv(f'{OUT}/F0_learner_tests.csv', index=False)
KEY['F0_calls_equal_n_plus_rho_nu'] = float((F0.calls_binary == F0.n_plus_rho_nullity).mean())

# F1: matched-cost policy comparison
instances = {'binary n16 r5': lambda g: rand_binary(16, 5, g), 'graphic n15 r6': lambda g: rand_graphic(7, 15, g),
             'ternary n14 r5': lambda g: rand_ternary(14, 5, g), 'sparse paving n14 r5': lambda g: rand_sparse_paving(14, 5, g),
             'relaxed AG(3,2) n8 r4': lambda g: Relaxed(AG32(), circuit_hyperplanes(AG32())[g.randrange(14)])}
CK = [10, 30, 100, 300, 1000, 1500]; T = 1500; out = []
for iname, mk in instances.items():
    for seed in range(3):
        for local in (False, True):
            g = random.Random(1000 * seed + 7); M = mk(g)
            Q = workload(M.n, M.r, T, random.Random(seed * 31 + local), local)
            truth = [M.rank(S | 1 << e) == M.rank(S) for S, e in Q]; lb = flippable_lb(M, Q)
            for P in make_policies(M, random.Random(seed)):
                setup = P.O.calls; errs = 0
                for t, (S, e) in enumerate(Q, 1):
                    if P.answer(S, e) != truth[t - 1]: errs += 1
                    if t in CK:
                        out.append(dict(instance=iname, seed=seed, workload='local' if local else 'uniform', policy=P.name, t=t,
                                        oracle_calls=P.O.calls, setup_calls=setup, ops=P.ops, storage_bits=P.storage(), errors=errs,
                                        refuted_at=getattr(P, 'refuted_at', None), yes_rate=float(np.mean(truth[:t])), flip_lb=lb))
F1 = pd.DataFrame(out); F1.to_csv(f'{OUT}/F1_policies.csv', index=False)
led = F1[F1.t.isin([100, 1500])].groupby(['instance', 'workload', 'policy', 't']).agg(
    calls=('oracle_calls', 'mean'), ops=('ops', 'mean'), bits=('storage_bits', 'mean'), errors=('errors', 'mean')).reset_index()
for c in (0, 1e-3, 1e-2): led[f'total_at_op_price_{c}'] = led.calls + c * led.ops
led.to_csv(f'{OUT}/F1b_ledger.csv', index=False)

# F3: zero reuse on U(5,14); value of positive findings under the sparse-paving prior
rows = []
for truth_name in ('uniform U(5,14)', 'sparse paving, maximal circuit-hyperplane set'):
    for seed in range(3):
        g = random.Random(1000 * seed + 7)
        M = SparsePaving(14, 5, []) if truth_name.startswith('uniform') else rand_sparse_paving(14, 5, g)
        allX = [sum(1 << i for i in c) for c in itertools.combinations(range(14), 5)]
        h = random.Random(seed); Q = []
        for _ in range(3000):
            X = h.choice(allX); x = h.choice(list(bits(X))); Q.append((X ^ (1 << x), x))
        truth = [M.rank(S | 1 << e) == M.rank(S) for S, e in Q]; lb = flippable_lb(M, Q); distinct = len({S | 1 << e for S, e in Q})
        for P in [Memo(M, random.Random(0)), Axiom(M, random.Random(0)), EBL(M, random.Random(0), False), SPPrior(M, random.Random(0), 5)]:
            errs = sum(P.answer(S, e) != tr for (S, e), tr in zip(Q, truth))
            rows.append(dict(truth=truth_name, seed=seed, policy=P.name, oracle_calls=P.O.calls, distinct_r_sets=distinct,
                             flip_lower_bound=lb, errors=errs, circuit_hyperplanes=len(M.CH),
                             answers_certified_by_positive_findings=getattr(P, 'free_by_pos', None)))
F3 = pd.DataFrame(rows); F3.to_csv(f'{OUT}/F3_zero_reuse_and_positive_findings.csv', index=False)

# F4: ternary sign queries as refutations of the binary hypothesis
rows = []; rng = random.Random(5)
for trial in range(60):
    n, rho = (9, 4) if trial % 2 else (12, 5)
    M = rand_ternary(n, rho, rng); O = Oracle(M); B, mB = learn_basis(O, n); supp = learn_supports(O, n, B, mB)
    Mb = binary_model(n, B, mB, supp); is_bin = same_matroid(Mb, M); rec = []
    class Rec:
        def __init__(s, O): s.O = O
        def rank(s, m):
            v = s.O.rank(m); rec.append((m, v)); return v
    val, c, _ = learn_signs(Rec(O), n, B, mB, supp)
    ref = [i for i, (m, v) in enumerate(rec) if Mb.rank(m) != v]
    rows.append(dict(n=n, rho=rho, truth_is_binary=is_bin, support_calls=n + rho * (n - rho), sign_calls=c,
                     sign_queries_refuting_binary=len(ref), first_refuting_sign_query=(ref[0] + 1) if ref else None))
F4 = pd.DataFrame(rows); F4.to_csv(f'{OUT}/F4_binary_refutation_by_sign_queries.csv', index=False)

# F5: all 67 linear knowledge states of the Fano plane, cache rank 2
F7cols = [1, 2, 4, 3, 5, 6, 7]; n = 7; Z = relation_space(F7cols, n)
subs = {frozenset([0])}; frontier = [frozenset([0])]
while frontier:
    nxt = []
    for S in frontier:
        for z in Z:
            if z not in S:
                Tt = span(list(S) + [z])
                if Tt not in subs: subs.add(Tt); nxt.append(Tt)
    frontier = nxt
subs = sorted(subs, key=lambda S: (len(S), sorted(S)))
seqs = np.random.default_rng(11).integers(0, n, size=(400, 40)); m = 2; st = {}
for S in subs: st[S] = state_metrics(KR(n, S), m, seqs)[0]
pd.DataFrame([dict(dim_R=len(reduce_basis(S)), short_relations=sum(1 for z in S if pc(z) == 3), **st[S]) for S in subs]).to_csv(f'{OUT}/F5_fano_states.csv', index=False)
w3 = lambda S: sum(1 for z in S if pc(z) == 3)
edges = []
for S in subs:
    for Tt in subs:
        if len(Tt) == 2 * len(S) and S <= Tt:
            a, b = st[S], st[Tt]
            edges.append(dict(S=S, dim_from=len(reduce_basis(S)), d_opt=a['opt_per_request'] - b['opt_per_request'],
                              d_online=a['online_per_request'] - b['online_per_request'], d_cap=b['capacity_max'] - a['capacity_max'],
                              d_capmean=b['capacity_mean'] - a['capacity_mean'], d_level=a['level_game_top'] - b['level_game_top'],
                              d_packing=a['packing_ratio_m2'] - b['packing_ratio_m2'], d_ratio=a['empirical_ratio'] - b['empirical_ratio'],
                              d_short_circuits=w3(Tt) - w3(S)))
ED = pd.DataFrame(edges); ED.drop(columns=['S']).to_csv(f'{OUT}/F5_fano_edges.csv', index=False)
res = []
for key, g in ED.groupby(ED['S'].map(lambda s: tuple(sorted(s)))):
    if len(g) < 2 or g.d_opt.max() - g.d_opt.min() < 1e-12: continue
    best = g.d_opt.max()
    for proxy in ('d_cap', 'd_capmean', 'd_level', 'd_packing', 'd_ratio', 'd_short_circuits'):
        pick = g.loc[g[proxy].idxmax(), 'd_opt']
        rs = spearmanr(g[proxy], g.d_opt).correlation if g[proxy].nunique() > 1 else np.nan
        res.append(dict(proxy=proxy, regret=best - pick, picks_best=abs(best - pick) < 1e-12, spearman=rs))
pd.DataFrame(res).to_csv(f'{OUT}/F5_fano_predictors.csv', index=False)
sq = []
for S in subs:
    ups = [Tt for Tt in subs if len(Tt) == 2 * len(S) and S <= Tt]
    for T1, T2 in itertools.combinations(ups, 2):
        U = frozenset(span(list(T1 | T2)))
        if len(U) == 4 * len(S):
            for key in ('opt_per_request', 'online_per_request'):
                sq.append(dict(dim_from=len(reduce_basis(S)), metric=key, interaction=st[T1][key] + st[T2][key] - st[S][key] - st[U][key]))
pd.DataFrame(sq).to_csv(f'{OUT}/F5_fano_squares.csv', index=False)
def flags(S):
    ups = [Tt for Tt in subs if len(Tt) == 2 * len(S) and S <= Tt]
    return [[S]] if not ups else [[S] + f for Tt in ups for f in flags(Tt)]
FL = flags(frozenset([0])); comp = []
for ci, f in enumerate(FL):
    for k in range(1, len(f)):
        comp.append(dict(chain=ci, step=k, d_opt=st[f[k - 1]]['opt_per_request'] - st[f[k]]['opt_per_request'],
                         d_online=st[f[k - 1]]['online_per_request'] - st[f[k]]['online_per_request']))
CP = pd.DataFrame(comp); CP.to_csv(f'{OUT}/F5_fano_chain_steps.csv', index=False)
grp = pd.DataFrame([dict(short=tuple(sorted(z for z in S if pc(z) == 3)), opt=st[S]['opt_per_request'], online=st[S]['online_per_request']) for S in subs]).groupby('short')
KEY['F5_short_relation_groups'] = int(grp.ngroups)
KEY['F5_max_within_group_spread'] = float(max((grp.opt.max() - grp.opt.min()).max(), (grp.online.max() - grp.online.min()).max()))
mm = CP.groupby('step').d_opt.mean().values; KEY['F5_mean_marginal_opt_by_step'] = [round(x, 5) for x in mm]

# F6: random discovery chains in PG(3,2) and PG(2,3)
def nullspace_mod(cols, n, q, rho):
    A = [[cols[i][r] % q for i in range(n)] for r in range(rho)]; piv = []; r = 0
    for c in range(n):
        p = next((i for i in range(r, rho) if A[i][c] % q), None)
        if p is None: continue
        A[r], A[p] = A[p], A[r]; inv = pow(A[r][c], q - 2, q); A[r] = [(x * inv) % q for x in A[r]]
        for i in range(rho):
            if i != r and A[i][c]: f = A[i][c]; A[i] = [(a - f * b) % q for a, b in zip(A[i], A[r])]
        piv.append(c); r += 1
        if r == rho: break
    free = [c for c in range(n) if c not in piv]; basis = []
    for fc in free:
        z = [0] * n; z[fc] = 1
        for i, p_ in enumerate(piv): z[p_] = (-A[i][fc]) % q
        basis.append(tuple(z))
    return basis
class KRq(Mat):
    def __init__(s, n, Rb, q): super().__init__(n); s.Rb = list(Rb); s.q = q; s.d = len(Rb)
    def _rank(s, m): return gf3_rank(s.Rb + [tuple(1 if j == i else 0 for j in range(s.n)) for i in bits(m)], s.n) - s.d
def pg_points(dim, q):
    return [v for v in itertools.product(range(q), repeat=dim) if any(v) and v[next(i for i, x in enumerate(v) if x)] == 1]
def random_flag(Zb, q, n, nu, g):
    while True:
        vecs = []
        for row in [[g.randrange(q) for _ in range(nu)] for _ in range(nu)]:
            if q == 2:
                v = 0
                for a, z in zip(row, Zb):
                    if a: v ^= z
            else: v = tuple(sum(a * z[i] for a, z in zip(row, Zb)) % q for i in range(n))
            vecs.append(v)
        if (gf2_rank(vecs) if q == 2 else gf3_rank(vecs, n)) == nu: return vecs
def run_chains(name, q, dim, nchains, N, L, m, seed):
    pts = pg_points(dim, q); n = len(pts); seqs = np.random.default_rng(seed).integers(0, n, size=(N, L)); out = []
    Zb = reduce_basis(relation_space([sum(b << i for i, b in enumerate(v)) for v in pts], n)) if q == 2 else nullspace_mod(pts, n, q, dim)
    nu = len(Zb)
    for c in range(nchains):
        vecs = random_flag(Zb, q, n, nu, random.Random(seed * 100 + c))
        for k in range(nu + 1):
            K = KR(n, span(vecs[:k])) if q == 2 else KRq(n, vecs[:k], q)
            Fl = flats_upto(K, m); top = [F for F in Fl if K.rank(F) == m]
            out.append(dict(geometry=name, chain=c, step=k, opt=opt_dp(K, m, seqs).mean() / L, online=fifo_online(K, m, seqs).mean() / L,
                            cap_mean=float(np.mean([pc(F) for F in top]))))
    return pd.DataFrame(out)
CH = pd.concat([run_chains('PG(3,2)', 2, 4, 30, 120, 40, 2, 5), run_chains('PG(2,3)', 3, 3, 30, 120, 40, 2, 6)], ignore_index=True)
CH['d_opt'] = -CH.groupby(['geometry', 'chain']).opt.diff(); CH['d_online'] = -CH.groupby(['geometry', 'chain']).online.diff()
CH.to_csv(f'{OUT}/F6_chains_PG32_PG23.csv', index=False)

# F7: expected number of short relations known after d uniformly random discoveries
def weight_profile_check(name, q, dim, trials, seed):
    pts = pg_points(dim, q); n = len(pts); g = random.Random(seed)
    if q == 2:
        Zall = relation_space([sum(b << i for i, b in enumerate(v)) for v in pts], n); Zb = reduce_basis(Zall); A3 = sum(1 for z in Zall if pc(z) == 3)
    else:
        Zb = nullspace_mod(pts, n, q, dim); A3 = 0
        for coef in itertools.product(range(q), repeat=len(Zb)):
            if sum(1 for i in range(n) if sum(c * z[i] for c, z in zip(coef, Zb)) % q) == 3: A3 += 1
    nu = len(Zb); rows = []
    for d in range(nu + 1):
        cnt = []
        for t in range(trials):
            vecs = random_flag(Zb, q, n, nu, g)[:d]
            if q == 2: c = sum(1 for z in span(vecs) if pc(z) == 3)
            else: c = sum(1 for co in itertools.product(range(q), repeat=d)
                          if sum(1 for i in range(n) if sum(a * x[i] for a, x in zip(co, vecs)) % q) == 3)
            cnt.append(c)
        rows.append(dict(geometry=name, d=d, mean_short=float(np.mean(cnt)), predicted=A3 * (q ** d - 1) / (q ** nu - 1), A3=A3, nu=nu, trials=trials))
    return pd.DataFrame(rows)
pd.concat([weight_profile_check('PG(3,2)', 2, 4, 200, 1), weight_profile_check('PG(2,3)', 3, 3, 30, 2)], ignore_index=True).to_csv(f'{OUT}/F7_short_relation_law.csv', index=False)
pd.Series(KEY).to_json(f'{OUT}/key_numbers.json', indent=1)
print('done in', round(time.time() - t0, 1), 's'); print(KEY)
