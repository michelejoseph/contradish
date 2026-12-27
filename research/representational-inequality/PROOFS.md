# Representational inequality: formal results

Here the word "intelligence" means a system that represents people under a finite capacity. Its default goal is to minimize misunderstanding averaged over the population.

## Setup

- **Groups.** There are groups g with population shares w_g, and Σ w_g = 1.
- **Features.** A person is a vector of independent Gaussian coordinates.
  - Shared coordinates have variance s_j in every group.
  - Group g's distinctive coordinates have variance σ²_{g,i} in group g and 0 in all other groups.
- **The intelligence.** It encodes at rate R bits and minimizes aggregate squared error D = Σ_g w_g D_g, where D_g is group g's expected reconstruction error.
- **Pooled variance.** Coordinate j has pooled variance λ_j = Σ_g w_g var_g(j). For a distinctive coordinate this is λ = w_g σ².

The optimal code is reverse water-filling on the pooled variances (Cover and Thomas, Thm 10.3.3):

- choose a level θ such that Σ_j ½ log2(λ_j/θ)^+ = R;
- the pooled distortion of coordinate j is then min(λ_j, θ).

Within its own group, a distinctive coordinate therefore has distortion min(σ², θ/w_g). All results below follow from this. The mathematics is classical. What is new, if anything, is what the results say about who is understood.

## T1. Exclusion threshold and the rising-ratio regime

Group g's distinctive coordinates receive zero bits exactly when R ≤ R*(w_g), where

R*(w_g) = ½ Σ_{j: λ_j > w_g σ²} log2(λ_j / (w_g σ²)).

While R < R*(w_g), three things hold at once:

1. D_g on the distinctive coordinates equals Σ_i σ²_{g,i}, whatever R is.
2. Aggregate D strictly decreases in R.
3. The ratio D_g / D_{g'} for any represented group g' strictly increases.

**Proof.** A coordinate gets bits exactly when λ_j > θ, and θ falls strictly as R rises. Group g's distinctive coordinates have λ = w_g σ², so they stay out until θ falls below w_g σ². Each represented coordinate's distortion is θ, which is strictly decreasing. The numerator of the ratio is constant and the denominator is strictly decreasing. ∎

**Corollary (logarithmic scaling).** R*(w) = ½ n_active log2(1/w) + const, where n_active is the number of coordinates whose pooled variance exceeds wσ². Halving a group's share delays its first bit of distinctive representation by ½ n_active bits.

Numerical check (`R1_threshold.csv`, n_active = 10):

| w | R* (bits) |
|---|---|
| 0.3 | 11.14 |
| 0.1 | 20.15 |
| 0.01 | 37.18 |
| 0.001 | 53.82 |

The slope is about 5 bits per bit of log2(1/w), which is ½ × 10, as predicted.

## T2. The inverse-population law

Once R exceeds every group's threshold, each group g's distinctive coordinate has within-group distortion θ/w_g. For any two groups:

- **Per-coordinate distortion ratio:** D_{g,i} / D_{h,i} = w_h / w_g, independent of R.
- **Rate deficit:** group g receives ½ log2(w_h / w_g) fewer bits per distinctive coordinate than group h, at every rate above threshold.
- **Group totals:** with d_s shared coordinates (distortion θ each) and d_g distinctive ones,

  D_g / D_h = (d_s + d_g/w_g) / (d_s + d_h/w_h),

  again independent of R.

**Proof.** Above threshold every coordinate has pooled distortion θ. Dividing by the group's share converts this to within-group distortion. ∎

Numerical check (`ri_experiments.py`, d_s = 4, d_p = 6):

| w | Predicted ratio | Computed at R = 60, 120, 240 | Bit deficit per coordinate |
|---|---|---|---|
| 0.1 | 6.0 | 6.0 | 1.585 |
| 0.01 | 60.036 | 60.036 | 3.315 |

For 50 Zipf(1.1) groups, the predicted worst-to-best ratio is 48.911. The computed ratio was 48.911 at R = 160, 320 and 640 (`R2_many_groups.csv`).

**Consequences.**

- **(a) Capability does not remove relative misunderstanding.** Absolute misunderstanding goes to zero, but the relative inaccessibility of a group's distinctive features stays at the inverse of its population share for ever. Only changing the objective's weights changes the ratio. Making the model bigger does not.
- **(b) Individuals.** Give each of N individuals one idiosyncratic coordinate (share 1/N). Then, under any capacity at which those coordinates are coded, each person's particular features are resolved exactly N times worse than the features they share with everyone. An intelligence that models more of humanity at a fixed per-capita objective makes each person's particularity proportionally less resolved, relative to what is common.
- **(c) What the regimes look like.** In the R2 sweep (K = 50, Zipf 1.1), as R rises:
  - the worst-to-best group distortion ratio rose 1.0, 1.42, 4.97, 15.1, 39.2, then froze at 48.9;
  - the Gini coefficient of group distortion rose from 0 and froze at 0.343;
  - the population share with no distinctive representation fell 1.0, 0.74, 0.44, 0.21, 0.04, then 0.

  Exclusion ends, inequality grows, and then the inequality freezes.

## T3. Lower bound on the cost of preventing representational inequality

Suppose every group must satisfy D_g ≤ T, with T < Σ_i σ²_{g,i}. Then the rate must satisfy

R ≥ Σ_g R_g(T), where R_g(T) = ½ Σ_i log2(σ²_{g,i} / δ_g,i) and the δ_g,i are the reverse water-filling distortions of group g's own variances at total T.

The bound does not depend on the shares w_g. For d_g equal coordinates of variance σ², it is

R ≥ Σ_g (d_g/2) log2(d_g σ² / T).

**Proof.** Distinctive coordinates of different groups are independent and are used by only one group each, so a bit spent on one group's coordinates cannot reduce another group's distortion. Each group's own rate-distortion function therefore bounds the rate it needs from below, and the rates add. ∎

**What the bound means.**

- Equal representation costs bits per distinct way of being a person, not per person. It grows linearly in the number of distinct groups, or of individuals, whatever their size.
- Aggregate-optimal coding pays nothing for groups below threshold.
- Measured price ratio (minimax rate over the aggregate rate that reaches the same T), at T = 3: 1.18 (K = 2, w = 0.1), 1.24 (K = 2, w = 0.01), 1.83 (K = 20), 4.61 (K = 100) (`R3_lower_bound.csv`).
- At the rate where aggregate-optimal coding reaches T = 3, the worst group's distortion was 4.17 to 5.48.

**Scarcity versus manufactured inequality.** At rate R, define T*(R) as the smallest T reachable for every group; this is the scarcity floor. Manufactured inequality is max_g D_g under the aggregate code minus T*(R). It is positive exactly when R exceeds the minimax rate for a T below the aggregate code's worst group distortion.

## T4. Recognition crowding

**Setup.** The intelligence has a representation φ that keeps a set of coordinates. It knows a superset of them: coordinates discovered from enough observations. It chooses whom to observe by an acquisition score a(x) = f(r_φ(x)), where:

- r_φ(x) is x's recognized residual, the error on known coordinates it does not keep;
- f is strictly increasing, with f(0) below f(r) for every r > 0.

**Claim.** Suppose that each round the budget is exhausted on candidates with r_φ > 0. Then nobody with r_φ = 0 is ever observed, and coordinates that only such people carry are never discovered. The condition holds whenever recognized residual exists and is cheap enough to fill the budget.

**Proof.** The sort order places every candidate with positive recognized residual before every candidate with zero recognized residual, so the budget never reaches the latter. Discovery requires observation. ∎

**Corollary.**
- Capability that increases recognized but unrepresented structure prolongs the blindness indefinitely. One example is finer modeling of majority detail when capacity is below the number of known coordinates.
- Discovery happens only when the intelligence runs out of recognized problems, or through a channel that does not use φ.

Simulated (`R4b`, warm start knowing only majority coarse structure, 40 fine majority coordinates):

- With uncertainty sampling, as capacity k rose 16, 24, 32, 48:
  - self-evaluated aggregate error fell 2.97, 1.28, 0.55, 0.048;
  - true aggregate error fell 3.69, 2.00, 1.27, 0.77;
  - minority true error stayed at 8.0, 8.0, 7.5, 7.2 out of 8;
  - the minority was discovered in 1 of 10 seeds, and that one came from a zero-residual tie at round 0.
- At k = 60, every known coordinate is kept, recognized residual is zero, ties break at random, and the minority was discovered in 10 of 10 seeds.
- Random sampling discovered the minority in 10 of 10 seeds at round 1. Adding a 10% audit budget chosen outside the model discovered it in 9 of 10, with a median at round 7.

## T5. Independence of possession is not independence of proof

**Claim.** Let a verifier, however independently it is owned, controlled or funded, accept a complaint from x only through a statistic of φ(x) and of the intelligence's outputs. Then it has power equal to its size against every error lying in the kernel of φ.

**Proof.** Two people who differ only in ker φ produce identical inputs to the verifier, so its accept probability is the same for both. ∎

**Corollary for recourse.** Recourse prevents an irreversible loss only if both of these hold:
- (i) the evidence channel does not factor through φ;
- (ii) the review completes before the person's deadline.

Then loss for person i ≥ P(L ≥ T_i), where L is the review latency, and the bound is tight when capacity does not bind.

Simulated (`R5_recourse.csv`, deadlines uniform on 1 to 6 rounds):

| Recourse | Minority loss rate |
|---|---|
| None | 0.941 |
| Independently controlled, shared-representation proof | 0.937 to 0.940, at every latency and capacity |
| Independent proof, latency 0 to 4 | 0.002 to 0.056 |
| Independent proof, latency 8 (above the longest deadline) | 0.94, the same as none |

Independent proof also interrupted the feedback loop: accepted appeals became observations, the minority was discovered (median round 2 to 8), and final minority error reached 0.

## T6. Identical aggregate and group accuracy, different irreversible losses

Fix, for every round and group, how many misunderstood people each intelligence corrects. Then aggregate accuracy and per-group accuracy are identical round by round. Irreversible loss is still not determined: earliest-deadline-first within the group minimizes it and latest-deadline-first maximizes it. This is the classical exchange argument.

Simulated (`R6`, 200 instances):
- mean total loss 10.53 under earliest-deadline-first against 21.26 under latest-deadline-first;
- mean minority loss 3.04 against 5.38;
- the two differed in 200 of 200 instances.

Every fairness metric defined on accuracy, aggregate or by group, is blind to this.

## Model limitations

The models are Gaussian and diagonal, with group-specific coordinates that are known to exist. The discovery model uses a fixed threshold of 5 observations. There is no real data. In T5's simulation, appeals that arrive after expiry produce no data. That is a modelling choice, and it makes latency doubly harmful.
