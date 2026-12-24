"""Letter-to-letter unambiguous transducers between word languages (the kind of object the Béal-Lombardy-Sakarovitch
theorem produces). States: (m, last input letter, last output letter), m in 0..M-1 a free 'guess' register.
A transition reads input a, writes output b, with a allowed after the last input letter (law F) and b after the
last output letter (law G); which transitions exist, which states are initial and final, is synthesized.

Requirement (makes the transducer a bijection L_F -> L_G, letter to letter):
  every F-word has exactly one accepting run, and every G-word is the output of exactly one accepting run.
Exact verification for all lengths: the input-run-count series and the output-run-count series are N-rational;
each must equal the characteristic series of its language. Equality of rational series is decided by linear
algebra (Schützenberger): build the difference representation and test whether the reachable span annihilates
the final vector. Exact rational arithmetic (fractions)."""
import itertools
from fractions import Fraction


def words(A, n):
    q = len(A); out = [()]
    for _ in range(n):
        out = [w + (c,) for w in out for c in range(q) if not w or A[w[-1]][c]]
    return out


def states(M, q):
    return [(m, a, b) for m in range(M) for a in range(q) for b in range(q)]


def series_is_zero(alpha, mats, beta):
    """alpha: row vector (list), mats: dict letter -> matrix (list of lists), beta: column (list). Exact."""
    n = len(alpha)
    basis = []  # list of (vector, pivot)

    def reduce(v):
        v = list(v)
        for bv, piv in basis:
            if v[piv] != 0:
                f = v[piv] / bv[piv]
                v = [x - f * y for x, y in zip(v, bv)]
        return v
    queue = [[Fraction(x) for x in alpha]]
    while queue:
        v = reduce(queue.pop())
        nz = [i for i, x in enumerate(v) if x != 0]
        if not nz:
            continue
        basis.append((v, nz[0]))
        if sum(x * y for x, y in zip(v, beta)) != 0:
            return False
        for a, Mx in mats.items():
            queue.append([sum(v[i] * Mx[i][j] for i in range(n)) for j in range(n)])
    return True


def verify(T, A, B, M):
    """T = dict(init=set(states), fin=set(states), trans=set((s, a, b, s2))). Exact check for all lengths."""
    q = len(A)
    S = states(M, q)
    idx = {s: i for i, s in enumerate(S)}
    n = len(S)

    def proj(side):
        # run-count automaton over the input (side=0) or output (side=1) alphabet, with a start state
        mats = {c: [[0] * (n + 1) for _ in range(n + 1)] for c in range(q)}
        for (s, a, b, s2) in T["trans"]:
            c = a if side == 0 else b
            if s == "start":
                mats[c][n][idx[s2]] += 1
            else:
                mats[c][idx[s]][idx[s2]] += 1
        alpha = [0] * n + [1]
        beta = [1 if s in T["fin"] else 0 for s in S] + [0]
        return alpha, mats, beta

    def charset(L):
        # deterministic automaton of the law's words: states = last letter, plus start
        mats = {c: [[0] * (q + 1) for _ in range(q + 1)] for c in range(q)}
        for c in range(q):
            mats[c][q][c] = 1
            for p in range(q):
                if L[p][c]:
                    mats[c][p][c] = 1
        return [0] * q + [1], mats, [1] * q + [0]

    def diff(r1, r2):
        a1, m1, b1 = r1; a2, m2, b2 = r2
        n1, n2 = len(a1), len(a2)
        alpha = a1 + a2
        beta = b1 + [-x for x in b2]
        mats = {}
        for c in m1:
            Mx = [[0] * (n1 + n2) for _ in range(n1 + n2)]
            for i in range(n1):
                for j in range(n1):
                    Mx[i][j] = m1[c][i][j]
            for i in range(n2):
                for j in range(n2):
                    Mx[n1 + i][n1 + j] = m2[c][i][j]
            mats[c] = Mx
        return alpha, mats, beta
    ok_in = series_is_zero(*diff(proj(0), charset(A)))
    ok_out = series_is_zero(*diff(proj(1), charset(B)))
    return ok_in and ok_out, ok_in, ok_out


def synth(A, B, M, D=6, timeout_ms=120000, max_iter=200):
    """Z3: transitions as Bools; for all F-words and G-words of length <= D the run counts must be exactly 1.
    Then exact verification; on failure, the bound D grows (counterexample lengths are not extracted)."""
    import time, z3
    q = len(A); t0 = time.perf_counter()
    S = states(M, q)
    tv = {}
    for s in S:
        m, la, lb = s
        for a in range(q):
            if not A[la][a]:
                continue
            for b in range(q):
                if not B[lb][b]:
                    continue
                for m2 in range(M):
                    tv[(s, a, b, (m2, a, b))] = z3.Bool("t_%s_%d_%d_%d" % ("_".join(map(str, s)), a, b, m2))
    for a in range(q):
        for b in range(q):
            for m2 in range(M):
                tv[("start", a, b, (m2, a, b))] = z3.Bool("i_%d_%d_%d" % (a, b, m2))
    fv = {s: z3.Bool("f_%s" % "_".join(map(str, s))) for s in S}
    s_ = z3.Solver(); s_.set("timeout", timeout_ms)
    # symmetry breaking is omitted; correctness only

    fronts = {0: {(): {"start": z3.IntVal(1)}}, 1: {(): {"start": z3.IntVal(1)}}}

    def extend():
        for side, L in ((0, A), (1, B)):
            nxt = {}
            for w, vec in fronts[side].items():
                for c in range(q):
                    if w and not L[w[-1]][c]:
                        continue
                    nv = {}
                    for (s, a, b, s2), var in tv.items():
                        lab = a if side == 0 else b
                        if lab != c or s not in vec:
                            continue
                        nv[s2] = nv.get(s2, 0) + z3.If(var, vec[s], 0)
                    nxt[w + (c,)] = nv
            for w, vec in nxt.items():
                s_.add(z3.Sum([z3.If(fv[s], e, 0) for s, e in vec.items()] or [z3.IntVal(0)]) == 1)
            fronts[side] = nxt
    t_solve = 0.0; t_ver = 0.0; it = 0
    for _ in range(D):
        extend()
    Dc = D
    while it < max_iter:
        it += 1
        ts = time.perf_counter(); r = s_.check(); t_solve += time.perf_counter() - ts
        if r == z3.unsat:
            return dict(result="no_transducer", M=M, D=Dc, iterations=it, t_solve=t_solve, t_verify=t_ver, total=time.perf_counter() - t0)
        if r != z3.sat:
            return dict(result="gave_up", M=M, D=Dc, iterations=it, t_solve=t_solve, t_verify=t_ver, total=time.perf_counter() - t0)
        mdl = s_.model()
        T = dict(trans={k for k, v in tv.items() if z3.is_true(mdl.eval(v, model_completion=True))},
                 fin={s for s, v in fv.items() if z3.is_true(mdl.eval(v, model_completion=True))})
        tt = time.perf_counter(); ok, oi, oo = verify(T, A, B, M); t_ver += time.perf_counter() - tt
        if ok:
            return dict(result="proved", T=T, M=M, D=Dc, iterations=it, t_solve=t_solve, t_verify=t_ver, total=time.perf_counter() - t0)
        extend(); Dc += 1
    return dict(result="gave_up", M=M, D=Dc, iterations=it, t_solve=t_solve, t_verify=t_ver, total=time.perf_counter() - t0)


def synth_unstructured(A, B, s, D=5, timeout_ms=120000, max_iter=30):
    """Baseline without the derived structure: s anonymous states, any transitions (p, a, b, p'), initial and final
    sets free. Requirements as before, plus: words outside L_F (resp. L_G) of length <= D have no run."""
    import time, z3
    q = len(A); t0 = time.perf_counter()
    S = list(range(s))
    tv = {(p, a, b, p2): z3.Bool(f"t{p}_{a}_{b}_{p2}") for p in S for a in range(q) for b in range(q) for p2 in S}
    iv = {p: z3.Bool(f"i{p}") for p in S}; fv = {p: z3.Bool(f"f{p}") for p in S}
    sol = z3.Solver(); sol.set("timeout", timeout_ms)
    fronts = {0: {(): {p: z3.If(iv[p], 1, 0) for p in S}}, 1: {(): {p: z3.If(iv[p], 1, 0) for p in S}}}
    def inlang(L, w):
        return all(L[w[i]][w[i + 1]] for i in range(len(w) - 1))
    def extend():
        for side, L in ((0, A), (1, B)):
            nxt = {}
            for w, vec in fronts[side].items():
                for c in range(q):
                    nv = {}
                    for (p, a, b, p2), var in tv.items():
                        if (a if side == 0 else b) != c:
                            continue
                        nv[p2] = nv.get(p2, 0) + z3.If(var, vec[p], 0)
                    nxt[w + (c,)] = nv
            for w, vec in nxt.items():
                sol.add(z3.Sum([z3.If(fv[p], e, 0) for p, e in vec.items()]) == (1 if inlang(L, w) else 0))
            fronts[side] = nxt
    for _ in range(D):
        extend()
    t_solve = 0.0; it = 0
    ts = time.perf_counter(); r = sol.check(); t_solve += time.perf_counter() - ts
    res = "found_bounded" if r == z3.sat else ("no_transducer" if r == z3.unsat else "gave_up")
    out = dict(result=res, s=s, D=D, t_solve=t_solve, total=time.perf_counter() - t0)
    if r == z3.sat:
        m = sol.model()
        T = dict(trans={("start" if False else p, a, b, p2) for (p, a, b, p2), v in tv.items() if z3.is_true(m.eval(v, model_completion=True))},
                 init={p for p in S if z3.is_true(m.eval(iv[p], model_completion=True))},
                 fin={p for p in S if z3.is_true(m.eval(fv[p], model_completion=True))})
        out["T"] = T
    return out
