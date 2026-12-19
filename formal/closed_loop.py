#!/usr/bin/env python3
"""
Machine-checked: an intelligence cannot guarantee its own correction if its current understanding governs both what
information reaches it and how it is revised. (docs/CLOSED_LOOP.md)

    pip install z3-solver
    python formal/closed_loop.py      every result PROVED, every key hypothesis shown necessary, or exit 1

Model. R are states of understanding; I are items of information. The current understanding r admits item i through
its own relevance test admit(r, i). An independent path may admit i as well: through chance, reality, another person,
or another system, by a selector whose criterion is not a function of r. Admitted information revises r; information
that is not admitted changes nothing. wrong(r, i): r is in error about what i bears on. A run presents item x(k) at step
k. Uninterpreted sorts: every result holds for every domain size, and for EVERY revision rule (any learning algorithm).

  B1  closed loop: with no independent path, an error the current understanding does not find relevant is absorbing.
      In the environment that keeps presenting the correcting information, the understanding never changes and the
      error never goes. Nothing is assumed about how revision works: no learning algorithm compensates for information
      that never arrives. The independent path is necessary.
  B2  an independent path that can reach the correcting information makes every such error correctable the first time
      that information appears, whatever the current understanding finds relevant. Reach is necessary.
  B3  the independent path need not be unselected: a selector with its own criterion, independent of the current
      understanding, suffices.
  B4  a selector DERIVED from the current understanding (trained by it, or copying its relevance test) is not
      independent: with it, the error is absorbing again, though a second path formally exists.
  B5  across diverse environments: correction is guaranteed in every environment that presents the information iff
      every item has some admitting path not gated by the current understanding (full reach).
"""
import sys

from z3 import (BoolSort, Const, Consts, DeclareSort, ForAll, Function, Implies, IntSort, Not, And, Or, Solver, Int,
                sat, unsat, If)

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
    print("     %-12s without %s" % ("NECESSARY" if res == sat else "NOT SHOWN", removed))


R, I, S = DeclareSort("R"), DeclareSort("I"), DeclareSort("S")
admit = Function("admit", R, I, BoolSort())         # the current understanding's own relevance test
path = Const("path", BoolSort())                    # does an independent path exist?
reach = Function("reach", I, BoolSort())            # can the independent path admit item i?
revise = Function("revise", R, I, R)                # ANY revision rule
wrong = Function("wrong", R, I, BoolSort())
r = Function("r", IntSort(), R)
x = Function("x", IntSort(), I)
k = Int("k")
e = Const("e", I)                                   # the correcting information
q = Const("q", I)
seen = lambda rr, ii: Or(admit(rr, ii), And(path, reach(ii)))  # noqa: E731
step = r(k + 1) == If(seen(r(k), x(k)), revise(r(k), x(k)), r(k))
corrects = ForAll([q], Implies(True, Not(wrong(revise(r(k), q), q))))  # revision fixes the error it sees (generous)

# B1: closed loop. The invariant "the understanding is unchanged, the error remains, and it is not found relevant"
# is preserved by every step of the environment that keeps presenting e, for every revision rule.
inv = lambda j: And(r(j) == r(0), wrong(r(j), e), Not(admit(r(j), e)))  # noqa: E731
prove("B1", [step, Not(path), x(k) == e, inv(k)], inv(k + 1),
      "closed loop: an error the understanding does not find relevant persists, whatever the revision rule")
bites("B1", [step, path, reach(e), x(k) == e, inv(k), corrects], inv(k + 1), "the closed loop (an independent path that reaches the information breaks it)")

# B2: an independent path with reach corrects the error the first time the information appears
prove("B2", [step, path, reach(e), x(k) == e, wrong(r(k), e), Not(admit(r(k), e)), corrects], Not(wrong(r(k + 1), e)),
      "an independent path that reaches the information corrects the error, whatever the understanding finds relevant")
bites("B2", [step, path, x(k) == e, wrong(r(k), e), Not(admit(r(k), e)), corrects, Not(reach(e))],
      Not(wrong(r(k + 1), e)), "reach (a path that cannot admit the correcting information)")

# B3, B4: the path's selector. other(s, i): a selector with its own state s. Independent: s is not a function of r.
other = Function("other", S, I, BoolSort())
s0 = Const("s0", S)
seen_sel = lambda rr, ii, ss: Or(admit(rr, ii), other(ss, ii))  # noqa: E731
step_ind = r(k + 1) == If(seen_sel(r(k), x(k), s0), revise(r(k), x(k)), r(k))
prove("B3", [step_ind, other(s0, e), x(k) == e, wrong(r(k), e), Not(admit(r(k), e)), corrects],
      Not(wrong(r(k + 1), e)),
      "selection suffices: a selector with its own criterion, independent of the understanding, corrects the error")
derive = Function("derive", R, S)                   # a selector formed by the understanding itself
copy = ForAll([q], other(derive(r(k)), q) == admit(r(k), q))
step_der = r(k + 1) == If(seen_sel(r(k), x(k), derive(r(k))), revise(r(k), x(k)), r(k))
prove("B4", [step_der, copy, x(k) == e, inv(k)], inv(k + 1),
      "a selector derived from the understanding is not independent: the error is absorbing again")
bites("B4", [step_ind, other(s0, e), x(k) == e, inv(k), corrects], inv(k + 1),
      "derivation (a selector with its own state)")

# B5: across environments. Full reach: every item has an admitting path not gated by the understanding.
full = And(path, ForAll([q], reach(q)))
prove("B5", [step, full, wrong(r(k), x(k)), corrects], Not(wrong(r(k + 1), x(k))),
      "with full reach, whatever information an environment presents, an error it bears on is corrected")
bites("B5", [step, path, wrong(r(k), x(k)), corrects, Not(admit(r(k), x(k))), Not(reach(x(k)))],
      Not(wrong(r(k + 1), x(k))), "full reach (some item no independent path can admit)")

ok = all(RESULTS) and all(BITES)
print("\n%d/%d results; %d/%d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if ok else 1)
