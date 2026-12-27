# Independent verification

Date: 2026-12-27. A separate agent session reviewed revision 1 of README.md and PROTOCOL.md, and the corrections section of `../recipient-capability/README.md`. It used its own code and read `design_checks.py` only afterwards. It made no network or model calls and changed no repository files.

## Confirmed

| Check | Verifier's result |
|---|---|
| I1 | 0.99902, 9.15042, P(independent) = 0.28907. Conditioning Raz's bound on the full-rank event is valid, with constant ≥ 0.2888 for every n. |
| I2 | 120 distinct rules. |
| I3 | Answer-only gives exactly 1.000 bit (every case splits the rules 60/60). X: 4.76920 exactly. k = 1 and 2: 1.91391 and 2.75285 exactly. k = 5: 4.7197 (Monte Carlo, 10⁵ draws). |
| I3b | Answer-only has 0.0023 bits left at trial 30; the rule stays unresolved in 0.22% of sessions. |
| I4 | The map is invertible. 8 of 120 rules remain two-cue rules. Encoded support is 2/3/4/5/6 cues for 8/16/24/32/40 rules. |
| I5 | 258 and 195 per arm; 323 recruited per arm; 2,261 in total. |
| SUSTAIN re-score | Every number confirmed, plus the CI −0.723 to 0.051 for the assisted withdrawal correlation. |
| Withdrawal-test schema | Fits the protocol's records. |
| RECLAIM quote | Verified. |
| Claims | No originality claimed; no module added. |

## Corrected in revision 2

1. **Raz example.** The selection argument is now stated for general n. At n = 10 Raz's memory window is empty, so those numbers illustrate only the information count.
2. **Taxonomy.** The four sources are now defined operationally (PROTOCOL section 0).
3. **X against S.** "Matched trial by trial" was false; the protocol's own 0.1-bit criterion failed at trial 3. Revision 2 adds arm L (the six neighbour cases shown raw), which induces exactly the same partition as X on every case. X − L is now the encoding contrast for explanations. S keeps six random cases as an exploratory selection-at-equal-count contrast and is no longer treated as information-matched. C0 was dropped, since it was nearly identical to P.
4. **End-of-session matching.** It is stated as holding in expectation for an ideal observer, and only for within-group contrasts.
5. **Support criterion.** Requiring the estimate to be ≥ δ had 50% power at a true effect of δ. Support is now Holm rejection, with the estimate against δ reported separately.
6. **H4.**
   - It was underpowered (power about 0.76). It now uses 20 items per occasion: power 0.950 for superiority and 0.988 for equivalence, under an assumed slope SD of 0.03.
   - Probe occasions are now equally spaced (days 3, 5, 7 and 9).
   - Decoder learning predicting a rising E slope is prespecified.
7. **Encoding and complexity.** Encoding raises apparent rule complexity, so rule assignment is counterbalanced by (type × encoded support × session). The E+D decoder table supports lookup in both directions. A cap on raw-view use in E is now an invalidity condition.
8. **Base rates.** Conjunctions approve 1/4 of cases and disjunctions 3/4. All test sets are now balanced and scored by balanced accuracy, so chance and base-rate guessing both give 0.5.
9. **Decision rules.**
   - An explicit A − (E+D) equivalence contrast was added.
   - All nine H1 × H4 outcomes now map to an HC verdict.
   - The intersection–union structure is stated.
   - Randomization is stratified.
10. **Invalidity conditions.** The vacuous session-time condition was replaced by recorded dwell time. Arm P has a separate acted-accuracy threshold (0.90). The pilot checks that arm L can be read in 25 seconds.
11. **Wording.** Ferri et al. is now cited as an analogy. The Chandrasekaran–Klivans entry gains the smoothing detail and is called a clarification. The SUSTAIN CI was added. CAPACITY fade and SHAPING were added to the audit, along with the guidance hypothesis, transfer-appropriate processing and the testing effect as empirical precedents.

## Not verified

- The verifier could not check bibliographic details offline. The DOIs were resolved through Crossref in this session.
- The between-person slope SD (0.03) and the accuracy SD (0.15) are assumptions, to be replaced by the pilot.

# Part 2: review of revision 3 (2026-12-27)

A separate agent session reviewed revision 3 with its own simulation code, written before it read `focused_checks.py`. It edited nothing.

## Confirmed

- **Power.** F2 power and its TOST power reproduce within Monte Carlo error under the stated assumptions: 0.925 and 0.929 at base 0.75; 0.894 and 0.904 at base 0.65. Per-cell against common-slope ANCOVA is immaterial.
- **Identification and timing.** Randomizing dose identifies the interaction. Calendar time, contact time and the interval from the last session to the test are equated.
- **Pre-randomization measures.** The day-0 R0 criterion is pre-randomization.
- **Prior art and scope.** The Maier et al. odds ratios are internally consistent. Pedersen et al. and Cabitza and Vicente are appropriately hedged. No module or framework was added.

## Blocking problems, fixed in revision 3.1

1. **The decoder was pooled into the "unaided" primary.** With the decoder fully restoring half of E, F2 power falls to 0.39. Fix: the aid is given only in block 2, and block 1 is unaided for everyone.
2. **The decoder was randomized after day 7,** so dropouts before day 7 had no assignment. Fix: it is now randomized at baseline.
3. **Y1 changed with dose** (4 rules of differing age against 1 rule), so F2 could reflect forgetting of older rules. Fix: the primary Y1 is the day-7 rule, identical across doses. Older rules are secondary, with rule age modelled. The outcome scale is fixed, and the logit is reported.
4. **F3 measured deterioration only relative to the active A condition.** Fix: F3a (absolute), F3b (relative) and F3c (cumulative); the classification table is complete; the withdrawal link is called a group-level analogue.

## Other corrections applied

5. **M1 was a gate.** It is now a reported manipulation check, and the claim that "no validity condition depends on post-treatment behaviour" was removed.
6. **Imputation.** The model now includes the aid arm, T1 outcomes and M1. The direction and range of the tipping point are specified.
7. **Power assumptions.**
   - Base accuracy and R² on true ability are stated.
   - SE inflation now uses √(1/(1 − d)).
   - The decoder contrast is recomputed at 450 per cell.
   - F3c and F6 power were added; Y2 was raised to 40 items, giving 0.894 power and 0.904 TOST power.
   - The reviewer noted that F1 alone needs about 300 participants; this is now stated.
8. **Section 8.**
   - The identical-input claim is now stated as a modelling choice, under which the RECLAIM equality is tautological.
   - The timeout rule and log checks were added.
   - The insufficiency claim is narrowed to "do not imply withdrawal non-depletion".
   - The capability-loss reading is hedged: a decoder can also fail because it is slow to use.
9. **Wording.**
   - The Maier et al. results are hedged.
   - The README reports that the interaction drives the sample size.
   - A pilot check that A's Y1 is above 0.65 was added, since both conditions are advice-only.

## Still outstanding (by design)

Ethics approval, the pilot, frozen stimuli, and independent review of revision 3.1. Revision 3.1 has not been re-reviewed by a second agent.
