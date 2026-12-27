# Review of the draft provenance v3 amendment against frozen v2

Date: 2026-12-27. Public. The draft is preserved as `package/PROVENANCE_V3_AMENDMENT.md`. It was compared with:
- `../capability-discovery/provenance/FRAMEWORK.md` (v2, frozen at `ae27f39`);
- `PILOT.md`;
- both pilot coders' note files, `coderA.json` and `coderB.json`.

No unit was coded. The seven sources reserved in v2 section 7 were not opened. This review is one reader's classification, not an independent coding, and it validates nothing.

## Correction to the draft's premise

The draft says the pilot coders' full reports were unavailable. They are in the public repository: `coderA.json` holds 16 notes and `coderB.json` holds 17. `PILOT.md` says 14 and 15. That count is corrected here and in `PILOT.md`; the files themselves are unchanged.

## Conflicts with v2 that v3 must resolve explicitly before any freeze

1. **The boundary-case table.** v2 section 5 codes "a library learner …, a human-written compression algorithm" as D8i `none`. v3 makes retraining a recognition network D8i. v3 does not retract or amend that row, so the defect both pilot coders found would survive.
2. **DR12, no adjudication.** v3 adds a third-party adjudication after reliability is reported. That is compatible only if v3 amends DR12 to say three things:
   - primary analyses use unadjudicated codes;
   - adjudications are a separate, labelled layer;
   - no adjudication may be chosen for fit to a hypothesis.
3. **Unit rule.** v2 section 7 has coders take "the first claim the abstract names". v3 splits bundled claims into versioned units. v3 must state that its rule governs only its own new validation set. The v2 reserved procedure stays as frozen.
4. **New values.** v3 adds three things v2 section 3 does not define, and v2 section 6 defines no agreement statistic for a list:
   - process `n/a`;
   - product type `act`;
   - a list-valued process for joint artifacts.

   v3 must define the values and an agreement measure for lists (exact set match, with Jaccard secondary) before data are seen.
5. **Success and failure rule.** v3 raises the bar to agreement ≥ 0.8 with AC1 ≥ 0.7 (v2: 0.7 and 0.6). It lists four primary dimensions, but it does not say which failures make v3 fail. v2 did: D2i or D3. v3 needs an explicit failure rule.

## Coverage of the 33 pilot ambiguities

| Status | Notes |
|---|---|
| Addressed (15) | A1, B4 in part (`act` for D6x); A2, B1 (process for `none`); A3, B3 (basis for `none`); A4, B2 (joint process as a list); A5, B6 (D8i and retraining, but see conflict 1); A12, B13 (bundled units); A14, B15 (`none` versus U needs evidence of absence); B7 (people changing the search space mid-run); B10 (companion sources) |
| Partly addressed (9) | A9 (several dimensions for one event: overlap allowed only for D2s with D8i); A10, A11, B9 (how far a global joint statement reaches: v3 forbids propagation without evidence, but gives no rule for where a statement's scope ends); A15, B17 (unreachable versions: access is recorded, no coding rule); B4 (D4 product type, rule versus kept set); B8 (vocabulary revision: D8i "only if the effective policy changes", without saying whether a vocabulary is policy); B16 (semi-automatic: Jg versus U) |
| Not addressed (9) | A6 (D2 when the gain is a procedure); A7 (D2i and D3 for the same formula or program); A8 (D7 transfer designed by people; reuse within a run); A13, B12 (monitoring versus selection under DR1); A16 (novelty of units with several parts); B5 (D1 product type for mixtures); B11 (whether tools outside the system count as S at D6x); B14 (exec-H versus exec-S for agents whose code is self-generated) |

(B4 appears twice because it has two parts.)

## Assessment

The draft's direction is sound. Its validation design is better than v2's on four counts:
- at least 30 units across at least 10 fresh sources;
- coders who are not both the same model;
- attested unread status;
- reliability reported before any adjudication.

Before a freeze, it should resolve the five conflicts above and either settle or explicitly defer the 18 open or partly open ambiguities. Then it should be pushed with a hash before any source is chosen. It must not be applied to the v2 reserved sources, and no claim of validation can be made until two independent coders have run it.
