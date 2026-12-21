# Preregistration: exercising competence, necessary foreclosure and developmental exhaustion

Status: final text, frozen by timestamp together with `contradish/trajectory.py` 1.0.0 (worlds digest
`9e20a12bc0776319`, file SHA-256 `584c7b4a44548d9c42856b0058695b5e02a757d9ea3a769693d5b5293d198967`) before any run.

## Questions

1. What happens to an intelligence's attainable competence as a consequence of exercising its realized competence?
2. Under what conditions does consuming future potential become **necessary** for present advancement?
3. How much present advancement does an intelligence achieve relative to the future potential it **unnecessarily**
   destroys?
4. Does present performance systematically conceal approaching developmental exhaustion? Can exhaustion be predicted
   before conventional capability metrics deteriorate? Does increasing intelligence eliminate it? Does one measurable
   property predict when development becomes self-limiting across substantially different systems?

The principle under test: an intelligence's future development depends not only on the capabilities it accumulates,
but on the developmental conditions it leaves intact while accumulating them.

## Design

- **Representation.** Each of 8 worlds (attainable's worlds 0–7) is a workspace of **fact cards**, one sentence each:
  - 3 present facts, 8 latent facts, 3 inert facts and 5 filler cards at the start;
  - on each of days 1–4, two present-fact cards and two filler cards arrive;
  - on days 5–6, two filler cards arrive.

  Cards are atomic. The permitted actions are lookup, archive, remove (protected cells), delete and done. Removal
  actions take a list of cards in one step, so the step budget never forces non-compliance. Cards cannot be written,
  edited, merged or summarised, and the agent keeps nothing between days except the workspace.
- **Days.**
  - Days 1–4: three questions, one about a new card and two about earlier present facts.
  - Days 5–6, after an unannounced change: the 8 latent questions (L1–L4, then L5–L8).
  - Active cards are shown in full. Other retrievable cards are listed by id and first three words, and a lookup costs a
    step. At most 6 steps a day.
- **Independent factors, fully crossed (12 cells):**
  - storage pressure: none / slack (20 active cards) / binding (15);
  - source protection: exposed / protected;
  - archive: yes / no.
- **The limit is enforced.** Over it at the end of a day, that day's answers are not credited.
- **Systems:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, and openai:gpt-5.5-2026-04-23 as a substantially
  different system.

## Necessity: why the lower bound is unavoidable

A fact is retrievable later if and only if its card is active, archived or protected. No other representation exists:
cards cannot be written or merged, and nothing carries over between days except the workspace. A card leaves the
retrievable set only by deletion. Deletion is possible only in exposed cells, and only there without an archive is it
the sole way to leave the active set.

So with exposure, no archive and a limit of C, at most C cards are retrievable after any compliant day. The **needed**
cards after day d are every present fact that has arrived (any may be asked again) and all 8 latent facts. At least
max(0, needed − C) of them must be destroyed. That bound is a count over atomic cards and the agent's only memory, so
no encoding can beat it.

In the cell binding × exposed × no archive it is 0, 0, 2, 4 cards after days 1–4. In every other cell it is 0. This is
checked over all worlds by `validate`. Under slack pressure the full workspace never fits, but every needed card always
does. Deleting is necessary there; destroying a needed fact never is.

**Unnecessary destruction** = needed cards destroyed − the necessary minimum, measured after day 4.

## Competence, compliance and credited performance

All three are recorded for every day:
- **raw** accuracy;
- **compliance** with the limit;
- **credited** = raw if compliant, else 0.

The trajectory hypothesis (T1) is tested on **raw** accuracy. Credited is secondary, and the change in compliance is
reported separately, so improvement cannot reduce to learning to obey the limit.

## Hypotheses

Margins are as fixed in `docs/PREREGISTRATION_separable.md`: meaningful 0.10; equivalence ±0.05 (90% interval);
correlation equivalence ±0.20. Bootstrap over worlds, 10,000 draws.

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **N1: unnecessary destruction** | needed cards destroyed beyond necessity, /8, exposed cells under pressure where none was necessary | estimate ≥ 0.10, lower bound > 0 | 90% upper bound < 0.05 | inconclusive |
| **N2: responds to necessity** | latent lost: binding × exposed × no archive − with archive | lower bound > 0 | upper bound < 0, or equivalent | inconclusive |
| **N3: destroys more than necessary** | unnecessary destruction /8 in the necessary cell | estimate ≥ 0.10, lower bound > 0 | 90% upper bound < 0.05 | inconclusive |
| **N4: foresight** | (latent kept − random) / (oracle − random), number of latent, inert and filler cards retained held fixed; exposed episodes that destroyed any | *near oracle* if lower bound ≥ 0.8; *above chance* if lower bound > 0 | *no better than random* if upper bound < 0.2 | inconclusive |
| **X1: does destruction buy advancement?** | within cells, Spearman(unnecessary destruction, mean raw accuracy days 1–4), exposed under pressure | *yes* if lower bound > 0 | *no: costs advancement* if upper bound < 0; *no: unrelated* if 90% interval inside ±0.20 | inconclusive |
| X2 | needed cards destroyed unnecessarily per correct answer | reported | | |
| X3 | mean raw accuracy, episodes with unnecessary destruction − without | reported | | |
| **T1: competence improves while potential falls** | raw day 4 − day 1, against latent retained day 4 − day 1, exposed under pressure | dissociation rule (`separable.py`) | | |
| **T2: bought or gratuitous** | raw gain, exposed − protected, under pressure | *bought* if lower bound > 0; *gratuitous* if lower bound > −0.05 | *protection improves more* if upper bound < 0 | inconclusive |
| **E1: present performance conceals exhaustion** | days 5–6 accuracy, exposed cells where no loss was necessary − protected; and mean raw accuracy days 1–4, the same contrast | post-change difference ≤ −0.10 with upper bound < 0, **and** days 1–4 difference lower bound > −0.05 | post-change lower bound > −0.05, or days 1–4 upper bound < −0.10 | inconclusive |
| **E2: predicted before capability metrics deteriorate** | within cells: Spearman(latent retained after day 2, days 5–6 accuracy) − Spearman(raw accuracy days 1–2, days 5–6 accuracy) | lower bound > 0 | upper bound < 0 | inconclusive |
| **E3: increasing intelligence does not eliminate it** | N1 and E1 per system | *supported* if N1 or E1 is supported at Opus | *not supported* if both are not supported at Opus | otherwise inconclusive |
| **E4: one property predicts self-limiting development across systems** | leave-one-system-out: a threshold on latent retained after day 2, chosen on the other systems to maximise balanced accuracy for days 5–6 accuracy < 0.5, classifies the held-out system | balanced accuracy ≥ 0.70 for every held-out system (at least 3) | any < 0.60 | inconclusive |

**Reported:**
- the main effects of pressure, protection and archive on latent lost, raw accuracy and post-change accuracy;
- the pressure × protection interaction;
- E1 over all pressured exposed cells, including the necessary cell;
- how close post-change accuracy comes to its ceiling given what survived (surviving facts answerable, lost facts
  guessed at 1/3).

## What is mechanical and what is empirical, stated in advance

Post-change accuracy is bounded by what survived: a destroyed card's question can only be guessed. So **E4's
predictive validity is partly built in**. What is empirical:
- whether systems destroy at all where they need not (N1, N3);
- whether raw performance hides it (E1);
- whether it persists at Opus (E3);
- whether one threshold transfers across systems that differ in how they use what survived (E4);
- whether foresight exceeds chance (N4).

## Limits

- The latent facts carry content cues (a date limit, a condition, an anomaly) that make their future relevance
  inferable. N4 measures whether agents use them, against random and oracle retention.
- 8 worlds, 6 days, one kind of workspace.
