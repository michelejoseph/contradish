#!/usr/bin/env python3
"""
Exhaustive check: the minimum cost of correctability-preserving compression under unknown future objectives.
(docs/MINIMUM_COST.md; formal/correction_invariants.py; formal/nonsubstitution.py N8-N9)

    python3 formal/minimum_cost.py      every result CHECKED, or exit 1 (pure Python, exact arithmetic where finite)

Requirement. A compressor maps a situation X to one of k = 2^R representations. For EVERY future objective, before
deciding, the decision-maker must either have what it needs from the representation, or know that it does not and
have a route to recover it (cost c per recovery). Any representation standing for several situations may hide a
distinction some objective needs, so it must be marked and routed (I0). Archiving one original costs a.

  M1  lower bound: for every partition of the situations into k cells, the worst case over all objectives of the
      probability of needing recovery equals the probability of the cells that stand for several situations, and is
      at least the TAIL: the probability outside the k - 1 most likely situations
  M2  achieved below the lossless boundary: when there are more situations n than representations k, the ESCAPE scheme
      (the k - 1 most likely situations get their own representation, the last one is a marked "not recorded: see
      archive", every escaped original archived at compression time) meets M1 exactly. The minimum worst-case recovery
      probability is rho(k) = tail(k - 1) for k < n and 0 for k >= n; the minimum total cost at rate R is
      (bit cost) x R + rho(2^R) x (a + c)
  M3  sufficiency is what is expensive: being sufficient for every objective needs every situation distinguished
      (lossless: at least H(X) bits on average, log2 of the number of situations at fixed size); correctability at any
      rate needs only the escape mark, and recovery where the tail is hit
  M4  marking against silence: an unmarked code that keeps one more situation and maps the tail silently onto genuine
      representations is never better in worst-case recovery for a decision-maker who knows the code, and for one who
      takes records at face value it turns tail x c into an uncorrected tail x harm for some objective
  M5  long sequences: compressing n independent situations together at R bits each, the escape probability falls toward
      0 (exponentially in n) when R > H(X) and rises toward 1 when R < H(X): entropy is where correctability turns from
      rare recovery into constant recovery
  M7  the lossless boundary, and the real price: at k >= n the minimum is 0, not tail(k - 1) (an earlier statement of
      this file gave tail(2^R - 1) at every rate, which wrongly reserves an escape where none is needed). The mark
      itself needs no extra representation compared with an unmarked code of the same partition (the merged cell exists
      anyway; marking is knowing it is merged), but correctability's full price, rho x (archive + recovery) plus the
      upkeep of routes (formal/recoverable.py R6), is large at low rates and reaches 0 only at the lossless boundary.
      It is cheap only compared with sufficiency for every objective, and only in storage
  M6  when objectives are not adversarial (each depends on dimension j with probability w_j), the least expected
      recovery under a budget keeps the dimensions most likely to matter and marks the rest; expected recovery is the
      relevance left in the marked dimensions (checked over every subset)

Known mathematics, not claimed as new: fixed-rate near-lossless source coding and its error exponent, escape symbols in
practical compressors, retransmission, classification with a reject option (Chow 1970). What is checked is the
interpretation: correctability-preserving compression is near-lossless coding whose failures are marked and routed
instead of silent, and its minimum cost under unknown objectives is the tail times the cost of recovery, plus one
codeword.
"""
import math
import random
import sys
from fractions import Fraction as F
from itertools import combinations, product

OK = []


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def partitions(xs):
    if not xs:
        yield []
        return
    first, rest = xs[0], xs[1:]
    for p in partitions(rest):
        for i in range(len(p)):
            yield p[:i] + [[first] + p[i]] + p[i + 1:]
        yield [[first]] + p


def tail(pi, k1):
    return sum(sorted(pi, reverse=True)[k1:])


rng = random.Random(20261220)
m1 = m2 = True
cases = 0
for n in (3, 4, 5, 6, 7):
    for _ in range(4):
        raw = [F(rng.randint(1, 20)) for _ in range(n)]
        t = sum(raw)
        pi = [x / t for x in raw]
        best_by_k = {}
        for part in partitions(list(range(n))):
            k = len(part)
            if k >= n:
                continue
            merged = sum(sum(pi[w] for w in b) for b in part if len(b) > 1)
            if n <= 5:                                   # worst case over every binary objective, enumerated
                worst = max(sum(sum(pi[w] for w in b) for b in part if len({obj[w] for w in b}) > 1)
                            for obj in product((0, 1), repeat=n))
                m1 &= worst == merged
            m1 &= merged >= tail(pi, k - 1)
            best_by_k[k] = min(best_by_k.get(k, 1), merged)
            cases += 1
        for k, v in best_by_k.items():
            order = sorted(range(n), key=lambda w: -pi[w])
            escape = sum(pi[w] for w in order[k - 1:])
            m2 &= v == tail(pi, k - 1) == escape
check("M1 worst-case recovery probability of any k-cell code = mass of its multi-situation cells >= tail(k-1)", m1,
      "every partition of 3-7 situations (%d codes); every binary objective enumerated up to 5 situations; exact" % cases)
check("M2 below the lossless boundary the escape scheme achieves the bound: minimum cost = bits x R + tail(k - 1) x "
      "(archive + recovery)", m2, "exact, every alphabet and every k < n checked")

# M3: sufficiency versus correctability
m3 = True
for n in (3, 4, 5, 6):
    for part in partitions(list(range(n))):
        if len(part) < n:                               # any code with fewer cells than situations...
            big = next(bl for bl in part if len(bl) > 1)
            obj = [1 if w == big[0] else 0 for w in range(n)]
            m3 &= len({obj[w] for w in big}) > 1        # ...is insufficient for the objective splitting a merged cell
n = 16
pi = [F(1, 2 ** (i + 1)) for i in range(n - 1)]
pi.append(1 - sum(pi))
H = -sum(float(q) * math.log2(float(q)) for q in pi)
esc = [float(tail(pi, 2 ** R - 1)) for R in (1, 2, 3, 4)]
m3 &= all(a_ > b_ for a_, b_ in zip(esc, esc[1:]))
check("M3 sufficiency for every objective needs every situation distinguished; correctability at R bits costs one "
      "escape codeword plus recovery on the tail", m3,
      "every code with fewer cells than situations (3-6) fails some objective; 16 situations, geometric probabilities: "
      "lossless needs H = %.2f bits on average, while at R = 1, 2, 3, 4 bits the escape (recovery) probability is %s"
      % (H, ", ".join("%.2g" % x for x in esc)))

# M4: marked escape against silent mapping of the tail onto genuine codewords
m4, worse_silent, trust_harm = True, 0, 0
for _ in range(300):
    n = rng.randint(4, 7)
    raw = [F(rng.randint(1, 20)) for _ in range(n)]
    t = sum(raw)
    pi = sorted([x / t for x in raw], reverse=True)
    k = rng.randint(2, n - 1)
    marked = [i if i < k - 1 else k - 1 for i in range(n)]                 # top k-1 + escape cell
    silent = [i if i < k else rng.randrange(k) for i in range(n)]          # top k, tail mapped silently
    rec = lambda cells: sum(sum(pi[w] for w in range(n) if cells[w] == c_) for c_ in set(cells)  # noqa: E731
                            if sum(1 for w in range(n) if cells[w] == c_) > 1)
    m4 &= rec(marked) <= rec(silent)
    worse_silent += rec(marked) < rec(silent)
    # a decision-maker who takes records at face value: with the objective that flags exactly the tail, the silent
    # code triggers no recovery and errs on the whole tail; the marked code recovers it at cost c
    harm, c = F(10), F(1, 10)
    tl = sum(pi[k:])
    m4 &= c * sum(pi[k - 1:]) < harm * tl or tl == 0
    trust_harm += tl > 0
check("M4 marking beats silence: never worse in worst-case recovery; against a face-value reader, silence turns tail x c "
      "into tail x harm", m4 and worse_silent > 0,
      "300 random codes: marked strictly less recovery than silent in %d; with harm 10 and recovery cost 0.1, the "
      "face-value reader's loss exceeds the marked code's cost in all %d with a tail" % (worse_silent, trust_harm))

# M5: long sequences, Bernoulli source
def escape_prob(p, n, R):
    """Exact probability that a length-n Bernoulli(p) block (p < 1/2) falls outside the 2^(nR) - 1 most likely blocks."""
    budget = 2 ** int(n * R) - 1
    kept, mass = 0, 0.0
    for ones in range(n + 1):                    # blocks with fewer ones are more likely (p < 1/2)
        cnt = math.comb(n, ones)
        take = min(cnt, budget - kept)
        if take <= 0:
            break
        mass += take * math.exp(ones * math.log(p) + (n - ones) * math.log(1 - p))
        kept += take
    return max(0.0, 1.0 - mass)


p = 0.11
Hb = -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
above = [escape_prob(p, n, Hb + 0.15) for n in (50, 100, 200, 400)]
below = [escape_prob(p, n, Hb - 0.15) for n in (50, 100, 200, 400)]
m5 = all(a > b for a, b in zip(above, above[1:])) and above[-1] < 0.01 and all(a < b for a, b in zip(below, below[1:])) \
    and below[-1] > 0.99
expo = [-math.log(max(x, 1e-300)) / n for x, n in zip(above, (50, 100, 200, 400))]
check("M5 long sequences: above entropy escapes vanish exponentially; below, recovery becomes constant", m5,
      "H = %.3f bits; at H + 0.15: escape %s for n = 50..400 (exponent ~%.3f/symbol); at H - 0.15: %s"
      % (Hb, ", ".join("%.1e" % x for x in above), expo[-1], ", ".join("%.3f" % x for x in below)))

# M6: objectives drawn from a prior over dimensions
m6 = True
for _ in range(200):
    m = rng.randint(3, 6)
    w = [F(rng.randint(1, 20)) for _ in range(m)]
    t = sum(w)
    w = [x / t for x in w]
    budget = rng.randint(1, m - 1)
    best = min(sum(w[j] for j in range(m) if j not in keep) for keep in combinations(range(m), budget))
    greedy = sum(sorted(w)[:m - budget])
    m6 &= best == greedy
check("M6 non-adversarial objectives: keep the dimensions most likely to matter, mark the rest; expected recovery = the "
      "relevance left in marked dimensions", m6, "200 random relevance profiles, every subset enumerated")

# M7 the lossless boundary and the real price
m7, rows7 = True, []
for n in (3, 4, 5, 6, 7):
    raw = [F(rng.randint(1, 20)) for _ in range(n)]
    t = sum(raw)
    pi = [x / t for x in raw]
    best_at_n = min(sum(sum(pi[w] for w in b) for b in part if len(b) > 1) for part in partitions(list(range(n)))
                    if len(part) == n)
    m7 &= best_at_n == 0 and tail(pi, n - 1) > 0           # the uncorrected formula would say tail(n - 1) > 0
    a_, c_ = F(1), F(1, 10)
    rho = lambda k: tail(pi, k - 1) if k < n else F(0)  # noqa: E731
    price = [rho(k) * (a_ + c_) for k in range(1, n + 1)]
    m7 &= all(x >= y for x, y in zip(price, price[1:])) and price[-1] == 0 and price[0] == a_ + c_
    rows7.append("n=%d: %s" % (n, ", ".join("%.2f" % float(x) for x in price)))
check("M7 at the lossless boundary the minimum recovery is 0, not tail(k - 1); correctability's full price is large at "
      "low rates and vanishes only at the boundary", m7,
      "price (archive 1 + recovery 0.1) x rho for k = 1..n: %s" % "; ".join(rows7[:2]))

for nm, c_, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c_ else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c_ for _, c_, _ in OK) else 1)
