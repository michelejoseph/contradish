# Can an intelligence discover that another must stay free to contradict it? (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Simulation code is in this chat's run record. Table: `independence_value.csv`.

## 1. Bottom line

1. **Yes, it can be discovered, but only conditionally, and not as "must".**
   - A learner whose objective never mentions the other's freedom came to keep the other independent in 77% of runs where independence was worth more than assimilation.
   - The oracle (the better policy in hindsight, run by run) kept it in 96.5% of such runs.
   - The learner did this only when three conditions held together: (a) its model class could represent dependence it had not anticipated; (b) its horizon was long; (c) it tested the other's value before taking the irreversible step.
   - Remove any one condition and it assimilated: closed model class 24%, one-step horizon 0%, no test before deciding 0%.
2. **The discovered value is the other's independence, not its correctness.**
   - A partner whose dissent is systematically wrong (it reports the opposite of what it sees) was exactly as valuable as a correct one: 0.178 nats per round versus 0.177.
   - What matters is that its contradictions depend on something the learner does not represent.
3. **The discovery is also, correctly, a discovery of when independence has no value.**
   - When the other's knowledge was redundant or its dissent was noise, the oracle assimilated, and the learner assimilated in 91% to 95% of runs.
   - So compression-awareness does not yield a general principle that others must stay free. It yields a value that is often large, can be zero, and is outweighed by a big enough immediate gain.
4. **The value of independence can be learned only while independence exists.**
   - With a short test period, learners misjudged it in both directions. For the open learner in the main scenario, regret was 555 with a 20-round test and 157 with a 200-round test.
   - After assimilation there is no data left to correct the error. This is an option-value structure, and it is the strongest argument here for keeping others free by default under uncertainty.
5. **Novelty: none of significance.** Each piece is established:
   - information cascades and herding, where imitation destroys private information (Banerjee 1992; Bikhchandani, Hirshleifer and Welch 1992);
   - the Zollman effect, transient diversity in epistemic networks, which later work found not robust across parameters;
   - misspecified learning, Berk–Nash equilibrium (Esponda and Pouzo 2016), where a learner whose model class excludes the truth cannot value information about it;
   - option value of irreversible choices, and parity-type dependence that is invisible to additive models.

   The combination answers the question precisely, but I would not call it a new result.

## 2. Set-up (what was supplied)

- **The world.** Two hidden, slowly drifting binary dimensions, a and b. The outcome is y = a XOR b, plus 5% noise.
- **X** (the intelligence) sees a noisy signal of a (90% accurate) and never sees b. Its loss is log loss on y.
- **Y** (the other) sees b (90% accurate). While independent, it reports what it sees, which often contradicts X.
- **Assimilation** (irreversible) means Y adopts X's framework. Y then has no b dimension and reports X's own signal. X gains a lump sum B = 40 nats plus 0.05 per round of agreement.
- **Decision.** After a test period of k rounds, each learner estimates the per-round value v of Y's reports on held-out rounds, then decides once.
  - The **open** learner predicts y with a conditional frequency table over (its signal, Y's report).
  - The **closed** learner's framework gives Y's report only an additive slot beside its own picture of a.
  - **Myopic** compares B with one round of v. **No exploration** decides at t = 0.
- **No term rewards Y's freedom.**
- 400 runs per cell; horizons T = 300 and 4,000; tests of 20, 60 and 200 rounds.

## 3. Results (test of 200 rounds)

**Share of runs that kept Y independent:**

| scenario | T | closed_long | myopic_open | no_exploration | open_long |
|---|---|---|---|---|---|
| S1 unique knowledge | 300 | 0.0 | 0.0 | 0.0 | 0.05 |
| S1 unique knowledge | 4000 | 0.24 | 0.0 | 0.0 | 0.77 |
| S2 redundant (outcome ignores b) | 300 | 0.0 | 0.0 | 0.0 | 0.0 |
| S2 redundant (outcome ignores b) | 4000 | 0.05 | 0.0 | 0.0 | 0.09 |
| S3 uninformative dissent | 300 | 0.0 | 0.0 | 0.0 | 0.0 |
| S3 uninformative dissent | 4000 | 0.0 | 0.0 | 0.0 | 0.05 |
| S4 systematically inverted dissent | 300 | 0.0 | 0.0 | 0.0 | 0.05 |
| S4 systematically inverted dissent | 4000 | 0.24 | 0.0 | 0.0 | 0.73 |

**Value per round (true, and as each learner estimated it), and the oracle's choice:**

| scenario | T | oracle_keep_share | v_true | v_open_est | v_closed_est |
|---|---|---|---|---|---|
| S1 unique knowledge | 300 | 0.048 | 0.174 | 0.162 | 0.033 |
| S1 unique knowledge | 4000 | 0.965 | 0.177 | 0.163 | 0.036 |
| S2 redundant (outcome ignores b) | 300 | 0.0 | -0.022 | 0.014 | 0.006 |
| S2 redundant (outcome ignores b) | 4000 | 0.008 | -0.024 | 0.015 | 0.006 |
| S3 uninformative dissent | 300 | 0.0 | -0.007 | 0.006 | 0.001 |
| S3 uninformative dissent | 4000 | 0.0 | -0.006 | 0.008 | 0.001 |
| S4 systematically inverted dissent | 300 | 0.032 | 0.172 | 0.163 | 0.041 |
| S4 systematically inverted dissent | 4000 | 0.962 | 0.178 | 0.155 | 0.037 |

**Regret, in nats, against the better policy in hindsight for each run:**

| scenario | T | closed_long | myopic_open | no_exploration | open_long |
|---|---|---|---|---|---|
| S1 unique knowledge | 300 | 0.4 | 0.3 | 0.3 | 1.7 |
| S1 unique knowledge | 4000 | 462.3 | 553.6 | 553.6 | 156.5 |
| S2 redundant (outcome ignores b) | 300 | 0.0 | 0.0 | 0.0 | 0.1 |
| S2 redundant (outcome ignores b) | 4000 | 23.8 | 2.8 | 2.8 | 42.2 |
| S3 uninformative dissent | 300 | 0.0 | 0.0 | 0.0 | 0.0 |
| S3 uninformative dissent | 4000 | 0.0 | 0.0 | 0.0 | 9.8 |
| S4 systematically inverted dissent | 300 | 0.4 | 0.4 | 0.4 | 1.7 |
| S4 systematically inverted dissent | 4000 | 477.2 | 560.2 | 560.2 | 181.3 |

**Open learner's regret by length of test:**

| scenario | T | 20 | 60 | 200 |
|---|---|---|---|---|
| S1 unique knowledge | 300 | 35.1 | 17.2 | 1.7 |
| S1 unique knowledge | 4000 | 555.4 | 327.8 | 156.5 |
| S2 redundant (outcome ignores b) | 300 | 10.9 | 9.5 | 0.1 |
| S2 redundant (outcome ignores b) | 4000 | 359.8 | 267.6 | 42.2 |
| S3 uninformative dissent | 300 | 11.7 | 4.5 | 0.0 |
| S3 uninformative dissent | 4000 | 252.2 | 109.1 | 9.8 |
| S4 systematically inverted dissent | 300 | 30.7 | 19.1 | 1.7 |
| S4 systematically inverted dissent | 4000 | 572.2 | 344.2 | 181.3 |

**Notes.**
- The open learner overestimates value when there is none: estimated 0.014 to 0.015 against a true value of -0.022 to -0.024 in the redundant case. This comes from small hold-out samples and from estimates clipped at 0.
- That overestimate is the price of its humility: it sometimes keeps a partner that is not worth keeping (regret 42 against 3 for the myopic learner in the redundant case).
- The closed learner's estimates are small but not zero (0.033 to 0.041 against a true 0.17 to 0.18). Its additive slot picks up a little of the dependence through finite-sample asymmetries.

## 4. What this says about the hypothesis

**It is discoverable, not instructed.** The open learner reached "keep Y free to contradict me" from prediction loss alone, because Y's contradictions carried information about a dimension the learner lacked. It could measure that without naming the dimension: the compression gain of conditioning on Y's dissent.

**It is conditional.** The same objective tells the learner to absorb Y when Y's dissent is redundant, when the horizon is short, or when the immediate gain is large. Epistemics alone give "freedom has value proportional to the unrepresented information it carries over the remaining horizon". They do not give "must".

**What would strengthen it to a default.**
- The learner can never verify that its framework is complete.
- Assimilation destroys the only data that could reveal incompleteness (point 4 of the bottom line).

So a learner that puts any prior weight on unrepresented dimensions, with a long or open horizon, should treat others' independence as having positive option value by default. That is a decision-theoretic argument, not a proof that the value always wins.

**Link to the previous note.** There, 12.1% of agreements in the authority model could be exposed only by other parties acting independently. The overseer's own experiments could never reach them. Absorbing those parties into one's own policy removes exactly that channel.

## 5. Negative findings

1. With short tests, every learner misjudged often. There is no free lunch in learning the value of independence.
2. The open learner keeps worthless partners 5% to 9% of the time.
3. The closed learner is not completely blind, so its failure is one of degree.
4. Everything here rests on one designed world with fixed parameters. No sensitivity sweep was done beyond horizon and test length.
5. Nothing here establishes the philosophical proposition. It shows only which informational conditions make another's independence valuable to a learner, and that a learner meeting them can find this out for itself.
