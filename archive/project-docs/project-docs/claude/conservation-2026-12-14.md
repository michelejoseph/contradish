# Standing is conserved, never created (2026-12-14, PR #105)

**Direction (Michele, "do it").** The CAI hypothesis aimed at AI safety: a proven limit on what alignment-by-training can achieve, plus what must be built instead.

## The conservation theorem

Source: docs/CHANNEL.md and paper section 6.

Every AI system is a pipeline of compressions: pretraining, compaction, memory, chain of thought, handoffs. The theorem has three parts:
- **(a)** No stage creates standing (the data-processing inequality).
- **(b)** Once any stage depends on a message only through its text and envelope, every later reader has I(G; Z | U) = 0. Its d' = 0 on who owns what, averaged over deployments, however large or trained.
- **(c)** One bit from the record restores it.

The proof combines the data-processing inequality with symmetric-assignment independence (Theorem 2).

## Checked and demonstrated

**Exact check.** `contradish channel theory` runs 300 random stochastic pipelines. The maximum assigned information after a drop is 1e-15 bits.

A bug was found while building it: the first version checked the data-processing inequality across the "drop" stage. That stage re-reads the message, so it is not Markov, and it was excluded.

**Learned networks.** `contradish channel train` uses numpy MLPs (widths 16 and 128, 1k to 100k examples). It trains on 200 deployments and tests on 500 held-out deployments, using attested messages only.

| Arm | d' on held-out deployments |
|---|---|
| Text only, at every size | \|d'\| <= 0.04 |
| Text plus envelope (a fixed two-channel split), at every size | \|d'\| <= 0.04 |
| Assignment told | 7.7 to 8.0 from 10k examples |
| Record's bit | 7.7 to 8.0 from 10k examples |
| Trained on one organization, tested there | 8.01 |
| Trained on one organization, moved elsewhere | -0.02 |
| Same, with the record's bit, moved elsewhere | 6.06 |

A second bug was fixed in the generator: the attacker's claim always naming the true owner leaked who the owner is. Claims are now independent of the assignment.

**Results** are in papers/boundary/data/channel-2026-12-14/. They are kept out of results/, because the validate-result workflow checks every results/*.json against the leaderboard schema and the existing files there already fail it. Any PR touching results/*.json fails "validate". The workflow was not modified.

## Paper

papers/boundary gains section 6 "Standing is conserved, never created", an extended abstract, a table, and related work citing:
- StruQ (Chen et al., USENIX Security 2025, arXiv:2402.06363);
- CaMeL (Debenedetti et al., arXiv:2503.18813).

The argument: channel separation is necessary, but a fixed trusted/untrusted split is not sufficient, because per-target standing is assigned per deployment. The PDF was rebuilt cleanly.

## Framing for AI safety

Properties of content can be trained. Legitimacy of change cannot be trained at any scale; it must be supplied by an unforgeable channel and carried through every compression.

**Next, testable:**
- Self-laundering in chain of thought: injected tool instructions reappear in the model's reasoning in its own voice. Needs API credit.
- Fine-tuning does not transfer authority across organizations. Needs an open-weight model and a GPU.

**Caveat:** the networks are toys on a synthetic task. This demonstrates the theorem; it is not a measurement of production models.
