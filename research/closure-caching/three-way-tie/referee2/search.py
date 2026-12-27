
import sys, csv, random, time
sys.path.insert(0, '/mnt/user-data/outputs/referee2')
from cc_exact import Config
from math import prod
QS = [2,3,4,5,7,8,9,11,13]
PP = {2,3,4,5,7,8,9,11,13,16,25,27,32,49,64,81,101,121,125,128}
def realizable(bl):
    return all(k <= 2 or q in PP or k == 1 for k, q in bl)
def nstates(bl): return prod(k + 1 for k, _ in bl)
def canon(bl): return tuple(sorted(bl, key=lambda b: (-b[0], -b[1])))
cfgs = {}
def add(bl, fam):
    bl = canon(bl)
    if len(bl) < 3 and fam != 'F0': pass
    if sum(k for k, _ in bl) - 1 < 2: return
    if nstates(bl) > 6000: return
    cfgs.setdefault(bl, fam)
P = (1, 1)
# F1 large q
for q in [7,8,9,11,13]:
    for k in range(2, 7):
        for others in [[P,P],[P,P,P],[(2,2),P],[(2,q),P],[(3,q),P],[(2,13),(2,7)],[(3,2),P,P],[(2,q),(2,q),P],[(4,2),P],[P,P,P,P]]:
            add([(k,q)] + others, 'F1_largeq')
# F2 high rank next to points
for k in range(5, 10):
    for q in QS:
        for t in range(2, 6):
            add([(k,q)] + [P]*t, 'F2_highrank_points')
        add([(k,q),(2,2),P], 'F2_highrank_points'); add([(k,q),(2,13),P,P], 'F2_highrank_points')
# F4 isomorphic copies + one large
for big in [(k,q) for k in (3,4,5,6) for q in (2,3,7,13)]:
    for small in [P,(2,2),(2,7),(2,13),(3,2),(3,9)]:
        for t in range(2, 6):
            add([big] + [small]*t, 'F4_copies_plus_large')
# F5 two points + PG (residual-one face), up to rank 9
for k in range(2, 10):
    for q in QS + [16,25,32,64,101]:
        add([(k,q),P,P], 'F5_two_points')
        add([(k,q),P,P,P], 'F5_two_points')
# F6 stress, non-realizable or huge q
for q in [6,10,12,16,25,32,64,101]:
    for others in [[P,P],[(2,2),P],[(3,2),P,P],[(2,q),(2,2),P],[(3,13),P]]:
        for k in (3,4,5):
            add([(k,q)] + others, 'F6_stress_q')
# F3 random 4 to 6 blocks
rng = random.Random(20261224)
menu = [P] + [(k,q) for k in (2,3,4,5) for q in QS]
tries = 0
while sum(1 for v in cfgs.values() if v == 'F3_random') < 700 and tries < 100000:
    tries += 1
    nb = rng.choice([3,4,4,5,5,6,6])
    bl = [rng.choice(menu) for _ in range(nb)]
    if sum(k for k,_ in bl) > 14: continue
    add(bl, 'F3_random')
# F7 exhaustive small: all multisets of 3 or 4 blocks from a small menu
small_menu = [P,(2,2),(2,3),(2,7),(2,13),(3,2),(3,3),(3,9),(4,2),(4,8)]
from itertools import combinations_with_replacement as cwr
for nb in (3,4):
    for bl in cwr(small_menu, nb):
        add(list(bl), 'F7_exhaustive_small')
print('configs', len(cfgs))
rows = []; tot = dict(states=0, trans=0, S=0, O=0, T=0)
worst = dict(Orel=None, Srel=None, T=None, Tratio=None)
viol_all = []
t0 = time.time()
for bl, fam in cfgs.items():
    C = Config(bl); o = C.check()
    tot['states'] += o['states']; tot['trans'] += o['trans']; tot['S'] += o['S_checks']; tot['O'] += o['O_checks']; tot['T'] += o['T_checks']
    viol_all += [(bl, v) for v in o['viol']]
    def f(v): return '' if v is None else repr(float(v))
    rows.append(dict(family=fam, blocks=' + '.join(f'PG({k-1},{q})' if k > 1 else 'pt' for k,q in bl), n=len(bl), realizable=realizable(bl),
                     m=C.m, R=str(1 + C.g), R_float=float(1 + C.g), states=o['states'], transitions=o['trans'], S_checks=o['S_checks'], O_checks=o['O_checks'],
                     min_hedge=f(o['min_w']), min_S_abs=f(o['min_S']), min_S_rel=f(o['min_Srel']), min_O_abs=f(o['min_O']), min_O_rel=f(o['min_Orel']),
                     T_checks=o['T_checks'], min_LemmaT_slack=f(o['min_T']), max_LemmaT_ratio=f(o['max_Tratio']), pair_identity_errors=o['pair_err'],
                     h_in_invariant=o['inH'], violations=len(o['viol'])))
    for key, ok in (('Orel','min_Orel'),('Srel','min_Srel'),('T','min_T')):
        if o[ok] is not None and (worst[key] is None or o[ok] < worst[key][0]): worst[key] = (o[ok], bl)
    if o['max_Tratio'] is not None and (worst['Tratio'] is None or o['max_Tratio'] > worst['Tratio'][0]): worst['Tratio'] = (o['max_Tratio'], bl)
with open('/mnt/user-data/outputs/referee2/exact_search.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('time', round(time.time() - t0, 1))
print('totals', tot)
from collections import Counter
print(Counter(r['family'] for r in rows))
print('n blocks', Counter(r['n'] for r in rows))
print('violations', len(viol_all), viol_all[:5])
print('pair identity errors', sum(r['pair_identity_errors'] for r in rows), 'all h in H', all(r['h_in_invariant'] for r in rows))
for k, v in worst.items(): print('worst', k, float(v[0]), v[1])
