# Independent verification

Date: 2026-12-27. A separate agent session re-derived every claim in README sections 2–5 and in the corrections to `../agency-preservation/`. It wrote its own code (standard library, exact fractions) and read `deliberation_checks.py` only afterwards. It made no network, API or model calls and changed nothing in the repository.

## Confirmed, with the verifier's own numbers

- **A1.** Tree counts 9, 244 and 238,145 for n = 2, 3, 4. On every tree, success = 1/2 + P[all read]/2 and E[cost] ≥ n·P[all read]. Every tree of depth below n has success exactly 1/2.
- **A2.** The exact upper hull of the mixtures equals 1/2 + min(B,n)/(2n) for B = 0, 1/4, …, n + 1/2 at n = 2, 3, 4. The bound is attained by mixing the empty tree with a full read.
- **A3.** E[#correct] = k/2 + ⌊B/n⌋/2 and P[all correct] = 2^−(k−⌊B/n⌋), for (2,2), (3,2) and (2,3) at every B. Both proofs are sound.
- **B1.** Majority at n = 7: 1/2, 21/32, 21/32, 3/4, 3/4, 27/32, 27/32, 1.
- **C1.** 5,000 of 5,000 of the verifier's own instances agree. EDF matched brute-force schedules on 400 of 400. 2,943 per-job-affordable infeasible sets were found; the README's 2,129 came from a different generator.
- **C2.** D(f) = 1, D(g) = 2, joint D(f,g) = 2. No strategy determines both decisions by their deadlines. The best expected number correct is 7/4.
- **C3.** Follows from A3.
- **D1.**
  - D, C₀, C₁ are as tabled.
  - Accuracies at B = 0, 1: 343/512. At B = 2: 373/512. At B = 3: 415/512.
  - Shares of inputs with C_x > B: 1, 1 and 0.
- **D3, B2, E.** Confirmed.
- **F1.** u* = 32/47.
- **F3.** λ = 8/25, a stable fixed point.
- **F4.** 28 retrievals by 10⁷. At horizons 10³, 10⁵, 10⁷ and 10⁹ there are 12, 20, 28 and 36 retrievals.
- **The general bound d/(a+d).** The proof is sound, and the bound is tight in F1.
- **Originality.** Appropriately hedged; no overclaim found.

## Corrected after verification (all now applied in README.md and the agency-preservation corrections)

1. **Hardness.** In the explicit item model, the joint-affordability check is itself NP-hard: with one deadline it equals exact feasibility. The text had implied that the joint check was the cheap one. Also, a per-decision check is cheap only when D(f) is given or each decision is a single fact.
2. **C4 "only if".** It needs three assumptions:
   - each gate's maximum load can be reached;
   - an adversary chooses arrivals and demand;
   - gates are static and do not communicate, and costs add.

   A counterexample without the first: indivisible size-2 jobs, caps (3, 3), budget 4. Now checked in the script.
3. **Gain factor.** Only the worst-case ratio satisfies D/C ≤ C(f). The per-input gain D/C_x can exceed C(f): x₀ OR (OR of three ANDs of 3) has D = 10 and C = 4, with C_x = 1 when x₀ = 1. Now checked in the script.
4. **Baseline.** A checked summary raises accuracy from BIDA_B, which need not be 1/2, to 1.
5. **"Undetected."** This now reads "a true summary cannot be told from a false one at budget B". A sound principal never accepts a false claim.
6. **Wording.**
   - C1 needs preemption.
   - The headline formula needed min(B, n).
   - The D1 table header was wrong.
   - F3 needs passive learning faster than practice at the stated parameters.
   - The general bound's assumptions are now stated.
7. **This file.** It was cited before it existed.

## Not verified

The verifier could not resolve the prior-art DOIs offline. They had been resolved through Crossref earlier in this session, and four wrong DOIs were replaced. The papers themselves were not read in full, and each is marked as such.
