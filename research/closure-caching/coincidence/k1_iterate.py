"""Raise the k = 1 certificate by excluding robust balls around its surviving points (ENTROPY_RIGIDITY_AUDIT.md, 7).

Loop: run k1_group_certificate at TARGET with flags global merge tv balls; for each distinct surviving point with no
tail (t = 0), check the robust exclusion lemma (robust_balls.check_ball); add every ball that is excluded for all
N = 2^d to k1_balls.json; stop when the run certifies, or when a survivor cannot be excluded this way.
Usage: python k1_iterate.py OUTDIR TARGET_NUM TARGET_DEN [MAX_ROUNDS]
"""
import sys, os, json, importlib
from fractions import Fraction as Fr
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import robust_balls as RB
out, num, den = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); rounds = int(sys.argv[4]) if len(sys.argv) > 4 else 8
bp = os.path.join(here, 'k1_balls.json')
balls = json.load(open(bp)) if os.path.exists(bp) else []
log = []
for rnd in range(rounds):
    json.dump(balls, open(bp, 'w'), indent=1)
    import k1_group_certificate as C; C = importlib.reload(C)
    st = C.run(Fr(num, den), {'global', 'merge', 'tv', 'balls'})
    pts = []
    for s in st['survivors']:
        if s['point'] not in pts: pts.append(s['point'])
    entry = dict(round=rnd, certified=st['certified'], nodes=st['nodes'], seconds=st['seconds'],
                 survivors=[dict(point=p, objective=next(s['objective'] for s in st['survivors'] if s['point'] == p)) for p in pts])
    print(json.dumps(entry)); sys.stdout.flush(); log.append(entry)
    if st['certified']: break
    new = []
    for p in pts:
        fr = [Fr(x) for x in p]
        if fr[6] != 0: entry.setdefault('not_excludable', []).append(dict(point=p, why='has a tail')); continue
        L = 1
        for x in fr[:6]: L = L * x.denominator // __import__('math').gcd(L, x.denominator)
        q = [int(x * L) for x in fr[:6]]
        r = RB.check_ball(q)
        if r['all_powers_of_two_excluded'] and r['q'] not in [b['q'] for b in balls + new]: new.append(r)
        elif not r['all_powers_of_two_excluded']: entry.setdefault('not_excludable', []).append(dict(point=p, why=r['why']))
    if not new: break
    balls += new
json.dump(balls, open(bp, 'w'), indent=1)
json.dump(dict(target=f'{num}/{den}', rounds=log, balls=balls), open(os.path.join(out, f'k1_iterate_{num}over{den}.json'), 'w'), indent=1)
