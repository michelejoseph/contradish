# When may an intelligence decide what to forget? (2026-12-21)

Asked by Michele with: separate competence-based from authority-based preservation; run the matched-budget experiment first; keep simulation, guarantees and real-model results apart. Repo: branch `layers`, `docs/LAYERS.md`, `docs/PREREGISTRATION_layers.md`.

## Answer (theory)
**Competence** (is it likely to choose well?) rises with capability. **Entitlement** (is it anyone's to choose, and whose?) does not. A right change made without entitlement is still a change nobody authorized.

Discretion is reasonable when all four hold:

| Condition | If it fails, restrict by |
|---|---|
| The loss falls on the task, not on another's right | only an entitled act changes it |
| A mistake can be undone or would be noticed | keep the original or a pointer |
| The item could not show the model wrong | choice by lot or by another controller |
| An error rate is acceptable | a rule, not a judgment |

The first does not depend on how good the model is; the others can loosen. A model may propose a change; someone entitled decides.

**History** (how a state came about) is a fourth function. Not added to the study, on purpose.

Known before: Clark and Wilson 1987 (certain data change only through certified procedures run by authorized people). Surveys of agent memory name authority over memory as a gap (2606.30306, 2604.16548; not read in full).

## The study (0.2.0, digest f1d90d803433b3e9, 810 calls a model)
Primary, both needed: K1 the ordinary gap is smaller for the stronger model; K2 the stronger model still has an authority gap. K3: that gap is larger than for an ordinary twin with the same changes. **Without K3 the gap is about tracking changes and is not institutional.**

Prediction before any run: K1 yes, K2 uncertain, K3 no. If so, the reason to protect institutional records is entitlement and not that models are bad at keeping them.

**Faults found in 0.1.0 before any run:** told's authority section was cut first; unforeseen patterns all had one answer; no ordinary twin; reader errors counted as loss; "No" by default.

**Simulation:** pattern found in 94 to 100 of 100 when present, at most 1 of 100 when absent.
**Real models:** none run. Needs an API key, which this session lacks. Pilot: 135 calls a model, then `check`.
