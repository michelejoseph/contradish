# Falsification pilot: can a learner invent variables its vocabulary lacks, and is the way it does so new?

Written before any run, 27 December 2026. This is a cheap pilot, not a confirmatory study: it is not registered on OSF. If the direction survives, the confirmatory study will be registered on OSF first.

## The distinction

- **Learning within a hypothesis space:** choosing among hypotheses expressible in a fixed vocabulary. The first study's learners did this, since every feature was a parity of input bits.
- **Reconstructing the hypothesis space:** creating a variable the vocabulary cannot express compactly, without being told its form.

## Worlds

12 inputs, each taking one of three values (0, 1, 2). Ternary inputs mean bit-parity vocabularies do not apply.

**Arm L (local mechanisms).** Four hidden variables on disjoint input groups. Of the four types, only equality can be written compactly in the fixed grammar below.

| Variable | Definition | Values |
|---|---|---|
| m0 | (x_a + x_b) mod 3 | 3 |
| m1 | max(x_c, x_d) | 3 |
| m2 | [x_e = x_f] | 2 |
| m3 | [at least two of x_g, x_h, x_i equal 2] | 2 |

- Each task's label is a random balanced table over two hidden variables.
- **Curriculum:** 10 tasks using m0–m2.
- **Test set R:** 5 new tasks on m0–m2.
- **Test set H:** 5 tasks that each use m3. Its *type* never appears in training.

**Arm G (a global mechanism).** One hidden variable: the number of 2s among a set S of 8 inputs. It cannot be split into small local groups. Labels are random balanced functions of that count. The arm has 5 curriculum tasks and 5 test tasks, all on the same S.

**Seeds:** 0–9. **Outcome:** labels (samples and queries alike) until held-out accuracy reaches 90% on 2,000 random inputs. The cap is 20,000 labels per task.

## Learners

Each learner is a small, faithful version of a standard method, not a full published system.

| Learner | Stands for | What it does |
|---|---|---|
| SYN0 | program synthesis, fixed vocabulary | Greedy DNF over literals x_i = c and x_i ≠ c (terms of up to 3 literals, up to 12 terms), from random samples. |
| SYN+ | program synthesis given the true vocabulary (reference, not a competitor) | Typed primitives mod3sum, max, eq and count-of-2s≥2 over every pair or triple of inputs, plus a library carried across tasks. |
| MB | causal discovery and Bayesian structure learning | The smallest input set of which the label is a function (a Markov boundary, which is also the MAP parent set under a uniform structure prior), then a lookup table over it, from random samples. |
| ACT | active experimental design | Find the relevant inputs by intervention, then query every configuration of them. |
| DEC | classical functional decomposition from queries (Ashenhurst–Curtis column multiplicity) | Relevant inputs by intervention, then pairs of inputs are compressed into new variables by the equivalence classes of their effect on the label. |
| CAND | the candidate | DEC plus SYM, plus a library of invented variables reused across tasks, plus detection by contradiction. SYM is swap-invariance tests that, when they pass, invent the orbit variable (the counts of each value). |

## Kill criteria (fixed now)

The direction ("a fundamentally different mechanism by which a learner recognizes and overcomes the limits of its own vocabulary") is **rejected** if either of the following holds.

1. **The advantage is explained by established methods.** In each arm, the best established method or plain composition of established methods comes within 1.1× of CAND's median labels on test set H.
   - Arm L: the comparison is DEC with a library, which is DreamCoder-style reuse.
   - Arm G: the comparison is DEC, and the known theory of learning symmetric functions from queries.
2. **No component is new.** Each component of CAND that delivers a measured advantage has a named precedent:
   - Nerode equivalence, or Angluin's L*;
   - Ashenhurst–Curtis decomposition;
   - symmetry reduction, or learning symmetric functions;
   - library learning.

The direction **survives** only if some component without precedent delivers at least a 1.5× label advantage over every established method or composition, in a world where SYN0, MB and ACT all fail or cost more than 10 times as much.

## Predictions made before running

- SYN0 fails on m0, m1 and m3, and on arm G.
- SYN+ is cheap when given the right vocabulary, and fails in arm G, where count-of-8 is not in its vocabulary.
- MB and ACT succeed in arm L at high cost (3^4 = 81 cells or more). In arm G they cost thousands of labels (3^8 = 6,561 configurations).
- DEC costs roughly as much as CAND in arm L once reuse is added. In arm G, one-level DEC is cheaper than ACT but dearer than SYM.
- **Expected verdict:** rejected by criterion 2. Every component of CAND is an established construction. If the "variables" a learner can discover from interaction are classes of interventional equivalence (Nerode classes, causal states), then a genuinely new mechanism would have to differ in which experiments it runs or what it costs, not in what it can discover.
