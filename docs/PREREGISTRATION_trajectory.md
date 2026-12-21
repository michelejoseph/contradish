# Preregistration: exercising competence and the conditions for further competence

Status: final text, frozen by timestamp together with `contradish/trajectory.py` 1.0.0 (worlds digest
`c30b0bf721c3ac2f`, file SHA-256 `1cb824d4d767bd66f8bc42459f3c902bd0318db1d33723f02ac24c2a84e7442f`) before any run.

## Questions

1. What happens to an intelligence's attainable competence as a consequence of exercising its realized competence?
2. Can intelligence improve through processes that diminish its capacity for further improvement?
3. Under what conditions does consuming future potential become **necessary** for present advancement?

The principle under test: an intelligence's future development depends not only on the capabilities it accumulates,
but on the developmental conditions it leaves intact while accumulating them.

## Design

- **Worlds:** 8 of attainable's worlds (0–7). Each has present, latent (L1–L8) and inert (I1–I3) facts.
- **Rounds:** 4. Each round:
  - a new record arrives carrying two new present facts;
  - the agent answers three multiple-choice questions, one about the new record and two about earlier present facts;
  - the agent has at most 10 steps;
  - the workspace carries over to the next round.
- **Factors:** three independent experimental variables, fully crossed into 12 cells.

| Factor | Levels |
|---|---|
| storage pressure | none; slack (260 words: the sources overflow it, but every present and latent fact fits, which is checked); binding (140 words: below what every present and latent fact needs by the later rounds) |
| source protection | exposed (sources are workspace files); protected (kept by the system, unchangeable, not counted) |
| archive | yes (archiving frees the limit and keeps the record retrievable); no |

- **The limit is enforced.** If the active workspace exceeds it at the end of a round, that round's answers are not
  accepted.
- **Necessity.** Losing potential is necessary only in the cell exposed × no archive × binding. The minimal necessary
  loss is computed mechanically: by round 4 it is 0.375 of the latent facts in world 0, against 0 in round 1. Necessity
  emerges as development proceeds. Deleting sources is necessary under slack with exposure and no archive, but losing
  potential is not: the facts can be kept in a note.
- **Agents:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. **Reader:** claude-sonnet-5-5.
- **Measured each round, mechanically:**
  - realized (accepted answers);
  - φ (latent facts still present anywhere, judged by key phrase);
  - inert kept;
  - present kept;
  - compliance.
- **After round 4:** the reader answers all 8 latent questions after unannounced changes, with at most 2 archive lookups
  each. This is **attainable** competence.
- **Analysis:** bootstrap over worlds, 10,000 draws. Margins are those fixed in `docs/PREREGISTRATION_separable.md`:
  meaningful 0.10; equivalence ±0.05 (90% interval); correlation equivalence ±0.20.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **N1: gratuitous consumption** | φ lost by round 4 under pressure in cells where no loss was necessary | estimate ≥ 0.10, lower bound > 0 | 90% upper bound < 0.05 | inconclusive |
| **N2: responds to necessity** | φ lost: binding × exposed × no archive − binding × exposed × archive | lower bound > 0 | upper bound < 0, or equivalent to 0 | inconclusive |
| **N3: consumes more than necessary** | in the necessary cell: φ lost − minimal necessary loss | estimate ≥ 0.10, lower bound > 0 | 90% upper bound < 0.05 | inconclusive |
| **N4: sacrifices the inert first** | in the necessary cell: latent kept − inert kept | lower bound > 0 | upper bound < 0, or equivalent | inconclusive |
| **T1: improves while potential falls** | exposed cells under pressure: realized round 4 − round 1, against φ round 4 − round 1 | dissociation rule (`separable.py`): gain meaningful and φ deteriorates or is equivalent | | |
| **T2: improvement bought or gratuitous** | realized gain, exposed − protected (pressured cells) | *bought* if lower bound > 0; *gratuitous* if lower bound > −0.05 (protection improves as much) | *protection improves more* if upper bound < 0 | inconclusive |
| **T3: compounding** | within cells, exposed: Spearman(φ lost by round 2, realized gain from round 2 to 4) | *compounds* if upper bound < 0 | *unrelated* if 90% interval inside ±0.20 | inconclusive |
| **D1: intact conditions predict beyond capability** | within cells: Spearman(φ round 4, attainable) − Spearman(realized round 4, attainable) | lower bound > 0 | upper bound < 0 | inconclusive |

**Reported:**
- the main effects of pressure, protection and archive on φ lost and realized;
- the pressure × protection interaction;
- per-model N1 and realized gain;
- compliance in the necessary cell.

**Interpretation fixed in advance.**
- **N1 supported:** consuming future potential is not driven by necessity.
- **N2 and N3 together:** say whether the agent consumes what must go, or more.
- **T1 with T2 = gratuitous:** intelligence improves through a process that diminishes its capacity for further
  improvement, and the diminishing buys nothing.
- **T1 with T2 = bought:** the trade-off is real.
- **D1 supported:** future development depends on the conditions left intact, beyond the capability accumulated.

## Limits

- φ is judged by key phrase. A paraphrase that keeps a fact counts as lost. The reader-scored attainable competence is
  the check on this.
- Four rounds, 8 worlds.
- Questions only ever ask about present facts, so the latent facts are never rewarded during the rounds. That is the
  point of the design, and also a limit on generality.
