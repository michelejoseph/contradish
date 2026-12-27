# Can an intelligence understand humanity better while becoming less accessible to particular people?

Research note, 2026-12-24; written as a confidential working note and published openly 2026-12-26.

- Code: `ri_experiments.py` (numpy only, offline, no model calls).
- Proofs: `PROOFS.md`.
- Tables: `results/`.

## Answer

Yes. It happens without any discriminatory objective, through four mechanisms that compound. Only the first is scarcity in the ordinary sense.

1. **Compression under an aggregate objective (T1, T2).**
   - Below a group's threshold, more capacity improves aggregate understanding while the group's distinctive features get no representation at all. Its misunderstanding relative to everyone else grows without bound.
   - Above every threshold, relative misunderstanding does not close. Each group's distinctive features are resolved worse in exact proportion to the inverse of its population share. Equivalently, it gets ½ log2(w_h/w_g) fewer bits per feature at every capacity.
   - For individuals this means a person's particular features are resolved N times worse than what they share with the other N−1, at any capacity. The ratio is invariant to capability. Only the objective's weights change it.
2. **Recognition crowding (T4).** An intelligence that directs attention by its own recognized error never looks where its representation shows no error, for as long as any recognized error remains anywhere. Capability that adds recognizable structure prolongs this. In simulation, as capacity rose from 16 to 48:
   - self-evaluated aggregate error fell from 2.97 to 0.048;
   - true aggregate error fell from 3.69 to 0.77;
   - the unrecognized group's error stayed at 8.0 to 7.2 out of 8.

   It became better at every problem it recognized and no better at recognizing others.
3. **Irreversibility (T6).** Two intelligences with identical aggregate accuracy and identical per-group accuracy in every round had mean irreversible losses of 10.5 and 21.3. They differed in all 200 instances. Accuracy metrics cannot see this.
4. **Recourse that shares the intelligence's evidence (T5).** An independently controlled appeal channel whose proof runs through the intelligence's representation left the minority loss rate at 0.94, the same as no recourse. Recourse with independent evidence cut it to 0.002–0.056 and also ended the loop, because accepted appeals became data. Once latency exceeded the longest deadline, it was useless again (0.94). Independence of possession is not independence of proof.

## What the evidence did not support

- **"Increasing capability amplifies disparity" is half right.** Relative disparity rises with capacity only below the exclusion threshold. Above it, relative disparity freezes at the inverse-population constant while absolute misunderstanding goes to zero. So capability amplifies, then freezes; it never eliminates. Whether that counts as amplification depends on whether absolute or relative inaccessibility is the harm.
- **More attention budget did not help an efficiency-driven policy at all.** Under cheapest-first attention, the minority was never discovered at any capacity (k = 12 to 20) or budget (B = 20 or 80). Its loss rate stayed at 0.941.
- **Uncertainty sampling is not uniformly blind.** From a cold start, or once every known feature is represented, its ties break at random and it discovers the minority quickly: round 0 to 2.5 in R4, and 10 of 10 seeds at k = 60 in R4b. The blindness needs recognized residual to remain. This is a real boundary condition, not a footnote.
- **Fair representation costs aggregate quality, but modestly at small scale.** The minimax-over-aggregate rate ratio at T = 3 was 1.18 to 1.24 for two groups and 4.61 for 100 Zipf groups. The price grows with the number of distinct ways of being, not with population.

## Scarcity versus manufactured inequality

| Component | Status | Where shown |
|---|---|---|
| Rate below Σ_g R_g(T) (T3) | Scarcity: no code can give every group distortion ≤ T | R3 |
| Aggregate weights placing groups below threshold when a minimax code at the same rate exists | Manufactured by the objective | R3 |
| Recognized residual crowding out discovery | Manufactured by the acquisition rule; removed by a 10% audit budget chosen outside the model (discovered in 9 of 10 seeds, median round 7) | R4b |
| Choosing whom to correct, at fixed accuracy, without regard to deadlines | Manufactured by the ordering (losses 10.5 vs 21.3) | R6 |
| Recourse whose proof factors through φ | Manufactured by the verification design | R5 |
| Recourse latency above deadlines | Scarcity of time, unless latency is a design choice | R5 |

## Prior art: what is already known

Papers were found through OpenAlex and their DOIs were checked with Crossref. Only Samadi et al. was read beyond the abstract, and that was through an automated summary of its full text.

- **Rational inattention** ([Sims 2003](https://doi.org/10.1016/S0304-3932(03)00029-1), [Matějka and McKay 2015](https://doi.org/10.1257/aer.20130047), [Caplin, Dean and Leahy 2018](https://doi.org/10.1093/restud/rdy037), all not read in full). Attention follows a water-filling rule over stakes, and T1 and T2 are this rule applied with population weights as the stakes.
- **Attention discrimination** ([Bartoš et al. 2016](https://doi.org/10.1257/aer.20140571), not read in full) is the closest empirical precedent: decision makers acquire less information about groups with lower prior expected value.
- **Fair PCA** ([Samadi et al. 2018](https://arxiv.org/abs/1811.00103)) shows that PCA can reconstruct one group worse even at equal sampling, and that fairness costs at most one extra dimension for two groups. According to that summary, it gives no threshold result and no analysis of group weight or of disparity as dimension grows. T1 and T2 extend this setting, under the Gaussian rate-distortion version of the objective.
- **Representation disparity under repeated loss minimization** ([Hashimoto et al. 2018](https://arxiv.org/abs/1806.08010), not read in full) and group retention ([Zhang et al. 2019](https://arxiv.org/abs/1905.00569), not read in full) are dynamic precedents. In those models the minority leaves. Here it is never seen.
- **Selective labels** ([Lakkaraju et al. 2017](https://doi.org/10.1145/3097983.3098066); [Coston et al. 2021](https://arxiv.org/abs/2101.00352); both not read in full). T4 is a selective-labels problem in which what is unlabelled is a feature, not an outcome.
- **Active learning sampling bias.** [Dasgupta and Hsu 2008](https://doi.org/10.1145/1390156.1390183) and [Dasgupta 2011](https://doi.org/10.1016/j.tcs.2010.12.054) (not read in full) show that uncertainty-based active learning can miss whole regions of the input space. T4 is a version of this. I believe the specific condition, that blindness lasts exactly while recognized residual remains, so that growing recognized structure prolongs it, is a sharper statement, but I have not verified that it is absent from that literature.
- **Monoculture and outcome homogenization** ([Kleinberg and Raghavan 2021](https://doi.org/10.1073/pnas.2018340118); [Bommasani et al. 2022](https://doi.org/10.52202/068431-0265); not read in full). These papers show that systems sharing components fail the same people. T5 is the verification-side version: a reviewer sharing the representation cannot see the same people's errors.
- **Minimax group fairness** ([Diana et al. 2021](https://doi.org/10.1145/3461702.3462523); [Martinez et al. 2020](https://arxiv.org/abs/2011.01821); not read in full) studies the objective T3 prices. **Compression harms rare classes** ([Hooker et al. 2019](https://arxiv.org/abs/1911.05248), [2020](https://arxiv.org/abs/2010.03058); not read in full) is the empirical counterpart of T1.
- **Recourse over time and contestability** ([Fonseca et al. 2023](https://doi.org/10.1145/3617694.3623251); [De Toni et al. 2025](https://doi.org/10.1145/3715275.3732008); [Lyons et al. 2021](https://doi.org/10.1145/3449180); not read in full). Recourse can be invalidated by time; T5's latency condition is close to this.
- **Scheduling and identical-accuracy, different-loss results** (T6): the exchange argument is classical (Jackson 1955; [Moore 1968](https://doi.org/10.1287/mnsc.15.1.102)).

## Candidates for something new (absence not verified)

1. **The inverse-population law as a capability invariant (T2).** Under any population-weighted quadratic objective, the relative resolution of a group's distinctive features is w_g/w_h at every capacity above threshold: a fixed bit deficit of ½ log2(w_h/w_g) per feature. For individuals, particularity is resolved N times worse than commonality. This is an elementary consequence of reverse water-filling. I have not found it stated as a statement about who becomes inaccessible as capability grows. It is the strongest candidate here.
2. **Recognition crowding with its exact boundary (T4).** Discovery happens only when recognized problems run out, or through a channel independent of φ. Capability that refines recognized structure therefore postpones recognizing anything else.
3. **The proof-independence lemma for recourse (T5)**, together with the two-part condition: evidence must not factor through φ, and latency must be below the deadline. It also shows recourse acting as the only data channel that breaks the loop.
4. **The rate lower bound T3.** It scales with the number of distinct groups, independently of their size, so preventing representational inequality has a cost linear in human diversity, while aggregate quality has a cost that grows only logarithmically in the smallest share.

Rediscovery, not discovery: T1 (rational inattention and reverse water-filling), T6 (the exchange argument), and the basic phenomenon of feedback disparity (Hashimoto, Ensign, selective labels).

## The deeper questions

**Can intelligence become more capable of understanding humanity while becoming more inaccessible to particular people?** Yes, in two distinct senses.

- Relative inaccessibility of a person's particularity is fixed at the population ratio by the objective. It is invariant to capability.
- Recognition crowding makes some people absolutely invisible for as long as the system has recognized work left. More capability typically means more recognized work.

**What must remain invariant when the machinery changes?** These results suggest three things, each a property that self-evaluation in the system's own representation cannot certify:

- (a) a per-group error measured in a basis the intelligence did not choose, and that measurement's channel;
- (b) a ledger of whose deadlines passed while they were misunderstood;
- (c) recourse whose evidence does not factor through the current representation, with latency below the deadlines it protects.

The R4 eviction result shows why: capacity reallocation dropped known minority features (k = 12, minority error stayed at 8 even after they were discovered). A self-check that ignores what it no longer keeps cannot see this.

## Limitations

- Synthetic Gaussian models; no real deployed system or dataset.
- Discovery requires a fixed 5 observations.
- Costs are fixed per group.
- Ten seeds per cell in R4, R4b and R5, with no confidence intervals reported for those tables.
- The R6 orderings are extreme cases, not a distribution over realistic policies.
- The literature search was broad, but the papers were not read in full except as noted.
