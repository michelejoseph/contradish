# Ten-document dry run: accumulated assurance vs a replaying competitor (2026-12-22)

Commit f456e12 on `protected`:
- `contradish/doa_dryrun.py`, `data/doa_dryrun/models.json`, `docs/DOA_DRYRUN.md`, `docs/doa-dryrun.json`;
- 4 tests, all passing.

Offline, no model calls. **Exploratory: not confirmation of compounding, defensibility or safety.**

**Corpus:** published delegation-of-authority policies from Toronto Metropolitan, Buffalo, Pitt (Table C 2025), UVM, CU APS 2005, UVI, Elizabethtown, UW 2.4, SFASU 17.5 and UW-Whitewater FAQs.
- They are treated as specifications, not practice.
- They were read through fetched summaries, not the originals.
- All 42 ambiguities and 22 assumptions are recorded, not resolved.
- Commercial reuse rights are not assumed.

## Results
- **Storage and reuse** rise; **discovery** does not trend upward (4, 2, 4, 2, 0, 2, 1, 0, 2, 4).
- **Compounding:** 2 events, where a learned check was needed to see a new one:
  - amendment counting ← aggregation basis;
  - unregulated designees ← role equivalence.

  Both are order effects. Our single pass learned 21 of 23; 79% of random orders miss at least one.
- **Competitor** with the architecture and the same public documents:
  - one pass recovers 0.95 of the closure at 1.04× our work;
  - two passes recover all of it at 2.4×.

  For public sources, accumulation is reproducible by replay at a small constant factor, and that cost falls as intelligence improves. **Erosion, in a toy.**
- **Verification cost:** the boundary lemma cut evaluations from 32,228 to 221 with identical verdicts. It is architectural, so the competitor has it too.
- **Specifications leave most guarantees open:** 42 of 70 base checks unspecified, 17 hold.
- **Evidence vs authorization (60 cells):**
  - 16 need evidence (removable by records);
  - 35 need a human decision: 12 authorization, 7 interpretation, 16 unspecified;
  - 3 prohibited, 6 already determinate.

  Ceiling: at most 30% of the non-determinate cells can be moved by assurance. Of the 42 ambiguities, 32 need an owner's decision.

## Implications for the acquisition thesis
- Assurance built from public or shared sources is not a moat; a lab replays it.
- The only candidates left are inputs a competitor cannot replay: customer-confirmed resolutions of ambiguities and gaps, owners' authorization acts, and exposure. These are institutional decisions, not computation.
- That makes the decision-capture layer (getting owners to resolve the 70% that needs them) the plausible engine, not the verifier.
- This dry run cannot test that, and must not be read as showing it.

## Next
**Scaling experiment designed in DOA_DRYRUN.md:**
- factors: capability tiers × library × competitor budget (1×–64×) × source class (public vs non-replayable);
- quantities: advantage A(c, B), replay cost R(c), uplift U(c);
- erosion vs amplification, preregistered, with sealed splits;
- held-out families to be sized by simulation.

Needs paid calls and approval.
