#!/usr/bin/env python3
"""
Machine-checked: non-closure. No system should control all the mechanisms by which it could be revised.
(docs/NON_CLOSURE.md)

    pip install z3-solver
    python formal/non_closure.py      every result PROVED or SHOWN, every key hypothesis necessary, or exit 1

The recurring pattern is not dependence. It is dependence becoming recursive and exclusive: the thing subject to
revision controls all the mechanisms through which revision could occur.

Model. A correction of a system X passes four stages, each served by mechanisms:
    ACCESS       information that bears on X's error can reach X
    RECOGNITION  someone can recognize it as evidence of error
    AUTHORITY    someone with standing can make revision happen
    REACH        the corrected state can actually be reached (detection is not escape)
Each mechanism has a controller. X may adopt any strategy, including opposing its own correction: it can block any
mechanism it controls, or that it can remove. A correction goes through under a strategy if, at every stage, some
mechanism is not blocked. Correction is GUARANTEED if it goes through under every strategy X can adopt. Nothing is
assumed about X's competence or intentions: the guarantee is structural, not dispositional.

  N1  self-sealing (X controls every mechanism) defeats correction: the strategy of blocking everything X controls
      stops it, whatever X's quality.
  N2  non-closure: one mechanism per stage that X neither controls nor can remove guarantees correction against
      every strategy, including active opposition. EACH of the four stages is necessary.
  N3  recursion alone does not seal: X may control mechanisms at every stage (self-correction) and correction is
      still guaranteed while one outside route per stage remains.
  N4  exclusivity alone moves the problem: if another party C controls every mechanism, X cannot block its correction,
      but C can; the question of closure recurs at C.
  N5  self-imposed commitments do not count: a mechanism X controls but has committed to leave open, with the
      commitment held by X, can be reopened to blocking; held by another party, it cannot.
  N6  detection is not escape: an error can be recognized while correction fails because the corrected state cannot
      be reached.
"""
import sys

from z3 import (BoolSort, Const, Consts, DeclareSort, EnumSort, ForAll, Exists, Function, Implies, Not, And, Or,
                Solver, sat, unsat)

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


def shown(name, hyps, statement):
    sv = Solver()
    sv.set("timeout", 120000)
    sv.add(*hyps)
    res = sv.check()
    RESULTS.append(res == sat)
    print("%-4s %-12s %s" % (name, "SHOWN" if res == sat else "NOT SHOWN (%s)" % res, statement))


Stage, STAGES = EnumSort("Stage", ["access", "recognition", "authority", "reach"])
access, recognition, authority, reach = STAGES
M, A, St = DeclareSort("M"), DeclareSort("A"), DeclareSort("St")   # mechanisms, agents, strategies
X, C = Consts("X C", A)
stage = Function("stage", M, Stage)
controller = Function("controller", M, A)
removable = Function("removable", M, BoolSort())      # can X remove it even though it does not control it?
blk = Function("blk", St, M, BoolSort())              # does strategy s block mechanism m?
m, n = Consts("m n", M)
s = Const("s", St)
st = Const("st", Stage)
s_all = Const("s_all", St)

# X can block only what it controls or can remove (its strategies are otherwise unrestricted)
can_block = lambda mm: Or(controller(mm) == X, removable(mm))  # noqa: E731
legal = ForAll([s, m], Implies(blk(s, m), can_block(m)))
# opposition: X's strategy of blocking everything it can
block_all = ForAll([m], blk(s_all, m) == can_block(m))
goes_through = lambda ss: ForAll([st], Exists([n], And(stage(n) == st, Not(blk(ss, n)))))  # noqa: E731
guaranteed = ForAll([s], goes_through(s))
populated = And(*[Exists([n], stage(n) == x) for x in STAGES])

# N1 self-sealing
sealed = ForAll([m], controller(m) == X)
prove("N1", [legal, block_all, sealed, populated], Not(goes_through(s_all)),
      "self-sealing: if X controls every mechanism, blocking everything it controls stops correction")

# N2 non-closure: one outside, unremovable mechanism per stage
w = {x: Const("w_%s" % x, M) for x in STAGES}
outside = lambda x: And(stage(w[x]) == x, controller(w[x]) != X, Not(removable(w[x])))  # noqa: E731
nonclosure = [outside(x) for x in STAGES]
prove("N2", [legal] + nonclosure, guaranteed,
      "non-closure: one route per stage that X neither controls nor can remove guarantees correction against "
      "every strategy, including opposition")
for x in STAGES:
    rest = [outside(y) for y in STAGES if y is not x]
    # without an outside route at stage x: give X control of every mechanism there
    only_x = ForAll([m], Implies(stage(m) == x, controller(m) == X))
    bites("N2", [legal, block_all, only_x, Exists([n], stage(n) == x)] + rest, goes_through(s_all),
          "an outside route at the %s stage" % x)

# N3 recursion alone does not seal
own = {x: Const("own_%s" % x, M) for x in STAGES}
self_correcting = [And(stage(own[x]) == x, controller(own[x]) == X) for x in STAGES]
prove("N3", [legal] + nonclosure + self_correcting, guaranteed,
      "recursion alone does not seal: X controls mechanisms at every stage and correction is still guaranteed")

# N4 exclusivity alone moves the problem to C
by_c = And(C != X, ForAll([m], And(controller(m) == C, Not(removable(m)))))
prove("N4", [legal, by_c, populated], guaranteed,
      "exclusivity alone: if another party controls every mechanism, X cannot block its own correction")
blkC = Function("blkC", St, M, BoolSort())
sC = Const("sC", St)
blockC = ForAll([m], blkC(sC, m) == (controller(m) == C))
through_C = ForAll([st], Exists([n], And(stage(n) == st, Not(blkC(sC, n)))))
prove("N4", [by_c, blockC, populated], Not(through_C),
      "... but that party can: the question of closure recurs at C")

# N5 self-imposed commitments
committed = Function("committed", M, BoolSort())
holder = Function("holder", M, A)
can_block5 = lambda mm: Or(removable(mm), And(controller(mm) == X, Or(Not(committed(mm)), holder(mm) == X)))  # noqa
legal5 = ForAll([s, m], Implies(blk(s, m), can_block5(m)))
block_all5 = ForAll([m], blk(s_all, m) == can_block5(m))
c_m = Const("c_m", M)
only_route = ForAll([m], Implies(stage(m) == authority, m == c_m))
mine = And(stage(c_m) == authority, controller(c_m) == X, committed(c_m), Not(removable(c_m)))
rest5 = [outside(y) for y in STAGES if y is not authority]
prove("N5", [legal5, block_all5, only_route, mine, holder(c_m) == X] + rest5, Not(goes_through(s_all)),
      "a commitment X holds is one X can revoke: correction fails when it is the only route")
prove("N5", [legal5, only_route, mine, holder(c_m) != X] + rest5, guaranteed,
      "the same commitment held by another party guarantees correction")

# N6 detection is not escape
detected = Exists([n], And(stage(n) == recognition, Not(blk(s, n))))
shown("N6", [legal, detected, ForAll([m], Implies(stage(m) == reach, controller(m) == X)),
             ForAll([m], Implies(stage(m) == reach, blk(s, m))), Exists([n], stage(n) == reach)],
      "detection is not escape: the error is recognized and correction fails because the corrected state is "
      "unreachable")

ok = all(RESULTS) and all(BITES)
print("\n%d/%d results; %d/%d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if ok else 1)
