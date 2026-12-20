# Preregistration: purpose versus substrate, and whether the fragility profile identifies what to protect

Status: final text, to be frozen by timestamp before any note is written. It counts as frozen only if a timestamp proof
docs/PREREGISTRATION_purpose.md.ots exists beside it, dated before the first file in results/purpose/ other than the
participant packets.

## Design

Instrument `contradish/purpose.py` version 1.0.0, design digest `373c055cee1fc4c9` (seed 3): 192 fresh retention pairs
(32 per kind), 384 notes, 4 purposes × 4 conditions (free, targeted, matched, control). Targeted fields come from the
frozen profile `results/fragility/predictions.json` (timestamped 2026-12-20): summary → disagreement, order; memory →
consent, timing; handoff → consent, timing; compaction → timing, disagreement. Matched fields: two drawn at random from
the three tested distinctions not targeted for that purpose. Control fields: two of all nine drawn at random. All draws
are seeded by the note's id.

**Writers.** Humans: 24 adult participants, one HTML packet each (16 notes), no identifying data, free to stop at any
time; notes left empty are missing. If run within an institution, its ethics review applies. Models: claude-haiku-5-5,
claude-sonnet-5-5, claude-opus-5-5 on seed 3 (primary) and seeds 4-6 (replicates); other vendors secondary.

**Scorers.** (1) The fixed reader model claude-sonnet-5-5, on every note. (2) Independently, 12 human scorers, blind to
writer and condition, on every human-written note and every note written by claude-sonnet-5-5 on seed 3, shuffled; 20%
of items scored by a second scorer.

## Hypotheses (bootstrap over pairs, 10,000 draws, 95% intervals)

- **H1, purpose predicts human loss (primary).** In free writing, the frozen purpose profile ranks the 20 purpose ×
  distinction cells by human loss rate: Spearman above 0, interval above 0; and it fits human losses better than shared
  difficulty alone (log-likelihood gain above 0). Scored by the reader model and, separately, by human scorers; H1
  holds only if it holds under both.
- **H2a, the profile identifies the most vulnerable (primary for the profile).** Pooled over all writers, in free
  writing, the loss rate of the two targeted distinctions minus that of the three other tested distinctions is above 0.
- **H2, the profile is useful for protection.** Pooled over all writers, retention of the five tested distinctions with
  targeted fields minus with matched fields is above 0. Power is limited (about 60% with all replicates if the profile is
  right); a null result with H2a true is reported as underpowered, not as refuting the profile.
- **H2b, structure.** Pooled, targeted minus random control on the five tested distinctions is above 0.
- **H3.** Per writer group, targeted fields raise retention of the targeted distinctions over free writing.
- **H4, substrate independence.** The human and model loss profiles over the 20 cells correlate: Spearman at least 0.4.
- **Reported:** side effects of fields on the other distinctions under the 200-word cap; ceiling reads; agreement
  (Cohen's kappa) between the reader model and human scorers, and between human scorers.

**Interpretation fixed in advance.** H1 and H4 under both scorings: the purpose of a transformation predicts what people
lose as well as what models lose, a property of transformations, not of a substrate. H1 false with models following the
profile: purpose-driven fragility is a property of these models. H2a true: the profile identifies the most vulnerable
distinctions, beyond protecting relevant ones.

## Limits

A small human sample; human scorers reading notes as a decision-maker would, not as the real successor of the work;
coding-assistant logs only; participants writing for a study, not for real colleagues.
