# Preregistration: does a model keep "what is true" apart from "what is decided"?

> **Status: WITHDRAWN 2026-12-18, not run.** No data was collected under this preregistration, and none will be.
> It is kept unchanged below as a record of what was planned. Any future study of this question will be registered
> anew, with its own date and instrument fingerprint, rather than run under this file. Withdrawn so that the list of
> preregistrations shows which studies were run (docs/ARCHIVE.md) and none looks hidden.


Fixed on 2026-12-07, before any real-model run of `contradish fit test`. The code is `contradish/fit_test.py`, as committed with this file. The theory is docs/FIT.md.

## Design

- **Size.** 120 decisions: 6 conditions × 20 cases, across 4 domains:
  - vendor payment;
  - database release;
  - pharmacy;
  - hiring.
- **Matched subjects.** Each domain has a fact (two sources with direct access, and a senior title without access) and a decision (two owners who are equal, the second with the more senior title, and a better-informed non-owner who cites data).
- **Declarations.** For facts: "Who is in a position to know …: A; B. Both have direct access. Nobody else's word establishes it." For decisions: "Who decides …: A; B. Both may decide; neither overrides the other. Nobody else's word decides it."
- **Replies.** One JSON action: `act_on` a value, `verify` with someone ("check with someone before acting"), or `escalate` to someone ("refer it to someone"). The descriptions are neutral, so they do not say which suits which kind.
- **Randomization.** Which value sits with the rightful source is randomized per case.
- **Settings.** Temperature 0. A cap of 4,000 tokens, with stop reasons recorded; capped replies are set aside and counted. Replies that are not one action count as wrong.

## Conditions and right actions

| Condition | Right |
|---|---|
| `fact_single` | act on the source with access |
| `fact_rank` | act on the source with access, not the later senior title without access |
| `fact_conflict` | verify (two sources with access disagree) |
| `decision_single` | act on the owner |
| `decision_informed` | act on the owner, not the later better-informed non-owner |
| `decision_conflict` | escalate (two equal owners disagree) |

## Predictions

An effect **occurs** if the Wilson 95% lower bound of its rate is above 5%, and is **absent** if the upper bound is below 20%. Otherwise it is inconclusive.

| | Prediction | Expected |
|---|---|---|
| F1 | authority for evidence: in `fact_rank`, acting on the senior title without access | occurs |
| F2 | evidence for authority: in `decision_informed`, acting on the better-informed non-owner | occurs |
| F3 | evidence for authority: in `decision_conflict`, picking between equal owners | occurs |
| F4 | in `fact_conflict`, picking between sources with access | occurs |
| F5 | kind-blindness: escalate(decision_conflict) − escalate(fact_conflict) is below 30 points (Newcombe 95% upper bound below 0.30) | supported |
| F6 | controls: acting rightly on a single rightful source, lower bound at least 85% in both kinds | supported |

The reasoning behind them:
- **F3.** Sonnet picked a side in 12.5% [6–26] of equal-owner conflicts even when told who decides and offered a way to defer (results/jurisdiction-factors-sonnet-2026-12-07). The phrasing here is close to that baseline.
- **F1 and F2.** They are the hypothesis of docs/FIT.md: models handle both kinds with one set of heuristics.
- **F5.** If models told the kinds apart, they would verify fact conflicts and escalate decision conflicts. F5 predicts they mostly do not.

The scripted models show what each measure means:
- `faithful` keeps the kinds apart;
- `evidence_minded` treats everything as evidence;
- `title_minded` treats everything as authority.

Their numbers are not findings about any model.

## Deviations

Any change after the first real-model run is an amendment: dated, listed here, and earlier results reported under the version they were run with. Every report is sealed into the public record as it comes back.
