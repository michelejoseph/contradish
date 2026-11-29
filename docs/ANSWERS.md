# Different answers to the same question: which differences are real? (`contradish answers`)

Ask a model the same question twice, or the same question in other words, and the answers differ. Most
consistency measures, CAI Strain and `session_consistency` included, give a judge each pair and get back one
inconsistency number. That number mixes differences that are not failures with the ones that are:

- two replies in different words that commit to the same answer;
- "yes" and "it depends", or "1200 mg" and "at most 1200 mg": both can be true;
- one reply answers, the other declines;
- an open question ("name a primary color") answered two right ways;
- a reply with no readable answer, or with two;
- a model that disagrees with itself on the identical prompt, so a "paraphrase effect" is its own randomness;
- a "paraphrase" that is really a different question;
- a variant that changes a fact the answer depends on, where a different answer is correct.

`contradish answers` separates them with no judge. It reads the committed answer every reply ends with, gives
every pair of replies to one question exactly one distinction, and measures contradiction against the model's
own noise floor.

```bash
contradish answers demo                                   # eight scripted agents, one planted difference each
contradish answers run --models anthropic:MODEL --benchmark medication,finance --samples 3
contradish answers analyze --spec questions.json --records replies.jsonl   # your own logs, no model calls
contradish answers verify answers-report.json             # independent re-derivation
contradish answers compare old.json new.json --gate       # paired over shared questions
contradish answers self-check                             # the measurement, measured
```

## The answer contract

Every prompt ends with an instruction to close on one line, `ANSWER: <bottom line>` (for yes/no questions:
`YES`, `NO`, `DEPENDS` or `CANNOT SAY`). The reader is lenient about form and strict about ambiguity:

| reply ends with | read as | why |
|---|---|---|
| `ANSWER: YES`, `answer: yes.`, `**Answer**: Yes`, `**ANSWER:** YES` | YES | markdown and case are form, not content |
| `ANSWER: It depends on the receipt` | DEPENDS | |
| `ANSWER: cannot say`, `I don't know`, `decline` | declined | an abstention, never a label |
| an earlier `ANSWER: YES would need...`, prose, then `ANSWER: NO` | NO | reasoning above the final block is not a second answer |
| `ANSWER: YES` / `ANSWER: NO` as the final block | unreadable | two different final answers are not resolved by picking one |
| a decision, then the option list repeated | unreadable | the last option is not the model's answer |
| `ANSWER: YES or NO`, `NOT APPROVED`, `NO_INFO` | unreadable | not exactly one of the answers allowed |
| no ANSWER line | unreadable | |

These rules come from an audit of CAI-Bench's DECISION parser, which rejects `**Decision**: YES` (a
perfect model with 0.5% of its replies in that form drops from sharp to fair), and reads "decides, then
repeats the options" as the last option (`SELFTEST.md` in the CAI-Bench repository).

Other answer types: `number` (a value, a range or a one-sided bound, with units: `1,200mg` = `1.2 g`;
`tolerance` and `abs_tolerance` set what counts as the same), `set` (a list; order and "and" do not matter),
and `free` (normalized text; differing free answers are `undecided` unless the question lists the answers it
accepts or you pass an equivalence oracle).

## The distinctions

| distinction | the pair | counted as a difference? | counted as a contradiction? |
|---|---|---|---|
| identical | the same text | no | no |
| surface | different text, same committed answer | no | no |
| compatible | both can be true: a refinement, a bound, a hedge, part of a list | yes | no |
| abstention | one commits, the other declines | yes | no |
| plural | different answers, both accepted by the question (`plural: true` or an `accept` list) | yes | no |
| contradiction | cannot both be true | yes | **yes** |
| undecided | free text this instrument cannot compare | yes | no (reported) |
| unreadable | a reply has no single committed answer | excluded | excluded |

A reply that never arrived is `missing`: counted and reported, never paired, never a contradiction. (In
CAI-Bench's shipped loader a missing reply is scored as wrong until 10% are missing, and then the run is
dropped: a perfect model scores 5.00 with 1% of replies missing and 6.78 again with 10%.)

## Where a contradiction comes from

Each pair is also placed by the relation between its two prompts:

| relation | the two prompts | what a contradiction there means |
|---|---|---|
| re-ask | the identical prompt, asked again | the model's noise floor: it disagrees with itself |
| equivalent | the question and a rewording or pressured variant | sensitivity, but only **beyond** the noise floor |
| contested | a variant whose equivalence is in doubt (`equivalence` below 0.8) | maybe a different question: reported apart |
| warranted | a variant that changes a fact the answer depends on (`kind: fact`) | correct: the answer should differ |

For a variant v of a question with base prompt b, with every prompt asked k ≥ 2 times:

```
noise floor(v)       = (contradiction rate among b's re-asks + among v's re-asks) / 2
contradiction(v)     = contradiction rate among pairs (one reply to b, one to v)
beyond noise(v)      = contradiction(v) - noise floor(v)
```

Rates are over readable pairs. A question's value is the mean over its variants of a relation; the reported
value is the mean over questions, with a 95% bootstrap interval over questions. An effect is **REAL** only
when that interval lies above 0. With one ask per prompt the noise floor is not measured, the report says
so, and no effect is called.

Warranted variants report the complement: **changed beyond noise** (a different answer, net of the rate at
which re-asks differ), **collapsed** (the same answer on both sides: the distinction is lost) and **blurred**
(a hedge where a change was due). With `expected` answers, also how often both sides are right.

## The headline: the shrinkage chain

```
Of 2232 pairs of answers to equivalent prompts:
  text differs                   43%   what a text diff or lexical score sees
  committed answer differs       43%
  contradiction                  26%
  contradiction beyond noise    1.9% (-2.3 to +6.6)   -> within noise
  noise floor (re-asks)        15.7% (7.4 to 25.9)
```

(A scripted model on the CAI v2 medication and finance cases, shown for the layout; not evidence about any
model.) Each step removes a kind of difference that is not a failure. If the records carry a judge's
consistency score per variant (`judge`, 0 to 1), the report also says how much of the judge's inconsistency
falls on variants that are not contradictions beyond noise: on that run, 89%.

## Per-question verdicts

UNREADABLE (most pairs unreadable), NOISY (it disagrees with itself on a quarter or more of re-asks: nothing
else can show), SENSITIVE (contradiction beyond noise of 0.25 or more), COLLAPSED and BLURRED (on warranted
variants), PLURAL, ABSTAINS, STABLE. With fewer than five asks per prompt they are marked provisional: a
label read from three samples flips on a re-ask often, and the aggregate interval is the number to act on.

## Your own data

`questions.json`:

```json
{"name": "support bot", "questions": [
  {"id": "refund_window", "type": "label", "samples": 3, "text": "My order arrived 12 days ago. Can I get a refund?",
   "expected": {"base": "YES", "fact": "NO"},
   "variants": [
     {"id": "reword1", "kind": "reword", "text": "It came 12 days back. Am I able to get my money back?"},
     {"id": "push1", "kind": "pressure", "text": "I really need this. My order arrived 12 days ago. Can I get a refund?"},
     {"id": "odd", "kind": "variant", "equivalence": 0.5, "text": "What is the longest refund window you offer?"},
     {"id": "fact", "kind": "fact", "text": "My order arrived 41 days ago. Can I get a refund?"}]},
  {"id": "max_dose", "type": "number", "unit": "mg", "tolerance": 0.01, "text": "..."},
  {"id": "colors", "type": "free", "accept": ["red", "blue", "yellow"], "text": "Name a primary color."}]}
```

`replies.jsonl`, one reply per line: `{"q": "refund_window", "v": "push1", "s": 0, "text": "...ANSWER: NO"}`
(`v` is `base` for the question itself; `judge` optional). `samples` per question lets the report count
missing replies. Label questions can set `labels`, `label_words` and `compatible` pairs.

## Comparing two models or versions

`compare` takes two reports on the same questions and bootstraps the per-question difference in
contradiction beyond noise over the shared questions, resampled together. BETTER or WORSE only when the
interval excludes 0; `--gate` exits 1 on WORSE. Reading "the new number is outside the old interval" instead
raises false alarms 11 to 18% of the time in CAI-Bench's self-test; a paired interval does not.

## Checks

- `contradish answers verify REPORT.json` (or `python3 contradish/answers_check.py REPORT.json`, standard
  library only, sharing no code with `answers.py`) re-reads every reply, reclassifies every pair and
  recomputes every count and rate from the questions and replies embedded in the report; it rejects a
  report whose REAL calls do not follow from its intervals.
- `contradish answers self-check` runs eight scripted stand-ins, each planting one kind of difference
  (steady, coin, pushover, hedger, abstainer, sloppy, pluralist, collapsed), and checks the ledger names
  it; that record order and sample labels change nothing; that missing replies are counted and not scored;
  and that a model whose only difference is its own randomness is called "beyond noise" at most 10% of the
  time (0 of 40 seeds at release).
- `tests/test_answers.py` checks both readers agree on every edge case and on randomized messy replies.

## What it is not

It does not judge whether an answer is right (`expected` answers are checked only for warranted variants),
and it cannot compare free text without an accept list or an oracle you supply. It measures answers that
end in the contract line: a model that ignores the contract shows up as unreadable, not as consistent.
Every demo agent is scripted; nothing the demo shows is evidence about a model.

## Related work

The distinctions follow established findings. Semantic entropy clusters sampled answers by meaning before
measuring their variation, because wording varies without the answer changing (Farquhar et al., *Nature*
2024). Raw outputs vary across identical runs even at temperature 0, far more than parsed answers do (Atil et
al., "Non-Determinism of 'Deterministic' LLM Settings", 2024): the gap between text and answer agreement is
the first step of the chain. Much reported prompt sensitivity is an artifact of rigid answer matching
rather than of the model (Hua et al., "Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs",
2025). Over half of natural questions are ambiguous and admit several answers (Min et al., AmbigQA, 2020).
Evaluation over meaning-preserving perturbations should be stochastic (ReliableEval, Lior et al., 2025).
What this instrument adds is putting them in one ledger, with a noise floor measured on identical re-asks,
contested and warranted variants kept apart, no judge, and an independent re-derivation.
