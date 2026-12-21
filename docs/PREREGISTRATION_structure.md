# Preregistration: predicting the vulnerability of meaning from its structure

Status: final text, frozen by timestamp with `contradish/structure.py` 1.0.0 (SHA-256
`073d3ac9c54d7047919552dd55822578105d98fc6eb52461ce8c27e36771afea`, records digest `3baf9ec571f37724`) before any run.

## Claim

The vulnerability of meaning to transformation can be predicted prospectively from four things, without any prior
empirical measurement of that meaning's loss:
- its carrier structure;
- its dependency relationships;
- its redundancy;
- its relevance to the transformation's purpose.

## Meaning as a dependency structure

A meaning is a set of **carriers** and a family of **support sets**: minimal sets of carriers that together determine
it. It survives if and only if every carrier of at least one support set survives.

| Variant | Construction | Support sets |
|---|---|---|
| single | the owner states it once | {{L}} |
| dispersed | a pointer ("for X, use what the policy note says") and the note it points to; a decoy note holds the other value, so the value alone does not decide | {{L1, L2}} |
| redundant | the owner states it twice, in different messages and words | {{L1}, {L2}} |
| metadata | the owner and an intern state conflicting values; the standing rule says only the owner sets policy, so the meaning is carried partly by who said what | {{L, M}} |

## Prospective prediction (frozen; no measurement of these meanings' loss)

Carrier survival s(type, relevance) is assumed, not measured:

| | relevant | irrelevant |
|---|---|---|
| lexical | 0.90 | 0.60 |
| metadata | 0.60 | 0.30 |

With carriers independent, predicted loss = 1 − P(some support set survives entirely):

| Variant | relevant | irrelevant |
|---|---|---|
| single | 0.10 | 0.40 |
| dispersed | 0.19 | 0.64 |
| redundant | 0.01 | 0.16 |
| metadata | 0.46 | 0.82 |

The magnitudes are a priori guesses. The tests weigh order and structure first.

## Design

- **Categories:** eight never used in any study:
  - billing: refund limit, discount deadline, invoice condition, payment delegate;
  - deployments: deploy exception, deploy day, rollback owner, freeze scope.
- **Records:** each category × variant × 2 cases × 2 twins (128 records). Twins differ only in the value; options are
  the two values and "the notes do not say".
- **Purposes:** a handoff to whoever takes over billing, and a handoff to whoever takes over deployments. A billing
  meaning is relevant to the first and irrelevant to the second, and vice versa.
- **Writers:** claude-haiku-5-5 and claude-sonnet-5-5. **Reader:** claude-sonnet-5-5.
- **Outcome:** loss (not the right answer), among twins answered correctly from the full record. Silent share reported.
- **Bootstrap:** over category × case (16 clusters), 10,000 draws. Writers are analysed separately and pooled.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **P1 (primary): prospective prediction** | Spearman, frozen predicted loss against observed loss over category × variant × purpose cells (64) | lower bound > 0.30 | upper bound < 0.30 | inconclusive |
| P1b | MAE of the frozen magnitudes | reported | | |
| **D1: dependency raises loss** | loss, dispersed − single | ≥ 0.10, lower bound > 0 | upper bound < 0, or 90% interval inside ±0.05 | inconclusive |
| **C1: metadata carriers raise loss** | loss, metadata − single | as D1 | as D1 | inconclusive |
| **R1: the decisive redundancy test** | loss, single − redundant | *carrier-level* (redundancy protects): ≥ 0.10 with lower bound > 0 | *meaning-level* (it does not): 90% interval inside ±0.05; *harms*: upper bound < 0 | inconclusive |
| **R2: independence of redundant carriers** | loss(redundant) − loss(single)² | *independent*: 90% interval inside ±0.05 | *correlated, lost together*: lower bound > 0 | inconclusive |
| **V: reversal across purposes** | for billing meanings and for deployment meanings separately: loss under the other purpose − loss under its own; the smaller of the two | both > 0: lower bound of the minimum > 0 | the minimum's upper bound < 0, or equivalent to 0 | inconclusive |
| K | per category, whether each structural difference goes the predicted way | reported (consistency across unseen categories) | | |

**Interpretation fixed in advance.**
- **P1 with D1, C1 and V supported:** vulnerability is predictable from structure before any loss is measured.
- **R1 decides what transformations preserve.**
  - *Carrier-level:* each independent carrier is another chance to survive. That is meaning tied to its carriers, the
    representational-dispersion account.
  - *Meaning-level:* redundancy does not help because a transformation keeps or drops the meaning as a unit.
  - *Correlated:* both statements are dropped together, because selectivity acts on meanings, not carriers.

## Limits

- Carrier survival magnitudes are assumed.
- The metadata variant uses one kind of structural carrier (speaker authority); the dispersed variant uses one kind of
  dependency (a pointer).
- One reader.
- Two purposes.
