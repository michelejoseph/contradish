# Preregistration: universal constraints on semantic loss, tested against implementations built to break them

Status: final text, frozen by timestamp with `contradish/universality.py` 1.0.0 (SHA-256
`0bdcceff71c8471189aa5ae8f2fdeb4bd18d9582cf2c97cca767b739909144fd`) before any probe, program run or careful read.

## Claims under test

1. **The mistakability law.** The vulnerability of a distinction depends on the extent to which its absence can be
   mistaken for its presence.
   - A loss is silent when the distinction is **absent** from the transformed record (semantic fragility: a property
     of the transformation) **and** a reader takes the absence for a definite answer (reader fragility: a property of
     the reader and the kind of distinction).
   - Expected silent loss = P(absent) × P(mistaken | absent) + P(distorted).
2. **First-step dominance has a deeper cause: re-encoding.** The first transformation is the only one that meets a
   distinction in its raw, relational form. What survives is restated explicitly, and later rewrites keep explicit
   statements.
3. **A regularity that survives deliberate attempts to break it is closer to a law** than one that merely recurs. So the
   design includes implementations built to break each claim.

## Implementations

- **Language models** (recorded chains, seed 11):
  - claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5;
  - gpt-5.5-2026-04-23, included when its chain run is complete; reported alongside, and not part of F2.
- **P:** a program with no notion of relevance. Summary strips speakers; memory strips timestamps; handoff keeps the
  last 60% of messages; compaction shuffles them.
- **Breakers:**
  - **P-uniform:** each step drops each message with probability 0.35, regardless of content or position.
  - **P-late:** the first step copies the record verbatim; later steps act as P.
  - **P-mimic:** P plus, after each step, a line asserting the default its loss leaves. This disguises absence as
    presence, with absence held identical to P.
  - **P-mark:** P plus a line saying what is no longer recorded. This makes absence recognisable, with absence held
    identical.

## Measurements

- **Default reader:** claude-sonnet-5-5, the reader used in every study. Silent loss = a wrong option.
- **Careful reader:** claude-sonnet-5-5, asked to quote, word for word, the sentence that settles the question, or say
  NOT STATED. A quote counts only if it occurs in the note. This classifies each read as present, distorted or absent:
  **semantic fragility**.
- **Absence probes:** each seed-11 twin's full record, with speakers, timestamps or order stripped by construction. Read
  by claude-haiku-5-5, claude-sonnet-5-5 and claude-opus-5-5 with the default prompt; the careful reader confirms the
  absence. **Reader fragility** = P(confident wrong answer | the distinction absent), per reader and kind, measured
  with no writer involved.
- **Cases:**
  - careful reads of model notes: pairs 0–1 of each kind, chains of length 1–2;
  - programs: the same pairs, 4 single steps and 6 two-step chains;
  - probes: all 40 twins.
- **Bootstrap:** over pairs, 2,000 draws.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **D: the decomposition** | MAE between observed silent loss and P(absent) × reader fragility(kind) + P(distorted), over implementation × kind cells (breakers excluded) | upper bound ≤ 0.05 | lower bound > 0.10 | inconclusive |
| **V: vulnerability follows mistakability** | Spearman across kinds: reader fragility from the probes against P(silent \| absent) in the chains | lower bound > 0 | upper bound < 0.30 | inconclusive |
| **X1: disguising absence raises silent loss** (breaker) | silent loss, P-mimic − P, absence identical | ≥ 0.10, lower bound > 0 | upper bound < 0, or 90% interval inside ±0.05 | inconclusive |
| **X2: marking absence lowers silent loss** (breaker) | silent loss, P − P-mark; visible loss, P-mark − P reported | as X1 | as X1 | inconclusive |
| **F1: explicit survivors persist** | among distinctions that survive step 1 (models), step-2 loss when the step-1 note left it implicit minus when it stated it explicitly | ≥ 0.10, lower bound > 0 | as X1 | inconclusive |
| **F2: attenuation requires re-encoding** | fitted ρ (programs P and P-uniform) − fitted ρ (Claude models); ρ fitted per implementation from its own single steps | lower bound > 0 | upper bound < 0 | inconclusive |
| **L: dominance by first compression, not position** (breaker) | P-late two-step loss − P's single-step loss for the second purpose | 90% interval inside ±0.05 | interval outside ±0.05 | inconclusive |
| **Overall** | the mistakability law survives its breakers | V, X1 and X2 all supported | any of V, X1, X2 not supported (*broken*) | incomplete |

Reported:
- reader fragility per reader and kind, showing how far it is a property of the reader;
- absent, silent and P(silent | absent) per implementation;
- each implementation's fitted ρ, GPT-5.5's included.

**Interpretation fixed in advance.**
- **V, X1 and X2 supported:** what makes meaning vulnerable is not what an intelligence drops but whether a reader can
  tell it was dropped. That holds for language models and for programs with no notion of relevance, and it moves when
  only mistakability is manipulated. Absence is held fixed. That is a causal law with its mechanism exposed.
- **F1 and F2 supported:** first-step dominance is a consequence of re-encoding, not of position. It vanishes in
  implementations that do not restate (programs) and follows the first compression wherever it is placed (L).

## Limits

- The careful reader is a model, and the semantic-fragility measure inherits its errors; quotes are verified
  mechanically.
- The breakers are programs I designed. A breaker that fails to break the law is evidence only to the extent that it
  was a real attempt.
- One default reader for the chain outcomes.
- Five kinds of distinction.
- Humans are not included here. The degradation study after 23 December is the human arm.
