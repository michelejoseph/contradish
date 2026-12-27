#!/usr/bin/env python3
"""Independent re-implementation (Claude, 26 Dec 2026) of the six-head box cover in ChatGPT's PROOF.md
("Global Shannon entropy rigidity in the triangle-incidence model"). Written from the proof's description,
without ChatGPT's verify.py or C++ code. Needs numpy.

Tests per box, in PROOF.md's order: sorting/sum tightening (iterated to a fixed point), the local rigidity
region (sum_i min(l_i, 1/6) >= 31/32), the majorization entropy lower bound (floating point; the smallest
margin of any entropy leaf is printed and must dwarf rounding error), the union-span obstruction mod 3,
corner/partition pruning to a fixed point, and the full incidence system mod 3. Boxes are bisected on the
widest coordinate in units 1/4096.
"""
import itertools, math, sys
from fractions import Fraction
import numpy as np

D = 4096
FULL = 63
LOG2_6 = math.log2(6)
MARGIN = float(sys.argv[1]) if len(sys.argv) > 1 else 1e-9

def bits(m): return [i for i in range(6) if m >> i & 1]

trip = set()
for assign in itertools.product(range(4), repeat=6):
    g = [0, 0, 0]
    for i, a in enumerate(assign):
        if a < 3: g[a] |= 1 << i
    if g[0] | g[1] | g[2]:
        trip.add(tuple(sorted(g)))
trip = sorted(trip)

def set_partitions(elems):
    if not elems:
        yield []; return
    first, rest = elems[0], elems[1:]
    for p in set_partitions(rest):
        for k in range(len(p)):
            yield p[:k] + [p[k] | (1 << first)] + p[k + 1:]
        yield p + [1 << first]
parts = [tuple(sorted(p)) for p in set_partitions(list(range(6)))]

T = len(trip)
A_ = np.array([t[0] for t in trip]); B_ = np.array([t[1] for t in trip]); C_ = np.array([t[2] for t in trip])
U_ = A_ | B_ | C_
maskbits = np.array([[m >> i & 1 for i in range(6)] for m in range(64)])
corners = [[c for c in (t[0] | t[1], t[1] | t[2], t[0] | t[2]) if c] for t in trip]
tri_cols = np.zeros((T, 70), dtype=np.int64)
for j, t in enumerate(trip):
    tri_cols[j, :6] = maskbits[U_[j]]
    for c in corners[j]: tri_cols[j, 6 + c - 1] += 1
part_cols = np.zeros((len(parts), 70), dtype=np.int64)
for j, p in enumerate(parts):
    for blk in p: part_cols[j, 6 + blk - 1] -= 1
    part_cols[j, 69] = 1
target = np.zeros(70, dtype=np.int64); target[:6] = 1; target[69] = 2

def rank_f3(M):
    M = M.copy() % 3; r = 0; rows, cols = M.shape
    for c in range(cols):
        piv = np.nonzero(M[r:, c])[0]
        if len(piv) == 0: continue
        p = r + piv[0]; M[[r, p]] = M[[p, r]]
        if M[r, c] == 2: M[r] = (M[r] * 2) % 3
        for q in np.nonzero(M[:, c])[0]:
            if q != r: M[q] = (M[q] - M[q, c] * M[r]) % 3
        r += 1
        if r == rows: break
    return r

def in_span_f3(cols, t):
    if len(cols) == 0: return not np.any(t % 3)
    M = cols.T
    return rank_f3(M) == rank_f3(np.column_stack([M, t]))

def mass(mask_arr, l): return maskbits[mask_arr] @ l

def allowed(l):
    z = np.maximum(np.maximum(mass(A_, l), mass(B_, l)), mass(C_, l))
    out = mass(FULL ^ U_, l)
    mx = (maskbits[U_] * l[None, :]).max(axis=1)
    return (3 * z + out <= D) & (2 * (z + mx) <= D)

def tighten(l, u):
    l = l.copy(); u = u.copy()
    while True:
        l0, u0 = l.copy(), u.copy()
        for i in range(4, -1, -1): l[i] = max(l[i], l[i + 1])
        for i in range(1, 6): u[i] = min(u[i], u[i - 1])
        s = l.sum()
        for i in range(6): u[i] = min(u[i], D - s + l[i])
        if np.array_equal(l, l0) and np.array_equal(u, u0): return l, u

def ent_lower(l, u):
    Q = [0] + [min(int(u[:j].sum()), D - int(l[j:].sum())) for j in range(1, 7)]
    vec = [Q[j] - Q[j - 1] for j in range(1, 7)]
    rem = D - Q[6]
    if rem > 0:
        if u[5] == 0: return None
        k, r = divmod(rem, int(u[5]))
        vec += [int(u[5])] * k + ([r] if r else [])
    x = np.array([v for v in vec if v > 0], float) / D
    return float(-(x * np.log2(x)).sum())

def prune(tmask):
    tri_ok = tmask.copy(); part_ok = np.ones(len(parts), bool)
    while True:
        avail = set()
        for j in np.nonzero(tri_ok)[0]: avail.update(corners[j])
        new_part = np.array([part_ok[k] and all(b in avail for b in parts[k]) for k in range(len(parts))])
        blocks = set()
        for k in np.nonzero(new_part)[0]: blocks.update(parts[k])
        new_tri = np.array([tri_ok[j] and all(c in blocks for c in corners[j]) for j in range(T)])
        if np.array_equal(new_tri, tri_ok) and np.array_equal(new_part, part_ok): return tri_ok, part_ok
        tri_ok, part_ok = new_tri, new_part

def main():
    print("projected patterns", T, "| vertex partitions", len(parts))
    st = dict(nodes=0, splits=0, inconsistent=0, local=0, entropy=0, union=0, prune=0, modular=0, unresolved=0)
    min_margin = math.inf
    stack = [(np.zeros(6, np.int64), np.full(6, D // 4, np.int64))]
    while stack:
        l, u = stack.pop(); st['nodes'] += 1
        l, u = tighten(l, u)
        if np.any(l > u) or l.sum() > D: st['inconsistent'] += 1; continue
        if 32 * sum(min(Fraction(int(x), D), Fraction(1, 6)) for x in l) >= 31: st['local'] += 1; continue
        e = ent_lower(l, u)
        if e is None: st['inconsistent'] += 1; continue
        if e > LOG2_6 + MARGIN: st['entropy'] += 1; min_margin = min(min_margin, e - LOG2_6); continue
        tm = allowed(l)
        if not in_span_f3(maskbits[U_[tm]], np.ones(6, np.int64)): st['union'] += 1; continue
        tri_ok, part_ok = prune(tm)
        if not part_ok.any() or not tri_ok.any(): st['prune'] += 1; continue
        if not in_span_f3(np.vstack([tri_cols[tri_ok], part_cols[part_ok]]), target): st['modular'] += 1; continue
        w = u - l; i = int(np.argmax(w))
        if w[i] <= 1: st['unresolved'] += 1; continue
        mid = (l[i] + u[i]) // 2
        l1, u1 = l.copy(), u.copy(); u1[i] = mid
        l2, u2 = l.copy(), u.copy(); l2[i] = mid
        stack += [(l2, u2), (l1, u1)]; st['splits'] += 1
    print(st)
    print(f"smallest entropy-leaf margin above log2 6: {min_margin:.3e} bits")
    return st['unresolved'] == 0

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
