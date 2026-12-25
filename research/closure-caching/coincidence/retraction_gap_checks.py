"""Part F of RETRACTION.md: the flag-to-page reduction on instances that HAVE a gap.

Uses the lattice, flag and DP functions of retraction_checks.py (same folder; only its definitions are executed).
(1) Part A's Boolean instance embedded in GF(2)^5 through the standard basis: geometric and virtual optima.
(2) Random GF(2)^4 instances with concave costs, kept only when the geometric nested optimum exceeds the sum:
    geometric and virtual optima compared per layer and nested.
"""
import os, sys, csv, random
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'retraction_checks.py')).read().split('# ---------------- Part A')[0]
ns = {}; exec(src, ns)
gf2_lattice, geom_opt, page_opt, lin, tab, R2 = (ns[k] for k in ('gf2_lattice', 'geom_opt', 'page_opt', 'lin', 'tab', 'R2'))
rows = []
L5, span5 = gf2_lattice(5)
e = lambda *js: span5([1 << j for j in js])
seq = [e(x) for x in (4, 3, 2, 0, 1, 0, 4)]
start = (e(0, 1), e(0, 1, 2))
upper = tab([4, 6, 7])
g, gn = geom_opt(L5, (2, 3), [lin, upper], seq, start, (1, 1))
p, pn = page_opt(L5, (2, 3), [lin, upper], seq, start, (1, 1))
rows.append(('F1', 'Part A embedded in GF(2)^5', f'geometric {g[0]}, {g[1]}, nested {gn}', f'virtual {p[0]}, {p[1]}, nested {pn}'))
print(rows[-1], flush=True)

rng = random.Random(5)
L4, _ = gf2_lattice(4)
for ks, costs, name in [((2, 3), [lin, tab([1, 1.25, 1.5])], 'upper (1, 1.25, 1.5)'),
                        ((2, 3), [tab([1, 1.25]), lin], 'lower (1, 1.25)'),
                        ((2, 3), [R2[2], R2[3]], 'rewrite q = 2')]:
    reqs = L4.level(1)
    pairs = [(a, b) for a in L4.level(ks[0]) for b in L4.level(ks[1]) if a <= b]
    found = 0; worst = 0.0; tried = 0
    while found < 12 and tried < 3000:
        tried += 1
        sq = [rng.choice(reqs) for _ in range(rng.randint(5, 8))]
        st = rng.choice(pairs)
        g, gn = geom_opt(L4, ks, costs, sq, st, (1, 1))
        if gn - g[0] - g[1] < 1e-9: continue
        found += 1
        p, pn = page_opt(L4, ks, costs, sq, st, (1, 1))
        worst = max(worst, abs(g[0] - p[0]), abs(g[1] - p[1]), abs(gn - pn))
    rows.append(('F2', f'GF(2)^4 ranks {ks}, {name}', f'{found} instances with a gap among {tried} tried',
                 f'max |geometric - virtual| = {worst}'))
    print(rows[-1], flush=True)
if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as fh:
        wr = csv.writer(fh); wr.writerow(['part', 'setting', 'geometric', 'virtual']); wr.writerows(rows)
