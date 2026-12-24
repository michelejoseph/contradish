"""Two-sided window codes on words: y_i = g(x_{i-1}, x_i, x_{i+1}), with None beyond the ends. Not sequential in
either direction, so the first/last-letter invariants do not apply. This is a bimachine whose left and right
automata both remember one letter.

Certificate for all lengths (exact): (1) every image is a G-word (windows of length <= 4 with boundaries);
(2) the map is injective on F-words of every length (product automaton over pairs of inputs, no reachable state
with distinct inputs and equal outputs); with equal word counts for every length, (1)+(2) imply a bijection.
"""
import itertools
import collections

N = None


def keys(A):
    q = len(A)
    out = []
    for l in list(range(q)) + [N]:
        for x in range(q):
            for r in list(range(q)) + [N]:
                if (l is N or A[l][x]) and (r is N or A[x][r]):
                    out.append((l, x, r))
    return out


def into_windows(A):
    """Pairs of adjacent cells' keys that occur in some F-word: ((l,x,r),(x,r,s)) with boundaries."""
    q = len(A)
    L = list(range(q)) + [N]
    pairs = set()
    for x in range(q):
        for r in range(q):
            if not A[x][r]:
                continue
            for l in L:
                if l is not N and not A[l][x]:
                    continue
                for s in L:
                    if s is not N and not A[r][s]:
                        continue
                    pairs.add(((l, x, r), (x, r, s)))
    return pairs


def image(g, w):
    n = len(w)
    return tuple(g[(w[i - 1] if i else N, w[i], w[i + 1] if i + 1 < n else N)] for i in range(n))


def into_ok(g, A, B):
    return all(B[g[k1]][g[k2]] for k1, k2 in into_windows(A))


def injectivity_counterexample(g, A):
    """BFS over pairs of F-words read in parallel. State after reading position i: (u_{i-1}, u_i, v_{i-1}, v_i, d)
    where outputs up to position i-1 have been compared equal, d = inputs differ so far. Output at i is emitted when
    the letter i+1 (or the end) is read. Returns a pair of words with equal images, or None."""
    q = len(A)
    start = []
    from collections import deque
    seen = {}
    dq = deque()
    for a in range(q):
        for b in range(q):
            st = (N, a, N, b, a != b)
            if st not in seen:
                seen[st] = ((a,), (b,)); dq.append(st)
    while dq:
        st = dq.popleft()
        up, uc, vp, vc, d = st
        u, v = seen[st]
        # end here: last outputs
        if g[(up, uc, N)] == g[(vp, vc, N)] and d:
            return u, v
        for a in range(q):
            if not A[uc][a]:
                continue
            for b in range(q):
                if not A[vc][b]:
                    continue
                if g[(up, uc, a)] != g[(vp, vc, b)]:
                    continue
                ns = (uc, a, vc, b, d or a != b)
                if ns not in seen:
                    seen[ns] = (u + (a,), v + (b,)); dq.append(ns)
    return None


def word_counts_by_prefix(A, n, plen):
    """Number of F-words of length n, by their first plen letters (plen <= n)."""
    q = len(A)
    cnt = collections.Counter()
    def rec(w):
        if len(w) == n:
            cnt[w[:plen]] += 1; return
        for c in range(q):
            if not w or A[w[-1]][c]:
                rec(w + (c,))
    rec(())
    return cnt


def synth(A, B, mode="cegis", L_derive=7, L_bounded=6, timeout_ms=60000, max_iter=400):
    """Synthesize g with Z3. mode:
       'cegis'   : into-constraints, then injectivity counterexamples added one at a time;
       'guided'  : as cegis plus derived necessary constraints (first- and last-image-letter counts, n<=L_derive);
       'bounded' : into-constraints plus explicit injectivity on all words of length <= L_bounded, then verify.
    Returns dict(result in {proved, no_code, gave_up}, g, iterations, times)."""
    import time
    import z3
    q = len(A)
    t0 = time.perf_counter()
    K = keys(A)
    v = {k: z3.Int("g_%s_%s_%s" % k) for k in K}
    s = z3.Solver(); s.set("timeout", timeout_ms)
    for k in K:
        s.add(v[k] >= 0, v[k] < q)
    for k1, k2 in into_windows(A):
        for a in range(q):
            for b in range(q):
                if not B[a][b]:
                    s.add(z3.Not(z3.And(v[k1] == a, v[k2] == b)))
    t_derive = 0.0
    if mode == "guided":
        td = time.perf_counter()
        for n in range(1, L_derive + 1):
            cF = word_counts_by_prefix(A, n, min(2, n)); cG = word_counts_by_prefix(B, n, 1)
            AT = [[A[j][i] for j in range(q)] for i in range(q)]; BT = [[B[j][i] for j in range(q)] for i in range(q)]
            cFr = word_counts_by_prefix(AT, n, min(2, n)); cGr = word_counts_by_prefix(BT, n, 1)
            for c in range(q):
                if n == 1:
                    s.add(z3.Sum([z3.If(v[(N, x, N)] == c, cF[(x,)], 0) for x in range(q)]) == cG[(c,)])
                else:
                    s.add(z3.Sum([z3.If(v[(N, w[0], w[1])] == c, m, 0) for w, m in cF.items()]) == cG[(c,)])
                    # last letter: reading reversed words, key is (prev, last, None) = (w[1], w[0], N) in reversed terms
                    s.add(z3.Sum([z3.If(v[(w[1], w[0], N)] == c, m, 0) for w, m in cFr.items()]) == cGr[(c,)])
        t_derive = time.perf_counter() - td
    if mode == "bounded":
        for n in range(1, L_bounded + 1):
            W = []
            def rec(w):
                if len(w) == n: W.append(w); return
                for c in range(q):
                    if not w or A[w[-1]][c]: rec(w + (c,))
            rec(())
            def expr(w):
                return [v[(w[i - 1] if i else N, w[i], w[i + 1] if i + 1 < n else N)] for i in range(n)]
            # distinct images: encode each image as an integer
            codes = [z3.Sum([e * (q ** i) for i, e in enumerate(expr(w))]) for w in W]
            if len(codes) > 1:
                s.add(z3.Distinct(codes))
    t_solve = 0.0; t_verify = 0.0; it = 0
    while it < max_iter:
        it += 1
        ts = time.perf_counter(); r = s.check(); t_solve += time.perf_counter() - ts
        if r == z3.unsat:
            return dict(result="no_code", iterations=it, t_derive=t_derive, t_solve=t_solve, t_verify=t_verify, total=time.perf_counter() - t0)
        if r != z3.sat:
            return dict(result="gave_up", iterations=it, t_derive=t_derive, t_solve=t_solve, t_verify=t_verify, total=time.perf_counter() - t0)
        mdl = s.model(); g = {k: mdl[v[k]].as_long() for k in K}
        tv = time.perf_counter(); cx = injectivity_counterexample(g, A); t_verify += time.perf_counter() - tv
        if cx is None:
            return dict(result="proved", g=g, iterations=it, t_derive=t_derive, t_solve=t_solve, t_verify=t_verify, total=time.perf_counter() - t0)
        u, w = cx
        def expr(x):
            n = len(x)
            return [v[(x[i - 1] if i else N, x[i], x[i + 1] if i + 1 < n else N)] for i in range(n)]
        s.add(z3.Or([a != b for a, b in zip(expr(u), expr(w))]))
    return dict(result="gave_up", iterations=it, t_derive=t_derive, t_solve=t_solve, t_verify=t_verify, total=time.perf_counter() - t0)


def enum_synth(A, B, budget_s=30, seed=0):
    """Unrestricted program-synthesis baseline: random tables g, keep those passing into_ok, test injectivity."""
    import random, time
    rng = random.Random(seed); q = len(A); K = keys(A); t0 = time.perf_counter(); tried = 0; into = 0
    while time.perf_counter() - t0 < budget_s:
        g = {k: rng.randrange(q) for k in K}; tried += 1
        if not into_ok(g, A, B):
            continue
        into += 1
        if injectivity_counterexample(g, A) is None:
            return dict(result="proved", tried=tried, into=into, total=time.perf_counter() - t0, g=g)
    return dict(result="gave_up", tried=tried, into=into, total=time.perf_counter() - t0)
