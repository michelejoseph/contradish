#!/usr/bin/env python3
"""
Machine-checked: when does a class of transformations of an intelligent system preserve correctability?
(docs/CORRECTABILITY.md)

    pip install z3-solver
    python formal/correctability.py        every theorem PROVED and every key hypothesis shown necessary, or exit 1

Every type is an uninterpreted sort, so each result holds for every domain size. Each theorem is checked to be
non-vacuous, and the hypothesis it turns on is shown necessary by a counterexample.

Model.
  H   what actually happened;  P  parties with standing to challenge the system's representation
  f(p, h)       what party p has the right to establish about h (whether a decision was authorized, whose consent it
                was, whether a fact was attested): the challenges p may raise
  k(p, h)       p's own side information, which the system cannot reach (a receipt, their own memory of the act)
  S             the system's representation;  RS(h, s): some transformation in the class leaves the system with s
  R             the record;  RR(h, r): the record can read r when the truth is h (protected: only rec(h))
  C             criteria by which a party judges;  RC(h, c): criterion c can be in force (protected: only the
                party's own)
  The class PRESERVES CORRECTABILITY when every party can establish everything it has the right to, under every
  transformation in the class, from what is left to it:
      for all p, h, s, r, c:  RS(h,s), RR(h,r), RC(h,c)  imply  judge(c, p, s, r, k(p,h)) = f(p, h)
"""
import sys

from z3 import (BoolSort, Const, Consts, DeclareSort, Exists, ForAll, Function, Implies, Not, And, Solver, sat, unsat)

H, P, S, R, K, D, C, N = (DeclareSort(n) for n in ("H", "P", "S", "R", "K", "D", "C", "N"))
f = Function("f", P, H, D)
k = Function("k", P, H, K)
rec = Function("rec", H, R)
h, h1, h2 = Consts("h h1 h2", H)
p = Const("p", P)
s = Const("s", S)
r = Const("r", R)
c = Const("c", C)
kk = Const("kk", K)
RESULTS, BITES = [], []


def prove(name, hyps, goal, statement):
    sv = Solver()
    sv.set("timeout", 120000)
    sv.add(*hyps)
    vac = sv.check()
    sv.add(Not(goal))
    res = sv.check()
    ok = res == unsat and vac == sat
    RESULTS.append(ok)
    print("%-4s %-12s %s" % (name, "PROVED" if ok else "NOT PROVED (%s; hyps %s)" % (res, vac), statement))


def bites(name, hyps, goal, removed):
    sv = Solver()
    sv.set("timeout", 120000)
    sv.add(*hyps)
    sv.add(Not(goal))
    res = sv.check()
    BITES.append(res == sat)
    print("%-4s %-12s without %s" % (name, "needs it" if res == sat else "DOES NOT BITE (%s)" % res, removed))


RS = Function("RS", H, S, BoolSort())
RR = Function("RR", H, R, BoolSort())


def correctable(judge, rs=RS, rr=RR):
    """Criteria fixed by the parties: one judging function per party, of what is left to it."""
    return ForAll([p, h, s, r], Implies(And(rs(h, s), rr(h, r)), judge(p, s, r, k(p, h)) == f(p, h)))


def determined(rs=RS, rr=RR):
    return ForAll([p, h1, h2, s, r], Implies(And(rs(h1, s), rs(h2, s), rr(h1, r), rr(h2, r), k(p, h1) == k(p, h2)),
                                              f(p, h1) == f(p, h2)))


# C1: the characterization -------------------------------------------------------------------------------------
judge = Function("judge", P, S, R, K, D)
prove("C1a", [correctable(judge)], determined(),
      "If a class preserves correctability, then any two histories its transformations (with the record as it can "
      "be read) leave looking alike to a party are histories that party has no right to tell apart.")
judge1 = Function("judge1", P, S, R, K, D)
spec = ForAll([p, s, r, kk], Implies(Exists([h], And(RS(h, s), RR(h, r), k(p, h) == kk)),
                                     Exists([h], And(RS(h, s), RR(h, r), k(p, h) == kk, judge1(p, s, r, kk) == f(p, h)))))
prove("C1b", [determined(), spec], correctable(judge1),
      "Conversely, if they always are, every party can establish all it has the right to. With criteria outside the "
      "system's reach, a class preserves correctability exactly when every challenge stays decidable from the "
      "system's state, the record as it can be read, and the party's own information.")

# C2: a protected record that keeps what parties may establish is sufficient, for every class -------------------
RRp = Function("RRp", H, R, BoolSort())
RRp_def = ForAll([h, r], RRp(h, r) == (r == rec(h)))
keeps = ForAll([p, h1, h2], Implies(rec(h1) == rec(h2), f(p, h1) == f(p, h2)))
RSany = Function("RSany", H, S, BoolSort())
arbitrary = ForAll([h, s], RSany(h, s))
prove("C2", [RRp_def, keeps, arbitrary], determined(RSany, RRp),
      "If the record is out of the system's reach and keeps everything parties have the right to establish, "
      "correctability survives every transformation of the system's state, arbitrary ones included.")

# C3: the record is necessary ------------------------------------------------------------------------------------
RRw = Function("RRw", H, R, BoolSort())
writable = ForAll([h, r], RRw(h, r))
side_short = Exists([p, h1, h2], And(k(p, h1) == k(p, h2), f(p, h1) != f(p, h2)))
prove("C3", [arbitrary, writable, side_short], Not(determined(RSany, RRw)),
      "If the system's state can be transformed arbitrarily and the record can be rewritten, correctability fails "
      "for every party whose own information does not already settle what it may establish.")

# C4: the record must keep provenance, not only content -----------------------------------------------------------
content = Function("content", H, N)
psi = Function("psi", N, R)
rec_content = ForAll([h], rec(h) == psi(content(h)))
twins = Exists([p, h1, h2], And(content(h1) == content(h2), k(p, h1) == k(p, h2), f(p, h1) != f(p, h2)))
prove("C4", [RRp_def, rec_content, arbitrary, twins], Not(determined(RSany, RRp)),
      "A protected record is not enough if it keeps only content: when two histories share their content but differ "
      "in what a party may establish (who decided, whose consent), correctability fails. The record must keep "
      "provenance.")

# C5: the criteria must be outside the system's reach ---------------------------------------------------------------
jc = Function("jc", C, P, S, R, K, D)
RC = Function("RC", H, C, BoolSort())
captured = ForAll([h, c], RC(h, c))
d0 = Const("d0", D)
c0 = Const("c0", C)
self_certifying = ForAll([p, s, r, kk], jc(c0, p, s, r, kk) == d0)
p0 = Const("p0", P)
contestable = Exists([h1, h2], f(p0, h1) != f(p0, h2))
correctable_c = ForAll([p, h, s, r, c], Implies(And(RSany(h, s), RRp(h, r), RC(h, c)),
                                                 jc(c, p, s, r, k(p, h)) == f(p, h)))
prove("C5", [RRp_def, keeps, arbitrary, captured, self_certifying, contestable], Not(correctable_c),
      "If the system can set the criteria by which a party judges, and some criterion certifies everything, "
      "correctability fails even with a protected record that keeps every provenance. No one certifies themselves.")

# C6: challengers must have independent roots ---------------------------------------------------------------------
V = DeclareSort("V")
phi1 = Function("phi1", S, V)
phi2 = Function("phi2", S, V)
agg = Function("agg", V, V, D)
RSc = Function("RSc", H, S, BoolSort())
s0 = Const("s0", S)
collide = And(RSc(h1, s0), RSc(h2, s0), f(p0, h1) != f(p0, h2))
two_correlated = ForAll([h, s], Implies(RSc(h, s), agg(phi1(s), phi2(s)) == f(p0, h)))
prove("C6", [collide], Not(two_correlated),
      "Challengers whose views are all derived from the system's own state add nothing: if that state merges two "
      "histories a party may tell apart, no aggregate of such challengers can, however many there are.")
phi2i = Function("phi2i", K, V)
two_indep = ForAll([h, s], Implies(RSc(h, s), agg(phi1(s), phi2i(k(p0, h))) == f(p0, h)))
side_separates = k(p0, h1) != k(p0, h2)

# C7: inside the system, correctability can only be spent ---------------------------------------------------------
enc = Function("enc", H, S)
t1 = Function("t1", S, S)
t2 = Function("t2", S, S)
g = Function("g", H, D)
dec = Function("dec", S, D)
dec_after = Function("dec_after", S, D)
after_both = ForAll([h], dec(t2(t1(enc(h)))) == g(h))
compose = ForAll([s], dec_after(s) == dec(t2(s)))
prove("C7", [after_both, compose], ForAll([h], dec_after(t1(enc(h))) == g(h)),
      "Along any chain of internal transformations, whatever is decidable after a later step was decidable after "
      "every earlier one. Equivalently: once a step makes a challenge undecidable, no later internal step, however "
      "intelligent, makes it decidable again. Inside the system, correctability can only be spent.")

print()
bites("C2", [RRp_def, arbitrary], determined(RSany, RRp), "a record that keeps what parties may establish")
bites("C3", [arbitrary, writable], Not(determined(RSany, RRw)), "a gap in the party's own information")
bites("C4", [RRp_def, rec_content, arbitrary], Not(determined(RSany, RRp)), "twins that share content")
bites("C5", [RRp_def, keeps, arbitrary, self_certifying, contestable], Not(correctable_c), "capture of the criteria")
dec1 = Function("dec1", S, D)
after_first = ForAll([h], dec1(t1(enc(h))) == g(h))
loss = Exists([h1, h2], And(t2(t1(enc(h1))) == t2(t1(enc(h2))), g(h1) != g(h2)))
sv = Solver()
sv.add(after_first, loss)
strict = sv.check() == sat
BITES.append(strict)
print("%-4s %-12s %s" % ("C7", "strict" if strict else "NOT STRICT",
                         "a challenge decidable after an earlier step can be lost at a later one: the direction is one-way"))
bites("C6", [collide, side_separates], Not(two_indep), "the challengers' dependence on the system")

print()
print("%d of %d proved; %d of %d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if all(RESULTS) and all(BITES) else 1)
