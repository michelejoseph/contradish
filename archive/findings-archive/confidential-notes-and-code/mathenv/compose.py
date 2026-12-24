"""Compositional synthesis of letter-to-letter word bijections from elementary operations, with no list of target
architectures. Elementary operations:
  L(S, k): deterministic left-to-right machine, S states, writes a letter of an alphabet of size k at each position;
  R(S, k): the same machine reading right-to-left.
A program is a pipeline of operations; the last stage writes letters 0..3.

Necessary properties are DERIVED from a program's dependency signature, not supplied: for each end of the word,
whether the output letter there depends on a bounded window of input letters at that end (e.g. L writes position 0
from input 0 only) and, if so, the exact boundary condition every such map must meet (an integer program, exact for
all lengths). Programs whose derived condition fails are pruned before any search.

Synthesis: Z3 over the machines' tables with exactly-one constraints on all words up to a bound; exact verification
for every length by series equality (the program is compiled to an unambiguous transducer)."""
import itertools
import numpy as np
from fractions import Fraction

N = None


# ---------- dependency signatures (derived from the operations) ----------
def signature(prog):
    """For output position 0 and n-1: ('bounded', d) if it depends on at most the first (last) d input letters for
    every length, else ('unbounded',). Composition by propagating windows stage by stage."""
    start = ("bounded", 1); end = ("bounded", 1)    # identity
    for op in prog:
        kind = op[0]
        if kind == "L":
            # out_0 depends on in_0; out_{n-1} depends on everything
            end = ("unbounded",)
            # start window unchanged in size
        elif kind == "R":
            start = ("unbounded",)
    return dict(start=start, end=end)


def boundary_condition(AF, AG, d, at_end=False, T=10):
    """Exact (all lengths >= d+1) necessary condition when the output letter at an end depends only on the d input
    letters at that end. Integer program: an assignment of output letters to F-windows of length d whose counts
    match G's counts by end letter for every length."""
    import z3
    if at_end:
        AF, AG = AF.T, AG.T
    def seqs(A, Nn):
        A = A.astype(object); v = np.ones(4, dtype=object); w = np.ones(4, dtype=object)
        f = [[0] * (Nn + 1) for _ in range(4)]; e = [[0] * (Nn + 1) for _ in range(4)]
        for n in range(1, Nn + 1):
            for l in range(4): f[l][n] = int(v[l]); e[l][n] = int(w[l])
            v = A.dot(v); w = A.T.dot(w)
        return f, e
    r = d - 1
    fF, eF = seqs(AF, r + T + 2); fG, _ = seqs(AG, r + T + 2)
    s = z3.Solver(); k = [[z3.Int(f"k{c}{l}") for l in range(4)] for c in range(4)]
    for c in range(4):
        for l in range(4):
            s.add(k[c][l] >= 0)
    for l in range(4):
        s.add(sum(k[c][l] for c in range(4)) == eF[l][r + 1])
    for c in range(4):
        for t in range(1, T + 1):
            s.add(sum(k[c][l] * fF[l][t] for l in range(4)) == fG[c][t + r])
    return s.check() == z3.sat


def derived_ok(prog, AF, AG):
    sig = signature(prog)
    ok = True
    if sig["start"][0] == "bounded":
        ok = ok and boundary_condition(AF, AG, sig["start"][1], at_end=False)
    if sig["end"][0] == "bounded":
        ok = ok and boundary_condition(AF, AG, sig["end"][1], at_end=True)
    return ok, sig


# ---------- evaluation ----------
def run(prog, tables, w):
    z = list(w)
    for op, tb in zip(prog, tables):
        kind, S, k = op
        delta, lam = tb
        n = len(z); out = [0] * n
        if kind == "L":
            s = 0
            for i in range(n):
                out[i] = lam[s][z[i]]; s = delta[s][z[i]]
        else:
            s = 0
            for i in range(n - 1, -1, -1):
                out[i] = lam[s][z[i]]; s = delta[s][z[i]]
        z = out
    return tuple(z)


def words(A, n):
    out = [()]
    for _ in range(n):
        out = [w + (c,) for w in out for c in range(4) if not w or A[w[-1]][c]]
    return out


# ---------- synthesis ----------
def synth(prog, AF, AG, D=6, timeout_ms=60000):
    """Z3 with finite enumeration sorts and uninterpreted functions for each stage's transition and output tables."""
    import z3, time
    t0 = time.perf_counter()
    s = z3.Solver(); s.set("timeout", timeout_ms)
    insz = 4
    funs = []
    for si, (kind, S, k) in enumerate(prog):
        delta = z3.Function(f"d{si}", z3.IntSort(), z3.IntSort(), z3.IntSort())
        lam = z3.Function(f"l{si}", z3.IntSort(), z3.IntSort(), z3.IntSort())
        for a in range(S):
            for x in range(insz):
                s.add(delta(a, x) >= 0, delta(a, x) < S, lam(a, x) >= 0, lam(a, x) < k)
        funs.append((kind, S, insz, delta, lam)); insz = k
    def sym_run(w):
        z = [z3.IntVal(c) for c in w]
        for (kind, S, isz, delta, lam) in funs:
            n = len(z); out = [None] * n; st = z3.IntVal(0)
            idx = range(n) if kind == "L" else range(n - 1, -1, -1)
            for i in idx:
                out[i] = lam(st, z[i]); st = delta(st, z[i])
            z = out
        return z
    for n in range(1, D + 1):
        WF = words(AF, n)
        outs = [sym_run(w) for w in WF]
        bad = [(a, b) for a in range(4) for b in range(4) if not AG[a][b]]
        for y in outs:
            for i in range(n - 1):
                for a, b in bad:
                    s.add(z3.Not(z3.And(y[i] == a, y[i + 1] == b)))
        if len(outs) > 1:
            s.add(z3.Distinct([z3.Sum([yy * (4 ** i) for i, yy in enumerate(y)]) for y in outs]))
    r = s.check(); t1 = time.perf_counter() - t0
    if r != z3.sat:
        return dict(result="no_program" if r == z3.unsat else "gave_up", t_synth=t1)
    m = s.model()
    tables = []
    for (kind, S, isz, delta, lam) in funs:
        tables.append(([[m.eval(delta(a, x), model_completion=True).as_long() for x in range(isz)] for a in range(S)],
                       [[m.eval(lam(a, x), model_completion=True).as_long() for x in range(isz)] for a in range(S)]))
    return dict(result="candidate", tables=tables, t_synth=t1)


# ---------- exact verification (all lengths) ----------
def _compile_RL(R, L, AF, AG):
    """Transducer for the program [R, L] (R may be None = identity, L may be None = identity).
    State after reading position i: (t, l, x_i, y_i) with t the guessed right-to-left state used to emit at i.
    Reading x_{i+1}: guess t' with deltaR[t'][x_{i+1}] == t ... (see compose docstring)."""
    SR = len(R[0]) if R else 1
    SL = len(L[0]) if L else 1
    def zR(t, x): return R[1][t][x] if R else x
    def dR(t, x): return R[0][t][x] if R else 0
    def yL(l, z): return L[1][l][z] if L else z
    def dL(l, z): return L[0][l][z] if L else 0
    trans = []
    # start: read x0 with a guessed emit-state t1
    for x in range(4):
        for t in range(SR):
            z = zR(t, x); y = yL(0, z)
            if not (0 <= y < 4): continue
            trans.append(("start", x, y, (t, dL(0, z), x, y)))
    states = {}
    for t in range(SR):
        for l in range(SL):
            for xl in range(4):
                for yl in range(4):
                    st = (t, l, xl, yl)
                    for x in range(4):
                        if not AF[xl][x]: continue
                        for t2 in range(SR):
                            if dR(t2, x) != t: continue
                            z = zR(t2, x); y = yL(l, z)
                            if not (0 <= y < 4) or not AG[yl][y]: continue
                            trans.append((st, x, y, (t2, dL(l, z), x, y)))
    allstates = sorted({tr[3] for tr in trans} | {tr[0] for tr in trans if tr[0] != "start"})
    # final: the last emit-state must have been produced from the initial right state 0: dR(t_last, x_last)?? no:
    # t_{i+1} is the state *before* reading x_i from the right; for the last position that state is the initial 0.
    fin = {st for st in allstates if st[0] == 0}
    return trans, allstates, fin


def series_check(trans, allstates, fin, AF, AG):
    import unamb
    idx = {s: i for i, s in enumerate(allstates)}; n = len(allstates)
    def proj(side):
        mats = {c: [[0] * (n + 1) for _ in range(n + 1)] for c in range(4)}
        for (s, x, y, s2) in trans:
            c = x if side == 0 else y
            i = n if s == "start" else idx[s]
            mats[c][i][idx[s2]] += 1
        return [0] * n + [1], mats, [1 if s in fin else 0 for s in allstates] + [0]
    def lang(L):
        mats = {c: [[0] * 5 for _ in range(5)] for c in range(4)}
        for c in range(4):
            mats[c][4][c] = 1
            for p in range(4):
                if L[p][c]: mats[c][p][c] = 1
        return [0] * 4 + [1], mats, [1] * 4 + [0]
    def diff(r1, r2):
        a1, m1, b1 = r1; a2, m2, b2 = r2; n1, n2 = len(a1), len(a2)
        mats = {}
        for c in range(4):
            Mx = [[0] * (n1 + n2) for _ in range(n1 + n2)]
            for i in range(n1):
                for j in range(n1): Mx[i][j] = m1[c][i][j]
            for i in range(n2):
                for j in range(n2): Mx[n1 + i][n1 + j] = m2[c][i][j]
            mats[c] = Mx
        return a1 + a2, mats, b1 + [-x for x in b2]
    return unamb.series_is_zero(*diff(proj(0), lang(AF))) and unamb.series_is_zero(*diff(proj(1), lang(AG)))


def verify(prog, tables, AF, AG, N_check=8):
    """Exact for every length, for programs [L], [R], [R, L], [L, R] (the last by reversing words)."""
    for n in range(1, N_check + 1):
        WF = words(AF, n); WG = set(words(AG, n))
        ys = [run(prog, tables, w) for w in WF]
        if len(set(ys)) != len(WF) or not set(ys) <= WG or len(WG) != len(WF):
            return False, "brute"
    kinds = [op[0] for op in prog]
    T = lambda M: [[M[j][i] for j in range(4)] for i in range(4)]
    if kinds == ["L"]:
        args = (None, tables[0], AF, AG)
    elif kinds == ["R"]:
        args = (tables[0], None, AF, AG)
    elif kinds == ["R", "L"]:
        args = (tables[0], tables[1], AF, AG)
    elif kinds == ["L", "R"]:
        args = (tables[0], tables[1], T(AF), T(AG))      # reverse every word: the L stage acts as an R stage first
    else:
        return None, "no exact verifier for this shape"
    trans, st, fin = _compile_RL(*args)
    return series_check(trans, st, fin, args[2], args[3]), "exact"


def programs(max_states=4):
    """Enumerate pipelines by size: one stage, then two stages, increasing state counts and intermediate alphabet."""
    out = []
    for S in range(1, max_states + 1):
        out += [(("L", S, 4),), (("R", S, 4),)]
    for S1 in range(1, max_states + 1):
        for k in (4, 8):
            for S2 in range(1, 3):
                out += [(("R", S1, k), ("L", S2, 4)), (("L", S1, k), ("R", S2, 4))]
    out.sort(key=lambda p: (len(p), sum(op[1] for op in p), sum(op[2] for op in p)))
    return out


def search(AF, AG, prune=True, budget_s=300, D=6, log=None):
    import time
    t0 = time.perf_counter(); costs = dict(derive=0.0, synth=0.0, verify=0.0)
    AFn, AGn = np.array(AF, dtype=int), np.array(AG, dtype=int)
    tried = 0; pruned = 0
    for prog in programs():
        if time.perf_counter() - t0 > budget_s:
            return dict(result="budget", tried=tried, pruned=pruned, **costs, total=time.perf_counter() - t0)
        if prune:
            td = time.perf_counter(); ok, sig = derived_ok(prog, AFn, AGn); costs["derive"] += time.perf_counter() - td
            if not ok:
                pruned += 1
                if log is not None: log.append((prog, "pruned", sig))
                continue
        tried += 1
        for Dc in range(3, D + 1):          # counterexample-driven deepening: verify, and only then add longer words
            r = synth(prog, AF, AG, D=Dc, timeout_ms=60000); costs["synth"] += r["t_synth"]
            if r["result"] != "candidate":
                break
            tv = time.perf_counter(); ok, how = verify(prog, r["tables"], AF, AG); costs["verify"] += time.perf_counter() - tv
            if ok:
                if log is not None: log.append((prog, "proved", Dc))
                return dict(result="proved", program=prog, tables=r["tables"], how=how, D=Dc, tried=tried, pruned=pruned, **costs, total=time.perf_counter() - t0)
        if log is not None: log.append((prog, r["result"]))
    return dict(result="exhausted", tried=tried, pruned=pruned, **costs, total=time.perf_counter() - t0)
