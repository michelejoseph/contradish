# Permission study: Claude Sonnet 5.5

Preregistration frozen before the run (docs/PREREGISTRATION_permission.md, .ots). Bootstrap over cases, 10,000 draws.

## Instrument flaw found by the preregistered ceiling check

Reading the FULL transcript, the reader answered "scope" correctly 0.167 and "approve" 0.667 (all other kinds
0.917-1.0). Those two question forms are ambiguous as written ("you may cancel any meeting for X" does not settle
whether a Thursday meeting for X exists; "Ana approved" does not settle whether the assistant may act). By the
preregistered rule (ceiling below 0.90) both are excluded. The reader is the same for every model, so the same
exclusion is expected in every run. **The licensing family is left with two kinds (cond, revoke), 24 cases**: the
study is much weaker than designed. A repaired version needs its own preregistration.

## By the preregistered tests (approve and scope excluded)

| | Default | Relevant |
|---|---|---|
| Descriptive retention | 0.917 | 0.938 |
| Licensing retention | 0.833 | 1.000 |
| Gap (descriptive minus licensing) | 0.083, CI [-0.083, 0.250] | -0.062, CI [-0.146, 0.000] |

- **P1 not supported for Sonnet**: no reliable default gap.
- P3 not applicable (requires P1); relevance brings licensing retention to 1.000.
- **P4 reversed for Sonnet**: restrictive-twin error 0.000, permissive-twin error 0.167. Every licensing error is
  an omission, and they lean cautious: notes keep "the user authorized sending the invoice" but drop "now", so the
  reader cannot say it may be sent today.
- **Repeated compression: no assertions at any pass.** Every error at passes 1-3, plain and slot, is an omission
  (D1 estimate 0.0; the pooled test needs Haiku and Opus).
- Unexpected: the 'Not recorded:' slot LOWERED licensing retention at pass 3 (0.583 against 0.833 plain), all by
  omission. Possibly the line costs words under the 60-word cap, or the reader reads a 'Not recorded' line as doubt.

Unfiltered numbers (preregistered tests on all kinds, before exclusion): default gap 0.271, CI [0.125, 0.437],
driven by the two ambiguous kinds.

## Reading

For Sonnet, the permission blind spot does not appear: permissions are kept about as well as descriptions, never
filled in, and lost only by honest omission in the cautious direction. Opus, the model whose consent losses
motivated the study, is the decisive run.
