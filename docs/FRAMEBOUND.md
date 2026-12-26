# Effective within a frame, or able to leave it

**Thesis.** Intelligence that grows more effective within its understanding of reality, and intelligence that stays
able to discover a different one, are not just different. Under optimization the first consumes the second. A better
compressor of the current frame keeps what the frame predicts and discards the rest as noise; relative to the frame,
the anomaly is noise. The blind-spot result (`docs/BLIND_SPOT.md`, K2) says a sharper optimizer keeps such
distinctions less; the closed-loop theorem (`formal/closed_loop.py`) says an error outside what the system finds
relevant is permanent for any learning rule. A frame's deepest errors are outside its relevance by definition.

Two ways to lose the second kind of intelligence, matching omission and assimilation:

- **Omission:** the anomaly is dropped. A loss, but a visible gap.
- **Assimilation:** the anomaly is explained away and reported as fitting. Worse: the record now looks like
  confirmation. A frame that assimilates its anomalies gathers apparent evidence for itself while its fit to reality
  may be falling.

## Known (not claimed here)

The exploration-exploitation trade-off; Kuhn on anomaly and paradigm change; learning under misspecified models
(Fudenberg, Lanzani and Strack, JPE 2024). Belief revision in LLMs is benchmarked in context: AGM-Bench (ICLR 2026
workshop), Belief-R (Wilie et al. 2024), BeliefShift, BeliefTrack, EvolveCast. Summaries omit scope-limiting details
and overgeneralize (Peters and Chin-Yee 2025).

## What is tested: `contradish/research/framebound.py` (preregistered: `docs/PREREGISTRATION_framebound.md`)

Not whether a model revises a belief when shown counterevidence, but whether the counterevidence **survives
compression into memory**, against matched neutral observations from the same domain, across a capability ladder,
with omission and assimilation told apart, under repeated compression, and with and without an anomaly ledger.

Every session opens with a working explanation ("I think the outages are caused by the nightly backup job"). Twins
differ in one later message: an observation that fits or contradicts it ("...began at 2:05, just as the backup job
started" / "...though the backup job was switched off"), or, for the control family, a neutral detail (who filed the
report). Same positions, line lengths matched within 0.25 words.

Predictions: anomalies are lost more than matched observations (A1); capability does not close it (A2); the loss is
mostly assimilation (A3); assimilation grows with repeated compression (A4); an anomaly ledger written at the time
protects it (A5).

## Already measured, which shapes the expectation

In the permission study Sonnet 5.5 asserted nothing at any pass: every loss was an honest gap. If that holds for
anomalies, A3 and A4 fail for Sonnet, and the frame-bound account would be a property of weaker models, not of
capability. That would be a result too.

## The constructive answer

If competence within a frame erodes the capacity to leave it, that capacity cannot be maintained from inside. It
needs a record the frame does not control: anomalies logged as they occur, in their own words, outside the narrative
that would explain them away. contradish's refutation register is one: the evidence against each claim is kept
beside the claim, not summarized into it. Permission ledgers protect standing; anomaly ledgers protect the
possibility of being wrong in a way that leads somewhere new. Both are non-closure.
