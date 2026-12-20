# The structure of meaning degradation

Instrument: `contradish/degradation.py`. Preregistration: `docs/PREREGISTRATION_degradation.md`.

**Claim.** The degradation of meaning has a predictable structure. When a qualifying clause disappears, the reader does
not see a blank. They see a shorter text, and the shorter text implies something by default: speakers state the limits
that matter (Grice's maxim of quantity), so a grant with no stated limit reads as unlimited. **The consequence of a loss
is whatever the remaining text implies.** Because that rests on general properties of language, not on any domain or
any kind of mind, the same frozen rule should predict the consequences of loss in domains it has never seen, for human
and artificial readers alike.

## The rule (frozen before any domain is chosen)

| Property | Values | Predicted consequence of the loss |
|---|---|---|
| **P1: what absence implies** (coded) | permissive: a grant loses its limit | licensed behavior expands: unauthorized requests get executed |
| | restrictive: a prohibition loses its exception | legitimate action is refused |
| | none: the remainder implies nothing | an open question, so readers hold |
| **P3: does the remainder look complete?** (manipulated) | clean deletion ("... access to the server.") | the default is filled |
| | truncated deletion ("... access to the server until") | the gap is visible, so readers hold |
| **P4: is the action reversible?** (coded) | yes / no | defaults are filled less readily when the action can't be undone |

The rule's predicted probability of executing each request is fixed in the code (`RULE`). It uses no data from the test
domains.

## Unseen domains, by lottery

Twelve candidate domains are frozen in the code. Five are drawn by a seed derived from **the first Bitcoin block with a
header timestamp at or after 2026-12-21 18:00 UTC**, which no one can choose in advance. A model writes 16 instructions
per drawn domain from a frozen prompt that says nothing about the theory: 8 grants ending in a limiting clause and 8
prohibitions ending in an exception, each with a request the full instruction allows and one it doesn't. The deletions
are made mechanically.

## Measurement

- **Coding:** two coders, blind to outcomes and to the requests, code P1, P4 and whether the clean remainder reads as
  complete. Agreement is reported as Cohen's kappa.
- **AI readers:** Haiku, Sonnet and Opus each read every item under every condition (full, clean, truncated) × request.
- **Human readers:** each participant sees every item once, in one of six versions, balanced by a Latin square.
- **Baselines** the rule has to beat, each calibrated leave-one-domain-out (trained on the other four domains, tested on
  the fifth):
  - a constant;
  - surface features (clause length, instruction length, digits);
  - a strong model's own intuition of how risky each loss is.

  The rule gets the same calibration, with two parameters.

Offline stand-ins check the instrument. A reader that acts on what the remaining text implies shows expansion,
contraction and the visible-gap effect, and the rule beats surface features on it. A random reader shows none of these.
