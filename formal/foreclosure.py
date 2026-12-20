#!/usr/bin/env python3
"""
Exact check: accumulation versus conversion, and the minimum irreversible foreclosure under finite resources.
(docs/FORECLOSURE.md)

    python3 formal/foreclosure.py      every result CHECKED, or exit 1 (pure Python, exhaustive enumeration)

Model. The world has n facts the learner needs. It has C bits of memory. Holding a fact costs b bits; holding a
POINTER to a fact costs p < b bits and makes the fact recoverable, but only if an external source for that fact still
exists (a record, a receipt, an untouched part of the world). A fact neither held nor pointed to (with a live source)
is IRREVERSIBLY FORECLOSED. Every allocation (hold / point / drop for each fact) is enumerated, so each minimum is exact.

Attainable distinctions D(S) = held facts plus pointed facts with a live source. Opening O = D(S') minus D(S);
foreclosure F = D(S) minus D(S'). Accumulation: a gain with F empty. Conversion: a gain with F non-empty.

  F1  with no external sources, the minimum irreversible foreclosure is max(0, n - floor(C/b)): finite memory
      forces it
  F2  with external sources for some facts, the minimum equals the overflow not preserved externally, and the optimal
      allocation is: hold what only you hold, point to what the world keeps
  F3  cheap pointers drive the minimum toward 0: pointers cost log-sized bits, holding costs the fact
  F4  power adds foreclosure: once memory binds, each external source the learner destroys adds at most one unit
      to the minimum, and destroying them all forecloses what memory cannot hold
  F5  two learners with identical realized knowledge (the same facts held) can differ in foreclosure: one keeps
      pointers to the rest, the other does not (accumulation versus conversion)
"""
import sys
from itertools import product

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def attainable(alloc, sources):
    return {i for i, a in enumerate(alloc) if a == "hold" or (a == "point" and i in sources)}


def min_foreclosure(n, C, b, p, sources):
    best, arg = None, None
    for alloc in product(("hold", "point", "drop"), repeat=n):
        cost = b * alloc.count("hold") + p * alloc.count("point")
        if cost > C:
            continue
        f = n - len(attainable(alloc, sources))
        if best is None or f < best:
            best, arg = f, alloc
    return best, arg


n, b, p = 6, 4, 1

# F1
f1 = all(min_foreclosure(n, C, b, p, set())[0] == max(0, n - C // b) for C in range(0, 30))
check("F1 no external sources: minimum irreversible foreclosure = max(0, n - floor(C/b))", f1,
      "n=%d facts, %d bits each: C=8 -> %d foreclosed, C=24 -> %d" % (n, b, min_foreclosure(n, 8, b, p, set())[0],
                                                                       min_foreclosure(n, 24, b, p, set())[0]))


# F2: closed form for the minimum with e externally preserved facts, u = n - e not
def closed(n, C, b, p, e):
    u = n - e
    best = n
    for h in range(0, min(n, C // b) + 1):          # facts held
        hu = min(h, u)                              # hold unpreserved first
        he = h - hu
        rest = C - b * h
        pts = min(e - he, rest // p) if e - he > 0 else 0
        best = min(best, n - (h + pts))
    return best


ok2, policy_ok = True, True
for e in range(0, n + 1):
    src = set(range(e))                             # facts 0..e-1 have external sources
    for C in range(0, 30):
        m, _ = min_foreclosure(n, C, b, p, src)
        ok2 &= m == closed(n, C, b, p, e)
        # some optimal allocation never spends full storage on a fact the world already keeps
        opt = [a for a in product(("hold", "point", "drop"), repeat=n)
               if b * a.count("hold") + p * a.count("point") <= C and n - len(attainable(a, src)) == m]
        policy_ok &= any(not any(a[i] == "hold" for i in src) for a in opt)
m12, a12 = min_foreclosure(n, 12, b, p, {0, 1, 2})
check("F2 with external sources: minimum = overflow not preserved externally; optimal policy holds what only it holds "
      "and points to what the world keeps", ok2 and policy_ok,
      "6 facts, facts 0-2 preserved, C=12: minimum %d, e.g. %s" % (m12, ",".join(x[0] for x in a12)))

# F3
src = set(range(4))
vals = [min_foreclosure(n, 12, b, q, src)[0] for q in (4, 2, 1)]
check("F3 cheaper pointers lower the minimum (same memory, same sources)", vals[0] > vals[1] > vals[2] and vals[2] == 0,
      "C=12, 4 of 6 facts preserved: pointer cost 4 -> %d foreclosed, 2 -> %d, 1 -> %d" % tuple(vals))

# F4
C = 12
base = min_foreclosure(n, C, b, p, set(range(6)))[0]
steps = [min_foreclosure(n, C, b, p, set(range(6 - k)))[0] for k in range(0, 7)]
inc = [y - x for x, y in zip(steps, steps[1:])]
check("F4 destroying external sources adds foreclosure once memory binds",
      steps[0] == base and all(d in (0, 1) for d in inc) and steps[-1] > steps[0],
      "C=12: minimum with 6,5,...,0 sources alive = %s" % steps)

# F5
held = ("hold", "hold", "hold", "drop", "drop", "drop")
with_ptr = ("hold", "hold", "hold", "point", "point", "point")
srcs = {3, 4, 5}
d0 = set(range(n))                                   # before: everything attainable
f_conv = d0 - attainable(held, srcs)
f_acc = d0 - attainable(with_ptr, srcs)
check("F5 identical realized knowledge, different foreclosure: conversion versus accumulation",
      [i for i, a in enumerate(held) if a == "hold"] == [i for i, a in enumerate(with_ptr) if a == "hold"]
      and len(f_conv) == 3 and len(f_acc) == 0 and 4 * 3 + 1 * 3 <= 15,
      "both hold facts 0-2; one drops 3-5 (3 foreclosed), the other keeps pointers to them (0 foreclosed, 3 more bits)")

for nm, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
