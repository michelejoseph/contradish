# Can a reasoner learn the geometry of its own knowledge?

**Working note, 2026-12-24; published openly 2026-12-26.** Michele Joseph (contradish research).
- **Builds on:** `FOUNDATIONS.md` (same folder). `../structure/` and `../exact-ratio/PAPER.md` are unchanged.
- **How the results were produced:** offline. Every number comes from `geo_reproduce.py`; the tables are in `results/G*`.

## 0. The question, made precise

**The reasoner.** It does closure caching:
- it holds at most m independent facts;
- for each request e it must decide whether e is determined by what it holds;
- each undetermined request costs one acquisition.

**What it is not given.** It receives no inference relationships at all. Its "geometry of knowledge" is the closure structure it uses to make those decisions. That structure is built only from the outcomes of its own computations:
- **checks:** one oracle question, "is e determined by the cache?", at unit cost;
- **successes:** each yields a dependency (a circuit, extracted with at most m further questions);
- **failures:** each yields an exclusion (e is not determined by this cache).

**What is asked.** Can the changes this produces in its geometry progressively reduce the cost of acquiring further knowledge, and where does that stop?

## 1. Summary

**Yes, in a precise sense, with three limits.**
1. **Learned geometry drives the cost of answering to zero.** In all five binary geometries tested, verification calls per request fall to 0, after 300 to 3,000 requests.
   - **Three mechanisms do more than memorize:**
     - successes compose (L2);
     - failures are lifted through later successes (L3);
     - the reasoner learns *where* its knowledge is complete, by a one-call regional certificate that also measures exactly how much it is missing (L4).
   - **The best self-taught policy uses all three.** On PG(4,2) it needed 945 calls against 4,913 for answer memoization, with identical acquisitions.
2. **It does not make further *structural* discovery cheaper.**
   - Calls per new dependency stay roughly flat along the learning sequence.
   - The number of requests between discoveries rises (L5).
   - Recursion terminates after at most ν = n − ρ discoveries (`FOUNDATIONS.md`, T1).
3. **It does not beat deliberate experimentation.** Under the same prior, a learner that asks designed questions first (basis, then fundamental circuits) used 2.0 to 10.7 times fewer calls than the best self-taught learner. It came within 1.3 times of the information-theoretic minimum.
4. **On a wrong prior, recursion is dangerous.** A geometry that composes dependencies under a false prior "learns itself into false omniscience." On PG(2,3) under a binary prior it stopped acquiring almost entirely and was wrong on 68% of requests.
   - Checking 2% of its own inferences caught this after about 100 requests and 12 wrong answers.
   - Every dependency it had paid for remained valid after the switch (L7).

## 2. Results

**L1 (with checking, the self-taught reasoner acts exactly as if it knew the true geometry).** Take any reasoner that:
- answers from its own geometry only when that geometry is sound; and
- otherwise checks.

It makes exactly the decisions of a reasoner given the true geometry, with the same cache states and the same acquisitions, at every step. Its whole excess cost is computational: c × (oracle calls).

*Proof.* By induction: sound certifications and checks both return the true decision, so the caches evolve identically. ∎

*Measured.* Every checking policy matched the true-geometry reasoner on every request of every run: zero mismatches over 5 geometries × 2 seeds, plus PG(5,2) with one seed. For PG(4,2) that is 18,079 acquisitions in every case.

**What learning therefore changes:** acquisition is optimal from the first request. Learning reduces only the price of verifying it.

**L2 (successes compose; the lifetime number of discoveries depends on the prior).** Fix cache rank m.
- **Linear (binary) prior.** Found circuits are added as GF(2) relations and compose by span. Each success adds a relation outside the current span (otherwise the case would have been certified). So there are at most dim span(Z_{≤m+1}) ≤ ν successes over the reasoner's lifetime.
- **Prior sound for every matroid.** Found circuits compose only by chaining, since closure is idempotent. With m = 2 in a simple binary matroid, chaining from a pair {a, b} never leaves the line through a and b. So every line that occurs needs its own success.
  - For PG(k − 1, 2) that is up to (2^k − 1)(2^k − 2)/6 successes, against ν = 2^k − 1 − k under the linear prior: a ratio growing like 2^k / 6.
  - In rank 3 the separation holds against every sound prior-free learner, not just this one. Each line of the Fano plane is a relaxable circuit-hyperplane (`FOUNDATIONS.md`, T3), so 7 lines must be checked, against at most 4 successes under the linear prior.

*Measured: lifetime successes.*

| Instance | Answer memo | Rules (chaining) | Linear (span) | ν |
|---|---|---|---|---|
| PG(3,2), m = 2 | 102 | 35 | 11 | 11 |
| PG(4,2), m = 2 | 347.5 | 152 | 26 | 26 |
| K7 graphic, m = 2 | 100 | 35 | 15 | 15 |
| PG(3,2), m = 3 | 1,290 | 34 | 11 | 11 |
| PG(5,2), m = 2 | 409 | 337 | 57 | 57 |

- PG(3,2) has 35 lines; PG(4,2) has 155, of which 152 occurred; PG(5,2) has 651, of which 337 occurred in 30,000 requests (one seed); K7 has 35 triangles.
- **Composition at work:** certifications that no single found circuit justified, only their span, numbered 1,954 on PG(3,2) with m = 3, and 498 on PG(4,2).

**L3 (failures are lifted by later successes).** Let a failure at (F, e) be stored. Then e ∉ cl(S) is certified for every S inside the reasoner's *current* closure of F.

*Proof.* The current geometry K is sound, so cl_K(F) ⊆ cl_M(F) and cl_M(S) ⊆ cl_M(cl_K(F)) = cl_M(F), which does not contain e. ∎

**Consequence.** K only grows, so each stored failure certifies more as later successes arrive. A failed computation becomes more useful the more the reasoner learns, without being asked again. This is where failure becomes structure rather than memory.

*Measured.*
- **PG(4,2), linear prior:** lifting raised the certifications obtained from stored failures to 9,153, and cut the failures that needed a check from 9,792 to 4,316.
- **Rules prior:** 7,919 lifted certifications.
- **Together:** total calls fell from 4,783 to 3,540 (linear) and from 4,913 to 4,048 (rules).

**L4 (the reasoner can learn where it is complete: a regional certificate and an exact census of what it is missing).** Let the learned geometry K be sound, meaning the truth M is a quotient of K.

**(a) One rank call certifies a whole region.** If r_K(X) = r_M(X), then K and M agree on every subset of X.

*Proof.* The quotient inequality for Y ⊆ X gives r_K(Y) ≤ r_M(Y) + (r_K(X) − r_M(X)) = r_M(Y), and for ∅ ⊆ Y it gives r_M(Y) ≤ r_K(Y). ∎

**(b) The gap is monotone and permanent.** The gap g(X) = r_K(X) − r_M(X) is non-decreasing in X, by the quotient inequality. Over time it only falls, because K only moves towards M. A certified region therefore stays certified forever.

**(c) The gap counts exactly what is missing.** For linear knowledge states, g(X) = dim(Z ∩ GF(2)^X) − dim(R ∩ GF(2)^X): the number of independent dependencies inside X that the reasoner has not yet found. In particular, g(E) = ν − dim R after one call on E, so the reasoner knows exactly how much structure remains to be found.

**(d) The gap locates what is missing.** Start from any X with g(X) > 0 and delete elements while the gap stays positive. This ends at a set that is exactly the support of an undiscovered dependency, at one call per deletion.

In Angluin's terms, a single membership-type query (a rank) acts here as an equivalence query on a whole region. The quotient structure is what makes that possible.

*Measured: the policy that tests the closure of the current configuration before checking.*
- **No failures needed.** It needed zero failure checks in every binary instance.
- **Fewer calls:**

  | Instance | Lifted exclusions only | With region certificates |
  |---|---|---|
  | PG(4,2) | 3,540 | 945 |
  | K7 | 1,488.5 | 672.5 |
  | PG(3,2), m = 3 | 295 | 113.5 |
  | PG(5,2) (one seed) | 18,923 | 4,171 |

- **Complete geometry reached early:** dim R = ν by request 300 to 500 on PG(3,2), 2,000 on PG(4,2), 1,500 to 2,250 on K7 and 2,250 to 3,000 on the random binary matroid.
- **Zero calls after that,** because the one-call global count certifies every remaining decision.

**L5 (recursion makes answering cheaper, not discovery).** Discoveries happen only at true determinations that the current geometry does not yet certify. Each discovery removes such cases, so the source of new discoveries dries up as the geometry improves.

*Measured (`G6`; calls and requests per discovery, by fifths of the discovery sequence, mean over 2 seeds).*

| Policy | Calls per discovery, first fifth to last fifth | Requests per discovery, first to last |
|---|---|---|
| Linear with region certificates, PG(4,2) | 27.0, 42.8, 27.5, 45.9, 40.4 | 24.2 to 93.5 |
| Linear with region certificates, K7 | 43.3, 26.0, 39.5, 61.8, 53.5 | 44.8 to 205.5 |
| Answer memo, PG(4,2) | 29.2 falling to 3.6 | |

The memo's calls per discovery fall only because its "discoveries" are single answers, which are cheap and worth little.

What compounds is the *value* of each discovery, through span (`FOUNDATIONS.md`, T6), and the *reach* of each stored failure (L3). What does not compound is the evidence a new dependency costs.

**L6 (deliberate experimentation dominates incidental learning in evidence).** Under the same binary prior, the deliberate learner asks n + ρν designed questions and nothing after. Its cost is within a small factor of the lower bound ρν (`FOUNDATIONS.md`, T2).

| Instance | Deliberate | Best self-taught | Ratio | Lower bound ρν |
|---|---|---|---|---|
| PG(3,2) | 56 | 146.5 | 2.6 | 44 |
| PG(3,2), m = 3 | 56 | 113.5 | 2.0 | 44 |
| PG(4,2) | 154 | 945 | 6.1 | 130 |
| K7 | 111 | 672.5 | 6.1 | 90 |
| Random binary, n = 24, ρ = 6 | 132 | 1,143 | 8.7 | 108 |
| PG(5,2) (one seed) | 390 | 4,171 | 10.7 | 342 |

**Why.** Questions that arise along a trajectory are mostly predictable once some structure is known, so each carries much less than a bit. Designed questions carry about a bit each. Learning from one's own computations is correct and convergent, but it is not the cheapest way to learn the same geometry.

**L7 (a wrong prior turns recursion into false confidence; sampled refutation contains it).** Truth PG(2,3) (13 points, rank 3), cache rank 2, reasoner assuming a binary geometry; 3 seeds of 8,000 requests.
- **No checks:** span composition of genuine ternary circuits produced false dependencies. Acquisitions collapsed from 5,558.3 to 85.3, and 5,478.7 answers were wrong.
- **Region certificates do not help:** they are only as sound as the prior, and gave 1,532.7 wrong answers.
- **Spot checks of 2% of its own certified inferences:** the prior was refuted at request 99 on average, after 12.0 wrong answers. The reasoner then continued soundly with chaining, keeping every circuit it had found, for 256.3 calls in all, against 254.0 for a reasoner that was sound from the start. With 10% checks: refuted at request 103, 10.7 wrong answers.

**Interpretation.** An incomplete but sound geometry errs only by asking too often. An unsound one errs silently, and grows more confident with every relation it learns.

**L8 (learned geometry transfers exactly).** PG(4,2): 10,000 requests inside a random 15-point sub-geometry, PG(3,2), then 10,000 over all 31 points (`G4`, 3 seeds).
- **The linear learner** needed 15 new dependencies in the second half, against 26 from a fresh start. The difference, 11, is exactly the sub-geometry's ν.
- **Second-half calls, continuing versus fresh:**

  | Policy | Continuing | Fresh |
  |---|---|---|
  | Linear with region certificates | 543.0 | 825.7 |
  | Linear with lifted exclusions | 2,905.7 | 3,310.7 |
  | Rules | 3,300.0 | 3,805.0 |
  | Answer memo | 3,859.7 | 4,387.3 |

## 3. Answer to the question

**Can learned changes in the geometry progressively reduce the cost of acquiring further knowledge?** It depends on which knowledge.

- **Answers (instance knowledge).** Yes. With checking, acquisitions are optimal from the start (L1), and the verification they need falls to zero as the geometry is learned.
  - Composition, lifting and regional certificates make this happen much faster than memorizing answers.
  - The regional certificate is the closest thing here to a reasoner learning the geometry of its own knowledge. It learns not only dependencies but an exact, permanent map of where its knowledge is complete and how much is missing.
- **Structure itself.** No. The evidence per new dependency does not fall (L5). The process ends after at most ν discoveries. Designed experiments under the same prior are 2 to 11 times cheaper (L6).

**The connection to recursive intellectual advancement** is therefore real but bounded:
- **What recursion buys:** each discovery makes future *answering* cheaper, and makes past failures more useful.
- **What it does not buy:** it does not make future *discovering* cheaper.
- **What it amplifies:** a wrong prior, unless the reasoner keeps testing its own inferences.

## 4. Precedents (none of these ideas is claimed as new)

- **Counterexample-guided abstraction refinement:** [Clarke et al. 2000](https://doi.org/10.1007/10722167_15) (not read in full). Checking on a miss and refining the abstraction when it is wrong is the same loop as L1.
- **Conflict clause learning:** [Marques-Silva and Sakallah 1999](https://doi.org/10.1109/12.769433) (not read in full). Stored exclusions; L3's lifting is close to generalizing a conflict through the current implication structure.
- **Explanation-based learning:** [Mitchell, Keller and Kedar-Cabelli 1986](https://doi.org/10.1023/a:1022691120807) (not read in full). Circuit extraction from a success.
- **Exact learning with queries:** [Angluin 1988](https://doi.org/10.1023/a:1022821128753) (not read in full). L4 is a regional equivalence query obtained from one membership-type query.
- **Learning to reason:** [Khardon and Roth 1997](https://doi.org/10.1145/265910.265918) (not read in full).
- **Equality saturation:** [Tate et al. 2009](https://doi.org/10.1145/1480881.1480915) (not read in full); [Willsey et al. 2021](https://doi.org/10.1145/3434304) (not read in full). Composition of learned rules, as in L2.
- **Matroid quotients:** [Oxley 2011](https://doi.org/10.1093/acprof:oso/9780198566946.001.0001) (not read in full). The inequality behind L4.

**What may be new, as far as we found:**
- the regional certificate and the exact census of missing structure for learned matroid geometries (L4), whose mathematics is a two-line consequence of the quotient definition;
- the measured separations L2, L5 and L6;
- the false-omniscience result L7 with its containment.

## 5. Limits

- **Small binary geometries:** n ≤ 63. Uniform random requests; FIFO only.
- **PG(5,2) was not run to convergence:** one seed of 30,000 requests. The memo and chaining learners were still checking at the end, so their totals there are lower bounds on their lifetime cost.
- **Unit-cost oracle:** each check is one exact rank question. Real reasoners check with noise and at varying cost.
- **One field:** the linear prior is tested over GF(2) only. PG(2,3) appears only as the wrong-prior case.
- **Restricted lower bound:** the lower bound for prior-free learners is proved only in rank 3 (L2). For larger PG it is the measured behavior of chaining, not a theorem about every learner.
- **Self-taught versus deliberate:** the comparison in L6 uses a demand-blind deliberate learner. A demand-driven deliberate learner, learning each element's column on first use, would cost the same or less on long runs (`FOUNDATIONS.md`, F1).

## 6. Files

| File | What it is |
|---|---|
| `geo_learn.py` | The self-taught reasoner: priors, lifting, completeness certificates; the deliberate learner |
| `geo_runs.py` | Run harness |
| `geo_reproduce.py` | Regenerates `results/G1` to `G4` (run time about 15 minutes) |
| `results/G1` | Learning curves, five geometries |
| `results/G2` | PG(5,2) |
| `results/G3` | Wrong prior |
| `results/G4` | Drift and transfer |
| `results/G5` | Calls per request by window |
| `results/G6` | Cost of each successive discovery |
