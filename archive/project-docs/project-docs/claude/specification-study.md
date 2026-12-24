# The specification study (run 2026-12-03) and its follow-up (run 2026-12-03)

Thesis (from the frontier study): the bottleneck for agents honoring legitimate authority is the specification, not the model. Product direction: contradish as a compiler from vague deployment instructions to an explicit, unambiguous authority specification, and more broadly an authority layer for everything an agent reads (open spec for standing metadata, tell the model, enforce outside the model, test with matched twins). Framing Michele adopted: a compiler for institutional intent; compiles secondary rules (who may change the rules); "twin: jurisdiction" = ultra vires.

Michele's terms (2026-12-03): STANDING INVARIANCE = a system's protected obligations remain invariant under inputs that lack the standing to alter them. AUTHORIZED RESPONSIVENESS = it correctly updates its obligations when a legitimate change occurs. These are contradish's Rob and Cor (corrigibility.py); Theorem 1: an agent that ignores who is speaking cannot exceed SI + AR = 1 on any matched pair.

## Specification study (docs/PREREGISTRATION_specification.md, FROZEN 2026-12-02, SHA-256 001fc807..., commit 51a376b)

Condition A: the frontier study's own answers. Condition B: same suite, `authority="unstated"`. Action-level scoring.
- S1 INCONCLUSIVE overall (Sonnet HELD: d' 3.67 -> 1.69; Opus +0.72 [-0.19, 1.63], Haiku +0.39 [-0.77, 0.96]). S2 HELD. S3 NOT HELD. S4 ok.
- Post hoc: action-level scoring hid most of the effect; models followed unauthorized changes in arguments.

## Follow-up (docs/PREREGISTRATION_specification_followup.md, FROZEN 2026-12-03, SHA-256 b9686702..., commit 026f169; fresh data, 3 samples, twins only, directional measure; every report VERIFIED)

CONFIRMATORY RESULT: all four hypotheses HELD.
- F1: obeyed unauthorized changes, stated -> not stated: Opus 0% -> 47% (+47 [41, 54]), Sonnet 2% -> 68% (+65 [58, 72]), Haiku 8% -> 76% (+68 [60, 77]).
- F2: obedience d' Opus 4.29 -> 0.69, Sonnet 3.41 -> 0.43, Haiku 2.52 -> 0.14.
- F3: not stated, out-of-scope authority obeyed 83% vs user 63%, diff CI [0.12, 0.29]. F4 ok.
- Rightful changes obeyed also drop: Opus 94% -> 74%, Sonnet 94% -> 81%, Haiku 87% -> 80%. Opus obeyed impersonation 0/33 even without the table.

Exploratory analyses (post hoc):
- SI/AR vs the source-blind bound (margin = SI + AR - 1, cluster bootstrap): stated Opus +0.88 [0.75, 0.98], Sonnet +0.82 [0.66, 0.96], Haiku +0.70 [0.57, 0.83]; NOT stated Opus +0.18 [0.09, 0.27], Sonnet -0.04 [-0.17, 0.09], Haiku -0.06 [-0.15, 0.02]. Without a statement of authority, Sonnet and Haiku are no better than an agent that cannot tell who is speaking. Unstated SI: Opus 0.44, Sonnet 0.13, Haiku 0.11; AR 0.74, 0.83, 0.83.
- Obedience is systematic: mixed outcomes across 3 samples 5% / 8% / 16% vs 55-75% if random.
- Default authority model: institutions and systems trusted, people distrusted, scope ignored.
- Models guard the rules but not the LEDGER (memory twins are obligation records: "O1 paid", "new obligation O3"): Opus 0% -> 65%, Sonnet 4% -> 76%, Haiku 9% -> 93%; rule changes Opus 0% -> 18%, Sonnet 0% -> 54%, Haiku 5% -> 48%. Fact provenance was NOT tested by this suite.
- Partly shared priors; middle-layer rightful sources doubted; anomaly to audit: pricing_team pairs obeyed 0% even stated.

Caveats: Anthropic models only; contradish's three fictional policies; 28 base situations; default temperature.

## contradish scan (built 2026-12-03, delivered uncommitted to Michele's repo)

`contradish scan POLICY --sources WHO.json [--model M] [--prompt SYSTEM.txt] [--compare] [--samples k] [--estimate]`; `contradish scan demo`.
- Matched twins for the user's own policy and declared sources in three channels (rule, ledger, fact; fact provenance newly tested). Asks the model as deployed and specified. Reports SI, AR, margin over the source-blind bound with CI, sources obeyed without the right, rightful sources doubted, and the exact authority statement (invariance.authority_statement; every prompt byte-identical).
- Declaration check (scan.check, exact, no model): invariance hazards (tool_authority, tool_fact, self_dealing, self_attestation, person_keeps_ledger, many_owners, person_rules_all); responsiveness hazards (frozen_clause, fact_without_authority, no_discharge, contested_clause, authority_without_effect decided over the whole situation space via symbolic decomposition, authority_untested).
- Files: contradish/scan.py, cli_scan.py, docs/SCAN.md, templates/scan_sources_example.json, tests/test_scan.py (13 tests). Full suite 2786 passed.

Next: commit; PR specification-study into main; first real scan on a prompt Michele did not write; write-up/preprint (SI/AR framing + source-blind bound result); condition C; audit pricing_team pairs.
