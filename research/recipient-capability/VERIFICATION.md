# Independent verification

Date: 2026-12-27. A separate agent session checked the first draft of README.md, and the correction appended to `../deliberation-capacity/README.md`. It used its own code (`python3 -I`, exact arithmetic where possible) and read `capability_checks.py` only afterwards. It made no network, API or model calls and changed no repository files.

## Confirmed, with the verifier's numbers

| Check | Verifier's result |
|---|---|
| R1, Bayes closure and Blackwell | 300 broader random environments: 2–5 states, 2–3 outcomes, 2–3 actions, 2–4 messages, random losses. No informative message ever worse than a constant one (largest excess 2.2e−16). Relabelling the outputs left the trajectories identical. |
| R2 | Accuracy 0.5000, 1.0000 and 1.0000 over 2,000 random targets. The 0.500 includes the zero target and predicts 0 on ties; for a nonzero target alone it is 15/31. |
| R3 | The learned b always satisfies Mᵀb = a. Accuracy is exactly 1 when Mᵀa = a and exactly 1/2 otherwise. The theoretical mean is 1/15 + (14/15)(1/2) = 8/15 ≈ 0.533. |
| f(x) ⊕ f(x ⊕ eᵢ) = aᵢ | Exhaustive for n ≤ 8. Storing x or the counterfactual labels is not needed. |
| R4 | Mean 1,051 from an equivalent enumeration learner over 400 trials, against a theoretical value of about 1,050. |
| R5 | All 930 pairs disagree on exactly 16 of 32 inputs. Simulated survival at t = 6 is 0.01583, against 2⁻⁶ = 0.01562. |
| R6 | Computation confirmed. |
| Awasthi–Feldman–Kanade results; junta problem open from random examples | Consistent with the verifier's own knowledge; it could not browse. |

## Corrected after verification (all applied)

1. **Bayesian closure.** The scope now requires a correct prior, a stationary environment and conditionally independent data. The guarantee is stated as holding in expectation over states. Counterexamples: under a misspecified prior, a truthful message raised the true loss in 156 of 2,000 cases; with a correct prior, some fixed state was worse off in 601 of 2,000. The dichotomy is now "well-specified, stationary Bayesian" against everything else, not "unbounded" against "bounded".
2. **Raz corollary.**
   - "Extracts nothing usable" became "cannot learn a except with probability 2^−Ω(n)".
   - The memory window (about n + log n to n²/25) was added.
   - B's labels are now described as local membership queries, outside Raz's model.
   - The information-equivalence claim is now cumulative only; per round, B discloses n + 1 labels.
   - The two Raz citations were merged.
3. **Main table.** "Bounded recipients separate" became "recipients outside that scope can separate". The polynomial-time row now says "no separation known". The V-information row, which had no witness, was removed.
4. **R6.** It no longer serves as a witness against semantic invariance, because its states hold different information. It now witnesses only that present performance does not determine capability. The text notes that the effect needs a change of target and a learner that cannot recover once its hypotheses run out.
5. **Nerode-style equivalence.**
   - It is now described as observational (Nerode-style) equivalence of learner states.
   - It is stated as sufficient, and necessary only for identical trajectories on every stream.
   - "Coincides only for Bayes-consistent recipients" was removed.
6. **Certificate correction.**
   - It is now stated as amortized, after-the-fact testing of the taught claim.
   - The 2⁻ᵗ survival figure requires independent uniform cases with observed outcomes; in general survival is (agreement rate)ᵗ, which can stay near 1.
   - The loosely attributed Goldreich–Goldwasser–Ron sentence was dropped.
7. **Open problem.**
   - "Unconditionally" is now marked as out of reach.
   - Artificial-class separations under one-way functions are easy, so the problem is restricted to natural classes.
   - Log n-juntas and Jackson's Harmonic Sieve were added.
   - "Is this question" became "contains this problem as an instance".
8. **R4.** The learner's acceptance test consulted the true parameter. It now accepts after 3n consecutive agreements without consulting it; the rerun gives a mean of 1,108. The number is labelled an illustration.
9. **"Rate-distortion optimum".** Now marked heuristic.
10. **The appended correction in `../deliberation-capacity/README.md`.** It received the same conditions as item 6 (amortized testing; independent uniform cases; agreement rate) after this review.
