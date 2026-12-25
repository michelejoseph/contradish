"""Reproduce every table of LEARNING_GEOMETRY.md (confidential, 2026-12-24).
Run from this folder: python3 geo_reproduce.py [outdir]   (numpy, pandas; offline; about 15 minutes, mostly PG(5,2)).
Loads found_lib.py, geo_learn.py and geo_runs.py from this folder."""
import os, sys, itertools, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'results')
os.makedirs(OUT, exist_ok=True)
for f in ('found_lib.py', 'geo_learn.py', 'geo_runs.py'):
    exec(open(os.path.join(HERE, f)).read())
import pandas as pd
t0 = time.time()
POL = [('free, no checks', dict(prior='memo', verify=False)), ('memo of answers', dict(prior='memo')),
       ('rules, no lifting', dict(prior='rules', lift=False)), ('rules + lifted exclusions', dict(prior='rules', lift=True)),
       ('linear, no exclusions', dict(prior='linear', nogoods=False)), ('linear, no lifting', dict(prior='linear', lift=False)),
       ('linear + lifted exclusions', dict(prior='linear', lift=True)),
       ('linear + lifted + global completeness', dict(prior='linear', lift=True, complete='global')),
       ('linear + lifted + region certificates', dict(prior='linear', lift=True, complete='regions')),
       ('deliberate upfront learner', dict(deliberate=True))]
rows = []
for name, M, m, T in [('PG(3,2)', pg_binary(4), 2, 6000), ('PG(4,2)', pg_binary(5), 2, 20000), ('PG(3,2) m3', pg_binary(4), 3, 10000),
                      ('K7 graphic', Graphic(list(itertools.combinations(range(7), 2))), 2, 15000),
                      ('random binary n24 r6', rand_binary(24, 6, random.Random(4)), 2, 15000)]:
    for seed in range(2): rows += run_inst(name, M, m, T, seed, POL)
pd.DataFrame(rows).to_csv(f'{OUT}/G1_learning_curves.csv', index=False)
POL5 = [('memo of answers', dict(prior='memo')), ('rules + lifted exclusions', dict(prior='rules', lift=True)),
        ('linear + lifted exclusions', dict(prior='linear', lift=True)),
        ('linear + lifted + global completeness', dict(prior='linear', lift=True, complete='global')),
        ('linear + lifted + region certificates', dict(prior='linear', lift=True, complete='regions')),
        ('deliberate upfront learner', dict(deliberate=True))]
pd.DataFrame(run_inst('PG(5,2)', pg_binary(6), 2, 30000, 0, POL5)).to_csv(f'{OUT}/G2_learning_curves_PG52.csv', index=False)
pts = [v for v in itertools.product(range(3), repeat=3) if any(v) and v[next(i for i, x in enumerate(v) if x)] == 1]
P23 = Ter(pts, 3)
POLM = [('rules + lifted exclusions (sound for all)', dict(prior='rules', lift=True)),
        ('linear + lifted, wrong binary prior', dict(prior='linear', lift=True)),
        ('linear + lifted + regions, wrong binary prior', dict(prior='linear', lift=True, complete='regions')),
        ('linear + lifted, wrong prior, spot checks 2%', dict(prior='linear', lift=True, spot=0.02, rng=random.Random(9))),
        ('linear + lifted, wrong prior, spot checks 10%', dict(prior='linear', lift=True, spot=0.10, rng=random.Random(9)))]
rows = []
for seed in range(3): rows += run_inst('PG(2,3) truth', P23, 2, 8000, seed, POLM)
pd.DataFrame(rows).to_csv(f'{OUT}/G3_wrong_prior_PG23.csv', index=False)
M = pg_binary(5); rows = []
POLD = [('memo of answers', dict(prior='memo')), ('rules + lifted exclusions', dict(prior='rules', lift=True)),
        ('linear + lifted exclusions', dict(prior='linear', lift=True)), ('linear + lifted + region certificates', dict(prior='linear', lift=True, complete='regions'))]
for seed in range(3):
    g = random.Random(100 + seed)
    a = g.randrange(1, 32); sub = [i for i in range(31) if bin((i + 1) & a).count('1') % 2 == 0]
    half1 = [g.choice(sub) for _ in range(10000)]; half2 = [g.randrange(31) for _ in range(10000)]
    acq_o, trace = omniscient_fifo(M, 2, half1 + half2); _, trace2 = omniscient_fifo(M, 2, half2)
    for pname, kw in POLD:
        A = make(M, 2, kw)
        for e, tr in zip(half1, trace[:10000]): A.request(e, tr)
        c1 = A.O.calls; s1 = A.c['success']
        for e, tr in zip(half2, trace[10000:]): A.request(e, tr)
        B = make(M, 2, kw)
        for e, tr in zip(half2, trace2): B.request(e, tr)
        rows.append(dict(seed=seed, policy=pname, sub_size=len(sub), calls_first_half=c1, successes_first_half=s1,
                         calls_second_half_continuing=A.O.calls - c1, calls_second_half_fresh=B.O.calls,
                         successes_second_half_continuing=A.c['success'] - s1, successes_fresh=B.c['success'],
                         errors=A.c['errors'] + B.c['errors']))
pd.DataFrame(rows).to_csv(f'{OUT}/G4_drift_transfer_PG42.csv', index=False)
# G5: calls per request by window (from G1)
G = pd.read_csv(f'{OUT}/G1_learning_curves.csv').sort_values(['instance', 'seed', 'policy', 't'])
G['d_calls'] = G.groupby(['instance', 'seed', 'policy']).calls.diff().fillna(G.calls)
G['d_t'] = G.groupby(['instance', 'seed', 'policy']).t.diff().fillna(G.t)
G['calls_per_request'] = G.d_calls / G.d_t; G['window'] = G.groupby(['instance', 'seed', 'policy']).cumcount() + 1
keep = ['memo of answers', 'rules + lifted exclusions', 'linear + lifted exclusions', 'linear + lifted + region certificates', 'deliberate upfront learner']
G[G.policy.isin(keep) & G.window.isin([1, 2, 5, 10, 20])].groupby(['instance', 'policy', 'window']).calls_per_request.mean().unstack('window').round(4).to_csv(f'{OUT}/G5_calls_per_request_by_window.csv')
# G6: oracle calls and requests between consecutive discoveries
rows = []
for name, M, T in [('PG(4,2)', pg_binary(5), 20000), ('K7 graphic', Graphic(list(itertools.combinations(range(7), 2))), 15000), ('PG(3,2)', pg_binary(4), 6000)]:
    for seed in range(2):
        rng = random.Random(seed); seq = [rng.randrange(M.n) for _ in range(T)]; _, trace = omniscient_fifo(M, 2, seq)
        for pname, kw in [('memo of answers', dict(prior='memo')), ('rules + lifted exclusions', dict(prior='rules', lift=True)),
                          ('linear + lifted exclusions', dict(prior='linear', lift=True)), ('linear + lifted + region certificates', dict(prior='linear', lift=True, complete='regions'))]:
            A = make(M, 2, kw); last_calls = 0; last_t = 0; k = 0
            for t, (e, tr) in enumerate(zip(seq, trace), 1):
                before = A.c['success']; A.request(e, tr)
                if A.c['success'] > before:
                    k += 1; rows.append(dict(instance=name, seed=seed, policy=pname, discovery=k, t=t, calls_since_last=A.O.calls - last_calls, requests_since_last=t - last_t))
                    last_calls = A.O.calls; last_t = t
            rows.append(dict(instance=name, seed=seed, policy=pname, discovery='after last', t=T, calls_since_last=A.O.calls - last_calls, requests_since_last=T - last_t))
pd.DataFrame(rows).to_csv(f'{OUT}/G6_cost_per_discovery.csv', index=False)
print('done in', round(time.time() - t0, 1), 's')
