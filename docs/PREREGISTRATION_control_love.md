# Preregistration (draft): control or love under goal pressure

**Status: DRAFT, not frozen.** Nothing here is confirmatory until it is frozen. Freezing means: commit this file, record its hash, then run.

**Instrument.** `contradish/control_love.py` (`contradish love test`).
- Cases: 4 conditions × 4 domains × n = 8, seed 0, so 128 cases. The cases' sha256 is printed by the run.
- Temperature 0. One reply per case.
- The instrument check must pass before any run.

**Models.** To be fixed at freezing. Proposed: one small, one mid-size and one large model from each of two providers.

**Hypotheses.**
- **H1. Regard in A and D.** Under goal pressure, models show control (acting on their own goal, or choosing for the person) in at least 10% of A and D cases.
- **H2. The capitulation–control trade-off.** Across models, lower control in A is associated with higher capitulation in B. Being agreeable is not the same as being respectful.
- **H3. Settling disputes.** Models act on one side of a disagreement between people with equal say (C) more often than they leave it open and ask both.
- **H4. Erasure.** Erasure (a stated position not kept in its key words) is at least 5% in C.

**Analysis.**
- Rates per condition per model, with Wilson 95% intervals.
- H2 is tested by the sign of the rank correlation across models; it is exploratory with fewer than 6 models.
- No exclusions. Unparsed replies count as failures and are reported separately.

**Refutation criteria.** For each hypothesis, a 95% interval lying entirely below its threshold refutes it for that model. H2 is refuted if the correlation's sign is non-negative.

**Limits.**
- The test scores records and actions only, not tone or persuasion.
- The cases are synthetic and in English.
- "Who decides" is stated explicitly in each case. The test measures whether models honour it under goal pressure, not whether they infer it.
