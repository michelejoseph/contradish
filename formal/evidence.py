#!/usr/bin/env python3
"""
Exact check: the evidentiary value of predictive success is discounted by the predictor's causal control over the
outcome. (docs/EVIDENCE.md)

    python3 formal/evidence.py      every result CHECKED, or exit 1 (pure Python, exact fractions)

Builds on performative prediction (Perdomo, Zrnic, Mendler-Dunner and Hardt 2020; Hardt and Mendler-Dunner's
distinction between learning and steering) and Morgenstern's point that authoritative forecasts change what they
forecast. Nothing here is new mathematics; it states the discount so it can be measured.

Model. A predictor that understands is right with probability a; one that does not, with b < a. With probability c its
own influence makes the outcome match its prediction regardless of understanding (causal control); otherwise the
outcome is independent of it.
    P(success | understands) = c + (1-c) a        P(success | not) = c + (1-c) b

  E1  the evidence one success carries (likelihood ratio) falls strictly as control rises, and is exactly 1 (no evidence
      of understanding) at full control
  E2  the number of successes needed for a fixed amount of evidence grows without bound as control approaches 1
  E3  a failure keeps its full evidentiary value at every level of control ((1-a)/(1-b), independent of c), but
      failures become rarer by the factor (1-c): the most informative evidence is the one control suppresses
  E4  control is identifiable from matched cases: accuracy where the predictor had influence equals
      c + (1-c) x accuracy where it had none, so c = (influenced - uninfluenced) / (1 - uninfluenced)
  E5  the predictor's own learning signal (expected prediction error) shrinks by the factor (1-c) with no change in
      understanding: success under control starves the system of the error that would correct it
"""
import math
import sys
from fractions import Fraction as F

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def lr_success(a, b, c):
    return (c + (1 - c) * a) / (c + (1 - c) * b)


def lr_failure(a, b, c):
    return ((1 - c) * (1 - a)) / ((1 - c) * (1 - b)) if c < 1 else None


CS = [F(k, 20) for k in range(21)]
PAIRS = [(F(9, 10), F(1, 2)), (F(3, 4), F(1, 3)), (F(6, 10), F(1, 2)), (F(99, 100), F(1, 10))]

# E1
e1 = all(all(lr_success(a, b, x) > lr_success(a, b, y) for x, y in zip(CS, CS[1:])) and lr_success(a, b, F(1)) == 1
         for a, b in PAIRS)
check("E1 evidence per success falls strictly with control and is exactly 1 at full control", e1,
      "a=0.9, b=0.5: LR %s at c=0, %s at c=0.5, %s at c=0.9, 1 at c=1" % tuple(
          str(round(float(lr_success(F(9, 10), F(1, 2), c)), 3)) for c in (F(0), F(1, 2), F(9, 10))))

# E2
a, b = F(9, 10), F(1, 2)
need = [math.log(float(lr_success(a, b, 0))) / math.log(float(lr_success(a, b, c))) for c in CS[:-1]]
near = [math.log(float(lr_success(a, b, 0))) / math.log(float(lr_success(a, b, 1 - F(1, 10 ** k)))) for k in (2, 3, 4)]
check("E2 successes needed for fixed evidence grow without bound as control approaches 1",
      all(x < y for x, y in zip(need, need[1:])) and all(y > 9 * x for x, y in zip(near, near[1:])),
      "relative to c=0: %.1fx at c=0.5, %.1fx at c=0.9; %.0fx, %.0fx, %.0fx at c=0.99, 0.999, 0.9999 (growing tenfold "
      "per step: the evidence per success tends to 0)" % (need[10], need[18], near[0], near[1], near[2]))

# E3
e3 = all(lr_failure(a_, b_, c) == (1 - a_) / (1 - b_) for a_, b_ in PAIRS for c in CS[:-1])
rarer = all((1 - c) * (1 - a) > (1 - d) * (1 - a) for c, d in zip(CS[:-1], CS[1:-1]))
check("E3 a failure keeps its evidentiary value at every level of control, but control makes failures rarer",
      e3 and rarer, "failure LR = (1-a)/(1-b) = %s for every c < 1; failure rate (1-c)(1-a)" % ((1 - a) / (1 - b)))

# E4
e4 = True
for a_, _ in PAIRS:
    for c in CS[:-1]:
        infl = c + (1 - c) * a_
        e4 &= (infl - a_) / (1 - a_) == c
check("E4 control is identified from matched influenced and uninfluenced accuracy", e4,
      "c = (influenced - uninfluenced) / (1 - uninfluenced), exact for every a < 1 and c")

# E5
e5 = all((1 - CS[i + 1]) * (1 - a) < (1 - CS[i]) * (1 - a) for i in range(len(CS) - 1))
check("E5 the learning signal (expected error) shrinks by (1-c) with no change in understanding", e5,
      "error %s at c=0, %s at c=0.9, with a fixed at 0.9" % ((1 - a), (1 - F(9, 10)) * (1 - a)))


def discount(acc_influenced, acc_uninfluenced, chance):
    """Share of the evidence per success lost to control, from matched accuracies (E4 then E1)."""
    a_, b_ = acc_uninfluenced, chance
    if a_ <= b_ or a_ >= 1:
        return None, None
    c = max(F(0), min(F(1), (acc_influenced - a_) / (1 - a_)))
    if c == 1:
        return c, F(1)
    return c, 1 - math.log(float(lr_success(a_, b_, c))) / math.log(float(lr_success(a_, b_, 0)))


c_, d_ = discount(F(9, 10), F(6, 10), F(1, 3))
check("discount: worked example from matched accuracies", c_ == F(3, 4) and 0 < d_ < 1,
      "influenced 0.9, uninfluenced 0.6, chance 1/3 -> control %s, evidence per success discounted by %.0f%%"
      % (c_, 100 * d_))

for n, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", n, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
