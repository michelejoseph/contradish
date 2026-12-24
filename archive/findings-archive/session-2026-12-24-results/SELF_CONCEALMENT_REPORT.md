# Self-concealing errors: certifying that a source of correction is worthless, and what preserves discoverability (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Numbers: `self_concealment_regret.csv` (this chat's run record).

## 1. Bottom line

1. **An ordinary error and a self-concealing error differ in one condition.** After a self-concealing error, the law of everything the intelligence will ever observe no longer depends on whether the action was a mistake. Its posterior on that question is frozen forever.
   - This is the structure of a self-confirming equilibrium. Fudenberg and Levine (1993) show that when such an equilibrium recurs, no player ever sees play contradicting his beliefs, even if beliefs about off-path play are wrong.
   - The only new element is that the action that takes play off the path is the elimination of the independent source itself.
2. **Certification is impossible without structural assumptions.** No intelligence can certify, from observations, that an independent source has no future value if its world class admits a dormant dependence. It has to rule that out by assumption.
   - This holds whatever its computation, observation time or representational capacity, because the two worlds generate identical observations up to the moment it matters (Theorem 2).
   - Representational capacity changes only whether the bad world gets prior weight. That turns the decision into the classical quasi-option-value calculation of Arrow and Fisher and of Henry (1974). It never yields a certificate.
3. **Tight bounds.**
   - **All-or-nothing policies (keep fully or eliminate irreversibly).** Worst-case regret is linear in the horizon, with an exact two-point minimax value Delta cT / (Delta + cT) (Theorem 3).
   - **Residual policies.** A policy that never lets independence fall to zero achieves order sqrt(c h T / q). It keeps the source independent on a share eps of rounds and restores it fully on the first warning.
   - Simulation slopes are 1.00 for elimination, 1.00 for always keeping, and 0.499 for the residual policy. At T = 10^6, worst-case regret was 245,723 for elimination, 10,000 for keeping, and 141 for the residual channel.
4. **Necessary and sufficient condition** (Theorem 4). Within a class of worlds, a source's future value can be certified from data before elimination if and only if that value is identifiable from the pre-elimination law of observations. Stationarity of the source's informativeness is one sufficient condition. Dormancy breaks it.
5. **Preserving useful disagreement is not the same as preserving the capacity to disagree.**
   - A policy that keeps a source only while its current disagreement is useful has linear regret in dormant worlds.
   - A policy that preserves the capacity (eps > 0, or reversibility) has square-root regret.
   - The minimax-optimal policy keeps independence beyond what the current representation can justify: on rounds where measured value is zero.
6. **Novelty.** Every part is a recombination of known results:
   - identifiability;
   - Le Cam's two-point method;
   - change detection with sampling cost (an explore-exploit trade-off);
   - quasi-option value;
   - self-confirming equilibrium;
   - traps in reinforcement learning. Cohen and Hutter show that exploration can make traps a certainty for asymptotically optimal agents, and that ergodicity assumptions avoid the problem.

   What may be new is the precise statement that the sqrt(T) versus T separation is a property of keeping the capacity to disagree rather than of keeping disagreement.

## 2. Definitions

**The setting.**
- The intelligence X acts over rounds 1..T and observes a stream O_t.
- An action e at time t0 is **irreversible** if no later policy restores the pre-e observation structure.
- Let W be X's world class (its hypothesis space).
- A world w is **e-mistaken** if, under w, the value of the best continuation after e is lower by Delta > 0 than that of the best continuation without e.

**An error is ordinary** if, for each pair of worlds w0 (e harmless) and w1 (e-mistaken) consistent with the history, the post-e observation laws differ: P_w0(O_{t0+1:T} | h, e) != P_w1(O_{t0+1:T} | h, e). Evidence then accumulates, and a Bayesian learner's posterior on w1 converges.

**An error is self-concealing** if the two post-e laws are equal, so the likelihood ratio is 1 forever after e.

**An error is detectable but irreparable** if the laws differ but e cannot be undone. The learner can then know it was wrong without being able to recover.

**Eliminating independence.** A source Y is independent when X does not choose Y's reports. Assimilation (setting Y's reports to a function of X's own state) is the action e. It is self-concealing exactly when Y was X's only channel to the dimension in which the mistake shows. That was the case in the authority model, where 12.1% of agreements could be exposed only by others acting.

## 3. Results

**Theorem 1 (observationally indistinguishable worlds).** For any T, cost c > 0, harm rate h > 0 and change time tau in (0, T), there are worlds w0 and w1 with these properties:
- they induce the same law on all of X's observations up to tau, under every policy;
- in w0 eliminating Y at time 0 is optimal, with regret 0 against keeping, which costs cT;
- in w1 eliminating Y costs h(T - tau);
- if X has no direct channel to the harm, they induce the same law on X's observations after elimination at every time.

*Construction.* Y observes a hidden dimension b. The quantity X is responsible for depends on b only after tau in w1, and never in w0. Before tau the two worlds are identical, and after elimination X sees nothing of b. ∎

**Theorem 2 (no certification).** Fix any learner, with any computational power, any observation period before elimination, and any hypothesis space. Suppose it issues the certificate "Y has no future value" at some time t <= tau and acts on it. Then the probability that it does so is the same in w0 and in w1. In w1 the certificate is false with probability 1, and the loss is h(T - tau).

So no procedure has a false-certificate rate below the probability that it certifies in w1, which equals its rate in w0. Certifying with confidence 1 - delta requires the world class to exclude w1 with prior mass at least 1 - delta.

*Proof.* The certificate is a function of the observations, whose law is identical in the two worlds. ∎

More intelligence, computation, observation time or representational capacity cannot help. All of them act on the same observations. Representational capacity can put w1 into the hypothesis space and so place prior weight on it. But that changes only the Bayes decision (keep iff pi h (T - tau) > (1 - pi) c T, the quasi-option value condition), never the certifiability.

**Theorem 3 (two-point minimax for all-or-nothing policies).** Over {w0, w1}, with Delta = h(T - tau):
- a deterministic policy has worst-case regret at least min(Delta, cT);
- a randomized policy has worst-case regret at least Delta cT / (Delta + cT), attained by eliminating with probability cT / (Delta + cT).

Both are linear in T when tau is a fixed fraction of T.

*Proof.* Before tau the policy cannot tell the worlds apart, so it eliminates with some probability p whatever the world. Its regret is p Delta in w1 and (1 - p) cT in w0. The maximum of the two is minimised where they are equal. ∎

**Theorem 4 (necessary and sufficient condition for certification).** Let 𝒲 be a class of worlds and V(w) the future value of keeping Y. A procedure that certifies "V = 0" with error at most delta in every world of 𝒲, from pre-elimination data of growing length, exists if and only if two conditions hold:
- (i) V is a function of the pre-elimination observation law on 𝒲 (identifiability);
- (ii) the set {V = 0} can be separated consistently from {V >= Delta} using that law.

*Proof.* Necessity is Theorem 2 applied to any pair in 𝒲 that has the same law but different V. Sufficiency is standard consistent testing. ∎

Corollaries:
- If Y's informativeness is stationary and ergodic, V is estimable and certification is possible. That is the regime of the previous experiment, where the learner did discover the value of independence.
- If 𝒲 contains dormant dependence, certification is impossible.

**Proposition 5 (residual independence restores discoverability).** Two conditions are needed:
- harm accrues at most h per round, rather than as a single catastrophe;
- each independent round after tau carries a warning with probability q > 0.

Under them, keeping Y independent on a share eps of rounds until the first warning, then fully, has worst-case regret at most

    c eps T + h / (eps q) + h,

which is 2 sqrt(c h T / q) + h at eps* = sqrt(h / (q c T)).

Both conditions are necessary for sublinear regret. A one-shot catastrophe at tau gives regret h with probability 1 - eps whatever eps is. With q = 0, w1 cannot be detected.

For the matching order: any policy that samples Y on n rounds in expectation before tau pays about cn in w0. In w1 it suffers expected detection delay of order T / (nq). Balancing gives order sqrt(c h T / q). This is the familiar square-root rate of explore-exploit trade-offs, and I state it at that level of rigour, not as a new theorem.

**Simulation** (c = 0.01, h = 1, q = 0.5; tau uniform on [T/4, 3T/4]; 4,000 runs per row; regret against the informed oracle in each world):

| T | policy | eps | regret_world0 | regret_world1 | worst | two_point_lower_bound | residual_upper_bound |
|---|---|---|---|---|---|---|---|
| 1000 | eliminate |  | 0.0 | 244.3 | 244.3 | 9.8 | 12.2 |
| 1000 | keep |  | 10.0 | 5.0 | 10.0 | 9.8 | 12.2 |
| 1000 | residual | 0.4472 | 4.5 | 3.9 | 4.5 | 9.8 | 12.2 |
| 10000 | eliminate |  | 0.0 | 2458.0 | 2458.0 | 98.0 | 36.4 |
| 10000 | keep |  | 100.0 | 49.8 | 100.0 | 98.0 | 36.4 |
| 10000 | residual | 0.1414 | 14.1 | 13.6 | 14.1 | 98.0 | 36.4 |
| 100000 | eliminate |  | 0.0 | 24406.1 | 24406.1 | 980.4 | 112.8 |
| 100000 | keep |  | 1000.0 | 501.9 | 1000.0 | 980.4 | 112.8 |
| 100000 | residual | 0.0447 | 44.7 | 44.3 | 44.7 | 980.4 | 112.8 |
| 1000000 | eliminate |  | 0.0 | 245723.1 | 245723.1 | 9803.9 | 354.6 |
| 1000000 | keep |  | 10000.0 | 4985.2 | 10000.0 | 9803.9 | 354.6 |
| 1000000 | residual | 0.0141 | 141.4 | 139.9 | 141.4 | 9803.9 | 354.6 |

The worst-case slopes against T are 1.0, 1.0 and 0.499. The two-point bound applies to all-or-nothing policies, and "keep" attains it within 2%. The residual policy is not in that class and beats it by a factor of about 70 at T = 10^6.

## 4. Useful disagreement versus the capacity to disagree

- **Preserving useful disagreement:** keep Y while the measured value of its reports is positive. In stationary worlds this is enough. In dormant worlds it eliminates Y exactly when Y's value cannot yet be seen, and so has linear regret.
- **Preserving the capacity to disagree:** never let Y's independent channel fall to zero (eps > 0), or keep elimination reversible. The cost is an insurance premium of order sqrt(c h T / q), paid on rounds where current evidence says independence is worthless.

The minimax policy therefore preserves independence beyond what the current representation justifies. Within the model, that is the decision-theoretic content of "beyond instrumental justification". It is instrumental after all, but only at the level of the world class: it rests on admitting that the class may contain worlds the data cannot reveal. It is not a demonstration of anything about love.

## 5. What existing theory already establishes

| Area | Established result | Role here |
|---|---|---|
| Quasi-option value (Arrow and Fisher 1974; Henry 1974; Hanemann 1989) | with learning and irreversibility, keep flexibility; ignoring learning biases toward early irreversible action | the Bayesian version of Theorem 3 |
| Value of information (Blackwell; Howard) | information has non-negative value to a Bayesian | assumes the learner's model contains the relevant world, which Theorem 2 removes |
| Unawareness (Heifetz, Meier and Schipper; Karni and Vierø's reverse Bayesianism) | agents can be unaware of states, and how awareness grows | a dormant dimension is unawareness that elimination makes permanent |
| Misspecified learning (Berk 1966; Esponda and Pouzo 2016) | beliefs converge to the best fit within the model | the closed learner of the earlier experiment |
| Self-confirming equilibrium (Fudenberg and Levine 1993) | wrong off-path beliefs persist because they generate no contradicting data | the definition of a self-concealing error |
| Traps and safe exploration (Lattimore and Hutter 2011; Leike 2016; Cohen and Hutter 2020; ergodic exploration) | without recoverability, no agent is both safe and asymptotically optimal | elimination is a trap in observation space |
| Statistics (Le Cam two-point; identifiability; change detection with sampling cost) | lower bounds; the sqrt(T) explore-exploit rate | Theorems 3 to 5 |
| Corrigibility (Soares et al. 2015; Hadfield-Menell et al. 2017) | deference requires uncertainty about the objective | the same structure for uncertainty about the world model |

## 6. Connection to Contradish and CAI

- **Contradish's preservation of independent authority.**
  - An owner's independent authority is a correction channel that the governed system must not compress into its own model.
  - Theorem 2 implies that no verifier inside the system can certify that an owner's authority has become unnecessary when the class of future cases includes ones the verifier cannot represent.
  - Proposition 5 gives the minimal mechanism: the authority must stay live and exercisable, at least sampled and always reversible, even when it currently changes no decision.
  - This matches the earlier finding that 12.1% of distinctions can be exposed only by other parties acting.
- **CAI's compression of diagnostic capacity.** A compression that drops a diagnostic channel because its current mutual information with outcomes is zero is preserving useful disagreement, not capacity. The cost of that choice is linear regret under dormancy, against sqrt(T) for a residual channel. This is a measurable version of the CAI claim that compression can destroy the capacity to diagnose its own failures.

## 7. Limits and negative findings

1. All four results follow from known theory; the contribution is the formulation and the separation.
2. The model has two worlds, binary independence, a bounded harm rate and a known warning probability.
3. Proposition 5's lower bound is argued only to the usual explore-exploit standard.
4. Residual independence does not help against one-shot catastrophes.
5. A source that is independent but never informative costs eps c T forever. The policy cannot learn that this is so, because that is exactly what Theorem 2 forbids.
