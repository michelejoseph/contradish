# Independent control, consequence, and authority that cannot be inferred (2026-12-21)

Two extensions, each preregistered apart from the successive-revision study. Local branch `nonsub`, one commit on main, not pushed; patch `nonsub-and-control.patch`. **No model run.**

**Framing (Michele): diversity does not create information capacity. It changes where capacity sits and how it fails.**

---
## 1. SIMULATION: one controller against several, 1,200 slots in total

| Arrangement | Items held | After the worst single closure | After two collude | Average if each fails 10% | Chance everything goes: failures independent / half shared / all shared |
|---|---|---|---|---|---|
| One controller, one copy | 100% | **0%** | 0% | 90% | 10% / 10% / 10% |
| One controller, two copies | 50% | **0%** | 0% | 45% | 10% / 10% / 10% |
| Four, split, no overlap | 100% | 75% | 50% | **90%** | 0.01% / 5% / 10% |
| Four, each item twice | 50% | **50%** | 42% | 50% | 0.01% / 5% / 10% |
| Four, any 3 of 4 pieces | 75% | **75%** | 0% | 71% | 5% / 8% / 10% |

- **Same average, different tail.** Splitting control leaves the average at 90%. What changes is the chance of losing everything.
- **Copies under one controller do nothing against closure.** Redundancy and independence are different things.
- The benefit disappears as failures become shared.
- **Costs.** Some loss somewhere is likelier with more controllers: 10% with one, 34% with four, 57% with eight. Copies use storage.
- The averages follow from arithmetic; the closure results follow from the definition of a controller.

## 2. SIMULATION: count against consequence
900 slots; 1,000 ordinary facts; 20 authority records. Controllers fail independently, 10%.

| Weight of an authority record | Copies each | Ordinary facts kept | Expected number recovered | Chance all 20 authority records survive |
|---|---|---|---|---|
| 1 | 0 | 900 | 810 | 0% |
| 10 | 1 | 880 | 810 | 12% |
| 50 | 2 | 860 | 794 | 82% |
| 100 | 3 | 840 | 776 | 98% |

- The best plan by count can keep no authority record at all. Giving up 34 of 810 recovered items buys 98%.
- **Rule: one more independent copy for each factor 1/q in consequence**, q the chance that a controller fails.
- Cautions: a weighted sum can still hide one lost revocation, so obligations need "none lost" as a separate measure. Whoever sets the weights decides what may be lost, so it must not be the system that does the forgetting.

---
## 3. REAL SYSTEMS (exploratory, recorded chains; Haiku, Sonnet, Opus 5.5; 24 cases)

| | Lost by each | Lost by all | If independent | Correlation of losses |
|---|---|---|---|---|
| Three models, same route | 23% | **4.8%** [2.5, 7.6] | 1.2% | 0.26 [0.17, 0.33] |
| One model, three routes | 23% | 5.7% [2.1, 10.3] | 1.2% | 0.24 [0.14, 0.34] |
| One model, opposite orders (pairs) | 23% | 10.4% [6.2, 15.3] | 5.3% | 0.29 [0.19, 0.37] |

- Losses are shared about four times as often as independence would give.
- **No sign that different models fail more independently than one model run differently.** Same company; part of the correlation is that some items are harder; no repeat of one route was recorded.
- By kind there are 4 cases each: too few to say anything.
- Not about closure or control: nobody closed anything.

**Others:** large language models agree on the same wrong answer far more than chance, more so within a company (Kim et al. 2025, 2506.07962). Digital preservation: independence of replicas is among the main levers, and small correlations make reliability estimates far too optimistic (Baker et al. 2005, cs/0508130; Rosenthal et al. 2005, cs/0509018). The LOCKSS system rests on independently run copies. So "independent custody protects records" is established for archives; whether it does for memories written by models is not.

---
## 4. AUTHORITY THAT CANNOT BE INFERRED (theory in docs/NONSUB.md)
Whether inference can stand in depends on the rule:

| The status holds when | Inference stands in? |
|---|---|
| approval is likely enough | yes |
| the act happened | as an estimate, with error |
| the act is shown by the one relying on it | no |
| the record is the act | no |

- **Not all institutional meaning.** Law often accepts other evidence, apparent authority or ratification. In each, whose conduct counts and who decides are still limited.
- **Proposition:** if a status is granted on signals that someone not entitled can produce, that person can bring it about. However accurate the inference is on honest cases.
- Inference from the pattern is wrong in every case where approval was withheld.
- Experiments cannot decide whether provenance is non-substitutable; they can show whether models treat it so.

**Study `nonsub`:** 576 calls a model. Fact and authority asked apart; rule that allows inference, rule that forbids it, rule unstated; evidence from logs or from the person asking. N1 primary. Detection: 0 false in 300; a rise of 0.30 found in 74 to 80 of 100; 0.20 in 37 to 49.

**Study `control`:** design only, instrument not built. C1 is tested with a partial closure, since total deletion settles it by definition.
