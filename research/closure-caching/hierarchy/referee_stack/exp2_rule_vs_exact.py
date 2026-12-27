"""Experiment 2: the nested rule (own implementation, random adapted bases, random common tie-break) against
independent exact solvers, on modular matroids, fixed random nested starts and free start."""
import sys, time, random, csv
D = '/mnt/user-data/outputs/pkg2/research/closure-caching/hierarchy/referee_stack'
sys.path.insert(0, D)
import numpy as np
import reflib as R


def build(name):
    if name == 'U(2,3)+U(2,3)':
        return R.Matroid([R.comp_uniform(2, 3), R.comp_uniform(2, 3)])
    if name == 'PG(2,2)+coloop':
        return R.Matroid([R.comp_pg(3, 2), R.comp_coloop()])
    if name == 'PG(2,2)+PG(1,3)':
        return R.Matroid([R.comp_pg(3, 2), R.comp_pg(2, 3)])
    if name == 'F7+PG(2,3)':
        return R.Matroid([R.comp_pg(3, 2), R.comp_pg(3, 3)])
    if name == 'NFPlane9+coloop':
        return R.Matroid([R.comp_nearfield_plane9(check=False)[0], R.comp_coloop()])
    if name == 'NFPlane9+U(2,3)':
        return R.Matroid([R.comp_nearfield_plane9(check=False)[0], R.comp_uniform(2, 3)])
    if name == 'PG(3,3)':
        return R.Matroid([R.comp_pg(4, 3)])
    if name == 'PG(4,2)':
        return R.Matroid([R.comp_pg(5, 2)])
    raise KeyError(name)


def random_seq(M, rng):
    L = rng.randint(1, 14)
    if rng.random() < 0.5:
        pool = list(range(M.n))
    else:
        pool = rng.sample(range(M.n), rng.randint(2, min(7, M.n)))
    return [rng.choice(pool) for _ in range(L)]


def run_config(name, ks, n_inst, seed, nested_max=4000, writer=None, budget_s=1e9):
    M = build(name)
    rng = random.Random(seed)
    LDs = [R.layer_data(M, k, 'meet') for k in ks]
    assert all(LD['metric'] for LD in LDs)
    nchains = len(R.build_chains(LDs))
    do_nested = nchains <= nested_max
    ND = None
    t0 = time.time()
    stats = dict(inst=0, layer_mismatch=0, nested_mismatch=0, nested_checked=0, flags_fail=0,
                 free_layer_mismatch=0, free_nested_mismatch=0, gap_nonzero=0, free_gap_nonzero=0)
    for it in range(n_inst):
        if time.time() - t0 > budget_s:
            break
        cs = [rng.choice([1, 2, 3, 7, 0.37]) for _ in ks]
        init = R.random_nested_chain(M, LDs, rng)
        seq = random_seq(M, rng)
        per, flags = R.run_rule(M, ks, init, seq, rng)
        opts = [R.single_opt(LD, seq, init[i]) for i, LD in enumerate(LDs)]
        lm = any(abs(p - o) > 1e-9 for p, o in zip(per, opts))
        stats['inst'] += 1
        stats['layer_mismatch'] += lm
        stats['flags_fail'] += not all(flags.values())
        # free start
        W0 = R.free_start_chain(M, ks, seq, rng)
        per_f, flags_f = R.run_rule(M, ks, W0, seq, rng)
        per_f = [p + k for p, k in zip(per_f, ks)]  # acquisition from nothing: k_i per layer
        opts_f = [R.single_opt(LD, seq, None) for LD in LDs]
        stats['free_layer_mismatch'] += any(abs(p - o) > 1e-9 for p, o in zip(per_f, opts_f))
        stats['flags_fail'] += not all(flags_f.values())
        nest = nest_f = None
        if do_nested:
            if ND is None:
                # every layer cost is a metric here (asserted above), so the chain cost (a positive sum of
                # metrics) is a metric and needs no shortest-path closure
                chs = R.build_chains(LDs)
                ND = dict(chains=chs, cpos={ch: i for i, ch in enumerate(chs)}, LDs=LDs)
            # weighted chain matrix: rebuild per weight vector (cheap relative to DP)
            chains = ND['chains']
            C = np.zeros((len(chains), len(chains)))
            for l, (LD, c) in enumerate(zip(LDs, cs)):
                a = np.array([ch[l] for ch in chains]); C += c * LD['raw'][np.ix_(a, a)]
            NDw = dict(ND); NDw['C'] = C; NDw['cs'] = cs
            nest = R.nested_opt(NDw, seq, init)
            nest_f = R.nested_opt(NDw, seq, None)
            rule_tot = sum(c * p for c, p in zip(cs, per))
            stats['nested_checked'] += 1
            stats['nested_mismatch'] += abs(nest - rule_tot) > 1e-9
            stats['gap_nonzero'] += abs(nest - sum(c * o for c, o in zip(cs, opts))) > 1e-9
            stats['free_nested_mismatch'] += abs(nest_f - sum(c * p for c, p in zip(cs, per_f))) > 1e-9
            stats['free_gap_nonzero'] += abs(nest_f - sum(c * o for c, o in zip(cs, opts_f))) > 1e-9
        if writer is not None:
            writer.writerow([name, ks, cs, [bin(w) for w in init], seq, per, opts, nest, per_f, opts_f, nest_f,
                             flags])
    stats['chains'] = nchains; stats['nested_exact'] = do_nested; stats['secs'] = round(time.time() - t0, 1)
    return {k: (int(v) if isinstance(v, (np.integer, np.bool_)) else v) for k, v in stats.items()}
