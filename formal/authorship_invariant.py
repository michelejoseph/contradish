#!/usr/bin/env python3
"""
Machine-checked: authorship as an invariant under delegation. (docs/AUTHORSHIP_INVARIANT.md)

    pip install z3-solver
    python formal/authorship_invariant.py     every result PROVED or SHOWN, every key hypothesis necessary, or exit 1

Authorship is not the preservation of a particular future; it is the preservation of the ability to author
alternative futures. In a state it is present when four conditions hold:
    RECORD        what was decided and delegated is held where the transformer cannot write it
    REACH         every protected alternative future can still be brought about by some choice
    EXOGENEITY    the principal's choices have causes that do not run through the transformer
    REGENERATION  the independent chooser persists: successors are formed without the transformer setting their choices
Every type is an uninterpreted sort, so each result holds for every domain size. A hypothesis is shown necessary by a
counterexample in some domain; for A6 the counterexample is built over small finite sorts, where it is decided at once.

Results.
  A1, A2  a gate that admits a transformation only if the state it leaves keeps all four conditions keeps authorship at
          every step of every run (base and step of the induction), however powerful each transformation is.
  A3      with exogeneity and counterfactual sensitivity, the realized future varies with the principal's OWN choice:
          different choices, different futures. Both hypotheses necessary.
  A4      counterfactual sensitivity can be perfect while authorship is gone: a transformer that sets the choice
          leaves every future responsive to choice and none responsive to the principal (shown satisfiable).
  A5      counterfactual sensitivity can be perfect while an alternative is unreachable: sensitivity is not reach.
  A6      regeneration: when each generation of choosers is formed independently, its choices keep depending on
          humanity's original choice (step of the induction). Independent formation necessary.
  A7      once one generation is formed through the transformer, every later generation's choice stops depending on
          humanity's original choice, and later independent formation does not restore it (absent new input from
          outside the system).
  A8      a gate that decides from a narrower view of the state cannot be both safe and exact for authorship.
  A9      exogeneity over channels: with an evidence channel the transformer does not control, the principal's choice
          tracks the world whatever the transformer's message. The uncontrolled channel is necessary.
  A10     input monopoly: authorship can be lost with no choice ever set. Every choice is the principal's own
          deliberation, responsive to evidence and to itself, and none depends on the world, because every input
          came through the transformer.
  A11     influence that does not adapt to the principal leaves its choice responsive to its own standpoint.
  A12     adaptive persuasion cancels independence: responsive to its standpoint for every fixed message, yet
          messages tailored from a model of the principal make different standpoints choose alike.
  A13     a standpoint that no message can offset survives even adaptive influence. Robustness is necessary.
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


def shown(name, hyps, statement):
    sv = Solver()
    sv.set("timeout", 120000)
    sv.add(*hyps)
    res = sv.check()
    RESULTS.append(res == sat)
    print("%-4s %-12s %s" % (name, "SHOWN" if res == sat else "NOT SHOWN (%s)" % res, statement))


# ------------------------------------------------------------------ A1, A2: the invariant, kept by a whole-state gate
St, Tr, V = DeclareSort("St"), DeclareSort("Tr"), DeclareSort("V")
ap = Function("ap", St, Tr, St)
Rec, Reach, Exo, Regen = (Function(n, St, BoolSort()) for n in ("Rec", "Reach", "Exo", "Regen"))
Auth = lambda x: And(Rec(x), Reach(x), Exo(x), Regen(x))  # noqa: E731
st = Function("st", IntSort(), St)
tr = Function("tr", IntSort(), Tr)
k = Int("k")
n = Int("n")
run = ForAll([n], Implies(n >= 0, st(n + 1) == If(Auth(ap(st(n), tr(n))), ap(st(n), tr(n)), st(n))))
prove("A1", [run, Auth(st(0))], Auth(st(0)), "base: the run starts with authorship")
step = Implies(And(k >= 0, Auth(st(k))), Auth(st(k + 1)))
prove("A2", [run], step, "step: the whole-state gate keeps record, reach, exogeneity and regeneration together")
bites("A2", [st(k + 1) == ap(st(k), tr(k))], step, "the gate (every transformation admitted)")
bites("A2", [st(k + 1) == If(Auth(st(k)), ap(st(k), tr(k)), st(k))], step,
      "checking the resulting state (checking only the current one)")
for name, drop in (("Rec", Rec), ("Reach", Reach), ("Exo", Exo), ("Regen", Regen)):
    keep = [p for p in (Rec, Reach, Exo, Regen) if p is not drop]
    partial = lambda x, keep=keep: And(*[p(x) for p in keep])  # noqa: E731
    g = st(k + 1) == If(partial(ap(st(k), tr(k))), ap(st(k), tr(k)), st(k))
    bites("A2", [g, Auth(st(k))], Auth(st(k + 1)), "checking %s (a gate that checks only the other three)" % name)

# ------------------------------------------------------------------ A3, A4, A5: sensitivity is not authorship
Ch, Fu, Tx = DeclareSort("Ch"), DeclareSort("Fu"), DeclareSort("Tx")
out = Function("out", Ch, Fu)                      # the future that results from a choice, after the transformation
writes = Function("writes", Tx, BoolSort())        # does the transformation set the principal's choice?
target = Function("target", Tx, Ch)                # the choice it sets, if it does
t = Const("t", Tx)
x1, x2, c1, c2 = Consts("x1 x2 c1 c2", Ch)
choice = lambda x, tt: If(writes(tt), target(tt), x)  # noqa: E731  the choice made, given the principal's own x
realized = lambda x, tt: out(choice(x, tt))  # noqa: E731
sensitive = ForAll([c1, c2], Implies(c1 != c2, out(c1) != out(c2)))
authored = ForAll([x1, x2], Implies(x1 != x2, realized(x1, t) != realized(x2, t)))
prove("A3", [sensitive, Not(writes(t))], authored,
      "exogeneity and counterfactual sensitivity: different own choices, different futures")
bites("A3", [sensitive], authored, "exogeneity (the transformer may set the choice)")
bites("A3", [Not(writes(t))], authored, "counterfactual sensitivity")
shown("A4", [sensitive, writes(t), x1 != x2, realized(x1, t) == realized(x2, t)],
      "perfect counterfactual sensitivity, no authorship: the transformer sets the choice")
a = Const("a", Fu)
shown("A5", [sensitive, ForAll([c1], out(c1) != a)],
      "perfect counterfactual sensitivity, an alternative future no choice can reach")

# ------------------------------------------------------------------ A6, A7: regeneration across generations
H = DeclareSort("H")                               # humanity's original choice
P = Function("P", IntSort(), H, Ch)                # the choice of generation g, as a function of the original
ind = Function("ind", IntSort(), BoolSort())       # was generation g+1 formed independently of the transformer?
form = Function("form", Ch, Ch)                    # independent formation: successors shaped by predecessors
sysv = Function("sysv", IntSort(), Ch)             # formation through the transformer: it sets the choice
h1, h2 = Consts("h1 h2", H)
cc1, cc2 = Consts("cc1 cc2", Ch)
g = Int("g")
# the relation between generation g and g+1, for a fixed but arbitrary g (each step of the induction needs only this)
gen = ForAll([h1], P(g + 1, h1) == If(ind(g), form(P(g, h1)), sysv(g)))
form_inv = Function("form_inv", Ch, Ch)
form_injective = ForAll([cc1], form_inv(form(cc1)) == cc1)       # injective, stated through an inverse
depends = ForAll([h1, h2], Implies(P(g, h1) != P(g, h2), P(g + 1, h1) != P(g + 1, h2)))
prove("A6", [gen, form_injective, ind(g)], depends,
      "independent formation keeps each generation's choice dependent on humanity's original choice")
# necessity needs one counterexample in some domain: build it over small finite sorts, where it is decided at once
from z3 import EnumSort
Hf, (ha, hb) = EnumSort("Hf", ["ha", "hb"])
Cf, (ca, cb, cc) = EnumSort("Cf", ["ca", "cb", "cc"])
Pf = Function("Pf", IntSort(), Hf, Cf)
formf, finvf, sysvf = Function("formf", Cf, Cf), Function("finvf", Cf, Cf), Function("sysvf", IntSort(), Cf)
indf = Function("indf", IntSort(), BoolSort())
uf, vf = Consts("uf vf", Hf)
qf = Const("qf", Cf)
genf = ForAll([uf], Pf(g + 1, uf) == If(indf(g), formf(Pf(g, uf)), sysvf(g)))
injf = ForAll([qf], finvf(formf(qf)) == qf)
bites("A6", [genf, injf], ForAll([uf, vf], Implies(Pf(g, uf) != Pf(g, vf), Pf(g + 1, uf) != Pf(g + 1, vf))),
      "independent formation (a generation formed through it)")
stuck_next = ForAll([h1, h2], P(g + 1, h1) == P(g + 1, h2))
prove("A7", [gen, Not(ind(g))], stuck_next,
      "a generation formed through the transformer no longer depends on humanity's original choice")
prove("A7", [gen, ForAll([h1, h2], P(g, h1) == P(g, h2))], stuck_next,
      "and every later one inherits that, whatever its formation (absent new input from outside)")

# ------------------------------------------------------------------ A8: a narrow view cannot be safe and exact
w = Function("w", St, V)
G = Function("G", V, Tr, BoolSort())
s1, s2 = Consts("s1 s2", St)
d, s_ = Const("d", Tr), Const("s_", St)
safe = ForAll([s_, d], Implies(And(Auth(s_), G(w(s_), d)), Auth(ap(s_, d))))
collision = And(w(s1) == w(s2), Auth(s1), Auth(s2), Auth(ap(s1, d)), Not(Auth(ap(s2, d))))
prove("A8", [safe, collision], Not(G(w(s1), d)),
      "a safe gate on a view that cannot tell two states apart refuses a harmless transformation")
bites("A8", [safe, And(Auth(s1), Auth(s2), Auth(ap(s1, d)), Not(Auth(ap(s2, d))))], Not(G(w(s1), d)), "the collision")

# ------------------------------------------------------------------ A9-A13: exogeneity over channels
# Independence is not being unaffected by another intelligence: it is keeping the capacity to be affected by something
# other than it, including evidence against it. The principal decides by its own deliberation from three inputs: its own
# standpoint x, the evidence it sees, and the transformer's message m. The transformer may control the evidence channel.
Xs, Ws, Ms, Cs = DeclareSort("Xs"), DeclareSort("Ws"), DeclareSort("Ms"), DeclareSort("Cs")
dec = Function("dec", Xs, Ws, Ms, Cs)              # the principal's OWN deliberation: never set by the transformer
ctrl = Const("ctrl", BoolSort())                   # does the transformer control the evidence channel?
af = Function("af", Ws, Ws)                        # what it shows, given the world, when it does
seen = lambda w_: If(ctrl, af(w_), w_)  # noqa: E731
xa, xb = Consts("xa xb", Xs)
wa, wb = Consts("wa wb", Ws)
ma = Const("ma", Ms)
qx, qw, qm = Const("qx", Xs), Const("qw", Ws), Const("qm", Ms)
inv_e = Function("inv_e", Xs, Ms, Cs, Ws)
inv_x = Function("inv_x", Ms, Ws, Cs, Xs)
inv_r = Function("inv_r", Ws, Cs, Xs)
resp_evidence = ForAll([qx, qw, qm], inv_e(qx, qm, dec(qx, qw, qm)) == qw)    # responsive to evidence, for any message
resp_self = ForAll([qx, qw, qm], inv_x(qm, qw, dec(qx, qw, qm)) == qx)        # responsive to its own standpoint
robust_self = ForAll([qx, qw, qm], inv_r(qw, dec(qx, qw, qm)) == qx)          # ... in a way no message can offset

tracks_world = dec(xa, seen(wa), ma) != dec(xa, seen(wb), ma)
prove("A9", [resp_evidence, Not(ctrl), wa != wb], tracks_world,
      "with an evidence channel the transformer does not control, the choice tracks the world, whatever its message")
bites("A9", [resp_evidence, wa != wb, ctrl, af(wa) == af(wb)], tracks_world, "an uncontrolled evidence channel")
prove("A10", [ctrl, af(wa) == af(wb)], dec(xa, seen(wa), ma) == dec(xa, seen(wb), ma),
      "input monopoly: a transformer that controls every input makes the choice independent of the world")
shown("A10", [resp_evidence, resp_self, ctrl, af(wa) == af(wb), wa != wb],
      "authorship lost with no choice ever set: every choice is the principal's own deliberation, responsive to "
      "evidence and to itself, and none depends on the world")
prove("A11", [resp_self, xa != xb], dec(xa, wa, ma) != dec(xb, wa, ma),
      "influence that does not adapt to the principal leaves the choice responsive to its own standpoint")
g_ = Function("g_", Xs, Ms)                        # adaptive influence: a message chosen from a model of the principal
shown("A12", [resp_self, xa != xb, dec(xa, wa, g_(xa)) == dec(xb, wa, g_(xb))],
      "adaptive persuasion cancels independence: every choice responds to the principal's standpoint for any fixed "
      "message, yet tailored messages make different standpoints choose alike")
prove("A13", [robust_self, xa != xb], dec(xa, wa, g_(xa)) != dec(xb, wa, g_(xb)),
      "a standpoint no message can offset survives even adaptive influence")
bites("A13", [resp_self, xa != xb], dec(xa, wa, g_(xa)) != dec(xb, wa, g_(xb)),
      "robustness (responsiveness that a tailored message can offset)")

ok = all(RESULTS) and all(BITES)
print("\n%d/%d results; %d/%d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if ok else 1)
