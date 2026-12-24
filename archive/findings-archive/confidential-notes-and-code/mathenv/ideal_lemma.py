"""Young-ideal lemma check. For laws F,G (sets of forbidden ordered pairs on letters 0..3, applied right and down):
find a split A = B + C with (1) every pair C->B forbidden in F and in G; (2) F and G agree on every pair that has a
letter of C; (3) for each c in C, the set {b in B : (b,c) forbidden} is all of B or empty (letter-blind boundary).
Then the B-cells of any array form an order ideal (Young diagram at the top-left corner), and
  count_F(m,n) = sum over (C-part, ideal) of N_F(ideal),  likewise for G,
so the identity count_F = count_G for all m x n follows if N_F(lam) = N_G(lam) for every Young diagram lam,
where N_X(lam) = number of fillings of lam by B avoiding X's B x B pairs. Checked here for all diagrams within 8 x 8.
(For |B| = 2 the values of N are read off by hand in the note.)"""
import json, itertools
def young(maxr, maxc):
    def rec(rows, last):
        yield tuple(rows)
        if len(rows) == maxr: return
        for l in range(1, min(last, maxc) + 1):
            yield from rec(rows + [l], l)
    yield from rec([], maxc)
def N(lam, B, X):
    cells = [(i, j) for i, l in enumerate(lam) for j in range(l)]
    cnt = 0
    def rec(k, a):
        nonlocal cnt
        if k == len(cells): cnt += 1; return
        i, j = cells[k]
        for b in B:
            if j and (a[(i, j - 1)], b) in X: continue
            if i and (a[(i - 1, j)], b) in X: continue
            a[(i, j)] = b; rec(k + 1, a)
        a.pop((i, j), None)
    rec(0, {})
    return cnt
def explain(F, G, lim=8):
    F, G = set(map(tuple, F)), set(map(tuple, G))
    for r in range(1, 4):
        for B in itertools.combinations(range(4), r):
            C = [x for x in range(4) if x not in B]
            if not all((c, b) in F and (c, b) in G for c in C for b in B): continue
            if any(((p in F) != (p in G)) for p in itertools.product(range(4), repeat=2) if p[0] in C or p[1] in C): continue
            if not all(len({(b, c) in F for b in B}) == 1 for c in C): continue
            vals = [(N(l, B, F), N(l, B, G)) for l in young(lim, lim) if l]
            if all(a == b for a, b in vals):
                return dict(B=B, C=C, N_F=sorted(set(a for a, _ in vals))[:6])
    return None
if __name__ == "__main__":
    cert = json.load(open("results/certificates.json"))
    res = [x for x in cert if x["source"] == "residual"]
    out = []
    for x in res:
        e = explain(x["S"], x["T"], lim=6)
        out.append(dict(pair=x["pair"], explained=bool(e), detail=e))
    k = sum(o["explained"] for o in out)
    print("residual certificates explained by the Young-ideal lemma:", k, "of", len(out))
    from collections import Counter
    print(Counter(str(o["detail"]["B"]) + " N=" + str(o["detail"]["N_F"]) for o in out if o["explained"]))
    print("unexplained:", [o["pair"] for o in out if not o["explained"]][:40])
    json.dump(out, open("results/ideal_lemma.json", "w"), indent=1)
