# Preregistration: purpose versus substrate, and targeted protection

Status: final text, to be frozen by timestamp before any note is written. It counts as frozen only if a timestamp proof
docs/PREREGISTRATION_purpose.md.ots exists beside it, dated before the first file in results/purpose/ other than
packets/.

## Design

Instrument `contradish/purpose.py` version 1.0.0, design digest `485a4f494ee9ef18`: 144 fresh retention pairs (seed 3,
24 per kind), 288 notes, 4 purposes × 3 conditions (free, targeted, control), fixed reader claude-sonnet-5-5. Targeted
fields come from the frozen profile `results/fragility/predictions.json` (timestamped 2026-12-20): summary → disagreement,
order; memory → consent, timing; handoff → consent, timing; compaction → timing, disagreement. Control fields are
two of nine drawn at random per note, seeded by the note's id.

**Substrates.** Humans: 24 adult participants, one HTML packet each, recruited by the maintainer; no identifying data;
participants may stop at any time; notes with no text are missing. If the study is run within an institution, its
ethics review applies. Models: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5 (primary); other vendors secondary.

## Hypotheses (bootstrap over pairs, 10,000 draws, 95% intervals)

- **H1, purpose predicts human loss (primary).** In the free condition, the frozen purpose profile ranks the 20 purpose ×
  distinction cells by human loss rate: Spearman correlation above 0, interval above 0; and it fits human losses better
  than shared difficulty alone (log-likelihood gain above 0).
- **H2, targeted protection.** On the predicted-fragile distinctions, retention with targeted fields minus retention
  with control fields is above 0: per substrate (reported), and pooled over all substrates (primary for H2).
- **H3.** Targeted fields raise retention of the predicted-fragile distinctions over free writing (per substrate).
- **H4, substrate independence.** The human and model loss profiles over the 20 cells correlate: Spearman at least 0.4.
- **Reported:** the side effect of targeted fields on the other distinctions (fields cost words under a 200-word cap);
  ceiling reads.

**Interpretation fixed in advance.** H1 and H4 together: the purpose of a transformation predicts what people lose as
well as what models lose, so the pattern belongs to the transformation. H1 false with models still following the
profile: purpose-driven fragility is a property of these models, not of transformations. H2 true: the profile is
useful for protection, beyond the effect of adding structure.

## Limits

A small human sample (power limited, especially for H2 per substrate); one reader model whose errors are part of what is
measured; coding-assistant logs only; participants writing for a study, not for real colleagues.
