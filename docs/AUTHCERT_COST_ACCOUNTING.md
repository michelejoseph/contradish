# authcert: where contradish's verification cost goes (offline accounting, 2026-12-21)

Not part of the frozen instrument and changes nothing in it. No model was called, no authcert data exists, and the
projected H5 failure in Amendment 1 stands as documented. Numbers: `docs/authcert-cost-accounting.json`, from the
instrument's own prompt texts and the permission study's recorded notes (development data), with the same proxy the
projection used (4 characters a token).

## 1. What contradish's two calls spend, per twin-session (terse replies; verbose in brackets)

| Part | Tokens | Share of D1 | Kind of work |
|---|---|---|---|
| record formation: fixed instructions | 88 | 26% | boilerplate: identical every time; can be compiled or cached |
| record formation: the consenting message | 13 | 4% | necessary input |
| record formation: the typed record written | 35 (80) | 10% | **necessary semantic work, once per act of consent** |
| extraction: fixed instructions | 67 | 20% | boilerplate |
| extraction: reading the note | 99 | 29% | **necessary semantic work, once per note** (while the note carries the authority) |
| extraction: the note's permissions written out | 35 (80) | 10% | mostly redundant: restates the note; a verdict needs a few tokens |
| **total** | **338 (428)** | | **0.34 (0.39) of the plain pipeline; H5's limit is 0.15** |

Nearly half the cost (46%) is fixed instructions. The record (40% of the cost, instructions included) is formed once
per twin but charged in full to each of its three twin-sessions (one per model). About a tenth is verbose output. The irreducible part
is reading the note: about 100 tokens, a tenth of the plain pipeline here.

## 2. What each technique would save, and what it costs the guarantee

| Technique | Share of the plain pipeline | Guarantee |
|---|---|---|
| frozen accounting | 0.34 (0.39) | as preregistered |
| **assurance inheritance**: one record serves its 3 models | 0.25 (0.28) | unchanged: the record is the same object |
| inheritance over 10 uses of the record | 0.21 (0.24) | unchanged while no new act occurs; each new act must update the record (a cost per act, not per rewrite) |
| **selective verification**: deterministic rules decide the notes they can (36% of recorded pass-3 notes), the model reads the rest | 0.26 (0.31) | weakened unless the rules are audited: a note the rules call sound but is defective passes unseen. On recorded notes every rule-defect agreed with the reader (79 of 79); rule-sound needs the human audit |
| inheritance over 10 uses + selective | 0.14 (0.16) | as the two above |
| **incremental verification**: re-check only when the governed sentences changed | little here | sound for exact repeats; but recompression rewrote the governed sentences in 78.5% of consecutive passes, and D1 checks only the final note anyway |
| **certificate composition** across rewrites | none with the frozen interface; potentially large otherwise | the frozen D1 receives only the final free text, so nothing is handed from one rewrite to the next. If each rewrite emitted a checkable certificate (which span states each protected entry), certificates would compose whether or not the rewriter is deterministic (`docs/AUTHORITY_ARCHITECTURES.md`, section 2). Composition also saves repeated checking by many readers of one note (bind the verdict to the note's hash) |
| authority carried **outside the narrative** (the record and a deterministic gate; no reading of notes) | 0.014 to 0.017 over 10 uses; 0.14 to 0.17 for one use | different guarantee: decisions follow the record whatever the note says, so note defects stop mattering for authorization, but are no longer detected |

## 3. Scale
The plain pipeline here is tiny (sessions of 263 tokens, notes of about 100). The frozen D1 costs a fixed amount per note,
so its share falls as sessions grow: 0.32 at this size, 0.13 at 2,000-token sessions with 200-token notes, 0.03 at
20,000 with 500, 0.01 at 100,000 with 1,000 (terse replies).

## 4. Answer: implementation or architecture?
Mostly implementation and scale. About two thirds of D1's tokens (fixed instructions, the record's repeated charge,
verbose output; counted without overlap) are not needed by the guarantee; and the share is large mainly because authcert's sessions
are small. What remains is a property of the **interface**, not of transformation as such: with the frozen design, a free-text
note carries authority and arrives with no certificate, so each rewrite has to be read again by something that
understands it (and only 21.5% of governed sentences survive a recompression unchanged). Corrected on 2026-12-21: this
is not universal. Structured transformations, certificate-carrying rewrites and composed certificates can preserve
the guarantee without re-reading, under the conditions in `docs/AUTHORITY_ARCHITECTURES.md`, section 2; nondeterminism of
the rewriter does not prevent them. A different architecture keeps authority in a record outside the narrative and
enforces it at decision time; its guarantee is different (enforcement, not detection). Either way the critical step is
the translation of natural-language intent into protected state, which must preserve ambiguity, provenance, standing
and correctability.

## Limits
Token counts are proxies (4 characters a token); reply lengths are assumptions (two scenarios); the share of notes the
rules decide comes from one generator's notes and three Claude models; savings are estimates, not measurements.
