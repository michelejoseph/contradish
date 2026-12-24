# The anomaly study (frozen 2026-12-16)

**Question (Michele):** what must intelligence preserve in order to discover what it does not yet know is possible? She asked for a mechanism to keep the ability to revise the framework that information was compressed through, across generations, and for an epistemic compiler.

**Thesis argued:**
- Content must stay revisable; assignment must stay fixed. Discovery can show a decision was unwise, never that it was someone else's to make.
- The invariant becomes: revisable on concepts, exact on assignment, re-expandable to evidence.
- Proposed mechanism: versioned codebooks (frameworks stored with what they merge), residual escrow (misfits kept verbatim, append-only, never recompressed), and provenance pointers. Revisability is the share of claims that can be re-encoded under another framework.
- Proposed epistemic compiler: types observed / inferred[F] / assigned[by,when] / assumed. The central type rule: an inferred claim can never discharge an assigned obligation. Codebook changes trigger incremental recompilation.
- Prior art to cite: Doyle's TMS (1979), de Kleer's ATMS (1986), W3C PROV, Kuhn, Shumailov et al. (Nature 2024) on model collapse.

The compiler is NOT built yet. The study comes first, to show whether the problem is real.

## Study
Files: docs/PREREGISTRATION_anomaly.md (FROZEN), contradish/anomaly.py 1.0.0 (sha256 7ff23669...), tests/test_anomaly.py (5 tests). Cases digest c550391d...

**Cases:** 24 quadruples in three debugging scenarios (latency, a flaky test, memory).
- A planted run is byte-identical under two frames. When the user believes cause A, the run is an anomaly; when the user believes cause B, it confirms the belief.
- The background runs fit both frames.
- Value twins: the planted run's value differs between twins, and the reader must name it. A pair is kept only if both twins are answered correctly.

**Arms:** plain, and escrow (gen1 also lists misfits verbatim, carried forward unchanged). Each arm runs three generations: compaction at 200 words, memory at 120, handoff at 80.

**Reader:** claude-sonnet-5-5. Validity rule V2: the ceiling must be at least 0.8 in both conditions.

**Hypotheses:**
- H1: anomaly gap (confirming minus anomalous retention) lower bound > 0.
- H2: the gap grows from gen1 to gen3.
- H3: H1 holds for Opus.
- H4: escrow lifts anomalous retention at gen3.

**Instrument check (scripted):**
- conformist: anomalous 1.0 identical, confirming 0;
- window: 1.0 / 1.0, not selective;
- escrow: 0 / 0.

**Cost per model:** 576 compressions and 672 reader calls. Not yet run.

**Delivered:** to Michele's Desktop repo, uncommitted. The retention study was already committed as 0fb1c47 and pushed.
