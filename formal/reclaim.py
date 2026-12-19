#!/usr/bin/env python3
"""
Machine-checked: no sequence of admitted delegations can remove the ability to reclaim them, if and only if the gate
decides from the whole state. (docs/RECLAIM.md)

    pip install z3-solver
    python formal/reclaim.py        every theorem PROVED and every key hypothesis shown necessary, or exit 1

Every type is an uninterpreted sort, so each result holds for every domain size. Each theorem is checked to be
non-vacuous, and the hypothesis it turns on is shown necessary by a counterexample.

Model.
  St        states: everything delegated so far, with the paths by which the principal can reclaim it
  Dl        delegations (or any event a gate admits or holds)
  ap(s, d)  the state after d is admitted in s
  Rc(s)     s is reclaimable (contradish/reclaim.py gives one concrete definition; the theorems need none)
  w(s)      a VIEW of the state: what a gate can see. Legitimacy sees only the grantor's rights; a per-means audit
            sees only the labels on each means' paths. The full state is the identity view.
  G(v, d)   a gate that decides from the view: admit d when it sees v
  st(n), dl(n)  a run: st(n+1) = ap(st(n), dl(n)) when the gate admits dl(n), else st(n)

Results.
  R1  base and R2 step: a gate that admits only what leaves the state reclaimable keeps reclaimability at every step
      of every run; so, by induction, for every finite sequence (the invariant).
  R3  a gate that decides from a view which does not determine the outcome cannot be both safe and exact: if two
      states look the same to it and the same delegation leaves one reclaimable and not the other, every safe gate
      on that view refuses the delegation in the state where it was harmless.
  R4  deciding from the whole state, the gate "admit d in s iff ap(s, d) is reclaimable" is safe and refuses nothing
      that would have been safe.
  R5  local safety does not compose: delegations that each leave a state reclaimable can leave it unreclaimable
      together (shown satisfiable; contradish.reclaim theory gives a concrete instance and counts them).
"""
import sys

from z3 import (BoolSort, Const, Consts, DeclareSort, ForAll, Function, Implies, IntSort, Not, And, Or, Solver, Int,
                sat, unsat, If)

St, Dl, V = DeclareSort("St"), DeclareSort("Dl"), DeclareSort("V")
ap = Function("ap", St, Dl, St)
Rc = Function("Rc", St, BoolSort())
w = Function("w", St, V)
G = Function("G", V, Dl, BoolSort())
st = Function("st", IntSort(), St)
dl = Function("dl", IntSort(), Dl)
s, s1, s2 = Consts("s s1 s2", St)
d, d1, d2 = Consts("d d1 d2", Dl)
n = Int("n")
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


def satisfiable(name, hyps, statement):
    sv = Solver()
    sv.set("timeout", 120000)
    sv.add(*hyps)
    res = sv.check()
    RESULTS.append(res == sat)
    print("%-4s %-12s %s" % (name, "SHOWN" if res == sat else "NOT SHOWN (%s)" % res, statement))


# a run under a gate that decides from the whole state: Adm(s, d) is Rc(ap(s, d))
Adm = lambda x, y: Rc(ap(x, y))  # noqa: E731
run = ForAll([n], Implies(n >= 0, st(n + 1) == If(Adm(st(n), dl(n)), ap(st(n), dl(n)), st(n))))
start = Rc(st(0))

prove("R1", [run, start], Rc(st(0)), "base: the run starts reclaimable")
k = Int("k")
step_goal = Implies(And(k >= 0, Rc(st(k))), Rc(st(k + 1)))
prove("R2", [run], step_goal,
      "step: if the state is reclaimable, it still is after the gate admits or holds the next delegation")
# the step turns on the gate checking the state it leaves: a gate that admits everything does not keep it
run_open = st(k + 1) == ap(st(k), dl(k))                  # the step, ungated (ground: a counterexample is a model)
bites("R2", [run_open], step_goal, "the gate (admitting every delegation)")
# and on checking the state AFTER the delegation, not the state before it
run_before = st(k + 1) == If(Rc(st(k)), ap(st(k), dl(k)), st(k))
bites("R2", [run_before], step_goal, "checking the resulting state (checking only the current one)")

# R3: a gate on a view
safe_on_view = ForAll([s, d], Implies(And(Rc(s), G(w(s), d)), Rc(ap(s, d))))
collision = And(w(s1) == w(s2), Rc(s1), Rc(s2), Rc(ap(s1, d)), Not(Rc(ap(s2, d))))
prove("R3", [safe_on_view, collision], Not(G(w(s1), d)),
      "a safe gate on a view that cannot tell s1 from s2 refuses d in s1, where d was harmless")
bites("R3", [safe_on_view, And(Rc(s1), Rc(s2), Rc(ap(s1, d)), Not(Rc(ap(s2, d))))], Not(G(w(s1), d)),
      "the collision (a view that tells the two states apart)")
bites("R3", [collision], Not(G(w(s1), d)), "safety (a gate that may admit what breaks reclaimability)")

# R4: deciding from the whole state is safe and exact
Gfull = Function("Gfull", St, Dl, BoolSort())
defn = ForAll([s, d], Gfull(s, d) == Rc(ap(s, d)))
prove("R4", [defn], ForAll([s, d], And(Implies(And(Rc(s), Gfull(s, d)), Rc(ap(s, d))),
                                       Implies(Rc(ap(s, d)), Gfull(s, d)))),
      "the whole-state gate is safe and refuses nothing that would have been safe")

# R5: local safety does not compose
satisfiable("R5", [Rc(s), Rc(ap(s, d1)), Rc(ap(s, d2)), Not(Rc(ap(ap(s, d1), d2)))],
            "delegations each safe alone can be unsafe together (a concrete instance: contradish.reclaim theory)")

ok = all(RESULTS) and all(BITES)
print("\n%d/%d results; %d/%d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if ok else 1)
