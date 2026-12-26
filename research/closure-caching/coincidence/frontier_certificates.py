"""Sandwich certificates for the nested-cache residual frontier (NESTED.md, section 3).

For a chain of nested caches W^(L-1) < ... < W^(0) with prescribed flag profiles, three quantities are computed for
every budget t:

  C(t)  all-no covering number: the fewest states left uncovered by t admissible yes-sets (outer or inner membership
        queries, mixed ones included) when at least one state stays uncovered. Exact, by integer programming.
        R(t) >= C(t) always (the adversary that answers "no" unless that empties the consistent set).
  F(t)  refined dependency-aware allocation: an explicit unmixed strategy, so R(t) <= F(t).
  F0(t) the cruder allocation of SCHUBERT_AF.md section 3 (a row is tested only after its pivot row and all its
        free rows are resolved). F(t) <= F0(t).
  AF(t) Alon-Furedi on the product grid, ignoring the nesting (R(t) >= AF(t) by Theorem N1's embedding).

If C(t) = F(t) for every t, the exact frontier is R = C = F, with no minimax search, and mixed queries cannot beat
unmixed ones in that cell. Small cells are also solved by exact minimax as a cross-check of the sandwich.
Usage: python frontier_certificates.py [out.csv] [--big]
"""
import sys, csv, math, itertools, time
from functools import lru_cache
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix

# ---------------- linear algebra over F_q, q prime ----------------
def rref(rows, q):
    M = [list(r) for r in rows]; piv = []; r = 0
    n = len(M[0]) if M else 0
    for c in range(n):
        p = next((i for i in range(r, len(M)) if M[i][c] % q), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        inv = pow(M[r][c], q - 2, q); M[r] = [(x * inv) % q for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % q:
                f = M[i][c]; M[i] = [(a - f * b) % q for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
        if r == len(M): break
    return M[:r], piv
def member(v, R, piv, q):
    w = list(v)
    for row, c in zip(R, piv):
        if w[c]:
            f = w[c]; w = [(a - f * b) % q for a, b in zip(w, row)]
    return not any(w)
def points(n, q):
    return [v for v in itertools.product(range(q), repeat=n) if any(v) and next(c for c in v if c) == 1]

# ---------------- chain cells ----------------
def chain_states(n, q, profs):
    """profs[0] outermost profile (1-indexed pivot positions), profs[l+1] subset of profs[l].
    Returns list of chains (each a tuple of bases, one per level, as actual vectors), and the row structure:
    rows[l] = list of (size, pivot_row_index_in_level_l-1 or None, free_row_indices_in_level_l-1)."""
    rows = []
    J0 = profs[0]
    rows.append([(q ** (j - i - 1), None, []) for i, j in enumerate(J0)])
    for l in range(1, len(profs)):
        P = [profs[l - 1].index(j) for j in profs[l]]  # 0-indexed rows of level l-1
        rows.append([(q ** (p - i), p, [m for m in range(p) if m not in P]) for i, p in enumerate(P)])
    # level 0 bases
    free0 = [[c for c in range(j - 1) if (c + 1) not in J0] for j in J0]
    levels = []
    def level0():
        for vals in itertools.product(*[list(itertools.product(range(q), repeat=len(f))) for f in free0]):
            B = []
            for i, j in enumerate(J0):
                v = [0] * n; v[j - 1] = 1
                for c, a in zip(free0[i], vals[i]): v[c] = a
                B.append(v)
            yield B
    chains = [(B,) for B in level0()]
    for l in range(1, len(profs)):
        P = [profs[l - 1].index(j) for j in profs[l]]
        k = len(profs[l - 1])
        freel = [[m for m in range(p) if m not in P] for p in P]
        new = []
        for ch in chains:
            Bprev = ch[-1]
            for vals in itertools.product(*[list(itertools.product(range(q), repeat=len(f))) for f in freel]):
                B = []
                for i, p in enumerate(P):
                    coef = [0] * k; coef[p] = 1
                    for m, a in zip(freel[i], vals[i]): coef[m] = a
                    B.append([sum(coef[m] * Bprev[m][c] for m in range(k)) % q for c in range(n)])
                new.append(ch + (B,))
        chains = new
    return chains, rows

def query_masks(n, q, chains):
    pts = points(n, q)
    L = len(chains[0]); N = len(chains)
    red = [[rref(ch[l], q) for ch in chains] for l in range(L)]
    masks = {}
    for l in range(L):
        for v in pts:
            m = 0
            for s in range(N):
                R, piv = red[l][s]
                if member(v, R, piv, q): m |= 1 << s
            if m and m != (1 << N) - 1:
                masks.setdefault(m, (l, v))
    return masks

# ---------------- quantities ----------------
def af_min(sizes, t):
    """Alon-Furedi minimum product: min prod y_i, 1 <= y_i <= s_i, sum y_i = sum s_i - t (1 once t >= sum(s_i-1))."""
    sizes = [s for s in sizes if s > 1]
    tot = sum(s - 1 for s in sizes)
    if t >= tot: return 1
    best = None
    @lru_cache(None)
    def go(i, rem):
        if i == len(sizes): return 1 if rem == 0 else None
        out = None
        for k in range(0, min(sizes[i] - 1, rem) + 1):
            r = go(i + 1, rem - k)
            if r is not None:
                val = (sizes[i] - k) * r
                out = val if out is None else min(out, val)
        return out
    return go(0, t)

def alloc_min(items, budget):
    """items: list of (size, cap). Minimise prod(size - k) with 0 <= k <= cap, sum k <= budget."""
    @lru_cache(None)
    def go(i, rem):
        if i == len(items): return 1
        s, cap = items[i]
        return min((s - k) * go(i + 1, rem - k) for k in range(0, min(cap, rem) + 1))
    return go(0, budget)

def formula(rows, q, t, crude=False):
    flat = [(l, i) for l in range(len(rows)) for i in range(len(rows[l]))]
    best = None
    for mask in range(1 << len(flat)):
        Res = {flat[b] for b in range(len(flat)) if mask >> b & 1}
        ok = True; cost = 0
        for (l, i) in Res:
            s, p, fr = rows[l][i]
            if l > 0 and not ((l - 1, p) in Res and all((l - 1, m) in Res for m in fr)): ok = False; break
            cost += s - 1
        if not ok or cost > t: continue
        items = []
        for (l, i) in flat:
            if (l, i) in Res: continue
            s, p, fr = rows[l][i]
            if l == 0: cap = s - 1
            elif (l - 1, p) not in Res: cap = 0
            else:
                r = sum((l - 1, m) in Res for m in fr)
                if crude: cap = s - 1 if r == len(fr) else 0
                else: cap = min(s - 1, q ** r)
            items.append((s, cap))
        v = alloc_min(tuple(items), t - cost)
        best = v if best is None else min(best, v)
    return best

def cover_min(N, masks, t, p0=0, general=False):
    """C(t) by MILP."""
    if t == 0: return N
    ms = list(masks)
    if not general:
        ms = [m for m in ms if not (m >> p0) & 1]
        others = [p for p in range(N) if p != p0]
        idx = {p: i for i, p in enumerate(others)}
        nz, nu = len(ms), len(others)
        rows_, cols_, vals_ = [], [], []
        for j, m in enumerate(ms):
            mm = m; p = 0
            while mm:
                if mm & 1 and p != p0:
                    rows_.append(idx[p]); cols_.append(j); vals_.append(1)
                mm >>= 1; p += 1
        for p in others:
            rows_.append(idx[p]); cols_.append(nz + idx[p]); vals_.append(1)
        A = csr_matrix((vals_, (rows_, cols_)), shape=(nu, nz + nu))
        B = csr_matrix((np.ones(nz), ([0] * nz, list(range(nz)))), shape=(1, nz + nu))
        c = np.r_[np.zeros(nz), np.ones(nu)]
        integ = np.r_[np.ones(nz), np.zeros(nu)]
        r = milp(c, constraints=[LinearConstraint(A, lb=1, ub=np.inf), LinearConstraint(B, lb=0, ub=t)],
                 integrality=integ, bounds=Bounds(0, 1), options={'time_limit': 600})
        if r.status != 0: return None
        return 1 + int(round(r.fun))
    # general formulation: some state must stay uncovered
    nz = len(ms)
    A_cov, A_w = [], []
    rr, cc, vv = [], [], []
    k = 0
    for p in range(N):
        for j, m in enumerate(ms):
            if m >> p & 1: rr.append(k); cc.append(j); vv.append(1)
        rr.append(k); cc.append(nz + p); vv.append(1); k += 1
    cover = csr_matrix((vv, (rr, cc)), shape=(N, nz + 2 * N))
    rr, cc, vv = [], [], []; k = 0
    for p in range(N):
        for j, m in enumerate(ms):
            if m >> p & 1:
                rr += [k, k]; cc += [j, nz + N + p]; vv += [1, 1]; k += 1
    excl = csr_matrix((vv, (rr, cc)), shape=(k, nz + 2 * N))
    budget = csr_matrix((np.ones(nz), ([0] * nz, list(range(nz)))), shape=(1, nz + 2 * N))
    some = csr_matrix((np.ones(N), ([0] * N, list(range(nz + N, nz + 2 * N)))), shape=(1, nz + 2 * N))
    c = np.r_[np.zeros(nz), np.ones(N), np.zeros(N)]
    integ = np.r_[np.ones(nz), np.zeros(N), np.ones(N)]
    r = milp(c, constraints=[LinearConstraint(cover, lb=1, ub=np.inf), LinearConstraint(excl, lb=-np.inf, ub=1),
                             LinearConstraint(budget, lb=0, ub=t), LinearConstraint(some, lb=1, ub=np.inf)],
             integrality=integ, bounds=Bounds(0, 1), options={'time_limit': 600})
    return int(round(r.fun)) if r.status == 0 else None

class Timeout(Exception): pass
def minimax(N, masks, T, limit_s=120):
    memo = {}; t0 = time.time(); ms = list(masks)
    def R(S, t):
        key = (S, t)
        if key in memo: return memo[key]
        if time.time() - t0 > limit_s: raise Timeout
        best = bin(S).count('1')
        if t > 0 and best > 1:
            cand = set()
            for m in ms:
                a = S & m
                if a and a != S: cand.add(min(a, S & ~a))
            for a in sorted(cand, key=lambda a: abs(bin(a).count('1') * 2 - best)):
                v = R(a, t - 1)
                if v >= best: continue
                v = max(v, R(S & ~a, t - 1))
                if v < best:
                    best = v
                    if best == 1: break
        memo[key] = best; return best
    return [R((1 << N) - 1, t) for t in range(T + 1)]

# ---------------- driver ----------------
def run_case(n, q, profs, rows_out, exact_limit=64, general_check=False):
    t0 = time.time()
    chains, rows = chain_states(n, q, profs)
    N = len(chains)
    sizes = [r[0] for lev in rows for r in lev]
    assert N == math.prod(sizes)
    masks = query_masks(n, q, chains)
    Q = sum(s - 1 for s in sizes)
    F = [formula(rows, q, t) for t in range(Q + 1)]
    F0 = [formula(rows, q, t, crude=True) for t in range(Q + 1)]
    AF = [af_min(sizes, t) for t in range(Q + 1)]
    C = [cover_min(N, masks, t) for t in range(Q + 1)]
    Cg = [cover_min(N, masks, t, general=True) for t in range(Q + 1)] if general_check else None
    R = None
    if N <= exact_limit:
        try: R = minimax(N, masks, Q)
        except Timeout: R = 'unfinished'
    row = dict(n=n, q=q, profiles=str(profs), states=N, sizes=str([[r[0] for r in lev] for lev in rows]),
               queries=len(masks), Q=Q, C=str(C), F=str(F), F0=str(F0), AF=str(AF), R=str(R),
               general_C=str(Cg), certificate=(C == F), crude_tight=(F0 == F), af_tight=(AF == F),
               secs=round(time.time() - t0, 1))
    rows_out.append(row)
    print({k: row[k] for k in ('n', 'q', 'profiles', 'states', 'C', 'F', 'F0', 'AF', 'R', 'certificate', 'secs')}, flush=True)
    return row

def cases(big=False):
    out = []
    def subsets(J):
        for r in range(1, len(J)):
            for c in itertools.combinations(J, r): yield c
    specs = [(4, 2), (5, 2), (3, 3), (4, 3)] + ([(6, 2), (5, 3)] if big else [])
    for n, q in specs:
        for k in range(1, n):
            for J in itertools.combinations(range(1, n + 1), k):
                for J1 in subsets(J):
                    out.append((n, q, (J, J1)))
                    for J2 in subsets(J1):
                        out.append((n, q, (J, J1, J2)))
    return out

if __name__ == '__main__':
    big = '--big' in sys.argv
    outp = next((a for a in sys.argv[1:] if not a.startswith('--')), None)
    res = []
    maxN = 4096 if big else 1024
    for n, q, profs in cases(big):
        # skip cells where the inner levels carry no hidden information, and very large ones
        _, rows = chain_states(1, q, ((1,),)) if False else (None, None)
        sz = []
        J0 = profs[0]; sz += [q ** (j - i - 1) for i, j in enumerate(J0)]
        inner = 1
        for l in range(1, len(profs)):
            P = [profs[l - 1].index(j) for j in profs[l]]
            inner *= math.prod(q ** (p - i) for i, p in enumerate(P))
        N = math.prod(sz) * inner
        if inner == 1 or N > maxN or N < 4: continue
        run_case(n, q, profs, res, exact_limit=32, general_check=(N <= 32))
    if outp:
        with open(outp, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
    print('cells', len(res), 'certified C=F', sum(r['certificate'] for r in res),
          'crude formula tight', sum(r['crude_tight'] for r in res), 'AF tight', sum(r['af_tight'] for r in res))
