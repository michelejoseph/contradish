"""Does the construction need random P? P is announced by the first public forms and its law does not depend on X,
so fixing P should keep every posterior uniform and lower the coin entropy. Exhaustive check on the circuit for
k = 1, 3, 4 with P fixed to the first j-dim subspace, using the protocol code of verify_randomized_frontier.py
(its definitions, lines before the main section, are executed here unchanged).
Usage: python fixed_P_check.py outdir
"""
import sys, os, json, math, itertools
from fractions import Fraction
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'verify_randomized_frontier.py')).read().split('# --- the circuit instance')[0]
out = sys.argv[1]
g = {'__name__': 'lib'}
sys_argv = sys.argv; sys.argv = ['x', out]
exec(compile(src, 'verify_randomized_frontier_defs', 'exec'), g)
sys.argv = sys_argv
dot, add, Instance, exhaustive, subspaces = g['dot'], g['add'], g['Instance'], g['exhaustive'], g['subspaces']
A = [0, 2, 19, 20, 21, 28, 50, 62]; Cset = [0, 3, 13, 14, 52, 55, 57, 58]
Cperp = [u for u in range(1, 64) if all(dot(u, c) == 0 for c in Cset)]
qb = {}; qf = []
for u in Cperp:
    if add(qb, u): qf.append(u)
inst = Instance(6, 3, A, qf)
rep = {}
for k in (1, 3, 4):
    r = k + 2; j = math.ceil(math.log2(r)); P0 = subspaces(3, j)[0]
    likes, coins, stats, _ = exhaustive(inst, k, restrict_P={P0})
    # renormalize: restrict_P keeps the 1/len(Ps) factor, which is the same for every x
    post = {}
    for x, L in likes.items():
        for tau, p in L.items(): post.setdefault(tau, {})[x] = p
    sizes = sorted({len(d) for d in post.values()}); uni = all(len(set(d.values())) == 1 for d in post.values())
    nchoices = (2 ** j - 1) * math.comb(2 ** j - 2, r - 2)
    rep[k] = dict(P_fixed=sorted(P0), posterior_sizes=sizes, all_uniform=uni, zero_error=stats['zero_error'],
                  coin_entropy_bits=math.log2(nchoices), private=[stats['min_private'], stats['max_private']])
    print(k, rep[k], flush=True)
json.dump(rep, open(os.path.join(out, 'fixed_P_check.json'), 'w'), indent=1)
