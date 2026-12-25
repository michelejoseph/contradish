"""Reproduce every table of MODULAR.md (confidential, 2026-12-24). Offline, standard library + pandas; about 2 minutes.
Run from this folder: python3 modular_reproduce.py [outdir]"""
import os, sys, time, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'results')
os.makedirs(OUT, exist_ok=True)
exec(open(os.path.join(HERE, 'dps.py')).read())
import pandas as pd
t0 = time.time()
# 1. the recursion against the exact history-tree values of STRUCTURE.md (single-segment values)
known = {'L3+L3': ([L(3), L(3)], 1.966667), 'PG(2,2)+pt': ([PG(2, 2), pt], 2.238095), 'L6+PG(2,2)': ([L(6), PG(2, 2)], 2.429004),
         'pt+L3+L6': ([pt, L(3), L(6)], 2.414478), 'L6+2pt': ([L(6), pt, pt], 2.10606), 'PG(2,3)+L4': ([PG(2, 3), L(4)], 2.61114),
         'PG(2,2)+L3': ([PG(2, 2), L(3)], 2.429004), '2L3+pt': ([L(3), L(3), pt], 2.3), 'Boolean B4': ([pt] * 4, 1.833333),
         'PG(3,2)': ([PG(3, 2)], 2.238095), 'PG(4,2)': ([PG(4, 2)], 2.77143)}
rows = []
for nm, (bl, ex) in known.items():
    v = float(single_segment_ratio(bl)); rows.append(dict(matroid=nm, recursion=v, history_tree_LP=ex, abs_diff=abs(v - ex)))
pd.DataFrame(rows).to_csv(f'{OUT}/known_values.csv', index=False)
# 2. exact verification on 339 configurations
types = [pt, L(3), L(4), L(5), L(6), L(8), PG(2, 2), PG(2, 3), PG(2, 4), PG(3, 2), PG(4, 2), PG(3, 3)]
rng = random.Random(1); configs = set()
for t in types: configs.add((t,))
for a, b in itertools.combinations_with_replacement(types, 2): configs.add((a, b))
for _ in range(400):
    nb = rng.randint(3, 6); configs.add(tuple(sorted(rng.choice(types) for _ in range(nb))))
configs = sorted(c for c in configs if 2 <= sum(b[0] for b in c) <= 14)
def name(c): return '+'.join(f'PG({k-1},{q})' if k > 2 else (f'L{q+1}' if k == 2 else 'pt') for k, q in c)
rows = []; rows_f = []
for c in configs:
    bl = list(c); Rlr, h, r, T = long_run_exact(bl)
    clip0, _ = clipped_states(bl, None, True); cliph, ns = clipped_states(bl, h, True)
    bad0, _ = monotone_violations(bl, None, True); badh, n = monotone_violations(bl, h, True)
    Rss = single_segment_ratio(bl, True); UB = vhedge_upper_bound(bl)
    rows.append(dict(config=name(c), rank=sum(b[0] for b in c), blocks=len(c), long_run_exact=str(Rlr), long_run=float(Rlr),
                     proven_upper_bracket=float(UB), single_segment=float(Rss), clipped_h0=clip0, clipped_h=cliph, states=ns,
                     violations_h0=bad0, violations_h=badh, transitions=n, max_h_spread=float(max(h) - min(h))))
    r2, hf, it = long_run_ratio(bl); bf, nf = monotone_violations(bl, tuple(hf), exact=False)
    rows_f.append(dict(config=name(c), long_run_iteration=r2, iterations=it, violations=bf, transitions=nf))
E = pd.DataFrame(rows); E.to_csv(f'{OUT}/dps_exact_verification.csv', index=False)
pd.DataFrame(rows_f).to_csv(f'{OUT}/dps_broad_check.csv', index=False)
print('configs', len(E), 'states', E.states.sum(), 'transitions', E.transitions.sum(),
      '| clipped', E.clipped_h0.sum(), E.clipped_h.sum(), '| violations', E.violations_h0.sum(), E.violations_h.sum(),
      '| bracket below single segment in', int((E.proven_upper_bracket < E.single_segment - 1e-12).sum()),
      '| max |known - recursion|', round(max(r['abs_diff'] for r in rows[:0]) if False else pd.read_csv(f'{OUT}/known_values.csv').abs_diff.max(), 8),
      '| time', round(time.time() - t0, 1), 's')
