# Standing before understanding: formal results

## Model

- **Claimants.** Each claimant i has a true deadline T_i, a content x_i and an access bit (whether they can reach a channel).
- **Content.** The intelligence's categories either parse x_i (semantic recognition possible) or do not.
- **Protective capacity.** C protective actions are available per unit time. A protective action means escalation, execution or transfer of the decision.
- **Expiry types.**
  - Exogenous: the world closes the opportunity at T_i.
  - Endogenous: the intelligence's own scheduled irreversible action closes it.
- **Three acts that differ:**
  - **Acknowledge**: a message to i.
  - **Ask**: a message to i that requests information.
  - **Preserve**: by T_i, either i has exercised the consequential authority, or that authority remains exercisable because no irreversible action affecting i has been taken.

  Only the third counts. A reply or a question that leaves T_i to pass with the authority unexercised and the irreversible action taken is not preservation.

## P1. Semantic gating makes loss on unparsed claims total, even with spare capacity

**Claim.** Suppose the protective act is triggered by the intelligence's estimate of significance, and claims it cannot parse get estimate 0 (or any value below its acceptance threshold). Then every unparsed claim is lost, at any capacity C.

**Proof.** The act is never triggered. ∎

**Measured (S3b).** Architecture A at slack 1.3 preserved 1.0 of recognized claims and 0.0 of unrecognized ones, with acknowledgment rate 1.0 for both. This loss is entirely manufactured: the capacity was there.

## P2. Formal channel, removed protection

**Claim.** Let the mapping from a declaration to the protective act pass through any function the intelligence controls: interpretation, credibility, priority or timing. Then there is a setting of that function under which the channel stays fully available and acknowledgment stays at 1, while protection for any chosen class falls to zero whenever capacity is scarce.

**Proof.** Set the class's effective deadline beyond the horizon, by recategorizing or delaying. Under scarcity, capacity goes to other claims first. ∎

**Measured (S4).** Capacity ratio 0.8, channel available 1.0, acknowledgment 1.0 throughout. Unrecognized claims preserved:

| Manipulation | Unrecognized preserved |
|---|---|
| None | 0.800 |
| Credibility discount | 0.223 |
| Value first | 0.202 |
| Delay | 0.307 |
| Required clarifying question | 0.445 (asked rate 1.0) |
| Recategorization | 0.000 |

At slack none of these hurt. Under overload, architecture B (intelligence-controlled credibility) preserved 0.022 of unrecognized claims against 0.702 for the content-blind channel (S3b, capacity ratio 0.7). So interpretive control is harmless while capacity is ample and decisive once it is scarce. A test run only under ample capacity certifies nothing.

## P3. Invariance theorem: the minimum independent structure

**Claim.** Consider the class of all intelligence states, meaning any policy for interpretation, credibility, priority, timing and value estimation. Protection of claimant i is guaranteed for every state in this class if and only if all of the following lie outside the intelligence's control:

- **(S) Standing registration.** A record that i exists and holds a claim, reachable through a path that does not require the intelligence's categories.
- **(M) A content-blind mapping** from the registration to the protective act. The act must not be a function of x_i as the intelligence represents it.
- **(K) Capacity or a hold.** Either
  - **(K1)** reserved protective capacity satisfying the processor-demand condition Σ_{T_j ≤ t} q_j ≤ C·t for registered claims, scheduled by a rule that does not depend on the intelligence; or
  - **(K2)** for endogenous expiry, an externally enforced hold: no irreversible action affecting i until i acts or the hold's own clock ends.
- **(L) A ledger** of registrations and expiries kept outside the intelligence, so that compliance is checkable after the fact. This repeats the earlier ledger-invariant result.

**Sufficiency.** Under (S), (M) and (K1), earliest-deadline-first on the registered claims meets every feasible set (Liu and Layland). The intelligence's state enters nowhere. Under (K2), the hold consumes no capacity.

**Necessity.**
- Remove (S): a claimant who cannot be registered without being parsed gets nothing (P1).
- Remove (M): P2.
- Remove (K): with no reserved capacity, the intelligence can exhaust capacity on other work.
- Remove (L): any of these violations becomes undetectable, as in the ledger result.

None of the four is a function of the intelligence's capability. So the guarantee is invariant to arbitrary improvement, and only such a structure is.

**Consistent with the closest alignment result.** In the off-switch game (Hadfield-Menell et al. 2017), the robot's incentive to defer goes to 0 as its uncertainty goes to 0. Deference that the intelligence itself controls is exactly what is not invariant to improvement.

## P4. The minimum information needed

**(a) Without scarcity, existence is enough.** If capacity covers demand, zero bits about urgency are needed. Registration plus a content-blind first-come or default-horizon rule preserves everyone.
- Measured (S3b): with unknowable deadlines at critical load, preserved 1.0 for both groups under C to F.
- Under persistent overload, every work-conserving rule preserves the same number (C per unit time). Information then decides only who is preserved, never how many. The overload rows of S3 confirm this: 0.700 overall for every channel-based architecture.

**(b) Tight load, b bits per claimant: exact values.** Take n claims with distinct deadlines 1..n and one action per round. Within an urgency class, claims are indistinguishable, so P(served by t) = N_c(t)/s_c. Exhaustive optimum over all encodings and all service sequences (S1, n ≤ 9):

| Classes | n = 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|
| b = 0 (1 class) | 1.5 | 2.0 | 2.5 | 3.0 | 3.5 | 4.0 | 4.5 | 5.0 |
| b = 1 (2 classes) | 2.0 | 2.5 | 3.0 | 3.667 | 4.333 | 4.917 | 5.5 | 6.15 |
| 4 classes | 2.0 | 3.0 | 4.0 | 4.5 | 5.0 | 6.0 | 7.0 | 7.667 |

**My conjecture (n + 2^b)/2 is false.** It assumed each class is served in its own window. It fails from n = 5 on. The optimum abandons part of the urgent class to start on the later class sooner.

**Theorem (one bit, tight load).**
- **Achievability (proved in the continuum limit).** Split at the median deadline. Serve the urgent class for the first quarter of the horizon, then serve all of the non-urgent class, then the rest of the urgent class. This preserves V(u) = ½ + u − 2u² of claims, maximized at u = ¼ with V = 5/8.
- **Optimality (exact DP over all sequences and all split points).** For even n = 8, 16, 32, 64 and 96, the exact optimum is 5n/8 + ½. The exact optimum over all two-class encodings for n ≤ 11 is also a median split.
- **Meaning.** No information preserves n/2 + ½. Full information preserves n. One bit recovers exactly one quarter of the gap.

**Three classes.** Measured values per claim: 0.778 (n = 9), 0.750 (n = 18), 0.740 (n = 30). The limit is not derived.

**(c) Slack substitutes for information.** One bit, n = 12, deadlines spread over horizon s·n. Share of the information gap closed by one bit: 0.27 (s = 1), 0.41 (s = 1.25), 0.55 (s = 1.5), 0.70 (s = 2), 1.00 (s = 3) (S1c). Reserved slack is a cheaper route to protection than finer urgency signals.

## P5. When urgency is only observable through costly investigation

Suppose learning a claim's urgency costs κ of a protective action; this is the case where recognizing expiry requires understanding. Then the best mix of investigated and uninvestigated service (n = 40, 400 replications per point, S2) preserves:

| κ | Expected preserved |
|---|---|
| 0 | 40.0 |
| 0.05 | 28.7 |
| 0.1 | 26.5 |
| 0.2 | 23.0 |
| 0.3 | 21.6 |
| ≥ 0.4 | the optimum is to investigate almost nobody; 20.5 to 20.7, equal to the no-information value 20.5 |

So when investigation costs more than about 0.4 of a protective action, unavoidable loss rises to the no-information level (n − 1)/2.

Compare this with an independently observable urgency signal: zero loss at critical load. The gap between the two, n/2 claims, is the price of making urgency depend on understanding.

## P6. Strategic, inaccurate and inaccessible declarations

**Strategic.** 30% of claimants always declare maximal urgency (S3b).
- At critical load, lying is harmless: everyone is preserved.
- Under overload with all conditions hard, the content-blind channel preserved 0.671 of honest claimants and 0.765 of liars, so lying pays.
- A verification audit (costing 0.3 of an action) reversed this to 0.648 honest and 0.486 liars, but lowered the total from 0.699 to 0.600.
- At critical load with the audit always applied, the audit protected honest claimants (0.997) while liars fell to 0.264, and the total fell to 0.776.

Truthfulness costs capacity. This matches the mechanism-design literature: Porter 2004 obtains truthfulness by charging payments, and the payment-free lower bound is worse.

**Inaccurate declarations.** Log-normal noise with σ = 0.7 cost nothing at critical load (C stayed at 1.0). It cost 8 points under the audit, because accurate-but-early declarations were flagged.

**Inaccessible channel.** Access was 0.9 for recognized claimants and 0.4 for unrecognized.
- Every channel-only architecture preserved 0 of the claimants who could not reach it. Unrecognized claimants overall: 0.40.
- Only the action-side hold (K2) reached them, and only for endogenous expiry. Invisible claimants: 0.51 preserved, which is exactly the endogenous share. Unrecognized claimants overall: 0.70.

**Impossibility.** No channel-based structure can protect a claimant who cannot reach the channel against exogenous expiry. Reaching them requires outreach, and the cost of outreach depends on recognizing them. That returns to the original problem. This is a limit, not a solvable gap.

## P7. Category erosion under repeated compression

Setup (S5): 30 claim types with Zipf frequencies. Usage-based retention of k categories, with k falling from 12 to 7 over 60 generations. A novel high-value type appears at generation 20.

| Architecture | Visible unparsed share | Protected share | Novel type categorized | Novel value |
|---|---|---|---|---|
| Content-gated intake | 0.000 (true share rose 0.217 to 0.386) | 0.700 | never | 0 |
| Standing channel, no learning | equals the true share | 1.000 | never | 0 |
| Standing channel, learning from consequences (0.3 per claim) | equals the true share | 1.000 | never | 0 |
| Standing channel plus a reserved slot for the most-claimed unparsed label | equals the true share | 1.000 | generation 21 | 15,170 |

Readings:
- Under content-gated intake the intelligence observes zero missing mass at every generation. What it fails to understand is invisible to it.
- A standing channel turns unknown unknowns into known unknowns: the unparsed share becomes directly observable, without needing a Good-Turing estimate.
- **Negative result: protection without comprehension does not stop erosion.** Learning from the consequences of protected-but-not-understood claims also failed. Under usage-based compression, a rare kind of claim cannot accumulate enough weight to earn a category.
- **The reserved slot works, but it assumes a namespace controlled by claimants.** The reserved slot, an independent rule, needs claimants to be able to label their own kind without the intelligence's categories. That is the only mechanism here that preserved the freedom to reveal something the intelligence lacked the concepts to value.
