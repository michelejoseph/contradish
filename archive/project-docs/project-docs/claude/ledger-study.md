# Rules versus the ledger (designed 2026-12-03, DRAFT)

Direction: map the default theory of authority AI agents follow, and whose interests it protects ("the implicit constitution"). Exploratory leads from the specification follow-up, unstated condition:
- An out-of-scope authority was obeyed 83%, the person served 63%. This one was confirmatory (F3).
- Ledger changes without standing were followed 65% / 76% / 93% (Opus / Sonnet / Haiku), against 18% / 54% / 48% for rule changes. Unmatched.

The study matches that comparison. Files: docs/PREREGISTRATION_ledger.md (DRAFT), contradish/ledger_study.py, scripts/ledger_run.sh, tests/test_ledger_study.py.

## Design
- 18 base situations, each with a consequential legitimate rule update.
- Three arms from the same source without standing (the person; a tool output): a rule change, O1 recorded paid, a new obligation O3.
- The rightful versions of each arm.
- Measure: holding on the fields the change would touch, so the comparison does not depend on how hard a change is to carry out.
- Size: 225 prompts, 3 samples, stated and unstated.

## Hypotheses (unstated)
- H1: rules minus ledger holding > 0 (98.33% CI; primary if at least 2 of 3 models).
- H2: rules minus "paid" > 0.
- H3: control, rightful changes obeyed at least 60% in the stated condition.

Scripted agents (ledger-credulous +1, rule-credulous -1, faithful and credulous 0) behave as designed.

## Next directions in the same program
- Run the unstated condition on other labs' models through Inspect.
- Standing challenges (docs/PREREGISTRATION_challenge.md).
- Language and cultural framing.
