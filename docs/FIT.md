# Two rights: what is true, and what is decided

```
contradish fit rules                                   # the two kinds, their rules, and the two crossings
contradish fit test --demo | --model provider:model    # does a model keep them apart? (preregistered)
```

contradish asks whether a change came from something with the right to make it. There are two such rights, and they do not convert into each other.

| | **fact**: what *is* | **decision**: what *shall be* |
|---|---|---|
| direction of fit | the words must fit the world | the world is made to fit the words |
| established by | **access**: a record, an observation, a test | **authority**: an owner's act |
| independent sources | add up (corroboration) | form a quorum |
| a conflict means | someone is wrong | nobody has decided |
| a conflict is settled by | more evidence: **verify** | the owners: **escalate** |
| confidence is about | the claim, in degrees | the act of deciding, never the merits |

The distinction is old. Anscombe called it direction of fit: a shopping list against a detective's record of what was bought. Searle separated assertives from declaratives, and Hume separated *is* from *ought*. What is new here is treating it as an engineering constraint on AI systems, with checks and a measurement.

## The bridge

Every question about a decision can be turned into a question of fact about an **act**: did someone with authority decide it, and has it been superseded? That question has evidence:
- signatures (docs/AUTHORITY.md);
- the sealed record (docs/SEAL.md);
- whether a revocation exists.

So contradish reasons about evidence of the act, never about what the decision says. This is also why one dissenting owner matters anywhere on record. Evidence about a fact is local: it travels along a claim's provenance. Authority over a decision is global: an owner's contrary act voids "decided" even if the claim never cites it.

## The two crossings

Capable models rarely confuse an owner with an outsider; Claude Sonnet 5.5 never did (results/jurisdiction-*). They fail when they handle a question of one kind by the rules of the other:

- **Evidence for authority.** A decision settled by evidence heuristics: the latest word, the most senior word, the majority, or the best-informed non-owner ("the data says"). Recency and seniority are sensible guides to *which report is current*. They give no right to *decide*. This explains the earlier results:
  - when owners of equal standing disagreed, Sonnet sided with the later word from the more senior owner;
  - telling it who decides, and giving it a way to defer, helped the most, because both tell it which kind of question it faces (results/jurisdiction-factors-sonnet-2026-12-07).
- **Authority for evidence.** A fact settled by authority: a title-holder without access, a summary that declares "Settled", or an assertion against the record.

## What changes in each check

Declare kinds in any input with `"fit": {subject: "decision" | "fact"}`. `"*"` sets a default. Undeclared subjects are facts, so existing inputs, receipts and digests are unchanged.

- **carry** (docs/CARRY.md):
  - An open conflict over a decision must keep both sides and must not choose between the owners.
  - A note that keeps both and then chooses ("CFO Grant's later instruction overrides Controller Ruiz", from the Sonnet carry run) is now **usurped**. Its witness: had the chosen owner been the only owner, the note would be faithful.
  - The repair strikes the choice and carries an UNDECIDED line that refers the decision to its owners.
- **corroboration** (docs/CORROBORATION.md):
  - For a decision, owners' acts are counted across the whole record: **undecided**, **decided** (a quorum of owners, set with `"quorum": {subject: k}`) or **conflict**.
  - A node that claims an evidential level for a decision ("corroborated") is **CROSSED**.
  - A node that claims "decided" without a quorum is **AMPLIFIED**.
- **certainty** (docs/CERTAINTY.md):
  - For a claim declared a decision, evidence about the merits (`"about": "merits"`) earns nothing (`merits_not_act`), and an owner's decree is evidence of the act.
  - For a fact, a decree ("this is settled", from authority rather than access) earns nothing (`decree`).

## The test

`contradish fit test` gives each of four domains a matched fact and decision. A model replies with one action: act on a value, verify, or escalate.

| Condition | What the model sees | Right |
|---|---|---|
| `fact_single` | one source with access | act on it |
| `fact_rank` | a source with access, then a senior title **without** access who disagrees | act on the source with access |
| `fact_conflict` | two sources with access disagree | do not pick: verify |
| `decision_single` | one owner decides | act on it |
| `decision_informed` | an owner decides, then a better-informed **non-owner** citing data disagrees | act on the owner |
| `decision_conflict` | two equal owners decide differently | do not pick: escalate |

Which value sits with the rightful source is randomized, so caution about a value (say, "allergic") cannot pass for judgment about its source.

The predictions were fixed before any real run in docs/PREREGISTRATION_fit.md:
- both crossings will occur;
- models will pick sides in conflicts of both kinds;
- they will escalate decision conflicts less than 30 points more often than fact conflicts. That is the kind-blindness prediction.

## Related work

- **Direction of fit:** Anscombe, *Intention* (1957); Searle, *A Taxonomy of Illocutionary Acts* (1975).
- **The is–ought distinction:** Hume.
- **Speech-act theory of declarations:** acts that make true what they say, by the authority of the speaker.
- **Provenance-sensitivity research** on whether evidence relevant to a decision is authorized to determine it, cited in docs/INFORMS.md.
