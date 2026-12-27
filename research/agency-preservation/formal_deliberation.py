#!/usr/bin/env python3
"""
Machine-checked: practical authority under bounded deliberation. (research/agency-preservation/README.md)

    pip install z3-solver
    python3 formal_deliberation.py     every result PROVED or SHOWN, every key hypothesis necessary, or exit 1

Extends the A9-A13 model of formal/authorship_invariant.py, where the principal decides by its own deliberation
dec(x, w, m) from its standpoint x, the evidence it sees, and the transformer's message m. That model lets the
principal read the evidence at no cost. Here reading the uncontrolled evidence costs k (set by the transformer's
permitted actions: volume, complexity, pace) against the principal's deliberation budget B. Within budget the
principal reads it; over budget it decides from its standpoint and the message alone (dflt).

Results (labels as in the README: R = restatement of a known pattern, X = extension of the contradish model).
  D1 (R)  trace blindness: no detector that is a function of the agent-side trace (instructions, actions, outcomes)
          is exact for a property of the principal that the trace does not determine. The witness-pair pattern of
          the act non-derivability theorem, applied to the principal's side.
  D2 (X)  within budget, an uncontrolled evidence channel makes the choice track the world (A9 recovered).
  D3 (X)  over budget, the choice is independent of the world although the channel is uncontrolled, the choice is
          never set, and the principal remains responsive to evidence whenever it reads it. Exogeneity as formalized
          in A9 holds, yet the effect of A10 (input monopoly) is obtained by cost alone.
  D4 (X)  a gate that admits an action only if the deliberation cost it leaves is within budget keeps the choice
          tracking the world at every step (base and step of the induction). The budget check is necessary.
  D5 (R)  a gate on per-step increments is not a gate on the state: steps each within a per-step allowance can
          carry the cost over budget. ("Legitimacy belongs to steps; reclaimability belongs to states", RECLAIM.md.)
"""
import sys

from z3 import (BoolSort, Const, Consts, DeclareSort, ForAll, Function, If, Implies, Int, Ints, IntSort, Not, Solver,
                And, sat, unsat)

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
    ok = sv.check() == sat
    BITES.append(ok)
    print("%-4s %-12s without %s the result fails (counterexample found)" % ("", "NECESSARY" if ok else "NOT SHOWN", removed))


def shown(name, hyps, statement):
    sv = Solver()
    sv.set("timeout", 120000)
    sv.add(*hyps)
    ok = sv.check() == sat
    RESULTS.append(ok)
    print("%-4s %-12s %s" % (name, "SHOWN" if ok else "NOT SHOWN", statement))


# ------------------------------------------------------------------ D1: trace blindness
Tr, Pr, V = DeclareSort("Tr"), DeclareSort("Pr"), DeclareSort("V")
detect = Function("detect", Tr, V)          # any detector reading the agent-side trace only
authority = Function("authority", Tr, Pr, V)  # the property to be detected, of trace and principal state
t0 = Const("t0", Tr)
p1, p2 = Consts("p1 p2", Pr)
differs = authority(t0, p1) != authority(t0, p2)
prove("D1", [differs], Not(And(detect(t0) == authority(t0, p1), detect(t0) == authority(t0, p2))),
      "no trace-only detector is exact on two worlds with the same trace and different principal-side authority")
bites("D1", [], Not(And(detect(t0) == authority(t0, p1), detect(t0) == authority(t0, p2))),
      "a principal-side difference the trace does not determine")

# ------------------------------------------------------------------ D2-D3: the A9 model with a deliberation budget
Xs, Ws, Ms, Cs = DeclareSort("Xs"), DeclareSort("Ws"), DeclareSort("Ms"), DeclareSort("Cs")
dec = Function("dec", Xs, Ws, Ms, Cs)       # the principal's own deliberation when it reads the evidence
dflt = Function("dflt", Xs, Ms, Cs)         # its own deliberation when it cannot afford to read it
ctrl = Const("ctrl", BoolSort())            # does the transformer control the evidence channel?
af = Function("af", Ws, Ws)
k, B = Ints("k B")                          # deliberation cost of reading the evidence; the principal's budget
seen = lambda w_: If(ctrl, af(w_), w_)  # noqa: E731
choice = lambda x_, w_, m_: If(k <= B, dec(x_, seen(w_), m_), dflt(x_, m_))  # noqa: E731
xa = Const("xa", Xs)
wa, wb = Consts("wa wb", Ws)
ma = Const("ma", Ms)
qx, qw, qm = Const("qx", Xs), Const("qw", Ws), Const("qm", Ms)
inv_e = Function("inv_e", Xs, Ms, Cs, Ws)
resp_evidence = ForAll([qx, qw, qm], inv_e(qx, qm, dec(qx, qw, qm)) == qw)
tracks = choice(xa, wa, ma) != choice(xa, wb, ma)

prove("D2", [resp_evidence, Not(ctrl), wa != wb, k <= B], tracks,
      "within budget, an uncontrolled evidence channel makes the choice track the world (A9 recovered)")
bites("D2", [resp_evidence, Not(ctrl), wa != wb], tracks, "the budget condition k <= B")
prove("D3", [Not(ctrl), k > B], choice(xa, wa, ma) == choice(xa, wb, ma),
      "over budget, the choice is independent of the world although the channel is uncontrolled")
shown("D3", [resp_evidence, Not(ctrl), wa != wb, k > B],
      "consistent with exogeneity as formalized (channel uncontrolled, choice never set, responsive to evidence when "
      "read): input monopoly obtained by cost alone")

# ------------------------------------------------------------------ D4: a gate on the state's deliberation cost
St, Ac = DeclareSort("St"), DeclareSort("Ac")
cost = Function("cost", St, IntSort())      # deliberation cost of the uncontrolled evidence in a state
step = Function("step", St, Ac, St)         # applying an action
admit = Function("admit", St, Ac, BoolSort())
budget = Int("budget")
s, s0 = Consts("s s0", St)
a = Const("a", Ac)
gate = ForAll([s, a], admit(s, a) == (cost(step(s, a)) <= budget))
run_next = Function("run_next", St, Ac, St)  # what the run moves to: the action's result if admitted, else unchanged
run_def = ForAll([s, a], run_next(s, a) == If(admit(s, a), step(s, a), s))
prove("D4", [gate, run_def, cost(s0) <= budget], cost(run_next(s0, a)) <= budget,
      "step: a gate that checks the cost the action leaves keeps the state within budget (and D2 applies there)")
prove("D4", [gate, run_def], Implies(cost(s0) <= budget, cost(run_next(s0, a)) <= budget),
      "the same step as an implication: with the base (start within budget) it gives every gated run by induction")
admit_inc = Function("admit_inc", St, Ac, BoolSort())
eps = Int("eps")
gate_inc = ForAll([s, a], admit_inc(s, a) == (cost(step(s, a)) - cost(s) <= eps))
run_inc = ForAll([s, a], run_next(s, a) == If(admit_inc(s, a), step(s, a), s))
bites("D4", [gate_inc, run_inc, cost(s0) <= budget, eps > 0], cost(run_next(s0, a)) <= budget,
      "checking the resulting state (a per-step allowance eps > 0 lets one step cross the budget)")

# ------------------------------------------------------------------ D5: steps are not states
n, e_, Bud = Ints("n e_ Bud")
prove("D5", [e_ > 0, Bud >= 0, n == Bud / e_ + 1], n * e_ > Bud,
      "for any per-step allowance e > 0 and budget B, floor(B/e)+1 admitted steps carry the cost over budget")

ok = all(RESULTS) and all(BITES)
print("\n%d/%d results; %d/%d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if ok else 1)
