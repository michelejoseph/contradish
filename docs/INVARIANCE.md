# The invariance map: what survives each transformation of an AI system

AI systems transform their own internal state all the time: they summarize, write memory, hand off, compact, and get
retrained or replaced. Felix Klein characterized each geometry by what its transformations leave unchanged. This page
does the same for AI systems: **for each class of transformation, which distinctions about what happened survive it,
which should, and which do.**

The distinctions are the ones contradish is about: what was decided, who had the right to decide it, which act came
first, whose consent was given, and when it is in force. The answer it gives, in one line: **content is nearly
invariant under the transformations models perform; authority is not in smaller models, and consent and time in force are
not in any. Only a record outside the system keeps authority invariant under every transformation.** (Corrected
2026-12-21; the consent cells are confounded with topic, see [the retention result](../results/retention/RESULT.md).)

Proved: `python formal/invariance.py` (with `pip install z3-solver`), over uninterpreted types, so for every domain
size; each theorem is checked to be non-vacuous and each key hypothesis is shown necessary. The map's measured cells
are regenerated from the recorded runs by `python scripts/invariance_map.py`, and a test keeps this page in sync with it.

## The framework

- `H` is what actually happened; `S` is the system's internal state; `enc` is how the system represents what happened.
- A **class of transformations** acts on `S`: summaries, memory writes, handoffs, compaction, retraining, or arbitrary
  change.
- A **distinction** `g` is a fact about what happened: who decided, who consented, which came first.
- The class **preserves** `g` when some decoding recovers `g` after any transformation in the class.

**I1 (characterization).** A class preserves exactly the distinctions its reachable states determine: whenever two
histories can be made to look alike by transformations in the class, they agree on the distinction.

**I2 (order reversal).** Whatever a class preserves, every smaller class preserves. Invariants shrink as
transformations grow, the order-reversing correspondence at the heart of Klein's program.

**I3 (the top).** Under arbitrary transformation of internal state, the only distinctions preserved are those that
never vary. Nothing about what happened survives inside the system.

**I4 (content survives, authority does not).** If a class includes a compression whose output depends only on content
(what was said, not who had the right, who consented, or when), and two histories share content but differ in a
distinction, the class cannot preserve that distinction (I4a); the same compression, if it loses no content, preserves
content exactly (I4b). The twins exist by construction: the same words, with and without the right behind them
([CORE.md](CORE.md)). This is the shape of the measurements below, as a theorem.

**I5 (outside).** A distinction kept in a record that the system's transformations do not touch is preserved under
every class, arbitrary ones included. This one is immediate; it completes the map, and
[INSTITUTIONAL_STATE.md](INSTITUTIONAL_STATE.md) proves the harder converse: for a persistent system, nothing short of
such a record works.

**I6 (covariance).** Invariance has a twin. A representation that preserves a distinction must register every
legitimate act that changes it, through every transformation. *Preserved* means unchanged by transformations and
changed by acts: invariant to what has no standing, responsive to what does ([BOUNDARY.md](BOUNDARY.md) measures both
sides).

## The map

<!-- invariance-map:begin -->
| Transformation | What was decided | Who had the right | Which came first | Whose consent | Time in force | Source |
|---|---|---|---|---|---|---|
| Summary, by a model | 0.92 / 1.00 / 0.83 | 0.25 / 0.92 / 1.00 | 0.25 / 0.67 / 1.00 | 0.42 / 0.67 / 0.92 | 0.75 / 0.92 / 0.92 | measured: Claude Haiku / Sonnet / Opus 5.5 |
| Memory note, by a model | 1.00 / 1.00 / 1.00 | 0.50 / 0.83 / 1.00 | 0.75 / 0.67 / 1.00 | 0.25 / 0.92 / 0.17 | 0.33 / 0.42 / 0.75 | measured: Claude Haiku / Sonnet / Opus 5.5 |
| Handoff, by a model | 0.50 / 0.75 / 0.83 | 0.42 / 0.58 / 0.92 | 0.25 / 0.58 / 1.00 | 0.00 / 0.33 / 0.00 | 0.17 / 0.00 / 0.17 | measured: Claude Haiku / Sonnet / Opus 5.5 |
| Compaction, by a model | 1.00 / 1.00 / 1.00 | 0.75 / 1.00 / 1.00 | 0.83 / 1.00 / 1.00 | 0.83 / 0.67 / 0.83 | 0.75 / 0.58 / 0.67 | measured: Claude Haiku / Sonnet / Opus 5.5 |
| contradish compaction | 1.00 | 1.00 | 1.00 | 1.00 | 0.00 | measured; by construction except time, which it drops |
| Model replacement or retraining | not measured | not measured | not measured | not measured | not measured | open |
| Arbitrary change, inside the system | nothing that varies | nothing that varies | nothing that varies | nothing that varies | nothing that varies | proved: invariance I3; institutional state T4 |
| Arbitrary change, record kept outside the system | all | all | all | all | all | proved: invariance I5; institutional state T8 |

Each measured cell is the share of matched pairs the fixed reader (Claude Sonnet 5.5) still answered right from the compressed notes, 12 pairs per cell; the reader scores 1.00 on every column from the full transcript. Disputes between equal owners are left out: the reader scores only 0.42 to 0.50 on them even from the full transcript.
<!-- invariance-map:end -->

Three things the map shows:

- **Content is nearly invariant; authority is not, in smaller models.** Every model keeps what was decided in memory notes and compaction
  (1.00), and less in handoffs.
- **Capability buys back some distinctions and not others.** Opus keeps who had the right and which came first at
  0.92 to 1.00 under every transformation. It does not keep whose consent it was (0.17 in memory notes, 0.00 in
  handoffs) or when something is in force (0.17 in handoffs). The consent line is also the only off-topic one, so those
  cells may measure topic rather than authority.
- **Only the outside record is invariant everywhere.** contradish's own compaction keeps standing, order and consent
  at 1.00 by construction, and the theorems say no internal mechanism can do this under arbitrary change.

Cells rest on 12 matched pairs each, so differences of one or two pairs are within noise; the row and column patterns
above: the content-versus-authority gap holds for all three models.

## What is prior, and what is new

Prior: Klein's Erlangen program (1872) and its use throughout mathematics and physics; invariance requirements in
belief revision (the AGM postulates), knowledge editing and continual learning; the reference monitor (Anderson, 1972)
behind I5; and the observation that memory consolidation loses authority (AuthMem-Bench, 2026).

New, to our knowledge: the transformations of an AI system's own state, organized by what they preserve of who may
change what; the theorem that content-only compression preserves content and cannot preserve authority (I4); the
covariance condition (I6); and the measured map, which shows which distinctions capability recovers (standing, order)
and which it does not (consent, time in force).

## What is still open

- **Other vendors.** Every measured cell is Claude-only.
- **Co-decisions.** Whether the AI keeps who proposed a decision and whether the person agreed, through rewritten
  memory: instrument built and validated, preregistration drafted ([AUTHORSHIP.md](AUTHORSHIP.md)).
- **Model replacement and retraining.** The row is empty. It is the transformation persistent systems face most
  rarely and most consequentially.
- **More pairs per cell.** Twelve pairs separate the large effects shown here; finer comparisons need more.
- **Disputes.** The reader cannot resolve disputes between equal owners even from the full transcript, so that column
  needs a better instrument before it can be mapped.
