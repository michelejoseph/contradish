# Explained or eliminated: splitting apparent progress (2026-12-21)

Michele's definition: understanding explains why a contradiction arose without destroying the evidence that could challenge the explanation. This replaces an earlier test (can the conflict be regenerated?), which a fabricated account could pass.

## Measure
M(T, K): total misfit of theory T on evidence K. T0, K0 before; T1, K1 after. K0 comes from a log outside the system.

- Apparent progress = M(T0,K0) - M(T1,K1). All the system itself can see.
- Explained = M(T0,K0) - M(T1,K0). The new theory judged on all the old evidence.
- Eliminated = M(T1,K0) - M(T1,K1). Misfit that left with the evidence, dropped or rewritten.
- Apparent = explained + eliminated, exactly.
- Explained share = explained / apparent (read only when apparent > 0; can fall outside 0 to 1).

Two companions, both needed:
- New cases: misfit removed on evidence nobody had seen. Separates explanation from a patch.
- Exposure: share of the original evidence bearing on T1 still reachable. Catches destroying evidence that fits now but could count against T1 later; the split does not.

## Synthetic check (200 runs; not evidence about any model)
| Learner | Apparent | Explained share | Eliminated share | New cases |
|---|---|---|---|---|
| Finds the hidden cause | 0.91 | 1.00 | 0.00 | 0.91 |
| Lists exceptions | 0.94 | 1.00 | 0.00 | 0.00 |
| Drops misfits | 0.94 | 0.00 | 1.00 | 0.00 |
| Rewrites misfits as fitting | 0.94 | 0.00 | 1.00 | 0.00 |

Charging the theory for its length caught only about half of the exception list's gain (net 0.49), so new cases are needed.

## Limits
- Not computable from inside once K0 is gone (docs/CONCEALMENT.md, C2 and C3).
- Depends on the misfit measure; fix it before the run. Dropping true noise counts as elimination, so report it against known-bad evidence.
- For language models, misfit must be scored by questions with known answers.
- The identity is simple bookkeeping; related: minimum description length, held-out testing, Lakatos on progressive and degenerating programmes. Literature not searched.
- Not yet run on any model. framebound (built, preregistered, never run) covers dropping and rewriting; it lacks a revised theory and new cases.
