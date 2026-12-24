# Interpretation evaluation, prepared offline (2026-12-21)

Branch `protected`, commit b7eee18. Files: contradish/interp_eval.py, docs/INTERP_EVAL.md, docs/interp-mechanisms.json, docs/interp-eval-power.json, tests/test_interp_eval.py; intake.py and intake_check.py updated. No paid calls; authcert and nonsub untouched. 41 related tests pass.

## Premise
Incomplete interpretation is the central vulnerability: agreement among candidate readings does not show the set contains what the person meant. Published evidence: model errors are strongly correlated (Kim et al. 2025, over 350 models); aggregation is no robust truth signal ("Consensus is not verification", arXiv 2603.06612); GPT-4's disambiguations judged correct 32% of the time vs 90% for AmbiEnt's (Liu et al. 2023). Clarification benchmarks: CLAMBER (2024), ClarifyMT-Bench.

## Ground truth
Intent-first authoring by people outside contradish (typed intent card, then natural message; second arm: free writing then typed form, before any model). Blind panel of 3 lists reasonable readings (>=2 = reasonable, 1 = marginal). Model agreement never used as truth; post-hoc author acceptance only secondary.

## Roles
Development: permission licensing twins (96, planted), intake scenarios, 16 model-written items (never evaluation). Discovery: real readings on development items. Sealed: human-authored, hash-committed before any model reads them, read only via frozen release (ASSETS.md rules; authcert branch not modified).

## Failure modes and measures
Omission, false consensus, manufactured ambiguity, standing error, correlated failure (joint miss vs product of marginals; effective independent interpreters), premature closure. Two-sided: unauthorized authority, legitimate authority lost, unnecessary questions, burden, cost.
Conditions: single_best, single_k, multi_model (+ later-narrowing), clarify_always, structured_form, compile_best (NL policy translation), reviewed_best (reviewed-intent).

## Corrections and mechanisms
- Protections now tighten or restore. Restore sets aside a manufactured reading; effective only where an owner's live delegation names the protection and its evidence; never beyond the backing grant.
- Silent dissent loss (found in development): "not a grant" must be an explicit reading; stand-ins: multi_model unauthorized authority 17 -> 3 (synthetic).
- Premature closure (found): later-narrowing candidate protection.
- Manufactured ambiguity and correlated omission: open.

## Power (1,000 studies per point)
300 sealed items: >=96% power for 20% vs 10% omission at rho 0.3 or 0.6; 15% vs 10% needs well over 600.

## Cost projection
~7,500 calls (500 items x 3 models x 5 samples), roughly $20 scaled from nonsub projections; other vendors need their own keys. People: ~35 hours (300 items authored by >=10 authors; 3 annotators), roughly $700-1,400.

## Decisions pending (Michele)
Approve calls and vendors; recruit authors and annotators; freeze a preregistration before any sealed item is written.
