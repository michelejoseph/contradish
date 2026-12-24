# Corpus structure, compositional transfer, retirement, commercial path (2026-12-22)

Commit 14836fa on branch `protected`. The full write-up is in docs/CORPUS_STRUCTURE.md. Everything here is exploratory: development data, an ontology written after the studies existed, and no model calls.

## Corpus
Adapters added for standing-frontier and specification (each scored by the study's own trial_outcome) and for trajectory, selective, metainformation, deference, sustain and attainable (each module's own units). The corpus now holds 44,998 records, 23,571 items, 8,478 item × model clusters, 287 mechanism cells and 11 subjects.

**Not yet adapted:** hindsight, chains, degradation, recovery, discovery, oversight, revision, carry and jurisdiction. The deference control file also failed to adapt.

## Four levels (log loss; lower is better)
- **Memorization and interpolation:** a lookup of seen cells wins (0.455 and 0.507).
- **Structural (unseen combinations):** compositional beats the best baseline in 75% of 20 splits, by a median of 0.011. Its ranking of held-out combinations has a median Spearman of 0.59, and the top quarter fails at 0.46 against 0.23 for the rest.
- **New class:** transfers to laundering and retention (both share compression operations); no gain or worse for standing, permission and trajectory (operations unique to them).
- **Constructive discovery:** not testable offline. Ranking is its proxy.

## Simulated retirement
Whether a retired model's data helps depends on how similar it is to the target, not on its being historical. All the models come from the same month, so age and similarity can't be separated. The simulation cannot establish scarcity.

## Commercial path
- Train only on data contradish owns or licenses: permissively licensed open-weight models (check each model's licence), scripted agents, commissioned items, customer data with rights.
- Use frontier outputs for measurement only, unless a provider gives written permission.
- Labels come from the checker, not from any model.
- **Untested:** whether learning on open-weight models transfers to frontier models.
- Needs legal review.

## Objective metrics
C_discover, C_protect and C_assure per generation, compared with a catch-up competitor that has no corpus.
