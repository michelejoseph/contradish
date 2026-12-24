# What to share: the reversal of collaboration with optimization strength

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The thirteenth note in the series.

Labels:
- **[math]**: elementary argument given
- **[known]**: in the cited literature
- **[measured]**: run here, offline, on a toy model
- **[proposed]**: a hypothesis
- **[rejected]**: a claim this note gives up

## Verdict first

1. **The reversal is real against the right baseline [measured].** The baseline is two lineages that share nothing.
   Sharing evaluation criteria raised formation of concepts neither lineage started with at search 1 (0.56 against
   0.44). It was neutral at search 4 (0.56 against 0.56) and nearly abolished formation at search 512 (0.002 against
   0.58). All arms: 200 runs per cell, standard errors ≤ 0.025.
2. **Its mechanism is identified, and it is known [measured, known].**
   - **The low-budget benefit is hitchhiking.** A change that adds a well-rewarded partner concept can carry a new
     concept with it. With single-slot mutations (no linked changes) the benefit disappeared: −0.01 at search 1 against
     +0.20 with two-slot mutations.
   - **The high-budget loss is purging of nearly neutral variation.** Carrying an unrewarded concept costs 0.79 noise
     units under a lineage's own criteria (nearly neutral), but 2.84 under the shared union, which fills every slot.
     Stronger selection removes it.
   - Population genetics predicts both: hitchhiking ([Maynard Smith and Haigh 1974](https://doi.org/10.1017/s0016672300014634)
     (not read in full)); interference between linked selected sites ([Hill and Robertson 1966](https://doi.org/10.1017/s0016672300010156)
     (not read in full)); the fate of nearly neutral variants set by selection strength against drift
     ([Ohta 1973](https://doi.org/10.1038/246096a0); [Kimura 1962](https://doi.org/10.1093/genetics/47.6.713); both not
     read in full).
3. **Which sharing is complementary and which convergent [measured]** (search 512; no sharing gives 0.58):
   - **Sharing representations** (the partner's solution offered as one more candidate) was complementary: 0.60, with
     convergence no higher than no sharing.
   - **Sharing evaluation criteria** converged the lineages: overlap of their final concepts reached 1.00, and new
     concepts 0.002.
   - **Sharing evidence** (pooled evaluation samples) lowered formation at every budget (0.36). Less noise acts as
     stronger selection.
   - **Sharing achievements** (partner concepts proposed as changes) lowered it at every budget (0.32). The proposals
     crowd out exploration.
   - **Sharing an objective at weight 0.25, or half the partner's criteria,** gave the same reversal, milder: 0.16 and
     0.08.
4. **Sharing achievements while keeping evaluation independent scales far better than sharing both:** 0.38 against
   0.000 at search 512. It is still worse than sharing nothing, because proposed achievements crowd out exploration.
5. **The reversal survived every variation tested:** asymmetric search, asymmetric starts, heterogeneous search
   strategies, and independent or common outside environments. Its size followed one quantity: how much of the
   representation the union of criteria fills.
6. **A mechanism validated on weaker intelligences can become harmful only because they become stronger [measured].**
   Criteria sharing helped at search 1 and destroyed formation at search 512. Its capability score, accuracy across all
   concepts, improved at every budget (0.714 against 0.677 at search 512). Validation on capability, or on weak
   systems, would have passed it.
7. **Novelty [rejected].** Existing models predict the reversal: the two genetics results above, plus network
   structure and exploration in collective problem solving (section 5).

## 1. Six things that can be shared

| Shared | Implementation in the model | Effect on new concepts as search grows | Final overlap of the two lineages (search 512) |
|---|---|---|---|
| nothing | two lineages in parallel | 0.44 → 0.58 | 0.34 |
| evidence | evaluation samples pooled (noise halved) | 0.27 → 0.36, below no sharing throughout | 0.18 |
| achievements | partner's concepts used for half of proposed changes | 0.22 → 0.32, below no sharing throughout | 0.78 |
| representations | partner's current solution added as a candidate | 0.36 → 0.60, above no sharing in mid range (0.73 at S = 16) | 0.33 |
| evaluation criteria | partner's criteria added with equal weight | 0.56 → 0.002 | 1.00 |
| criteria, half | half of partner's criteria added | 0.50 → 0.08 | 0.96 |
| objective | partner's criteria added at weight 0.25 | 0.40 → 0.16 | 0.89 |
| search strategy | partner uses fresh restarts instead of local change | not shared: 1.00 → 0.80; with shared criteria: 1.00 → 0.38 | 0.43; 0.78 |

**Reading:**
- **Sharing what has already passed the partner's evaluation is complementary.** The partner's solution enters only
  if it scores better under the receiver's own criteria, so the receiver's judgment stays its own.
- **Sharing what determines evaluation is convergent:** criteria, objectives, and to a lesser extent evidence.
- **Sharing what shapes the receiver's own proposals crowds out exploration.** Achievements offered as changes do this
  even when evaluation stays independent.
- **Capability rose under every form of criteria sharing.** Final accuracy across all eight concepts reached 0.714,
  the highest of any arm. Convergence produced better scores on the measured metric while abolishing discovery.

## 2. When the marginal effect of collaboration changes sign

**Decomposition [math].** The effect of sharing criteria on forming a new concept has two terms:
- **Linked gain (+).** Under shared criteria, changes that add a partner concept are strongly rewarded. Some carry a
  new concept in an adjacent slot.
  - When few candidates are compared, the first rewarded change wins, hitchhiker included.
  - The gain falls with search, because among many rewarded changes the best one usually lacks the costly
    passenger.
- **Purging loss (−).** Holding an unrewarded concept costs Δ, against evaluation noise σ.
  - Under own criteria, Δ/σ = 0.79: the slot is nearly neutral, and drift preserves it.
  - Under the shared union, Δ/σ = 2.84, because the union fills all capacity and the slot given up was the only copy
    of a rewarded concept.
  - For best-of-S selection with Gaussian noise, the winning margin grows like σ·√(2 ln S) (extreme-value theory,
    [Gumbel 1958](https://doi.org/10.7312/gumb92958) (not read in full)). So the chance that a candidate paying Δ
    still wins falls roughly like exp(−(Δ/σ)·√(2 ln S)).
  - The loss therefore grows with S much faster under shared criteria.

**Sign change.** The effect changes sign where the falling linked gain meets the rising purge loss.
- Conditions for a positive low-budget effect:
  1. changes are linked (several altered at once);
  2. selection is weak enough that a rewarded change wins without being refined;
  3. Δ/σ under shared criteria is not so large that even one comparison purges it.
- Conditions for a negative effect at high budget:
  1. the shared criteria fill the capacity (Δ jumps);
  2. selection is strong (√(2 ln S) large).
- In this world the sign changed between search 2 and 4.

**Measured checks of the decomposition:**
- **Remove linkage:** the positive term vanished (−0.01 at search 1) and the effect was negative throughout.
- **Asymmetric start** (union of five criteria, leaving a slot free): the loss was much smaller (0.27 at search 512
  against 0.002).
- **Partial criteria or a lower objective weight:** smaller Δ and a smaller loss (0.08 and 0.16).

## 3. Robustness of the reversal

**Concept formation, shared criteria against no sharing:**

| Variation | Search 1 | Search 8 | Search 64 | Search 512 |
|---|---|---|---|---|
| symmetric (reference) | 0.56 / 0.44 | 0.46 / 0.64 | 0.13 / 0.63 | 0.002 / 0.58 |
| partner searches 8× harder | 0.52 / 0.56 | 0.31 / 0.66 | 0.09 / 0.63 | 0 / 0.55 |
| partner starts with 2 concepts | 0.57 / n.a. | 0.52 / n.a. | 0.34 / n.a. | 0.27 / n.a. |
| partner uses fresh restarts | 1.00 / 1.00 | 0.96 / 0.96 | 0.73 / 0.92 | 0.38 / 0.80 |
| own outside probes each (f = 0.1) | 0.63 / 0.48 | 0.54 / 0.70 | 0.28 / 0.82 | 0.02 / 0.80 |
| common outside probes (f = 0.1) | 0.56 / n.a. | 0.51 / n.a. | 0.27 / n.a. | 0.04 / n.a. |

**Reading:**
- The reversal held everywhere.
- Asymmetry in search strength made it worse. The stronger partner's criteria spread faster.
- Heterogeneous search delayed it but did not prevent it.
- **Independent outside environments did not protect lineages that shared criteria** (0.02). They protected lineages
  that did not (0.80). Outside evidence helps only where it can change what each lineage values separately.

## 4. Scaling: share achievements, keep evaluation independent

| Search | 1 | 8 | 64 | 512 |
|---|---|---|---|---|
| no sharing | 0.44 | 0.64 | 0.63 | 0.58 |
| achievements + representations, evaluation independent | 0.16 | 0.34 | 0.37 | 0.38 |
| achievements + criteria | 0.35 | 0.29 | 0.04 | 0.000 |
| representations only | 0.36 | 0.61 | 0.67 | 0.60 |

**Answer:**
- Keeping evaluation independent turned a collapse into a flat curve.
- But sharing achievements as proposals cost discovery at every budget.
- The best scaling came from sharing finished representations only, judged by each lineage's own criteria. It was
  flat or rising with search and never below no sharing by more than 0.08.

## 5. Prior art and the novelty check

| Finding | Precedent |
|---|---|
| Efficient communication speeds early gains and ends exploration | [Lazer and Friedman 2007](https://doi.org/10.2189/asqu.52.4.667); [Zollman 2007](https://doi.org/10.1086/525605), [2009](https://doi.org/10.1007/s10670-009-9194-6); [Fang 2009](https://doi.org/10.1287/orsc.1090.0468) (semi-isolated subgroups); [March 1991](https://doi.org/10.1287/orsc.2.1.71); all not read in full |
| The effect of connectivity depends on the agents' learning strategy and the task | [Barkoczi and Galesic 2016](https://doi.org/10.1038/ncomms13109); [Mason 2008](https://doi.org/10.1037/a0012798); [Shore 2015](https://doi.org/10.1287/orsc.2015.0980); all not read in full |
| Partial connectivity increases cumulative culture | [Derex and Boyd 2016](https://doi.org/10.1073/pnas.1518798113) (not read in full) |
| Social influence reduces the diversity that makes crowds accurate, though it can also improve them | [Lorenz 2011](https://doi.org/10.1073/pnas.1008636108); [Becker 2017](https://doi.org/10.1073/pnas.1615978114); both not read in full |
| Diversity of problem solvers and division of cognitive labour | [Hong and Page 2004](https://doi.org/10.1073/pnas.0403723101); [Weisberg and Muldoon 2009](https://doi.org/10.1086/644786); [Kitcher 1990](https://doi.org/10.2307/2026796); all not read in full |
| Consensus dynamics | [DeGroot 1974](https://doi.org/10.1080/01621459.1974.10480137); [Hegselmann and Krause 2002](https://openalex.org/W2113096089); both not read in full |
| Copying versus innovating | [Rendell 2010](https://doi.org/10.1126/science.1184719) (not read in full) |
| Island models: migration rate trades convergence against diversity | [Whitley 1999](https://openalex.org/W133371706); [Cantú-Paz 2000](https://openalex.org/W2134954564); both not read in full |
| Coevolution and shared fitness | [Hillis 1990](https://doi.org/10.1016/0167-2789(90)90076-2); [Lehman and Stanley 2010](https://doi.org/10.1162/evco_a_00025); both not read in full |
| Large teams develop, small teams disrupt | [Wu 2019](https://doi.org/10.1038/s41586-019-0941-9) (not read in full) |
| Hitchhiking, linked selection, nearly neutral fate, recombination | Maynard Smith and Haigh 1974; Hill and Robertson 1966; Ohta 1973; Kimura 1962; [Felsenstein 1974](https://doi.org/10.1093/genetics/78.2.737); [Gillespie 2000](https://doi.org/10.1093/genetics/155.2.909); all not read in full |

**Do existing models already predict the reversal? Yes.**
- **Lazer and Friedman, and Zollman:** densely connected groups do better in the short run and worse in the long run.
  Our search budget plays the role of their time horizon and learning speed.
- **Barkoczi and Galesic:** the sign of the network effect depends on the learning strategy. Here it depends on
  mutation linkage.
- **Genetics:** the mechanism in both directions.

The one framing that may not appear in that literature is the decomposition by *what* is shared (evidence,
achievements, representations, criteria, objectives, strategies). Most network models share solutions or beliefs, not
criteria. That is a difference of framing. Each mechanism is known, and I make no novelty claim.

## 6. What this changes

- **Collaboration between strong systems.** Share finished, independently judged work. Keep evaluation criteria and
  objectives separate. Do not let a partner's criteria fill your evaluative capacity. In the model this was the only
  sharing that held its value as search grew.
- **Validation.** A collaboration mechanism must be validated at the optimization strength it will run at, and on
  discovery as well as capability. In the model, criteria sharing passed both tests at low strength and failed
  catastrophically at high strength while its capability score kept rising.
- **The previous note.** It found that criteria are what must be preserved. This one finds that sharing them is what
  destroys their diversity. The two together say that evaluation independence is the thing to protect, more than
  information or achievements.
- **Contradish.** Shared registers of signed acts are sharing of evidence and achievements. A shared, binding
  constitution across institutions is sharing of criteria. This is a design consideration for counsel: in the model,
  the second was the convergent one.
- **CAI.** Sharing criteria changes no information. It changes what is computationally reachable under selection.
  This is another case of an accessibility transformation that CAI's information framing does not cover.

## Negative results, kept

1. The reversal is predicted by existing models; no novelty claim.
2. Sharing evidence and sharing achievements lowered discovery at every budget.
3. Keeping evaluation independent did not make achievement sharing better than no sharing.
4. Independent outside environments did not rescue lineages that shared criteria.
5. The extreme-value sign-change condition is a rough derivation, checked by the linkage and partial-sharing
   experiments, not fitted.
6. The first run of this experiment used non-reproducible seeds and was stopped. The reported run uses fixed seeds.

Sources (not web results):
- Measured: Claude Science runs in the cloud workspace:
  - `run_mbgazpfrp1s0k6pb221zq84v41`, writing `what_to_share.json`;
  - `run_7yhyrwraz24svr5ya56kadwq7e`, writing `hitchhiking_test.json`.
- Notes 9 to 11.

Coverage:
- All papers are marked "not read in full"; claims come from abstracts and standard summaries.
- DOIs were matched through OpenAlex. Hegselmann and Krause, Whitley, and Cantú-Paz have no DOI and link to OpenAlex.
- Falconer and Mackay's textbook and Wright 1932 did not match and are not cited.
