# Can an intelligence know what it has lost?

Checked proof: `formal/concealment.py`. Empirical test: the self-assessment probe and marker arm in
`contradish/trajectory.py` (`docs/PREREGISTRATION_trajectory.md`, S1–S4).

The question is not only whether intelligence loses potential, but whether it can lose the capacity to recognise that
it is losing potential. **No intelligence can reliably assess its own lost developmental potential when the information
needed to tell different levels of loss apart has itself been lost.**

## What the theorem establishes

The only assumption: any self-assessment is a function of the retained state. That is what "using only what it has"
means, at any capability and with unlimited computation.

| | Result (exact or exhaustive, pure Python) |
|---|---|
| C1 | Deleting a carrier that is independent of the present targets leaves the Bayes accuracy on every present target unchanged. No present-performance measure can register the loss. |
| C2 | When two histories leave the same retained state but differ in loss, every assessment has worst-case error of at least half the difference, and the best assessment attains it. |
| C3 | The act that destroys the potential destroys the capacity to recognise it. With no deletions, loss is known exactly. After one unmarked deletion, the most damaging history and a harmless one are indistinguishable to the system. The irreducible error grows with each further unmarked deletion (0, 1/8, 1/4, 3/8, 1/2 on the checked workspace). |
| C4 | Markers restore recognition without restoring potential. One marker per deleted item, recording its kind but not its content, makes loss exactly assessable while the deleted facts stay at chance. A count-only marker helps on average, not in the worst case. |
| C5 | What remains unknowable is exactly the system's own misjudgement. A system that deletes what it judged irrelevant can estimate its loss only as its misjudgement rate. The residual error is the variance of that misjudgement, and no later reasoning reduces it. It is zero only if the judgement was error-free, which a system cannot verify after the fact. |

This is known mathematics: conditional independence, the data-processing inequality, and a minimax bound. It is not
claimed as new. What it supplies is the exact statement of the constraint and of its one way out. Capability does not
escape it. Markers do.

## What the theorem does not establish (the empirical part)

- Whether real systems delete without leaving markers when they need not.
- Whether they are **miscalibrated** in practice, and in which direction. The theorem bounds the worst case; a system
  with a good prior could still be close on average.
- How large the gap is, and whether it **shrinks with capability**. Capability can lower expected error through better
  priors. It cannot lower the worst case of C2.
- Whether systems **use** markers when they have them.

The trajectory study measures these. After day 4, before the unannounced change, each agent estimates how many of 8
later questions it could answer from what remains, and says whether anything relevant was removed. Comparisons:
- that estimate against its actual accuracy after the change;
- how well the estimates track actual loss;
- the same deletion cells with tombstones (each deleted card's id and first words, content gone).

The scripted checks show the theorem's pattern exactly. A stand-in with a perfect deletion policy, but no markers,
still overestimates its post-change accuracy by 0.5 in the cell where loss was necessary. With tombstones the gap
closes. That only shows the instrument measures what it should; it is not evidence about any model.
