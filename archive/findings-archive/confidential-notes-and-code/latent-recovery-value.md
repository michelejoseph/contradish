# Latent recovery value: can intelligence see it before the failure that reveals it?

Confidential. Local only. No paid calls; tier 1 untouched. All simulations ran in the cloud workspace, not on Michele's Mac.

Labels: **[F]** formal (derived here, or standard); **[S]** shown in simulation only; **[H]** hypothesized, not tested.

Two new worlds, deliberately unlike permutation search:

- **Causal-shift world (E1).** 20 random linear structural causal models, each with 14 observed variables, 3 hidden confounders and a target. 45 predictors per world come from three families (linear, quadratic, nearest-neighbour), each using a random subset of variables. The history holds 40 single-variable mean shifts on half the variables. The unseen future holds 60 regime changes, each altering 3 to 5 mechanisms (means, noise, or coefficients), hidden confounders included. A predictor fails when its error more than 1.5× its normal error. Only half the causal graph is visible, and the hidden nodes are invisible.
- **Institutional world (E2).** 40 worlds, each with 40 foundations. Every foundation has an implementation family, an authority chain (root, office, unit), 2 family-specific and 2 shared components (shared ones chosen by popularity), and 1 or 2 foundational assumptions. 60% of component links and only part of each authority chain are observed, and 40% of components are silent in normal operation. Failures are component compromises, revisions of assumptions, and revocations at unit, office or root level, with high-impact kinds made rarer. The history has 150 events; the future 150 more, plus a stress set of every high-impact failure type never seen in the history.

## 0. Answer to the central question

Partly. Compressing redundancy without compressing resilience to unanticipated change worked, as measured by recovery on held-out failures, when compression kept diversity in *how components fail* rather than in *what they do*. But no observable measure was reliable across both worlds, and the measure that worked best in one world was the worst in the other. Three results carry the answer:

1. **Redundancy that is visible in normal operation is close to useless as a guide [S].** In E1, 79% of pairs with a different form *and* no shared input variables still failed together on at least 30% of unseen shocks (1,821 of 2,316 pairs). Deduplicating by function kept 0.682 of unseen coverage when compressing 15 predictors to 4; deduplicating by failure history kept 0.847.
2. **What predicts recovery depends on whether the unseen failures resemble the seen ones [S].** In E1 (unseen shocks partly of the kinds already seen), joint failure in the history was the best predictor of joint failure in the future, with within-world Spearman 0.62. It beat even true dependency overlap (0.37). In E2 (unseen failures of new kinds) the same history measure was the worst (0.06), and implementation form was the best (0.20). There form carried information only because I built families to share assumptions and private components.
3. **Selection on what can be seen did worse than random against the unseen [S].** On E2's stress set of new high-impact failures, three foundations chosen at random survived 0.956 of them. Choosing the most efficient three gave 0.896, the history-robust three 0.906, and 12 incumbents of one family under one root 0.884.

## 1. Redundancy under operation versus under failure (Q1)

**[F].** Two foundations are redundant *under operation* if they give interchangeable results on the current inputs. They are redundant *under a failure class Φ* if, for every φ in Φ, one survives whenever the other does. The two coincide only when Φ is the class of failures that operation itself already exposes. The Eckhardt–Lee model is the canonical demonstration: independently developed versions fail together because some inputs are hard for everyone ([Eckhardt and Lee 1985](https://doi.org/10.1109/tse.1985.231895)).

**[S].** In E1, 52 of 1,577 same-family pairs whose normal-operation errors were correlated above 0.7 still failed jointly on no more than 5% of unseen shocks: functionally redundant, yet independent under failure. In E2, 7,724 of 9,980 same-family pairs never failed together on unseen events, while 6 of 21,220 different-family pairs failed together on at least 20% of them.

## 2. Can the value of an independent representation be estimated without enumerating failures? (Q2)

**Impossibility [F].** If a shared dependency has no effect on anything that can be observed (no operational signal, never failed in the history, absent from the recorded structure), then there are two worlds, with and without the dependency, that produce identical observations. Any estimator gives the same answer in both, so in one of them it is wrong by at least half the difference in recovery value. Recovery value is therefore not identifiable from observation alone. It can be bounded only by assumptions about what is hidden, or certified by construction: by building the alternatives on verified disjoint grounds.

**What can be estimated [F, S].** The *total* probability that the next failure is of a kind never seen before can be estimated without listing the kinds: the Good–Turing missing-mass estimate is the share of history events whose kind occurred exactly once. In E2 it gave 0.124 against a true unseen mass of 0.122 (per-world absolute error 0.032), and 12.4% of the next 150 events were of unseen kinds. It says how much insurance is warranted, not which foundation provides it. Unseen-kind events hit 3.05 foundations each on average, seen-kind events 0.65.

**Operational evidence says little [S].** In E2 the correlation of normal-operation errors between the dominant foundation and an alternative was essentially unrelated to how often the alternative survives what kills the dominant (Spearman 0.069).

## 3. Compression that keeps recovery diversity (Q3)

E1, compressing the 15 most accurate predictors to 4 (unseen coverage; the full 15 kept 0.943):

| compress by | unseen coverage |
|---|---|
| accuracy | 0.638 |
| deduplicating near-identical behaviour | 0.682 |
| form and variable diversity | 0.826 |
| greedy coverage of past failures (submodular set cover) | 0.847 |

Compressing by *failure* coverage rather than by *function* kept most of the resilience. The greedy set-cover method is the standard approximation for submodular coverage; nothing about it is new. In E2 every method kept at least 0.996 of the sampled future, because sampled failures were narrow. The test that discriminates is the stress set (section 6).

## 4. Which kind of diversity predicts recovery under unseen failure? (Q4)

Within-world Spearman correlation between a pairwise diversity measure and *not* failing together on unseen failures:

| measure | E1 causal shifts | E2 institutions |
|---|---|---|
| implementation form | 0.097 | 0.198 |
| variable or component overlap (observed) | 0.271 | 0.110 |
| decorrelation of normal-operation errors (functional) | 0.199 (0.517 on excess joint failure) | 0.129 |
| independence of control (observed chain) | n/a | 0.184 |
| failure correlation in the history | 0.311 (0.488 on excess) | n/a |
| joint failure in the history | 0.619 | 0.056 |
| true dependency overlap (not observable) | 0.370 | 0.207 |
| true control overlap (not observable) | n/a | 0.174 |

No measure was good in both worlds. History predicts the future when the future shares kinds with the past. When it does not, history is nearly blind, and true dependency overlap is only modestly predictive, because failures are often specific to one component or authority. Control independence was competitive in E2 with only part of the authority chain observed. That fits the institutional intuition that a common root is a common failure point. Its ρ of 0.18 is still weak.

## 5. Counterexamples (Q5)

Built into, and found in, both worlds:
- **Structurally different, shared vulnerability.** In E1, predictors of different families with no shared variables commonly read variables that are children of the same hidden confounder. A regime change on that confounder breaks both (1,821 of 2,316 such pairs failed together on ≥30% of unseen shocks). In E2, different families draw on the same popular shared component, or sit under the same root.
- **Structurally similar, independent recovery.** In E1, 52 same-family pairs with highly correlated normal errors were nearly never broken together. In E2, 77% of same-family pairs never failed together on unseen events, because their units, components and offices differed.

## 6. A minimal portfolio against a large homogeneous one (Q6)

E2, survival of the stress set (every unseen failure type hitting 5 or more foundations; 17.5 types per world on average, root revocations hitting 20.2 foundations each):

| portfolio | survives |
|---|---|
| 12 incumbents (same family, same root) | 0.884 |
| 12 most efficient | 0.944 |
| 2 of different form | 0.931 |
| 3 of different form | 0.978 |
| 3, combined observable diversity | 0.961 |
| 3 most efficient | 0.896 |
| 3 robust on history | 0.906 |
| 3 random | 0.956 |
| 3 chosen knowing the unseen failures | 1.000 |

A minimal diverse portfolio of 2 or 3 beat 12 homogeneous foundations. Random choice beat optimization on efficiency or on history. This is the beta-factor point in fault tolerance: common-cause failure puts a floor under the benefit of adding identical channels. It is also robust optimization's warning that optimizing against an uncertainty set defined by the past is no protection against what the set leaves out.

In E1 the result was different. Two predictors chosen to cover the history survived 0.807 of unseen shocks, against 0.517 for the two most accurate. But the 15 most accurate survived 0.943 and the 15 most accurate of one family 0.925: a large portfolio there was not truly homogeneous, because its members still used different variables.

## 7. Can keeping alternatives pay through ordinary work? (Q7)

- **Ensembles in E1 [S].** Averaging the three most accurate predictors barely beat the best single one (normalised error 0.123 against 0.125, better in 65% of worlds). Averaging three *diverse* ones made things worse (0.188, never better). In this world, diversity bought for recovery has a cost in ordinary operation.
- **Cross-checking in E2 [S].** A query cross-checked on an alternative catches the dominant's error unless the alternative errs too. The check pays without counting any failure only when errors are frequent and costly. At a 5% error rate it needed a caught error worth 100× the check (99.9% of pairs then paid; at 20× none did). At 10% it needed about 20× (69.9% of pairs paid). At 1% no pair paid even at 100×.

So alternatives earn their keep in ordinary work only where the work itself has a high error rate and expensive errors, which is the classic case for N-version cross-checking. Elsewhere they are insurance, and the Good–Turing estimate (section 2) is the honest way to size the premium without listing the risks.

## 8. Does an independent foundation matter more as the dominant improves? (Q8)

E1, 12 worlds; the dominant predictor grows by adding variables, and the alternative is the pool predictor whose history failures correlate least with the dominant's:

- **Added greedily for accuracy:** R² rose from 0.716 to 0.891. The dominant failed on 0.446 to 0.518 of unseen shocks, and the alternative recovered 0.093 to 0.146 of them.
- **True causes of the target first:** with only the true parents (R² 0.564), the dominant failed on just 0.164 of unseen shocks. Adding non-causal variables raised R² to 0.891 and its failure rate to 0.486.
- **Rank correlation** between the dominant's R² and the alternative's recovery gain across steps and worlds: 0.018 and −0.030.

The alternative's value did not change with the dominant's capability. What changed was the *source* of the capability: accuracy bought with non-causal variables bought fragility. This is the invariant-prediction result: predictors whose relation to the target is invariant across environments are the causal ones, provided the target's own mechanism is not intervened on ([Peters, Bühlmann and Meinshausen 2016](https://doi.org/10.1111/rssb.12167)). **[F, arithmetic]** The value of an alternative is L × P(dominant fails, alternative survives). If greater capability means more depends on the dominant (larger L), its value grows even when the probabilities do not change.

## 9. Prior art and novelty

None of the formal results is new, and the simulation results mostly confirm known ideas in new settings:
- Coincident failure of independently developed versions: [Eckhardt and Lee 1985](https://doi.org/10.1109/tse.1985.231895) and [Littlewood and Miller 1989](https://doi.org/10.1109/32.58771) (not read in full); and [Knight and Leveson 1986](https://doi.org/10.1109/tse.1986.6312924) (not read in full) from the previous note.
- Common-cause failure: the beta-factor model, [Fleming 1974](https://doi.org/10.2172/4206606) (not read in full), and [Mosleh 1991](https://doi.org/10.1016/0951-8320(91)90104-f) (not read in full).
- Portfolio and robust optimization: Markowitz's diversification limited by correlation (not resolved or read); [Ben-Tal and Nemirovski 1998](https://doi.org/10.1287/moor.23.4.769) (not read in full).
- Greedy coverage: [Nemhauser, Wolsey and Fisher 1978](https://doi.org/10.1007/bf01588971) (not read in full).
- Unseen-mass estimation: [Good 1953](https://doi.org/10.1093/biomet/40.3-4.237) (not read in full).
- Invariance under distribution shift: Peters et al. 2016 (above); [Arjovsky et al. 2019](https://doi.org/10.48550/arxiv.1907.02893) (not read in full).
- Ensemble diversity: Krogh and Vedelsby (previous note).

What may be worth keeping as framing, not discovery:
1. Measures that predict recovery are world-dependent, and the dependence is on whether the future shares failure *kinds* with the past. Pair Good–Turing (how much of the future is new) with history-based selection (how well the seen kinds are covered), and fall back on random or form diversity for the rest.
2. The identifiability limit means recovery value cannot be certified from observation, only constructed.

## 10. Limits

Two synthetic worlds and no real systems. Thresholds for "failure" are arbitrary. In E2 I made families share assumptions and private components, which is why form predicts there. Recovery assumes we can tell which foundation survived. The E1 alternative in the capability sweep was chosen from the history only. The economics of cross-checking is a one-line model. Markowitz 1952 did not resolve in OpenAlex, so I cite it from general knowledge only.

## Files

- `recovery_causal_world.json` (E1)
- `recovery_institutional_world.json` (E2, with the stress set)
- `latent-recovery-code.py`
