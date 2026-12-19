#!/usr/bin/env python3
"""
Machine-checked: what each class of transformation of an AI system's internal state preserves. (docs/INVARIANCE.md)

    pip install z3-solver
    python formal/invariance.py          every theorem PROVED and every key hypothesis shown necessary, or exit 1

As in formal/institutional_state.py, every type is an uninterpreted sort and every function is uninterpreted unless a
hypothesis constrains it, so each result holds for every domain size. Each theorem is checked to be non-vacuous, and
the hypothesis it turns on is shown necessary by a counterexample.

Model (in the spirit of Klein's Erlangen program: a class of transformations is characterized by what it preserves).
  H     what actually happened: the history of acts (who decided, who consented, in what order, when)
  S     the system's internal state: memory, notes, context, weights
  enc   H -> S        how the system represents what happened
  Tr    transformations of internal state;  ap(t, s) applies t
  cls   Tr -> Bool    a class of transformations (summaries, memory writes, handoffs, compaction, retraining, ...)
  g     H -> D        a distinction about what happened (content, standing, consent, order, time in force)
  The class preserves g when some decoding recovers g after any transformation in the class:
      exists dec: S -> D, for all h and t in cls:  dec(ap(t, enc(h))) = g(h)
"""
import sys

from z3 import (BoolSort, Const, Consts, DeclareSort, Exists, ForAll, Function, Implies, Not, And, Solver, sat, unsat)

H, S, D, Tr, K = (DeclareSort(n) for n in ("H", "S", "D", "Tr", "K"))
enc = Function("enc", H, S)
ap = Function("ap", Tr, S, S)
g = Function("g", H, D)
h, h1, h2 = Consts("h h1 h2", H)
s, s0 = Consts("s s0", S)
t, t1, t2 = Consts("t t1 t2", Tr)

RESULTS, BITES = [], []


def _check(hyps, goal):
    sv = Solver()
    sv.set("timeout", 60000)
    sv.add(*hyps)
    vac = sv.check()
    sv.add(Not(goal))
    return sv.check(), vac


def prove(name, hyps, goal, statement):
    r, vac = _check(hyps, goal)
    ok = r == unsat and vac == sat
    RESULTS.append(ok)
    print("%-4s %-12s %s" % (name, "PROVED" if ok else "NOT PROVED (%s; hyps %s)" % (r, vac), statement))


def bites(name, hyps, goal, removed):
    sv = Solver()
    sv.set("timeout", 60000)
    sv.add(*hyps)
    sv.add(Not(goal))
    r = sv.check()
    BITES.append(r == sat)
    print("%-4s %-12s without %s" % (name, "needs it" if r == sat else "DOES NOT BITE (%s)" % r, removed))


def preserved_by(cls, dec, dist=g):
    return ForAll([h, t], Implies(cls(t), dec(ap(t, enc(h))) == dist(h)))


def determined(cls, dist=g):
    return ForAll([h1, h2, t1, t2], Implies(And(cls(t1), cls(t2), ap(t1, enc(h1)) == ap(t2, enc(h2))),
                                             dist(h1) == dist(h2)))


cls = Function("cls", Tr, BoolSort())
dec = Function("dec", S, D)

# I1: characterization -------------------------------------------------------------------------------
prove("I1a", [preserved_by(cls, dec)], determined(cls),
      "If a class preserves a distinction, any two histories its transformations can make look alike agree on it.")
dec1 = Function("dec1", S, D)
dec1_spec = ForAll([s], Implies(Exists([h, t], And(cls(t), s == ap(t, enc(h)))),
                                Exists([h, t], And(cls(t), s == ap(t, enc(h)), dec1(s) == g(h)))))
prove("I1b", [determined(cls), dec1_spec], preserved_by(cls, dec1),
      "Conversely, if they always agree, decoding any reached state as some history that reaches it recovers the "
      "distinction. A class preserves exactly the distinctions its reachable states determine.")

# I2: more transformations, fewer invariants (the Galois structure) ---------------------------------------
small = Function("small", Tr, BoolSort())
big = Function("big", Tr, BoolSort())
inclusion = ForAll([t], Implies(small(t), big(t)))
prove("I2", [inclusion, determined(big)], determined(small),
      "Whatever a class preserves, every smaller class preserves: invariants shrink as transformations grow, the "
      "order-reversing correspondence at the heart of Klein's program.")

# I3: arbitrary transformation preserves nothing that varies ----------------------------------------------
arb = Function("arb", Tr, BoolSort())
arbitrary = ForAll([h, s0], Exists([t], And(arb(t), ap(t, enc(h)) == s0)))
prove("I3", [arbitrary, determined(arb)], ForAll([h1, h2], g(h1) == g(h2)),
      "Under arbitrary transformation of internal state, the only distinctions preserved are those that never vary: "
      "nothing about what happened survives inside the system.")

# I4: compression that keeps content cannot keep what content does not determine --------------------------
content = Function("content", H, K)
f = Function("f", K, S)
comp = Function("comp", Tr, BoolSort())
t0 = Const("t0", Tr)
content_only = And(comp(t0), ForAll([h], ap(t0, enc(h)) == f(content(h))))
twins = Exists([h1, h2], And(content(h1) == content(h2), g(h1) != g(h2)))
prove("I4a", [content_only, twins], Not(determined(comp)),
      "If a class includes a compression whose output depends only on content (what was said, not who had the "
      "right, who consented, or when), and two histories share their content but differ in a distinction, the "
      "class cannot preserve that distinction.")
only_t0 = ForAll([t], Implies(comp(t), t == t0))
f_injective = ForAll([Const("k1", K), Const("k2", K)],
                     Implies(f(Const("k1", K)) == f(Const("k2", K)), Const("k1", K) == Const("k2", K)))
prove("I4b", [content_only, only_t0, f_injective, twins], determined(comp, content),
      "The same compression, if it loses no content, preserves content exactly. Content survives and authority does "
      "not: the shape of the retention measurements, as a theorem.")

# I5: a protected external record is invariant under every class ------------------------------------------
R = DeclareSort("R")
rec = Function("rec", H, R)
anycls = Function("anycls", Tr, BoolSort())
rdec = Function("rdec", R, D)
record_suffices = ForAll([h], rdec(rec(h)) == g(h))
prove("I5", [record_suffices, arbitrary], ForAll([h, t], Implies(anycls(t), rdec(rec(h)) == g(h))),
      "A distinction kept in a record outside the system's state, which its transformations do not touch, is "
      "preserved under every class of transformation, arbitrary ones included.")

# I6: covariance -------------------------------------------------------------------------------------------
E = DeclareSort("E")
app = Function("app", H, E, H)
e = Const("e", E)
legit_change = And(g(app(h1, e)) != g(h1))
prove("I6", [preserved_by(cls, dec), legit_change],
      ForAll([t1, t2], Implies(And(cls(t1), cls(t2)), ap(t1, enc(app(h1, e))) != ap(t2, enc(h1)))),
      "Invariance has a twin: a representation that preserves a distinction must register every legitimate act "
      "that changes it, through every transformation. Preserved means unchanged by transformations and changed by acts.")

print()
bites("I2", [determined(big)], determined(small), "the smaller class being contained in the larger")
bites("I3", [determined(arb)], ForAll([h1, h2], g(h1) == g(h2)), "arbitrariness")
bites("I4a", [content_only], Not(determined(comp)), "twins that share content")
bites("I4b", [content_only, only_t0, twins], determined(comp, content), "a compression that loses no content")
bites("I6", [preserved_by(cls, dec)],
      ForAll([t1, t2], Implies(And(cls(t1), cls(t2)), ap(t1, enc(app(h1, e))) != ap(t2, enc(h1)))),
      "an act that changes the distinction")

print()
print("%d of %d proved; %d of %d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if all(RESULTS) and all(BITES) else 1)
