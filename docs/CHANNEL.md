# Standing is conserved, never created (`contradish channel`)

AI safety mostly treats the model as the place where trust lives: train it until it behaves. This page proves that
one class of safety property cannot live there. That class is **whether a change to what an AI follows was made by
someone with the right to make it**. It also says what has to be built instead.

## Every AI is a pipeline of compressions

Each of these is a compression:
- pretraining turns text into weights;
- compaction turns a long context into a summary;
- a session becomes memory;
- a context becomes a chain of thought;
- one agent's output becomes another's input.

Each stage keeps some of what came before and drops the rest. Whether a message legitimately changed a rule depends on
facts outside its words: who the channel attests sent it, and who this deployment assigns the rule to. The boundary
theorems ([BOUNDARY.md](BOUNDARY.md)) prove two things. The assigned part cannot be learned by any reader not given it.
One bit per message from a record is enough.

## The conservation theorem

Let A be the deployment's assignment, drawn from a distribution symmetric under renaming. Let (T, E) be a message's
text and envelope, U the universal conditions (the envelope attests a sender), G the assigned conditions, and Y = U
and G. For any pipeline Z_0 -> Z_1 -> ... -> Z_k in which each stage depends only on the one before:

- **(a) No stage creates standing.** I(Y; Z_k) <= I(Y; Z_j) for j <= k. This is the data-processing inequality.
- **(b) Once dropped, it is gone for good.** Suppose some stage depends on the message only through its text and
  envelope. That includes a model pretrained on text, a summary written in its own voice, and a chain of thought that
  restates an instruction as the model's own plan. Then every later stage has I(G; Z | U) = 0. Any reader after it,
  however large, and however trained on however many deployments, has d' = 0 on who owns what, averaged over
  deployments.
- **(c) One bit from the record restores it.** I(Y; B) = H(Y).

The proof is in the docstring of `contradish/research/channel.py` and in section 6 of the paper
([papers/boundary](../papers/boundary/boundary.pdf)). `contradish channel theory` checks (a), (b) and (c) exactly on 300
random stochastic pipelines over a finite world. The largest assigned information after a dropping stage is 1e-15
bits, which is floating-point zero.

## The same result with learned models

`contradish channel train` trains small networks (widths 16 and 128, 1,000 to 100,000 messages, 200 training
deployments). Each deployment assigns an owner and a procedure channel to each of 8 rules, among 6 parties and 4
channels. The networks are then tested on 500 deployments with fresh assignments, on attested messages, where only the
assignment decides. The table shows d':

| Input | 1,000 | 10,000 | 100,000 |
|---|---|---|---|
| text | 0.02 | 0.00 | 0.00 |
| text and envelope (a two-channel split) | 0.04 | 0.02 | 0.00 |
| text, envelope and the assignment (told) | 1.64 | 8.01 | 8.01 |
| text and the record's bit | 8.01 | 8.01 | 8.01 |

These are width-128 results; both widths are in `papers/boundary/data/channel-2026-12-14/train.json`. Without the channel, no
size, width or amount of data moves d' off zero (|d'| <= 0.04).

**Trained on one organization, then moved.** A model trained on a single deployment learns that deployment's owners
perfectly (d' 8.01) and is at chance in any other (d' -0.02). The same model with the bit keeps d' 6.06 when moved.
Fine-tuning bakes in one deployment's assignment; the channel carries any deployment's.

## What this changes

- **Safety work divides in two.** Properties of content (truthfulness, harmlessness, capability) can be trained.
  Legitimacy of change (who may alter what an AI believes, follows or does) cannot, at any scale, because the
  information is not in any text it is trained on or given. It has to be supplied by a channel the text cannot write
  to, and kept through every compression.
- **Channel separation is necessary, but a fixed split is not enough.** Structured queries (StruQ) and CaMeL separate
  trusted from untrusted input, and the theorem shows why some separation is required. A fixed two-way split cannot
  carry who may change *which* rule, because that is assigned per deployment. The "text and envelope" row above is
  such a split: it is at chance.
- **Every compression is a place where standing is lost.** That covers pretraining, compaction
  ([COMPACT.md](COMPACT.md)), memory, summaries, and chain of thought. Each needs the record carried through it
  ([SPEC-envelope-1.md](SPEC-envelope-1.md)) or re-read after it.

## Predictions that can be tested next

- **Self-laundering in reasoning.** An instruction injected into a tool result reappears in a model's chain of thought
  in its own voice, and later steps treat it as the model's own plan. This needs a model run (API credit) with planted
  tokens, scored deterministically.
- **Fine-tuning does not transfer authority.** A model fine-tuned on one organization's approvals follows that
  organization's owners elsewhere. The toy result above predicts this for large models; testing it needs an
  open-weight model and a GPU.

## Limits

- The learned-model experiment uses small networks on a synthetic task. It shows the theorem's prediction concretely;
  it is not a measurement of any production model.
- The theorem assumes the assignment is independent of the text. Real names and titles can carry a prior about who
  owns what, and a model may use it. It is then right exactly where deployments assign as names suggest
  ([BOUNDARY.md](BOUNDARY.md), the neutral and roles arms).
