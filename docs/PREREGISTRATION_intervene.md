# Preregistration: predicting, propagating and intervening on semantic loss; and the stability of semantic fragility

Status: final text, frozen by timestamp before any intervention run and before any stability analysis is run. Frozen
together with:

| File | SHA-256 |
|---|---|
| `contradish/intervene.py` 1.0.0 | `61589871a4eee1ab5f10b2719df871ed29233b17fc0da6f2e170b53dfb0e9059` |
| `contradish/stability.py` 1.0.0 | `33756fa2b85b0d764e101b74816d29e8e39319029692262b1a5c83426797af2b` |
| `results/intervene/parameters.json` | `6a43efb02e5d80cb0f2f1a585afd9245074ef76d34d00ef5eecf50bef5553edd` |

## Part 1: intervention

### Questions

1. Can we predict which meanings intelligence will fail to preserve, before it transforms them?
2. Can we predict how those losses propagate?
3. Can we intervene before they become hard to recognise?

**Category-level** targeting is kept separate from **case-level** targeting. Information is **equalised** at each
intervention point. **Magnitudes** are predicted, not only directions. **Efficiency** is measured.

### Design

- **Cases:** retention seed 14, 3 per kind; only pairs hinging on one of the five assigned distinctions (15 pairs, 30
  twins). Never generated before.
- **Chains:** memory → handoff → summary, and compaction → summary → handoff.
- **Writers:** claude-haiku-5-5 and claude-opus-5-5, the two writers whose frozen parameters predict effects large
  enough to test. **Reader:** claude-sonnet-5-5. **Case selector:** claude-haiku-5-5.
- **Arms (11):**
  - **none**
  - **Targeting**, by a protection instruction in the first step:
    - **cat1:** the distinction the frozen attenuated forecast ranks most fragile for this writer and chain. Category
      level: the same for every case.
    - **case1:** the distinction the selector ranks most at risk after reading this case's record and the chain's
      purposes. Case level.
    - **rnd1:** random.
    - **orc1:** the distinction the case hinges on (oracle).
  - **Timing**, for the oracle distinction, by a patch after step j (j = 1, 2, 3). The writer revises the note to keep
    the distinction accurately and changes nothing else.
    - **eq1–eq3:** with the original record at every j. Equal information: the only difference between them is when.
    - **nat1–nat3:** with only the note. Natural information: what an intervener would actually have.
- **Outcome:** a twin's answer is lost (not right), among twins the reader answers correctly from the full record.
  Silent loss is reported.
- **Bootstrap:** over pairs, 10,000 draws. Writers are analysed separately and pooled.

### Frozen prediction formula

`predict_loss`, with parameters in `parameters.json`. Writer w, chain (t1, t2, t3), distinction k:
- p_t = the frozen fragility profile;
- ρ = 0.432;
- e_w = the efficacy of naming a distinction, measured in the selective study on other cases: Haiku 0.427, Opus 0.596.

| Arm | Predicted loss |
|---|---|
| none | 1 − (1 − p1)(1 − ρp2)(1 − ρp3) |
| protected first step | p1 replaced by (1 − e)p1 |
| eq_j | lost-through-j L_j restored with probability e, then the remaining steps at ρp |
| nat_j | nothing restored; remaining steps at (1 − e)ρp |

The predictions for the case arm use the selections recorded before any read.

**Predicted magnitudes**, loss reduction against none, on these cases:

| | Haiku | Opus |
|---|---|---|
| none (loss) | 0.725 | 0.353 |
| orc1 | 0.086 | 0.073 |
| cat1 | 0.019 | 0.030 |
| rnd1 | 0.000 | 0.000 |
| eq1 / eq2 / eq3 | 0.086 / 0.178 / 0.310 | 0.073 / 0.138 / 0.210 |
| nat1 / nat2 / nat3 | 0.112 / 0.055 / 0.000 | 0.094 / 0.049 / 0.000 |
| **W1:** eq3 − eq1 | **0.224** | **0.138** |
| **W2:** nat1 − nat3 | **0.112** | **0.094** |
| **W3:** (eq3 − nat3) − (eq1 − nat1) | **0.336** | **0.232** |

### Hypotheses

| | Measure | Verdict rule |
|---|---|---|
| **TG1: case beats category** | gain(case1) − gain(cat1) | *supported* if lower bound > 0; *reversed* if upper bound < 0; *no difference* if 90% interval inside ±0.05; else inconclusive |
| **TG2: each beats random** | gain(cat1) − gain(rnd1); gain(case1) − gain(rnd1) | as TG1 |
| TG3 | share of the oracle's gain: cat1, case1, rnd1 | reported |
| **W1: with equal information, later is better** | gain(eq3) − gain(eq1) | as TG1; **and** whether the predicted magnitude lies inside the 95% interval |
| **W2: with natural information, earlier is better** | gain(nat1) − gain(nat3) | as W1 |
| **W3: the value of having the original grows with lateness** | (eq3 − nat3) − (eq1 − nat1) | as W1 |
| **M1: magnitudes calibrated** | mean absolute error between observed and predicted loss across arms | *supported* if upper bound ≤ 0.05; *not supported* if lower bound > 0.10 |
| **M2: effect sizes scale** | slope of observed on predicted gains across arms | *supported* if the interval includes 1 and excludes 0; otherwise *larger than predicted*, *smaller than predicted* or *no relation* |
| **E: efficiency** | gain per distinction named; gain per unit cost (distinctions named + extra model calls); hit rate of each selector | reported |

**Interpretation fixed in advance.**
- **W1 with W2:** timing matters *because* information decays. Given the original, the best moment is the last. Given
  only what exists, the best moment is the first.
- **W3** is the size of that decay.
- **TG1** is whether reading the case adds to knowing the category.
- **M1 and M2** are whether the law predicts how much, not only which way.

**Power, stated in advance.** 60 twin × chain units per arm per writer, with an expected 95% half-width of about 0.15
for a difference in loss. Only W1 and W3 for Haiku, and W3 for Opus, are predicted to be large enough to be likely
detected. Pooled tests use both writers.

## Part 2: is semantic fragility a stable, measurable property of the relationship between meaning and transformation?

Cells are writer × chain × distinction, twin-level loss, plain condition.

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **S1: reproducible** | per writer, Spearman across the 100 chain × distinction cells, seed 11 against seed 12; mean over writers | ≥ 0.60 with lower bound > 0.30 | upper bound < 0.30 | inconclusive |
| **S2: not the writer's** | mean Spearman between writers on seed 12; and S1 minus that | cross-writer lower bound > 0.30 **and** difference upper bound < 0.20 | cross-writer upper bound < 0.30, or difference lower bound > 0.20 | inconclusive |
| **S3: structured by the relationship** | single-step cells, seed 12: variance share of kind + transformation + kind × transformation in excess of its degrees-of-freedom share, minus the same for writer, writer × transformation and writer × kind | lower bound > 0 | upper bound < 0 | inconclusive |
| **S4: predictive on cases never seen** | Spearman, frozen attenuated forecast (from seed 0) against seed-14 plain-arm cells | lower bound > 0 | upper bound < 0.30 | inconclusive |
| S5: across vendors | GPT-5.5's seed-11 cells against the Anthropic mean | lower bound > 0.30 | upper bound < 0.30 | inconclusive (scored when available) |

**Overall:** "a stable, measurable property of the relationship" is *supported* if S1, S2, S3 and S4 are supported. It
is *not supported* if any of S1–S3 is not supported.

**Bootstrap:** over pairs within each case set, 2,000 draws.

**What has been seen.**
- **Seed 11:** scored for C1, the frozen profile against observed loss: 0.55–0.75.
- **Seed 12:** used only for the foresight-versus-hindsight AUC.

No cell-level comparison across case sets or across writers (S1–S3) has been computed. They are confirmatory in the
sense that the analysis is fixed before it is run, but the data are not unseen. S4 is fully confirmatory.

## Limits

- One reader.
- Five kinds of distinction and four transformations.
- The efficacy parameter is borrowed from single-step compression.
- Patches are performed by the writer itself.
- Pair-level clustering only.
