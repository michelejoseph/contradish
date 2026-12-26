"""Exact branch-and-bound certificate for the k = 1 seed-entropy lower bound (independent rebuild).

Variables: p1 >= ... >= p6 >= 0 (the six largest seed probabilities) and t = 1 - sum p (the rest), eliminated.
Objective: H(p1..p6, t) + k t on tail region R_k (the atoms after the sixth are each at most p6, so on
2^k p6 <= t <= 2^(k+1) p6 they add at least k t bits beyond a single coalesced atom); concave, so its minimum over a
polytope is at a vertex.

Necessary conditions used (each holds for every algorithm attaining the k = 1 frontier, on one tile):
  base: ordering, p1 <= 1/4, p1+p2+p3+p4 <= 7/8 (ChatGPT, audited earlier)
  TOP3: p1+p2+2p3+p4 <= 1 (ChatGPT, top-three counting obstruction; audited in ENTROPY_GROUP_AUDIT.md)
  disjunctions (at least one alternative holds):
  J4, J5, M5 (ChatGPT, 19/8 proof), M6 (Claude, triple merging), MERGE45 (ChatGPT, section 3 of the 2.42769 proof),
  LARGEST (ChatGPT, section 4), GROUP(i) for each tracked atom i (ChatGPT's triangle-group relaxation, here with all
  six atoms tracked and the tail t untracked): some triangle holds seed i; assign the other tracked seeds to its three
  edge groups or to 'unused'; with A_g the tracked mass of group g, A_g <= 1/3 and 3 A_g - (A_0+A_1+A_2) <= t.
Branch and bound: enumerate the vertices of a node's polytope exactly (double description in integers); if every
vertex has objective >= target the node is certified; otherwise branch on the first disjunction that the lowest
vertex violates; if none does, report that vertex as a surviving point of the relaxation.
Entropy comparisons: 60-digit decimal logarithms (correctly rounded by the decimal module) with a guard band of
1e-45; anything inside the band is compared exactly with integers.
Usage: python k1_group_certificate.py outdir target_num target_den [flags]
  flags: nogroup (omit GROUP), nonew (omit TOP3, MERGE45, LARGEST and GROUP: the 19/8 system plus M6),
         global (add ChatGPT's global transcript constraint w + p <= 1/2 to every GROUP alternative),
         only1 (apply GROUP to p1 alone), merge (add the automatic merging lemma for every partition of the six
         tracked seeds), tv (exclude the three total-variation balls TVU, TVA, TVB: see tv_disj),
         balls (also exclude the balls listed in k1_balls.json, written by robust_balls.py)
"""
import sys, os, json, itertools, time
from fractions import Fraction as Fr
from math import gcd, lcm
from decimal import Decimal, getcontext
getcontext().prec = 60
NV = 6  # p1..p6
LOG2 = Decimal(2).ln()

# ---------- linear forms over (p1..p6, t); a constraint is (coeffs[7], rhs) meaning coeffs . (p, t) <= rhs ----------
def form(d, rhs):
    a = [Fr(0)] * 7
    for k, v in d.items(): a[k] += Fr(v)
    return (tuple(a), Fr(rhs))
P = list(range(6)); T = 6
def ge(d, rhs):  # d . x >= rhs
    return form({k: -v for k, v in d.items()}, -Fr(rhs))
def sub(*ds):
    r = {}
    for sgn, d in zip([1] + [-1] * (len(ds) - 1), ds):
        for k, v in d.items(): r[k] = r.get(k, 0) + sgn * v
    return r
def elim(c):
    """substitute t = 1 - sum p: returns integer homogeneous row h with h . (1, p) >= 0."""
    a, b = c
    at = a[T]
    ap = [a[i] - at for i in range(NV)]; bb = b - at
    row = [bb] + [-x for x in ap]
    L = 1
    for x in row: L = lcm(L, x.denominator)
    row = [int(x * L) for x in row]
    g = 0
    for x in row: g = gcd(g, abs(x))
    return tuple(x // g for x in row) if g else tuple(row)

# ---------- exact double description ----------
def dot(u, v): return sum(x * y for x, y in zip(u, v))
def vertices(rows):
    """rows: integer homogeneous rows h with h.(x0, p) >= 0, x0 = 1. Starts from the simplex p >= 0, sum p <= 1."""
    d = NV + 1
    init = [tuple([0] + [1 if j == i else 0 for j in range(NV)]) for i in range(NV)] + [tuple([1] + [-1] * NV)]
    rays = [tuple([1] + [0] * NV)] + [tuple([1] + [1 if j == i else 0 for j in range(NV)]) for i in range(NV)]
    allrows = init + [r for r in rows]
    Z = []
    for r in rays:
        m = 0
        for j, h in enumerate(init):
            if dot(h, r) == 0: m |= 1 << j
        Z.append(m)
    for j in range(len(init), len(allrows)):
        h = allrows[j]
        s = [dot(h, r) for r in rays]
        pos = [i for i in range(len(rays)) if s[i] > 0]; neg = [i for i in range(len(rays)) if s[i] < 0]
        zer = [i for i in range(len(rays)) if s[i] == 0]
        if not neg:
            Z = [Z[i] | (1 << j) if s[i] == 0 else Z[i] for i in range(len(rays))]
            continue
        newr, newz = [], []
        for i in pos: newr.append(rays[i]); newz.append(Z[i])
        for i in zer: newr.append(rays[i]); newz.append(Z[i] | (1 << j))
        for a_ in pos:
            for b_ in neg:
                c = Z[a_] & Z[b_]
                if bin(c).count('1') < d - 2: continue
                ok = True
                for k in range(len(rays)):
                    if k != a_ and k != b_ and (Z[k] & c) == c: ok = False; break
                if not ok: continue
                v = [s[a_] * y - s[b_] * x for x, y in zip(rays[a_], rays[b_])]
                g = 0
                for x in v: g = gcd(g, abs(x))
                v = tuple(x // g for x in v)
                newr.append(v); newz.append(c | (1 << j))
        rays, Z = newr, newz
        if not rays: return []
    out = set()
    for r in rays:
        if r[0] <= 0: continue
        out.add(tuple(Fr(x, r[0]) for x in r[1:]))
    return [v + (1 - sum(v),) for v in out]

# ---------- entropy ----------
def Hdec(x):
    s = Decimal(0)
    for v in x:
        if v > 0:
            q = Decimal(v.numerator) / Decimal(v.denominator)
            s -= q * (Decimal(v.numerator).ln() - Decimal(v.denominator).ln())
    return s / LOG2
def Hcmp_exact(x, target):
    D = 1
    for v in x:
        if v > 0: D = lcm(D, v.denominator)
    D = lcm(D, target.denominator)
    lhs = 2 ** int(target * D)
    for v in x:
        if v > 0:
            a = int(v * D); lhs *= a ** a
    rhs = D ** D
    return (lhs < rhs) - (lhs > rhs)
GUARD = Decimal('1e-45')
def obj(v, k): return Hdec(v) + k * Decimal(v[T].numerator) / Decimal(v[T].denominator)
def obj_ge(v, k, target):
    """exact: H(v) + k t >= target"""
    tt = target - k * v[T]
    if tt <= 0: return True
    h = Hdec(v); td = Decimal(tt.numerator) / Decimal(tt.denominator)
    if h - td > GUARD: return True
    if td - h > GUARD: return False
    return Hcmp_exact(v, tt) >= 0

# ---------- constraints ----------
base = [form({P[i + 1]: 1, P[i]: -1}, 0) for i in range(5)] + [form({P[0]: 1}, Fr(1, 4)),
        form({P[0]: 1, P[1]: 1, P[2]: 1, P[3]: 1}, Fr(7, 8))]
TOP3 = form({P[0]: 1, P[1]: 1, P[2]: 2, P[3]: 1}, 1)
d4 = {P[4]: 1, P[5]: 1, T: 1}; d5 = {P[5]: 1, T: 1}
DISJ = {}
DISJ['J4'] = [[form(sub({P[3]: 1}, d4), 0)], [form({P[2]: 1, P[3]: 1}, Fr(1, 3)), form(sub({P[2]: 1, P[3]: 1}, {P[0]: 1}, d4), 0)]]
DISJ['J5'] = [[form(sub({P[4]: 1}, d5), 0)], [form({P[3]: 1, P[4]: 1}, Fr(1, 3)), form(sub({P[3]: 1, P[4]: 1}, {P[0]: 1}, d5), 0)]]
DISJ['M5'] = [[form(sub({P[2]: 1}, {P[3]: 1}, d5), 0)], [form(sub({P[4]: 1}, d5), 0)],
              [form(sub({P[2]: 1, P[4]: 1}, {P[0]: 1}, d5), 0)], [ge(d5, Fr(1, 8))]]
DISJ['M6'] = [[form(sub({P[2]: 1}, {P[3]: 1, P[4]: 1, T: 1}), 0)], [form(sub({P[2]: 1, P[3]: 1}, {P[0]: 1, P[5]: 1, T: 1}), 0)],
              [form(sub({P[2]: 1, P[5]: 1}, {P[0]: 1, T: 1}), 0)], [form(sub({P[5]: 1}, {T: 1}), 0)],
              [form(sub({P[3]: 1}, {P[5]: 1, T: 1}), 0)], [ge({T: 1}, Fr(1, 8))]]
# MERGE45 (section 3 of ChatGPT's 2.42769 proof), T3 = 1-p1-p2-p3 = p4+p5+p6+t, delta = d5; reversed inequalities:
DISJ['MERGE45'] = [[form(sub({P[2]: 1}, {P[3]: 1, P[5]: 1, T: 1}), 0)],          # p3 <= T3 - p5
                   [form({P[2]: 1, P[3]: 1}, Fr(1, 3))],                        # p3 + p4 <= 1/3
                   [form(sub({P[3]: 2}, {P[4]: 1, P[5]: 1, T: 1}), 0)],          # 3 p4 <= T3
                   [form({P[2]: 3, P[4]: 3, P[3]: 1}, 1)],                       # 3(p3+p5) <= 1 - p4
                   [form(sub({P[4]: 2}, {P[5]: 1, T: 1}), 0)],                   # 3 p5 <= T3 - p4
                   [ge(d5, Fr(1, 8))]]                                           # delta >= 1/8
# LARGEST (section 4), delta = d5; reversed inequalities:
DISJ['LARGEST'] = [[form({P[0]: 1, P[4]: 1}, Fr(1, 3))],                         # p1 + p5 <= 1/3
                   [ge(sub({P[2]: 1}, {P[0]: 1}, {k: -v for k, v in d5.items()}), 0)],  # p3 + delta >= p1
                   [form(sub({P[2]: 1, P[4]: 1}, {P[0]: 1}, d5), 0)],            # p3 + p5 <= p1 + delta
                   [form(sub({P[1]: 1, P[2]: 1}, {P[0]: 1}, d5), 0)],            # p2 + p3 <= p1 + delta
                   [form(sub({P[3]: 2, P[4]: 2}, {P[0]: 1, P[1]: 1}, d5), 0)]]   # 2(p4+p5) <= p1 + p2 + delta
# ---------- total-variation exclusions (ChatGPT, audited in ENTROPY_RIGIDITY_AUDIT.md) ----------
# For sorted p1..p6 and tail t, the least L1 distance to a six-atom law q (sorted) over all labellings is
# sum |p_i - q_i| + t. "TV >= r" is the union over sign vectors s of: sum s_i (p_i - q_i) + t >= 2r.
#   TVU: q = uniform on six, r = 1/32 (local optimality: TV <= 1/32 implies H >= log2 6 > every target used here)
#   TVA: q = (4,4,3,2,2,1)/16, r = 1/32;  TVB: q = (3,3,2,2,1,1)/12, r = 1/24 (forbidden neighbourhoods)
def tv_disj(q, r):
    alts = []
    for sgn in itertools.product((1, -1), repeat=6):
        d = {P[i]: sgn[i] for i in range(6)}; d[T] = 1
        alts.append([ge(d, 2 * r + sum(Fr(sgn[i]) * q[i] for i in range(6)))])
    return alts
TVQ = {'TVU': ([Fr(1, 6)] * 6, Fr(1, 32)),
       'TVA': ([Fr(x, 16) for x in (4, 4, 3, 2, 2, 1)], Fr(1, 32)),
       'TVB': ([Fr(x, 12) for x in (3, 3, 2, 2, 1, 1)], Fr(1, 24))}

def group_disj(i, glob=False):
    """glob adds ChatGPT's global transcript constraint w + p <= 1/2 for every participating seed p: here
    A_g + p_max <= 1/2 for each group g, p_max the largest tracked participating atom (the smallest index)."""
    alts = []
    others = [j for j in range(6) if j != i]
    for asg in itertools.product(range(4), repeat=5):   # 0,1,2 groups, 3 unused
        used12 = [a for a in asg if a in (1, 2)]
        if used12 and used12[0] == 2: continue           # G1/G2 symmetry
        groups = [{P[i]: 1}, {}, {}]
        for j, a in zip(others, asg):
            if a < 3: groups[a][P[j]] = 1
        tot = {}
        for g in groups:
            for k, v in g.items(): tot[k] = tot.get(k, 0) + v
        cons = []
        for g in groups:
            cons.append(form(g, Fr(1, 3)))
            cons.append(form(sub({k: 3 * v for k, v in g.items()}, tot, {T: 1}), 0))
        if glob:
            pmax = min(tot)  # index of the largest participating tracked atom
            for g in groups:
                gg = dict(g); gg[pmax] = gg.get(pmax, 0) + 1
                cons.append(form(gg, Fr(1, 2)))
        alts.append(cons)
    return alts
# ---------- automatic merging lemma (Claude) ----------
# A triangle type assigns each tracked seed to edge group 0, 1, 2 or 'unused' (groups unlabelled). It is feasible for a
# law iff some common weight w exists: A_g <= w <= 1/3, w + p_max <= 1/2 (global constraint), 3w <= sum A + t. Projected,
# this is the same linear system as a GROUP alternative. Lemma: if for a partition pi of the tracked seeds every type
# that splits a block of pi (some but not all of its seeds take part, or two of them lie in different groups) is
# infeasible, then each block's seeds always share an edge of the same transcript, so merging each block into one seed
# gives another law of the same relaxation, which must satisfy p <= 1/4 and top-four <= 7/8. Contrapositive, as a
# disjunction: some splitting type is feasible, or the merged law satisfies those two bounds.
def all_types():
    seen = set(); res = []
    for asg in itertools.product(range(4), repeat=6):
        relabel = {}; can = []
        for a in asg:
            if a == 3: can.append(3)
            else:
                if a not in relabel: relabel[a] = len(relabel)
                can.append(relabel[a])
        can = tuple(can)
        if can in seen or all(a == 3 for a in can): continue
        seen.add(can); res.append(can)
    return res
def type_cons(asg):
    groups = [{}, {}, {}]
    for j, a in enumerate(asg):
        if a < 3: groups[a][P[j]] = 1
    tot = {}
    for g in groups:
        for k, v in g.items(): tot[k] = tot.get(k, 0) + v
    pmax = min(tot)
    cons = []
    for g in groups:
        cons.append(form(g, Fr(1, 3)))
        cons.append(form(sub({k: 3 * v for k, v in g.items()}, tot, {T: 1}), 0))
        gg = dict(g); gg[pmax] = gg.get(pmax, 0) + 1
        cons.append(form(gg, Fr(1, 2)))
    return cons
def splits(asg, block):
    used = [asg[j] for j in block]
    if all(u == 3 for u in used): return False
    return len(set(used)) > 1
def set_partitions(items):
    if not items: yield []; return
    first, rest = items[0], items[1:]
    for p in set_partitions(rest):
        yield [[first]] + p
        for i in range(len(p)): yield p[:i] + [[first] + p[i]] + p[i + 1:]
def merge_disjunctions():
    types = all_types(); tc = [type_cons(a) for a in types]
    out = {}
    for part in set_partitions(list(range(6))):
        blocks = [b for b in part if len(b) > 1]
        if not blocks: continue
        sep = [i for i, a in enumerate(types) if any(splits(a, b) for b in blocks)]
        atoms = [{P[j]: 1 for j in b} for b in part]
        merged = [form(a_, Fr(1, 4)) for a_ in atoms if len(a_) > 1]
        for four in itertools.combinations(atoms, min(4, len(atoms))):
            s = {}
            for a_ in four:
                for k, v in a_.items(): s[k] = s.get(k, 0) + v
            merged.append(form(s, Fr(7, 8)))
        name = 'AUTO[' + '|'.join(''.join(str(j + 1) for j in b) for b in blocks) + ']'
        out[name] = [tc[i] for i in sep] + [merged]
    return out

K = 5
def regions():
    r = [(0, [form({T: 1, P[5]: -2}, 0)])]
    for k in range(1, K): r.append((k, [form({P[5]: 2 ** k, T: -1}, 0), form({T: 1, P[5]: -2 ** (k + 1)}, 0)]))
    r.append((K, [form({P[5]: 2 ** K, T: -1}, 0)]))
    return r

def satisfies(v, c):
    a, b = c
    return sum(x * y for x, y in zip(a, v)) <= b
def run(target, flags):
    order = ['J4', 'J5', 'M5', 'M6']
    cons0 = list(base)
    if 'nonew' not in flags:
        cons0.append(TOP3); order += ['MERGE45', 'LARGEST']
        if 'nogroup' not in flags:
            for i in ((0,) if 'only1' in flags else (0, 2, 1, 3, 4, 5)):
                DISJ[f'GROUP{i + 1}'] = group_disj(i, 'global' in flags); order.append(f'GROUP{i + 1}')
            if 'merge' in flags:
                md = merge_disjunctions(); DISJ.update(md); order += sorted(md, key=lambda s: (len(s), s))
            if 'tv' in flags:
                for name, (q, r) in TVQ.items():
                    DISJ[name] = tv_disj(q, r); order.append(name)
            if 'balls' in flags:   # robust exclusion balls from robust_balls.py (k1_balls.json beside this script)
                bp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'k1_balls.json')
                for bi, ball in enumerate(json.load(open(bp))):
                    if not ball['all_powers_of_two_excluded']: continue
                    q = [Fr(x, sum(ball['q'])) for x in ball['q']] + [Fr(0)] * (6 - len(ball['q']))
                    name = 'BALL[' + ','.join(map(str, ball['q'])) + ']'
                    DISJ[name] = tv_disj(q, Fr(ball['radius'])); order.append(name)
    stats = dict(nodes=0, certified_leaves=0, empty_leaves=0, vertices_checked=0, branchings={}, survivors=[])
    minleaf = [None]
    def node(cons, applied, k, depth):
        stats['nodes'] += 1
        rows = [elim(c) for c in cons]
        V = vertices(rows)
        if not V: stats['empty_leaves'] += 1; return
        stats['vertices_checked'] += len(V)
        vals = sorted((obj(v, k), v) for v in V)
        if minleaf[0] is None or vals[0][0] < minleaf[0][0]: minleaf[0] = (vals[0][0], vals[0][1], k)
        low = [v for _, v in vals if not obj_ge(v, k, target)]
        if not low: stats['certified_leaves'] += 1; return
        vstar = low[0]
        for name in order:
            if name in applied: continue
            alts = DISJ[name]
            if any(all(satisfies(vstar, c) for c in alt) for alt in alts): continue
            stats['branchings'][name] = stats['branchings'].get(name, 0) + 1
            for alt in alts:
                # exact pruning: a constraint violated at every vertex of the node is violated on the whole node
                if any(all(not satisfies(v, c) for v in V) for c in alt): stats['empty_leaves'] += 1; continue
                node(cons + alt, applied | {name}, k, depth + 1)
            return
        stats['survivors'].append(dict(point=[str(x) for x in vstar], region=k, objective=str(obj(vstar, k))[:18]))
    t0 = time.time()
    for k, reg in regions():
        node(cons0 + reg, frozenset(), k, 0)
    stats['seconds'] = round(time.time() - t0, 1)
    stats['certified'] = not stats['survivors']
    stats['min_objective_among_leaf_vertices'] = str(minleaf[0][0])[:18]
    stats['argmin_leaf_vertex'] = [str(x) for x in minleaf[0][1]]
    stats['argmin_region'] = minleaf[0][2]
    return stats

if __name__ == '__main__':
    out = sys.argv[1]; target = Fr(int(sys.argv[2]), int(sys.argv[3])); flags = set(sys.argv[4:])
    os.makedirs(out, exist_ok=True)
    st = run(target, flags)
    st['target'] = str(target); st['flags'] = sorted(flags)
    st['survivors'] = st['survivors'][:20]
    name = 'k1_group_certificate_' + '_'.join([str(target).replace('/', 'over')] + sorted(flags)) + '.json'
    json.dump(st, open(os.path.join(out, name), 'w'), indent=1)
    print(json.dumps({k: v for k, v in st.items()}, indent=1))
