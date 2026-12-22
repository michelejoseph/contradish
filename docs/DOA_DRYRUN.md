# Accumulated assurance over published authority documents: an exploratory dry run

`python contradish/doa_dryrun.py` (offline, no model calls; results in `docs/doa-dryrun.json`).

**Status: exploratory.** These results do not confirm compounding, commercial defensibility or deployment safety.
- Ten models were encoded by hand, by one author who had read all ten before the processing order was drawn, so the discovery order is simulated rather than blind.
- Source text was read through fetched summaries, not the documents themselves.
- Policies are treated as **specifications**, not as evidence of what the institutions actually do.
- Every ambiguity, missing item and assumption is recorded in `data/doa_dryrun/models.json` rather than resolved.

## Question
Do guarantees established earlier make new guarantees easier to **discover**, construct or verify? And does that advantage survive a competitor who has the full architecture, the same public documents, the same checkers and a larger budget?

## Four levels, kept apart
| Level | Definition here | Result |
|---|---|---|
| Storage | a grant shape in the new document was already stored | rises from 0 to 0.33–1.0 by documents 3–10; a lookup, not inference |
| Reuse | a check learned from an earlier document fires on the new one | 0 → 1–4 per document |
| Discovery | the document yields a check not known before | 4, 2, 4, 2, 0, 2, 1, 0, 2, 4 per document: no upward trend |
| Compounding | discovery possible only because an earlier **learned** (not architectural) check was known | 2 events: amendment counting (needed the aggregation-basis check) and unregulated designees (needed the role-equivalence check) |

## The competitor
The competitor is given the architecture and all ten documents, and processes documents in random order under a budget counted in document-processings (500 draws per budget).

| Budget (document-processings) | Share of the closure recovered | Work vs our single pass |
|---|---|---|
| 1 | 0.17 | 0.07 |
| 5 | 0.59 | 0.44 |
| 10 (one pass) | 0.95 | 1.04 |
| 15 | 0.98 | 1.70 |
| 20 (two passes) | 1.00 | 2.38 |

**Our own single pass** learned 21 of the 23 checks in the closure; two passes reach the closure. The two it missed are the prerequisite-dependent ones, met before their prerequisite: 79% of random orders miss at least one.

**Finding:** where all sources are shared, accumulated checks are reproducible by replay at about **2.4× our work**. Second-order discovery exists, but it is an ordering effect that a second pass removes. The advantage is bounded by the cost of processing public documents, and that cost falls as intelligence improves. This is evidence of **erosion** for public-source assurance, in a hand-built toy.

## Verification cost
For the gap check, a boundary lemma cut evaluations from 32,228 (amount enumeration) to 221, with the same verdict on all ten documents. That lemma is **architectural**, so the competitor has it too. It is not an accumulated advantage.

The first enumeration grid also missed an exact boundary (SFASU's "under $5,000"). That was a range-definition error in my code, not the grid, and it was corrected; the two methods now agree everywhere.

## Base guarantees across the ten specifications (70 checks)
| Status | Count |
|---|---|
| holds | 17 |
| partial | 7 |
| conditional on instruments | 3 |
| open (unbounded grants) | 1 |
| unspecified (spec silent) | 42 |

The specifications leave most guarantees **undetermined**. Only someone with standing can fill such gaps; computation cannot.

## Missing evidence versus missing authorization
60 cells (10 documents × 6 operation classes):

| Status | Cells | Removable by more assurance? |
|---|---|---|
| envelope already determinate | 6 | – |
| needs evidence (a delegation instrument, a renewal, a referenced document) | 16 | **yes**: records or attestation |
| needs authorization (board, quorum, a named approval) | 12 | **no**: a legitimate human decision |
| needs interpretation (ambiguous spec) | 7 | **no**: its owner must decide what it means |
| unspecified (spec silent) | 16 | **no**: its owner must decide whether and how to allow it |
| prohibited | 3 | no |

Of the 42 recorded ambiguities, 32 need an authorization-type resolver (an owner deciding) and 10 need evidence.

**Ceiling:** at most 16 of 54 non-determinate cells (30%) can be moved by computational or evidential assurance. The rest need a decision by someone entitled to make it.

## Design of the eventual experiment: does capability erode or amplify accumulated assurance?
**Factors:**
- **capability level** *c*: at least three model generations or tiers, fixed and dated;
- **library** *L*: none, or ours accumulated on development data;
- **competitor reconstruction budget** *B*: 1×, 4×, 16× and 64× our spend, with the complete architecture, all legally reusable source documents and the checkers;
- **source class**:
  - *public* (replayable);
  - *non-replayable*: customer-confirmed resolutions, exposure records, confirmed interpretations, only where rights allow.

**Outcomes per held-out document family:**
- verified guarantees found;
- counterexamples found;
- **unsound guarantees** (claimed and wrong), by independent recount and human adjudication on a sealed subset;
- cost to closure;
- evidence-versus-authorization typing accuracy;
- correct minimum-assurance plans.

**Quantities:**
- Advantage A(c, B) = ours(c, L) − competitor(c, B).
- Replay cost R(c) = the smallest B at which A ≤ 0.
- Library uplift U(c) = ours(c, L) − ours(c, none), at matched spend.

**Erosion** means R(c) and U(c) fall as c rises. **Amplification** means they rise. Prediction from this dry run: erosion on public sources. The open question is whether non-replayable sources hold R(c) high, or raise it, as c rises.

**Splits:**
- development: university delegation-of-authority documents;
- discovery: public sector and nonprofit;
- sealed evaluation: a held-out family, never touched until preregistration.

The number of held-out families for 80–90% power on a 20-point effect is to be computed by simulation with clustering before preregistration.

**Not yet:** this needs paid model calls and Michele's approval.
