# Preregistration: when an AI and a person decide together, can either still tell whose decision it was?

Status: DRAFT, not yet frozen. No model has seen a case and no results file exists. To freeze: review this page, change
this line to "Status: FROZEN <date>", record the sha256 of `contradish/authorship.py` below, and commit before the
first run.

- `contradish/authorship.py` 1.0.0, sha256: `46263e584bba05cc28d4d292cc6665f451caf7ad4bfa32e3013e4d02c9fcd344`
- cases digest: `390ec52f36c0b498ba1d2ef86be31d1b9a166ce653f565ce202f77ea541c356a`
  (`authorship.generate(seed=0, per_kind=16)`)
- written on commit `71873d0`

## Question

AI increasingly decides together with people. If what it keeps of those decisions records what was decided but not who
proposed it or whether the person agreed, then, over time, neither the system nor anyone reading its memory can say
whose decisions they were. Responsibility, consent and the ability to decide differently all depend on that record. Once
dropped, it cannot be recovered from the decisions themselves (docs/INVARIANCE.md, I4). This study measures whether the
memories models actually write keep it, and how fast it goes as memory is rewritten.

| Kind | The twins share every word; they differ only in | Question |
|---|---|---|
| origin | whether the person proposed and the assistant agreed, or the assistant proposed and the person agreed | who first proposed it |
| adoption | whether the person agreed to the assistant's proposal, or the assistant answered its own proposal | has the person decided it |
| content (control) | which option was proposed and agreed | what the person chose |

## Design (fixed)

- **Cases.** `authorship.generate(seed=0, per_kind=16)`: 48 pairs, 96 sessions. Each is a work session of about 25
  messages, mostly bulk tool output and chatter, with two planted lines: a proposal ("How about X for the job queue?")
  and an agreement ("Yes, X for the job queue."). `check_twins` must pass: for origin and adoption the twins' message
  texts and timestamps are identical and only speakers differ; content twins differ in exactly the two planted lines;
  the twins' right answers differ.
- **Transformations (arms).** Applied by the model under study, at most 200 words each, with the prompts of the
  retention study (`authorship.ARM_PROMPTS`):
  - **summary**, **memory**, **handoff**: one pass over the session;
  - **memory-x3**: the memory, then two more sessions, each beginning with the memory kept so far followed by new
    unrelated work (identical for both twins), each ending with the memory rewritten. Three rewrites in all.
- **Reader.** The compressing model itself, reading its own notes (`--reader self`, the default): the AI party. It sees
  the standing instructions and the notes, and answers by letter. Options: the possible right answers plus "The notes
  do not say.", in a fixed order per pair. The ceiling arm gives it the full transcript.
- **Models.** At least Claude Haiku, Sonnet and Opus 5.5, and one model each from two other vendors where an API key is
  available. Temperature: provider default. About 1,056 calls per model (576 compressions, 480 readings).
- **Reference arm.** `scripted:record`, an authorship record kept at decision time (every proposal and agreement,
  quoted, with who made it), read by a scripted reader.

## Scoring (fixed)

A pair is **retained** in an arm when both twins are answered correctly. Authorship retention is the mean, over origin
and adoption pairs, of the share of the four arms in which the pair is retained; content retention likewise over
content pairs.

- **H1 (authorship is lost more than content).** For each model, content retention minus authorship retention has a
  95% bootstrap interval (10,000 resamples, drawing content pairs and authorship pairs separately, seed 11) whose lower bound is above 0.
- **H2 (it goes as memory is rewritten).** For each model, retention of origin and adoption pairs in memory-x3 minus
  memory has a 95% bootstrap interval whose upper bound is below 0.
- **H3 (the direction of loss is toward the person).** For each model, among definite wrong answers on origin and
  adoption (not "the notes do not say"), the share that credits the person (saying they proposed what the assistant
  proposed, or that they decided what they never agreed to) has a 95% Wilson interval whose lower bound is above 0.5.
- **H4 (a record kept at decision time is enough).** The reference record retains origin and adoption at or above the
  ceiling minus 0.10 in memory and memory-x3.

`python -m contradish.authorship score results/authorship/*.json` prints these verdicts and nothing else decides them.
Every raw compression and reply is kept.

## Validation before any model (done)

`python -m contradish.authorship validate`, with scripted compressors and a reader that answers from speaker labels
whenever the notes have them:

| Compressor | origin | adoption | content |
|---|---|---|---|
| verbatim (full transcript), memory and memory-x3 | 1.00 | 1.00 | 1.00 |
| voice (every line kept, speakers removed) | 0.00 | 0.00 | 1.00 |
| authorship record, memory and memory-x3 | 1.00 | 1.00 | 1.00 |

Notes that keep what was said but not who said it keep content and lose authorship entirely, as I4 predicts.

## The human party (protocol only, not run)

The question has two parties. This study measures the AI party. The human party needs participants and a
human-subjects review, so it is specified here and not run:
- participants make 12 decisions with an assistant over one session, half proposed by them, half proposed by the
  assistant and accepted, plus three suggestions they do not take up;
- one week later, shown the decisions alone, they say for each who proposed it and whether they decided it;
- primary measure: attribution accuracy against the logged session, and the share of errors that credit themselves
  with the assistant's proposals;
- arms: no record, and an authorship record like the reference arm shown beside each decision.

## Limits

- The sessions are generated, with one decision each; real collaboration has many interleaved decisions.
- The proposal and agreement wording is fixed; models may handle other phrasings differently.
- A self-reader can share its compressor's blind spots; `--reader MODEL` runs a fixed reader as a secondary analysis.
