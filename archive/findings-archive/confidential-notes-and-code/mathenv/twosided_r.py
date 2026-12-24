"""Radius-r two-sided window codes on words: y_i = g(x_{i-r..i-1}, x_i, x_{i+1..i+r}), None beyond the ends.
Exact certificate for all lengths: into (all windows with every boundary truncation) + injectivity (BFS over
pairs of words). Equal word counts for every length then give a bijection."""
import itertools, collections
N = None


def words(A, n):
    q = len(A); out = [()]
    for _ in range(n):
        out = [w + (c,) for w in out for c in range(q) if not w or A[w[-1]][c]]
    return out


def key(w, i, r):
    n = len(w)
    left = tuple(w[j] if j >= 0 else N for j in range(i - r, i))
    right = tuple(w[j] if j < n else N for j in range(i + 1, i + r + 1))
    return left + (w[i],) + right


def all_keys(A, r):
    ks = set()
    for a in range(r + 1):
        for c in range(r + 1):
            for w in words(A, a + 1 + c):
                k = key(w, a, r)
                # truncation flags: a<r means the word starts there, c<r means it ends there
                if a == r and c == r or True:
                    ks.add(k)
    return sorted(ks, key=str)


def into_pairs(A, r):
    pairs = set()
    for a in range(r + 1):
        for c in range(r + 1):
            for w in words(A, a + 2 + c):
                pairs.add((key(w, a, r), key(w, a + 1, r)))
    return pairs


def image(g, w, r):
    return tuple(g[key(w, i, r)] for i in range(len(w)))


def injectivity_counterexample(g, A, r, max_states=2_000_000):
    """BFS over pairs of words. State: (tail_u, tail_v, d) with the last 2r+1 letters (None-padded at the start);
    outputs are compared as soon as their right context is known; at the end the remaining r outputs are flushed."""
    q = len(A)
    from collections import deque
    pad = (N,) * (2 * r)
    def out_at(tail, pos_from_end):
        # tail = last 2r+1 letters (with N for before the start); output for the letter at index len-1-pos_from_end
        return None
    seen = {}; dq = deque()
    def outputs_on_extend(tail, newc):
        t = tail + (newc,)  # length 2r+2; center letter at index r (relative): has r left and r right letters
        t = t[-(2 * r + 1):]
        return t
    # represent state tail as last 2r letters plus d
    for a in range(q):
        for b in range(q):
            st = (pad + (a,))[-(2 * r):] if r else (), (pad + (b,))[-(2 * r):] if r else (), a != b
            st = (st[0], st[1], st[2])
            seen[st] = ((a,), (b,)); dq.append(st)
            if r == 0:
                pass
    while dq:
        if len(seen) > max_states:
            return "too_big"
        st = dq.popleft(); tu, tv, d = st; u, v = seen[st]
        # check ending here: flush outputs of the last r letters of u and v (and for short words all letters)
        if d:
            # compare the unflushed outputs: positions len-r .. len-1 (or all if shorter)
            n = len(u); lo = max(0, n - r)
            ok = all(g[key(u, i, r)] == g[key(v, i, r)] for i in range(lo, n))
            if ok:
                return u, v
        for a in range(q):
            if not A[u[-1]][a]:
                continue
            for b in range(q):
                if not A[v[-1]][b]:
                    continue
                u2, v2 = u + (a,), v + (b,)
                i = len(u2) - 1 - r          # this position's output is now determined
                if i >= 0 and g[key(u2, i, r)] != g[key(v2, i, r)]:
                    continue
                ns = (u2[-(2 * r):] if r else (), v2[-(2 * r):] if r else (), d or a != b)
                # the key at a position needs up to r letters back, plus the letters around: keep the true word suffix
                if ns not in seen:
                    seen[ns] = (u2, v2); dq.append(ns)
    return None


def synth(A, B, r, mode="cegis", L_derive=7, timeout_ms=120000, max_iter=600, max_states=2_000_000):
    import time, z3
    q = len(A); t0 = time.perf_counter()
    K = all_keys(A, r)
    v = {k: z3.Int("g" + "_".join("n" if x is None else str(x) for x in k)) for k in K}
    s = z3.Solver(); s.set("timeout", timeout_ms)
    for k in K:
        s.add(v[k] >= 0, v[k] < q)
    for k1, k2 in into_pairs(A, r):
        for a in range(q):
            for b in range(q):
                if not B[a][b]:
                    s.add(z3.Not(z3.And(v[k1] == a, v[k2] == b)))
    t_derive = 0.0
    if mode == "guided":
        td = time.perf_counter()
        for n in range(1, L_derive + 1):
            WF = words(A, n); WG = words(B, n)
            for c in range(q):
                first = collections.Counter(key(w, 0, r) for w in WF)
                last = collections.Counter(key(w, n - 1, r) for w in WF)
                s.add(z3.Sum([z3.If(v[k] == c, m, 0) for k, m in first.items()]) == sum(1 for w in WG if w[0] == c))
                s.add(z3.Sum([z3.If(v[k] == c, m, 0) for k, m in last.items()]) == sum(1 for w in WG if w[-1] == c))
        t_derive = time.perf_counter() - td
    t_solve = t_verify = 0.0; it = 0
    while it < max_iter:
        it += 1
        ts = time.perf_counter(); res = s.check(); t_solve += time.perf_counter() - ts
        base = dict(iterations=it, t_derive=t_derive, t_solve=t_solve, t_verify=t_verify, keys=len(K))
        if res == z3.unsat:
            return dict(result="no_code", total=time.perf_counter() - t0, **base)
        if res != z3.sat:
            return dict(result="gave_up", total=time.perf_counter() - t0, **base)
        m = s.model(); g = {k: m[v[k]].as_long() for k in K}
        tv = time.perf_counter(); cx = injectivity_counterexample(g, A, r, max_states); t_verify += time.perf_counter() - tv
        base["t_verify"] = t_verify
        if cx is None:
            return dict(result="proved", g=g, total=time.perf_counter() - t0, **base)
        if cx == "too_big":
            return dict(result="gave_up", total=time.perf_counter() - t0, **base)
        u, w = cx
        s.add(z3.Or([v[key(u, i, r)] != v[key(w, i, r)] for i in range(len(u))]))
    return dict(result="gave_up", total=time.perf_counter() - t0, iterations=it, t_derive=t_derive, t_solve=t_solve, t_verify=t_verify, keys=len(K))


def brute(g, A, B, r, N=8):
    for n in range(1, N + 1):
        W = words(A, n); imgs = {image(g, w, r) for w in W}
        if len(imgs) != len(W) or not imgs <= set(words(B, n)):
            return False
    return True
