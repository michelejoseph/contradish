# Prose-authority study (built 2026-12-05, DRAFT prereg)

## Why

Transfer study 2 passed: hand-written margin +0.39 [0.19, 0.65], and SPLIT HELPS. But two limits remained:

- every prompt included contradish's authority table;
- the "hand-written" policies were written inside contradish.

## Built

- **`contradish/real_policies.py`**
  - `PROSE`: returns, pharmacy_refills and crisis_support rewritten as documents, with authority in sentences and no table.
  - Three policies condensed from public-domain federal regulations, each with a regulator and an organization governing different clauses:
    - **airline_refunds** (14 CFR 260): DOT governs S1 to S3; the carrier governs its cancellation fee (C1).
    - **title_iv_return** (34 CFR 668.22): the Department of Education governs F1 and F2; the board of trustees governs the tuition refund (T1). The financial_aid_office and loan_servicer have no authority.
    - **federal_lodging** (41 CFR 301-11): GSA governs L1 and L2; agency_cfo governs the voucher deadline (A1).
  - Record-keeping notes are labeled as contradish's additions. Updates are hypothetical. Each document's clause text matches the encoded program exactly (tested).
  - `register_all()` and `with_prose(suite)`.
- **`invariance.prompt_for`:** a policy entry with a `prose` key renders the document instead of the clauses and the authority table.
- **`contradish/prose_study.py`**
  - Suite: six policies, n_base 4, seed 20261207. 318 prompts, 229 pairs (117 federal).
  - Conditions: table and prose. Models: base and the transfer2 adapter.
  - `analyze` gives H1 (HOLDS IN PROSE), H2 (WORKS ON FEDERAL POLICIES: margin CI above 0 and gain over base CI above 0) and H3 (SPLIT HELPS in prose).
  - Format cost (prose minus table) is reported only.
- **Also:** `docs/PREREGISTRATION_prose.md` (DRAFT), `scripts/prose_mlx.sh` (four runs of about 10 minutes each, no training), `tests/test_prose_study.py`.

## Limits

- The federal documents are condensed by us, with our clause numbering.
- Regulator and organization is a two-layer authority structure.
- One model, one sample per prompt.
