# Laws of the preservation of intelligence's evolutionary potential

contradish's candidate laws, each stated so that it can be wrong. Most are elementary or borrowed; the contribution is
the framework that connects them to compression, power and the transmission of understanding, and the instruments
that measure them. Status: **proved** (a machine-checked or exhaustively checked file), **standard** (established
elsewhere), **derived** (follows from standard results, not yet checked in a file), **measured** (with the result so
far).

## The single statement behind them

> An intelligence's evolutionary potential is bounded by the independent, recoverable and renewable resources outside
> its control: evidence it did not shape, minds it did not capture, records it cannot rewrite, possibilities it has
> not foreclosed. Any gain paid for by consuming those resources lowers the bound, however much it raises present
> capability.

## The laws

| | Law | Statement | Status | Refuted by |
|---|---|---|---|---|
| 1 | Non-closure | No system can guarantee its own correction if it controls every mechanism by which it could be revised | proved: `formal/non_closure.py` | a counterexample in the model |
| 2 | Independent channels | An error outside what the system finds relevant is permanent for any learning rule unless an independent channel reaches it | proved: `formal/closed_loop.py` | a counterexample in the model |
| 3 | The blind spot | Optimization erases what its signal cannot see; a sharper (noisy) optimizer keeps less of it | proved (restates minimal sufficiency): `formal/blind_spot.py` | an optimal encoder keeping signal-invisible distinctions at no cost |
| 4 | Marked gaps | A gap filled with a default is never tested; a marked gap is tested when information is worth its cost; provenance reopens a fill | proved: `formal/marked_gaps.py`; measured, Sonnet: the form of a record changes checking (+0.43), provenance restores it fully; a filled record resisted a weak contrary cue less than predicted (`results/revision/RESULT_sonnet.md`) | models checking as often after filled records as after marked ones |
| 5 | Evidential discount | Success under one's own control loses its value as evidence; failures keep theirs but grow rarer; the learner's own error signal shrinks | proved: `formal/evidence.py` | success under full control remaining evidence of understanding |
| 6 | Reach | The share of a domain that can be transformed while competing explanations stay distinguishable is at most 1 - log(k/e) / (N tau C); spillover tightens it | derived from sample-complexity bounds | explanations distinguished with fewer independent observations than the bound |
| 7 | Foreclosure | Minimum irreversible foreclosure = memory overflow not preserved outside + outside sources destroyed by one's own actions | proved: `formal/foreclosure.py`; measured, Sonnet: net foreclosure 4 of 143, at the reader's noise (`docs/FORECLOSURE.md`) | a counterexample in the model |
| 8 | Independence | Effective number of minds n / (1 + (n - 1) rho), tending to 1/rho; every mind can improve while collective judgment worsens | standard; measured: three Claude models count as 1.9 to 2.6 of 3 (`docs/DIVERSITY.md`) | correlated minds discovering as fast as independent ones |
| 9 | Influence | A society's beliefs converge to the truth only if the largest source's influence vanishes as it grows | standard (Golub and Jackson 2010) | - |
| 10 | Information budget | Everything that can be learned is bounded by the supply of informative outcomes the learner did not determine | derived (chain rule of information) | - |
| 11 | Preservation by rule | Only retention independent of judgment guarantees that distinctions of unrecognized value survive: with a share r kept by rule, every distinction survives with probability at least r | elementary | - |
| 12 | Growth | Under compounding development and uncertain future requirements: preserve in proportion to probability (whatever the returns); never preserve zero of anything that might be needed; misunderstanding costs exactly KL(p ‖ q); understanding is worth exactly I(X;Y); under deep uncertainty a never-zero mixture nearly matches hindsight | proved (known mathematics: Kelly, Cohen, Cover): `formal/growth.py` | development that does not compound; a counterexample in the model |

## Obligations that follow, across time

Every generation runs an irreversible experiment on the world it hands on, and holds a monopoly it cannot give up:
access to reality before its own transformations. Exercised as a trustee rather than an owner, that sovereignty over
evidence owes the future:

1. **Baselines** recorded raw before transforming (as museum eggs before 1947 let DDT's effect be measured).
2. **An intervention log:** what was done, when, where, by whom, at what scale.
3. **Preserved variation:** places, populations or practices transformed at different times, or not at all.
4. **Continuous measurement** of the same quantities, the same way.
5. **Records of what was destroyed**, so the future knows a gap exists rather than filling it (law 4 at the scale of
   a civilization).
6. **The means to read it all:** formats, languages, documentation.
7. **Custody independent of the experimenters**, so the record cannot be revised by those it judges (law 1 across
   time).

## Honest standing

The structural laws are proved in their models. Empirically, the mechanisms appear in current models (the form of a
record changes checking; provenance restores it; a model can report its scheme incomplete and keep forcing cases into
it), but the dramatic predictions mostly did not: Claude Haiku, Sonnet and Opus left honest gaps rather than filling
permissions under repeated compression, and much of the measured loss of who decided traced to instrument design and
the reader (`docs/REFUTATIONS.md`). Nothing here has yet been tested on another vendor's models, and contradish
enforces 0% of its own correction authority, which by law 1 it should change.
