"""Experiment 5: (a) sabotaged rules must fail (detection power); (b) per-layer bases (no common basis);
(c) boundary cases; (d) Theorem P (nested follow-the-prediction) against exact per-layer optima."""
import sys, time, random, json
D = '/mnt/user-data/outputs/pkg2/research/closure-caching/hierarchy/referee_stack'
sys.path.insert(0, D)
import numpy as np, reflib as R

out = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); out.append(s)

F7PG = R.Matroid([R.comp_pg(3, 2), R.comp_pg(3, 3)])
P2P1 = R.Matroid([R.comp_pg(3, 2), R.comp_pg(2, 3)])
NF = R.Matroid([R.comp_nearfield_plane9(check=False)[0], R.comp_coloop()])
PGc = R.Matroid([R.comp_pg(3, 2), R.comp_coloop()])
U23 = R.Matroid([R.comp_uniform(2, 3), R.comp_uniform(2, 3)])

def rseq(M, rng, lo=3, hi=12):
    pool = rng.sample(range(M.n), rng.randint(3, min(7, M.n))) if rng.random() < 0.6 else list(range(M.n))
    return [rng.choice(pool) for _ in range(rng.randint(lo, hi))]

# (a), (b)
rng = random.Random(11)
for Mname, M, ks in [('PG(2,2)+PG(1,3)', P2P1, (2, 3, 4)), ('F7+PG(2,3)', F7PG, (2, 3)), ('NFPlane9+coloop', NF, (2, 3))]:
    LDs = [R.layer_data(M, k) for k in ks]
    for mode, plb in [('latest', False), ('noentry', False), ('entry', True)]:
        N = 150; sub = 0; nestfail = 0
        for _ in range(N):
            init = R.random_nested_chain(M, LDs, rng); seq = rseq(M, rng)
            per, fl = R.run_rule(M, ks, init, seq, rng, order_mode=mode, per_layer_basis=plb, check=False)
            opts = [R.single_opt(LD, seq, w) for LD, w in zip(LDs, init)]
            sub += any(a > b + 1e-9 for a, b in zip(per, opts)); nestfail += not fl['nested']
        log(f'(a/b) {Mname} ranks {ks}, order={mode}, per-layer basis={plb}: {N} instances, '
            f'some layer suboptimal {sub}, nesting violated at some step {nestfail}')

# (c) boundary cases with the correct rule against exact
rng = random.Random(12)
bcases = [('PG(2,2)+coloop', PGc, (1, 2), 'k_1 = 1'), ('PG(2,2)+coloop', PGc, (2, 4), 'top layer full rank'),
          ('PG(2,2)+coloop', PGc, (3, 3), 'equal ranks'), ('PG(2,2)+coloop', PGc, (1, 1, 4), 'equal ranks, k=1, full'),
          ('U(2,3)+U(2,3)', U23, (2, 2, 3, 3), 'two pairs of equal ranks'),
          ('PG(2,2)+PG(1,3)', P2P1, (1, 2, 3, 4, 5), 'all ranks incl. full'),
          ('NFPlane9+coloop', NF, (1, 2, 3, 4), 'all ranks incl. full')]
for Mname, M, ks, label in bcases:
    LDs = [R.layer_data(M, k) for k in ks]
    N = 100; bad = 0; flagbad = 0; L0 = 0
    for it in range(N):
        init = R.random_nested_chain(M, LDs, rng)
        seq = [] if it < 3 else ([rng.randrange(M.n)] if it < 8 else rseq(M, rng, 2, 10))
        per, fl = R.run_rule(M, ks, init, seq, rng)
        opts = [R.single_opt(LD, seq, w) for LD, w in zip(LDs, init)]
        bad += any(abs(a - b) > 1e-9 for a, b in zip(per, opts)); flagbad += not all(fl.values())
    log(f'(c) {Mname} ranks {ks} ({label}): {N} instances incl. 3 of length 0 and 5 of length 1: '
        f'rule != OPT_i in {bad}, Lemma B / cost / nesting flag failures {flagbad}')

# (d) Theorem P
def ftp(M, ks, init, pred, actual, rng):
    # schedule of the rule on the predicted sequence
    W = list(init); sched = []
    for t, x in enumerate(pred):
        W, _, _ = R.rule_step(M, W, ks, x, pred[t + 1:], rng, check=False); sched.append(list(W))
    cur = list(init); per = [0] * len(ks); reps = 0
    for t, x in enumerate(actual):
        tgt = sched[t]
        per = [p + (k - M.rank_of[c & g]) for p, k, c, g in zip(per, ks, cur, tgt)]; cur = list(tgt)
        if not (cur[0] >> x) & 1:
            new, cst, fl = R.rule_step(M, cur, ks, x, [], rng, order_mode='noentry')
            assert fl['nested'] and fl['cost']
            per = [p + c for p, c in zip(per, cst)]; cur = new; reps += 1
        assert (cur[0] >> x) & 1 and all(cur[i] & ~cur[i + 1] == 0 for i in range(len(ks) - 1))
    return per, reps

rng = random.Random(13)
for Mname, M, ks in [('F7+PG(2,3)', F7PG, (2, 3)), ('NFPlane9+coloop', NF, (2, 3)), ('PG(2,2)+PG(1,3)', P2P1, (2, 3, 4)),
                     ('F7+PG(2,3)', F7PG, (2, 3, 5))]:
    LDs = [R.layer_data(M, k) for k in ks]
    N = 150; viol = 0; viol_step = 0; worst = 0.0; maxrep_excess = 0
    for _ in range(N):
        init = R.random_nested_chain(M, LDs, rng); actual = rseq(M, rng, 4, 14)
        pred = list(actual); eta = rng.randint(1, min(4, len(actual)))
        for pos in rng.sample(range(len(actual)), eta):
            pred[pos] = rng.choice([e for e in range(M.n) if e != actual[pos]])
        eta = sum(a != b for a, b in zip(pred, actual))
        per, reps = ftp(M, ks, init, pred, actual, rng)
        oa = [R.single_opt(LD, actual, w) for LD, w in zip(LDs, init)]
        op = [R.single_opt(LD, pred, w) for LD, w in zip(LDs, init)]
        maxrep_excess = max(maxrep_excess, reps - eta)
        for i in range(len(ks)):
            if per[i] > oa[i] + 4 * eta + 1e-9:
                viol += 1
            if per[i] > op[i] + 2 * eta + 1e-9 or op[i] > oa[i] + 2 * eta + 1e-9:
                viol_step += 1
            worst = max(worst, (per[i] - oa[i]) / eta)
    log(f'(d) Theorem P on {Mname} ranks {ks}: {N} instances, eta in 1..4; layer violations of FTP_i <= OPT_i(a)+4eta: {viol}; '
        f'violations of either proof step (FTP_i <= OPT_i(p)+2eta, OPT_i(p) <= OPT_i(a)+2eta): {viol_step}; '
        f'max (FTP_i - OPT_i(a))/eta = {worst:.3f}; repairs - eta max = {maxrep_excess}')

open(D + '/out_05_sabotage_boundary_predictions.txt', 'w').write('\n'.join(out))
