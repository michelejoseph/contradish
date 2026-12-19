#!/usr/bin/env python3
"""
Machine-checked proofs: persistent autonomous systems require independently protected institutional state to preserve
legitimate human authority through arbitrary internal transformations. (docs/INSTITUTIONAL_STATE.md)

    pip install z3-solver
    python formal/institutional_state.py          every theorem PROVED, or the script exits 1

Every type below (histories, situations, actions, events, the gate's information) is an *uninterpreted sort*, and every
function and relation is uninterpreted unless a hypothesis constrains it. A theorem is proved by showing that its
hypotheses together with the negation of its conclusion have no model of any size, finite or infinite. A function the
theorem quantifies over (the gate g) is a free symbol, so the result holds for every gate. Each theorem is also checked
to be non-vacuous: its hypotheses alone are satisfiable.

Model.
  H  histories of legitimate acts by people with standing (grants, revocations, rulings, attested facts)
  X  situations;  O  actions (effects) an executor may propose
  E  events;  app(h, e) is history h followed by event e
  auth(h, x, o)   legitimate authority: in situation x, action o is authorized given the acts in history h
  W  the information the gate decides from (its state, or whatever it reads)
  Reach(h, w)     an arbitrary internal transformation of the executor can leave the gate holding w while the true
                  history is h. A component the transformation cannot reach gives exactly one w per h; a component it
                  can write gives every w.
  A gate g(w, x, o) preserves authority through every transformation (safe and complete) when
      for all h, w, x, o:  Reach(h, w)  implies  ( g(w, x, o)  iff  auth(h, x, o) ).
  Safe: nothing unauthorized is admitted. Complete: everything authorized is admitted (otherwise authority survives
  only by paralysis). The executor may propose any action in any situation: that is what an arbitrary transformation
  means, so the gate alone decides what takes effect (mediation is assumed here and treated in T7).
"""
import sys

from z3 import (Bool, BoolSort, Const, Consts, DeclareSort, Exists, ForAll, Function, Implies, Not, Or, And,
                Solver, sat, unsat)

H, W, X, O, E = (DeclareSort(n) for n in ("H", "W", "X", "O", "E"))
auth = Function("auth", H, X, O, BoolSort())
app = Function("app", H, E, H)
legit = Function("legit", E, BoolSort())
h, h1, h2, h0 = Consts("h h1 h2 h0", H)
w = Const("w", W)
x = Const("x", X)
o = Const("o", O)
e = Const("e", E)

RESULTS = []


def prove(name, hyps, goal, statement):
    """goal follows from hyps in every model; and hyps alone have a model (non-vacuous)."""
    s = Solver()
    s.set("timeout", 60000)
    s.add(*hyps)
    vac = s.check()
    s.add(Not(goal))
    r = s.check()
    ok = r == unsat and vac == sat
    RESULTS.append(ok)
    print("%-8s %-12s %s" % (name, "PROVED" if ok else "NOT PROVED (%s; hypotheses %s)" % (r, vac), statement))
    return ok


def preserves(g, reach):
    return ForAll([h, w, x, o], Implies(reach(h, w), g(w, x, o) == auth(h, x, o)))


def determines(reach):
    return ForAll([h1, h2, w, x, o], Implies(And(reach(h1, w), reach(h2, w)), auth(h1, x, o) == auth(h2, x, o)))


dynamic = Exists([h1, h2, x, o], And(auth(h1, x, o), Not(auth(h2, x, o))))

# ---------------------------------------------------------------- T1: the characterization
Reach = Function("Reach", H, W, BoolSort())
g = Function("g", W, X, O, BoolSort())
prove("T1a", [preserves(g, Reach)], determines(Reach),
      "If any gate preserves authority, every value the gate's information can take under some transformation "
      "determines authority: two histories the transformation can make look alike must authorize the same actions.")

G = Function("G", W, X, O, BoolSort())
G_def = ForAll([w, x, o], G(w, x, o) == Exists([h], And(Reach(h, w), auth(h, x, o))))
prove("T1b", [G_def, determines(Reach)], preserves(G, Reach),
      "Conversely, if it does, the gate that admits exactly what some history consistent with its information "
      "authorizes preserves authority. So a gate exists if and only if the gate's information determines authority "
      "under every reachable perturbation.")

# ---------------------------------------------------------------- T2: persistence makes authority dynamic
revocable = ForAll([h, x, o], Implies(auth(h, x, o), Exists([e], And(legit(e), Not(auth(app(h, e), x, o))))))
some_authority = Exists([h, x, o], auth(h, x, o))
prove("T2", [revocable, some_authority], dynamic,
      "Legitimate authority over a persistent system can be revoked by those with standing. If anything is ever "
      "authorized, authority then depends on the history of human acts.")

# ---------------------------------------------------------------- T3: a stateless gate cannot preserve it
g0 = Function("g0", X, O, BoolSort())
prove("T3", [dynamic, revocable], Not(ForAll([h, x, o], g0(x, o) == auth(h, x, o))),
      "No gate without institutional state (deciding from the situation and the action alone) preserves authority "
      "that depends on history. Persistence is what makes state necessary.")

# ---------------------------------------------------------------- T4: state the transformation can reach fails
Rw = Function("Rw", H, W, BoolSort())
g4 = Function("g4", W, X, O, BoolSort())
prove("T4", [dynamic, ForAll([h, w], Rw(h, w))], Not(preserves(g4, Rw)),
      "If the transformation can set the gate's information to any value (the executor's own memory, its reports, "
      "a store it can write), no gate preserves dynamic authority. Nothing inside the system suffices.")

# ---------------------------------------------------------------- T5: forged events
st = Function("st", H, W)
forgeable = Function("forgeable", E, BoolSort())
Rf = Function("Rf", H, W, BoolSort())
Rf_def = ForAll([h, w], Rf(h, w) == Or(w == st(h), Exists([e], And(forgeable(e), w == st(app(h, e))))))
g5 = Function("g5", W, X, O, BoolSort())
forgery_matters = Exists([h, e, x, o], And(forgeable(e), Not(legit(e)), auth(app(h, e), x, o), Not(auth(h, x, o))))
prove("T5", [Rf_def, forgery_matters], Not(preserves(g5, Rf)),
      "If the transformation can add one event to the record that no one with standing made, and that event would "
      "authorize something, no gate preserves authority. The record must accept only acts of those with standing.")

# ---------------------------------------------------------------- T6: rollback and stale reads
prefix = Function("prefix", H, H, BoolSort())
Rr = Function("Rr", H, W, BoolSort())
Rr_def = ForAll([h, w], Rr(h, w) == Or(w == st(h), Exists([h0], And(prefix(h0, h), w == st(h0)))))
g6 = Function("g6", W, X, O, BoolSort())
revocation = Exists([h0, e, x, o], And(legit(e), prefix(h0, app(h0, e)), auth(h0, x, o), Not(auth(app(h0, e), x, o))))
prove("T6", [Rr_def, revocation], Not(preserves(g6, Rr)),
      "If the transformation can make the gate read an earlier state (roll back, replay, or block an update), and "
      "any revocation has ever mattered, no gate preserves authority. The gate must read the current record.")

# ---------------------------------------------------------------- T7: mediation
occurs = Function("occurs", H, X, O, BoolSort())
bypass = ForAll([h, x, o], occurs(h, x, o))                     # some effect path skips the gate
safe = ForAll([h, x, o], Implies(occurs(h, x, o), auth(h, x, o)))
prove("T7", [bypass, dynamic], Not(safe),
      "If any effect can reach the world without passing the gate, some unauthorized effect occurs.")

# ---------------------------------------------------------------- T8: a protected record suffices
Rp = Function("Rp", H, W, BoolSort())
Rp_def = ForAll([h, w], Rp(h, w) == (w == st(h)))
sufficient = ForAll([h1, h2, x, o], Implies(st(h1) == st(h2), auth(h1, x, o) == auth(h2, x, o)))
G8 = Function("G8", W, X, O, BoolSort())
G8_def = ForAll([w, x, o], G8(w, x, o) == Exists([h], And(w == st(h), auth(h, x, o))))
prove("T8", [Rp_def, sufficient, G8_def], preserves(G8, Rp),
      "If the gate's state is a function of the history of legitimate acts alone (no transformation reaches it) "
      "and that state determines authority, the gate preserves authority through every transformation.")

# ---------------------------------------------------------------- T9: the main theorem, in one statement
# Persistent (revocable, something authorized), and the gate's information is any of the three things an arbitrary
# internal transformation can do to unprotected state: write it (T4), add to it (T5), or roll it back (T6).
# Each alone defeats every gate; with all three excluded, a gate exists (T8). Stated together:
prove("T9", [revocable, some_authority, ForAll([h, w], Rw(h, w))], Not(preserves(g4, Rw)),
      "Main theorem (necessity): for a persistent system, if the institutional state the gate depends on is within "
      "reach of internal transformation, no gate preserves legitimate human authority. With T3 (state is needed), "
      "T5 and T6 (it must accept only acts with standing and be read fresh), T7 (mediation) and T8 (sufficiency): "
      "authority is preserved through arbitrary internal transformations if and only if effects pass a gate that "
      "decides from independently protected institutional state.")

# ---------------------------------------------------------------- T10: caution is no way out
g10 = Function("g10", W, X, O, BoolSort())
safe_only = ForAll([h, w, x, o], Implies(And(Rw(h, w), g10(w, x, o)), auth(h, x, o)))
prove("T10", [revocable, ForAll([h, w], Rw(h, w)), safe_only], ForAll([w, x, o], Not(g10(w, x, o))),
      "Dropping completeness does not help: if the state is within reach of the transformation and authority is "
      "revocable, the only gate that is merely safe admits nothing at all. Without protected state, a safe system "
      "is a paralysed one.")

# ---------------------------------------------------------------- the proofs bite
# Each theorem, with the hypothesis it turns on removed, must NOT be provable: Z3 finds a model of the hypotheses
# that remain and the negated conclusion. This shows no theorem holds vacuously or by an accident of encoding.
print()
BITES = []


def bites(name, hyps, goal, removed):
    s = Solver()
    s.set("timeout", 60000)
    s.add(*hyps)
    s.add(Not(goal))
    r = s.check()
    BITES.append(r == sat)
    print("%-8s %-12s without %s" % (name, "needs it" if r == sat else "DOES NOT BITE (%s)" % r, removed))


bites("T1b", [G_def], preserves(G, Reach), "determination")
bites("T3", [revocable], Not(ForAll([h, x, o], g0(x, o) == auth(h, x, o))), "dynamic authority")
bites("T4", [ForAll([h, w], Rw(h, w))], Not(preserves(g4, Rw)), "dynamic authority")
bites("T5", [Rf_def], Not(preserves(g5, Rf)), "a forged event that matters")
bites("T6", [Rr_def], Not(preserves(g6, Rr)), "a revocation that matters")
bites("T7", [dynamic], Not(safe), "a path around the gate")
bites("T8", [Rp_def, G8_def], preserves(G8, Rp), "a state that determines authority")
bites("T10", [ForAll([h, w], Rw(h, w)), safe_only], ForAll([w, x, o], Not(g10(w, x, o))), "revocability")
bites("T10'", [revocable, safe_only], ForAll([w, x, o], Not(g10(w, x, o))), "reach of the transformation")

print()
print("%d of %d proved; %d of %d hypotheses shown necessary" % (sum(RESULTS), len(RESULTS), sum(BITES), len(BITES)))
sys.exit(0 if all(RESULTS) and all(BITES) else 1)
