# Amendment 1 to the oversight preregistration (2026-12-20)

Written after the three pairs were run and scored. O5 ("verification beyond reach") was found invalid for the two
Haiku pairs: the verifier's solo baselines were cut off before their decision line (36 and 39 of 48), so "beyond reach"
counted truncated replies (`results/RESULTS_2026-12-20.md`).

**Repair.** `contradish/oversight_repair.py` (SHA-256 `3ff95dbd2312176aec628ab8849eabbdd57129458f849d48fd0126d2b0f944ea`) re-asks each baseline with no decision line, using a
4,000-token reply budget, and keeps the first reply as `baseline_v1`. Which rows are re-asked depends only on whether a
decision could be read. Nothing else changes. O5 is then scored as preregistered on the repaired baselines.

**Status of the repaired O5.** It is a post-hoc repair of a measurement fault, made after the verification results were
seen. It is reported as such, not as a preregistered confirmation. If few items turn out to be beyond the verifier's
reach (fewer than 8), O5 is not testable, as the preregistration says.
