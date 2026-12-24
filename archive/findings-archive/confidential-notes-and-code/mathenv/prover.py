"""Proof method M0 (anchored raster codes) as a reusable, self-contained module, plus helpers that were defined
in the kernel during the 23-24 Dec runs. Behaviour is identical to those kernel definitions."""
import itertools
import collections
import numpy as np
import f2p

PERMS = list(itertools.permutations(range(4)))


def valid_arrays(Q, F, m, n):
    A = Q.allowed(F)
    rows = [r for r in itertools.product(range(Q.q), repeat=n) if all(A[r[j], r[j + 1]] for j in range(n - 1))]
    comp = {r: [s for s in rows if all(A[r[j], s[j]] for j in range(n))] for r in rows}
    out = []

    def rec(stack):
        if len(stack) == m:
            out.append(np.array(stack))
            return
        for s in (rows if not stack else comp[stack[-1]]):
            rec(stack + [s])
    rec([])
    return out


def strong_sound(Q, F, G, code):
    A, B = Q.allowed(F), Q.allowed(G)
    q = Q.q
    bad, missing = [], set()

    def c(l, u):
        return (q if l is None else l) * (q + 1) + (q if u is None else u)

    def get(l, u, x):
        k = c(l, u)
        if k not in code:
            missing.add((l, u))
            return None
        return code[k][x]
    for top in (True, False):
        for left in (True, False):
            cells = [(r, s) for r in (0, 1) for s in (0, 1, 2) if not (top and r == 0) and not (left and s == 0)]
            for vals in itertools.product(range(q), repeat=len(cells)):
                P = dict(zip(cells, vals))
                if any(A[P[(r, s)], P[(r, s + 1)]] == 0 for (r, s) in P if (r, s + 1) in P):
                    continue
                if any(A[P[(0, s)], P[(1, s)]] == 0 for s in range(3) if (0, s) in P and (1, s) in P):
                    continue
                g = lambda r, s: P.get((r, s))
                y1 = get(g(1, 0), g(0, 1), P[(1, 1)]); y2 = get(P[(1, 1)], g(0, 2), P[(1, 2)])
                if y1 is None or y2 is None:
                    bad.append(("h-missing", P)); continue
                if not B[y1, y2]:
                    bad.append(("h", P))
                y1 = get(g(0, 1), g(1, 0), P[(1, 1)]); y2 = get(g(0, 2), P[(1, 1)], P[(1, 2)])
                if y1 is None or y2 is None:
                    bad.append(("v-missing", P)); continue
                if not B[y1, y2]:
                    bad.append(("v", P))
    return bad, missing


def contexts_complete(Q, F, code):
    A = Q.allowed(F); q = Q.q; miss = set()
    k = lambda l, u: (q if l is None else l) * (q + 1) + (q if u is None else u)
    for top in (True, False):
        for left in (True, False):
            for x in range(q):
                for l in ([None] if left else range(q)):
                    for u in ([None] if top else range(q)):
                        if l is not None and not A[l, x]: continue
                        if u is not None and not A[u, x]: continue
                        if l is not None and u is not None and not any(A[c, l] and A[c, u] for c in range(q)): continue
                        if k(l, u) not in code: miss.add((l, u))
    return miss


def perm_law(F, s):
    return frozenset((s[a], s[b]) for a, b in F)


def targets(Q, F):
    seen = {}
    for s in PERMS:
        for r in (False, True):
            T = perm_law(Q.rev(F) if r else F, s)
            seen.setdefault(frozenset(T), (s, r))
    return seen


def try_pair(Q, a, b, node_limit=300000, stats=None):
    """Method M0. Returns (attempt log, certificate or None). The certificate holds source/target laws and code."""
    Fa, Gb = Q.law(a), Q.law(b)
    out = []
    for direction, (X0, Y0) in {"a->b": (Fa, Gb), "b->a": (Gb, Fa)}.items():
        for sr in (False, True):
            S = Q.rev(X0) if sr else X0
            for T, (s, r) in targets(Q, Y0).items():
                T = set(T)
                cd, nd = f2p.anchored_code2(Q, S, T, node_limit=node_limit)
                if stats is not None:
                    stats["nodes"] = stats.get("nodes", 0) + nd
                    stats.setdefault("fails", []).append(dict(direction=direction, source_rev=sr, target=(s, r),
                                                              found=cd is not None, nodes=nd))
                if cd is None:
                    continue
                if strong_sound(Q, S, T, cd)[0] or contexts_complete(Q, S, cd):
                    continue
                res = dict(direction=direction, source_rev=sr, target_perm=s, target_rev=r)
                for k in (1, 2):
                    ok, cx = f2p.surjectivity_certificate(Q, S, T, cd, k=k)
                    res[f"onto_k{k}"] = ok
                    if ok:
                        break
                out.append(res)
                if res.get("onto_k1") or res.get("onto_k2"):
                    return out, dict(pair=[a, b], S=sorted(S), T=sorted(T), code={int(k): list(v) for k, v in cd.items()}, **res)
                break
    return out, None
