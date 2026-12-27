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
