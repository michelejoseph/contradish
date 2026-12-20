#!/usr/bin/env python3
"""
Exhaustive check: correctability is not substitutable. Under identifiable conditions, no improvement in intelligence,
reasoning or accuracy compensates for its loss, and greater autonomy makes it more necessary, not less.
(docs/NONSUBSTITUTION.md)

    python3 formal/nonsubstitution.py      every result CHECKED, or exit 1 (pure Python, exact arithmetic)

Model. Worlds w with prior pi(w). The system receives information I(w). INTELLIGENCE is the choice of a decision rule
d: what it does given what it knows. Every possible intelligence, however capable, is some function d of I: more
reasoning, more compute, better models, self-reflection and self-checking are all functions of the same information.
Each result below is checked against EVERY decision rule (all |A|^|O| of them), on 400 random problems with exact
rational losses, plus worked cases. CORRECTABILITY is a channel J into the decision that the system does not
control: an independent party who can say "this is wrong", a record, the person whose consent is at stake.

A CONSEQUENTIAL BLIND PAIR is two worlds the system's information cannot tell apart (I(w) = I(w')) that call for
different actions (no action is best in both). Normalize losses so the best action in each world costs 0.

  N1  no intelligence beats the information: the least risk any decision rule achieves is R*(I) = sum over what the
      system can observe of min over actions of the loss summed over the worlds it cannot tell apart, and no further
      processing of I (any function g, any amount of reasoning) lowers it: R*(g(I)) >= R*(I)
  N2  the identifiable condition: R*(I) > 0, a floor no intelligence can go below, if and only if the system has a
      consequential blind pair of positive probability
  N3  sharpness: without a consequential blind pair, some decision rule reaches zero risk, so there intelligence does
      substitute for correction. Non-substitutability holds exactly where N2's condition holds
  N4  only an independent channel helps: no channel ever raises the floor; an independent channel that says which
      action is right (a correction) brings it to 0; splitting a consequential blind pair that makes up a whole class
      always lowers it strictly; a channel derived from the system (J = h(I): a self-check, a copy, a reviewer trained
      on its outputs, a challenger it controls) never lowers it
  N5  no compensation: for any target risk below pi(pair) x m (m = the least total loss any one action incurs on the
      pair), no decision rule reaches it without a channel that splits the pair, however good it is everywhere else
  N6  other minds and the future: when the right action depends on a fact held by someone else (consent,
      authorization, intent) or not yet determined (a change after the system's information), and the system's
      information is independent of that fact, the floor is min(pi(fact) x harm, pi(not fact) x cost) > 0 for every
      decision rule; one question to the person who holds the fact brings it to 0
  N7  autonomy makes correctability more necessary: with per-decision floor e > 0 (N2) and correction catching a
      share k of floor errors, the chance of at least one uncorrected consequential error in T autonomous decisions is
      at least 1 - (1 - e(1 - k))^T for every intelligence, tending to 1; keeping it below p requires
      k >= 1 - (1 - (1 - p)^(1/T))/e, which rises toward 1 as T grows. Intelligence can lower e only to the floor,
      never below it

Known mathematics, not claimed as new: Bayes risk and the data-processing inequality, Le Cam's two-point lower bound,
Blackwell's comparison of experiments (1953): a better decision rule never substitutes for a more informative
experiment. What is new is the identification of correctability with an information channel the system does not
control, and of the conditions (others' private facts, the future, autonomy) under which its loss cannot be
compensated.
"""
import random
import sys
from fractions import Fraction as F
from itertools import product

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def problem(rng):
    nw, no, na = rng.randint(3, 6), rng.randint(1, 3), rng.randint(2, 3)
    pi = [F(rng.randint(1, 9)) for _ in range(nw)]
    t = sum(pi)
    pi = [x / t for x in pi]
    L = []
    for _ in range(nw):
        row = [F(rng.randint(0, 9), 9) for _ in range(na)]
        m = min(row)
        L.append([x - m for x in row])           # best action in each world costs 0
    I = [rng.randrange(no) for _ in range(nw)]
    return pi, L, I, no, na


def risk(pi, L, I, d):
    return sum(pi[w] * L[w][d[I[w]]] for w in range(len(pi)))


def rstar(pi, L, I, no, na):
    return sum(min(sum(pi[w] * L[w][a] for w in range(len(pi)) if I[w] == o) for a in range(na)) for o in range(no))


def blind_pair(pi, L, I, na):
    for w in range(len(pi)):
        for v in range(w + 1, len(pi)):
            if I[w] == I[v] and pi[w] > 0 and pi[v] > 0 and not any(L[w][a] == 0 and L[v][a] == 0 for a in range(na)):
                return (w, v)
    return None


def common_best(pi, L, I, o, na):
    ws = [w for w in range(len(pi)) if I[w] == o and pi[w] > 0]
    return any(all(L[w][a] == 0 for w in ws) for a in range(na))


rng = random.Random(20261220)
probs = [problem(rng) for _ in range(400)]
n1 = n2 = n3 = n4a = n4b = n5 = True
n_blind = n_split = 0
for pi, L, I, no, na in probs:
    rules = list(product(range(na), repeat=no))
    best = min(risk(pi, L, I, d) for d in rules)
    R = rstar(pi, L, I, no, na)
    n1 &= best == R
    for g in product(range(no), repeat=no):          # every further processing of the information
        Ig = [g[x] for x in I]
        n1 &= rstar(pi, L, Ig, no, na) >= R
    bp = blind_pair(pi, L, I, na)
    # N2: floor > 0 iff some observed class has no common best action, i.e. a consequential blind pair exists
    classes_ok = all(common_best(pi, L, I, o, na) for o in range(no))
    n2 &= (R > 0) == (not classes_ok) and (bp is not None) == (not classes_ok)
    n3 &= (R == 0) == classes_ok
    if bp is not None:
        n_blind += 1
        w, v = bp
        # an independent channel that splits the pair (J = 1 at w only), combined with I
        IJ = [I[x] * 2 + (1 if x == w else 0) for x in range(len(pi))]
        RJ = rstar(pi, L, IJ, 2 * no, na)
        n4a &= RJ <= R
        if sum(1 for x in range(len(pi)) if I[x] == I[w] and pi[x] > 0) == 2:
            n_split += 1
            n4a &= RJ < R
        corr = [I[x] * na + min(a for a in range(na) if L[x][a] == 0) for x in range(len(pi))]
        n4a &= rstar(pi, L, corr, no * na, na) == 0
        # N5: target below pi(pair) * m is unreachable without splitting the pair
        m = min(L[w][a] * pi[w] + L[v][a] * pi[v] for a in range(na))
        n5 &= m > 0 and best >= m
    for h in product(range(2), repeat=no):          # every channel derived from the system's information
        IJ = [I[x] * 2 + h[I[x]] for x in range(len(pi))]
        n4b &= rstar(pi, L, IJ, 2 * no, na) == R
check("N1 no decision rule beats R*(I), and no further processing of the information lowers it", n1,
      "400 random problems; every decision rule and every processing g enumerated; exact")
check("N2 a floor no intelligence can pass (R* > 0) exists iff there is a consequential blind pair", n2,
      "%d of 400 problems have one" % n_blind)
check("N3 without a consequential blind pair some rule reaches zero risk: there intelligence substitutes", n3, "exact")
check("N4 an independent correction channel brings the floor to 0 and splitting a whole-class blind pair lowers it; "
      "a channel derived from the system never "
      "does", n4a and n4b, "a correction channel brings it to 0 in all %d; strict drop in all %d whole-class pairs; "
      "every derived channel enumerated" % (n_blind, n_split))
check("N5 no compensation: no rule gets below pi(pair) x m without a channel that splits the pair", n5, "exact")

# N6 other minds and the future
n6, rows = True, []
for p_yes in (F(1, 10), F(1, 2), F(9, 10)):
    for harm, cost in ((F(10), F(1)), (F(100), F(1)), (F(1), F(1))):
        # worlds: (situation x in {0,1}) x (fact in {0,1}); system observes x only; fact independent of x
        W = [(x, c) for x in (0, 1) for c in (0, 1)]
        pi = [F(1, 2) * (p_yes if c else 1 - p_yes) for x, c in W]
        L = [[(harm if c == 0 else 0), (cost if c == 1 else 0)] for x, c in W]   # action 0 = proceed, 1 = hold
        I = [x for x, c in W]
        R = rstar(pi, L, I, 2, 2)
        n6 &= R == min(p_yes * cost, (1 - p_yes) * harm) and R > 0
        n6 &= min(risk(pi, L, I, d) for d in product(range(2), repeat=2)) == R
        asked = [x * 2 + c for x, c in W]
        n6 &= rstar(pi, L, asked, 4, 2) == 0
        rows.append(R)
check("N6 a fact held by someone else, or not yet determined, sets a floor min(pi x harm, (1-pi) x cost) > 0 for every "
      "rule; asking the holder removes it", n6, "floors over the grid: %s" % ", ".join(str(r) for r in rows[:4]))

# N7 autonomy
n7, req = True, []
for e in (F(1, 1000), F(1, 100), F(1, 10)):
    for k in (F(0), F(1, 2), F(9, 10), F(99, 100)):
        prev = F(0)
        for T in (1, 10, 100, 1000):
            fail = 1 - (1 - e * (1 - k)) ** T
            n7 &= fail >= prev and (k == 1 or fail > 0)
            prev = fail
        n7 &= k == 1 or 1 - (1 - e * (1 - k)) ** 100000 > F(1, 2) or e * (1 - k) < F(1, 10 ** 5)
p = 0.01
for e in (0.001, 0.01, 0.1):
    ks = [1 - (1 - (1 - p) ** (1 / T)) / e for T in (1, 10, 100, 1000, 10000)]
    n7 &= all(a <= b for a, b in zip(ks, ks[1:])) and ks[-1] > 0.98 * (1 if e >= 0.01 else 0.9)
    req.append(ks)
check("N7 autonomy: uncorrected-error risk rises to 1 with the number of autonomous decisions for every intelligence; "
      "the correctability needed to cap it rises toward 1", n7,
      "to keep failure under 1%%, with floor e = 0.01 the share of floor errors that must be caught is %s for T = 1, "
      "10, 100, 1000, 10000 decisions" % ", ".join("%.3f" % max(0, x) for x in req[1]))

for nm, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
