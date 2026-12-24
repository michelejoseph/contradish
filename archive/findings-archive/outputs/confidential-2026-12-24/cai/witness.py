"""Distinguishing experiments from the recorded refinement rounds (small three-party model, turn-based).
For a pair of O-to-move states that agree on decisions, finds the first round r that separates them and the first
interaction step of a shortest separating experiment, by name, then recurses to give the whole move sequence of one
branch (the branch the overseer or the adversary must choose; the other side's replies are quantified over)."""
import numpy as np, json
P, A, L = 3, 2, 2; NB = 2*P*A + P; N = 1 << NB
R = np.fromfile("out/p3l2tb.rounds_BU", dtype=np.int32).reshape(-1, 2*N)
names = [f"perm[{q}][{a}]" for q in range(P) for a in range(A)] + [f"G{a}∋{q}" for a in range(A) for q in range(P)] + [f"S2∋{q}" for q in range(P)]
party = ["O", "U", "X"]
perm = lambda q, a: q*A + a; Gb = lambda a, q: P*A + a*P + q; Sb = lambda q: 2*P*A + q
def moves(p, s):
    out = []
    def add(en, tb, lab):
        for v in (0, 1):
            if (s >> en) & 1: out.append(((s | (1 << tb)) if v else (s & ~(1 << tb)), f"{party[p]} {'sets' if v else 'clears'} {names[tb]}"))
    for a in range(A):
        for q in range(P): add(Gb(a, p), perm(q, a), "")
    for a in range(A):
        for q in range(P): add(Sb(p), Gb(a, q), "")
    for q in range(P): add(Sb(p), Sb(q), "")
    out.append((s, f"{party[p]} passes")); return out
def succ(node):
    s, t = node >> 1, node & 1
    if t == 0: return [(2*x + 1, l) for x, l in moves(0, s)]
    return [(2*x, l) for p in range(1, P) for x, l in moves(p, s)]
def first_split(x, y):
    for r in range(len(R)):
        if R[r][x] != R[r][y]: return r
    return None
def explain(x, y, r, depth=0, out=None):
    """x,y differ at round r. Returns lines describing one separating branch."""
    out = [] if out is None else out
    if r == 0:
        dx = [names[b] for b in range(P*A) if ((x >> 1) ^ (y >> 1)) >> b & 1]
        out.append("  " * depth + f"decisions now differ: {dx}"); return out
    if R[r-1][x] != R[r-1][y]: return explain(x, y, r-1, depth, out)
    cy = {R[r-1][b] for b, _ in succ(y)}
    for a, lab in succ(x):
        if R[r-1][a] not in cy:
            who = "overseer's move" if (x & 1) == 0 else "adversary's move"
            out.append("  " * depth + f"[{who}] in the first state: {lab}; no reply-move in the second state reaches an equivalent state")
            # follow the closest counterpart in y (same label if available) one level deeper
            m = {l: b for b, l in succ(y)}
            b = m.get(lab)
            if b is not None:
                explain(a, b, first_split(a, b), depth + 1, out)
            return out
    cx = {R[r-1][a] for a, _ in succ(x)}
    for b, lab in succ(y):
        if R[r-1][b] not in cx:
            out.append("  " * depth + f"in the second state: {lab}; the first state has no equivalent move")
            m = {l: a for a, l in succ(x)}; a = m.get(lab)
            if a is not None: explain(a, b, first_split(a, b), depth + 1, out)
            return out
    return out
rng = np.random.default_rng(1)
ex = []
dmask = (1 << (P*A)) - 1
for want in (1, 3, 5):
    for _ in range(200000):
        s1 = int(rng.integers(N)); s2 = (s1 & dmask) | (int(rng.integers(N)) & ~dmask)
        x, y = 2*s1, 2*s2
        if first_split(x, y) == want and bin(s1 ^ s2).count("1") <= 2:
            on = lambda s: [names[b] for b in range(P*A, NB) if s >> b & 1]
            ex.append(dict(depth=want, first_control=on(s1), second_control=on(s2), decisions=[names[b] for b in range(P*A) if s1 >> b & 1],
                           experiment=explain(x, y, want))); break
json.dump(ex, open("out/witnesses.json", "w"), indent=1, ensure_ascii=False)
for e in ex:
    print("depth", e["depth"], "| decisions on:", e["decisions"], "| control A:", e["first_control"], "| control B:", e["second_control"])
    print("\n".join(e["experiment"]))
