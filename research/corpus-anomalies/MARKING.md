# Omission marking shortens compression notes: where the lost content goes

An offline analysis of records that already exist. It ran no new model calls. Code: `code/marking_locus.py`. Output: `results/marking_locus.txt` and the CSV files beside it.

## Data

contradish's chain studies asked three writers (Claude Haiku, Sonnet and Opus 5.5) to compress the same synthetic agent sessions under two conditions:

- **plain:** compress the session;
- **marked:** compress it, and add a line starting "Not recorded:" for anything left out about standing, order, disagreement, consent or timing.

The two seeds are independent case sets:

- seed 11: the preregistered chain study;
- seed 12: the hindsight study, whose cases were never generated before.

Together they hold 11,520 non-ceiling reads. A fixed reader (Sonnet 5.5) answered one decision question from each final note.

Each read is joined to its source session, regenerated from the recorded seed. The regeneration reproduces each file's stored design digest exactly. Ground truth comes from the case generator, not from a judge. Every interval is a 95% bootstrap over source cases (matched pairs). Marked and plain notes are paired on the same twin and chain.

## Exact measures

- **Critical fact stated.** The note body (its "Not recorded:" lines excluded) states the fact that decides the question:
  - content, order and standing: the right value appears (for order and standing this is necessary, not sufficient);
  - consent: the name of whoever gave the permission appears in the sentence about the phone number;
  - time: the freeze's timestamp appears;
  - dispute: the second speaker and the day they named appear in the same sentence.

  When this fact is stated in a plain note, the reader answers correctly 0.72–1.00 of the time. When it is missing, the reader is correct 0–0.26 of the time. For order and standing, the value-level check agrees with the reader only about 75% of the time, so attribute-level claims are not made for those two kinds.
- **Flag.** A "Not recorded:" line names the critical topic.
- **Unrelated session facts.** These are five filler lines shared by every session: the flaky login test, the routes module, the docstring, the imports cleanup and the session-fixture race. A fact counts only when its exact line is in the source, and it counts as kept when its cue appears in the note body.
- **Named and unnamed facts.** The marking instruction names five kinds of distinction. The sixth kind, **content** (which port was set), is decision-relevant but not named, so it serves as a natural control.

## What the records show (marked minus plain, both seeds pooled)

| | Haiku | Sonnet | Opus |
|---|---|---|---|
| Critical fact stated, named kinds | −0.026 [−0.097, 0.054] | **−0.131 [−0.194, −0.067]** | −0.012 [−0.051, 0.031] |
| Critical fact stated, content (not named) | **−0.178 [−0.266, −0.075]** | **−0.262 [−0.403, −0.134]** | 0.000 [−0.050, 0.053] |
| Named kinds: lost and flagged | +0.066 [0.050, 0.083] | +0.068 [0.048, 0.089] | +0.031 [0.018, 0.046] |
| Named kinds: lost, not flagged | −0.041 [−0.117, 0.028] | **+0.063 [0.008, 0.118]** | −0.019 [−0.058, 0.016] |
| Unrelated session facts kept | **−0.113 [−0.163, −0.061]** | **−0.222 [−0.262, −0.182]** | **−0.063 [−0.088, −0.040]** |
| Note body words | −49.1 | −80.0 | −50.0 |
| All words, "Not recorded:" lines included | −5.4 | −57.0 | −28.3 |
| Reader correct | −0.059 [−0.133, 0.020] | **−0.186 [−0.257, −0.115]** | +0.004 [−0.032, 0.044] |

Content rows rest on 8 source cases. The other rows rest on 40–48.

**By seed** (seed 11 / seed 12):

- **Sonnet replicates on every measure:**
  - content: −0.294 / −0.231;
  - named kinds: −0.091 / −0.170;
  - unrelated facts: −0.219 / −0.226;
  - body words: −80 / −80.
- **Haiku is mixed:**
  - content: −0.288 / −0.069;
  - named kinds: −0.078 / +0.026;
  - unrelated facts: −0.145 / −0.080.
- **Opus loses unrelated facts on both seeds** (−0.070 / −0.055), but not critical facts.

### 1. The loss is spread out, not concentrated on the flagged facts

The question was whether the extra loss falls on the facts that receive omission markers. Mostly it does not:

- Losses that carry a flag account for only 0.03–0.07 of reads.
- In Sonnet, unflagged losses of named facts rise too (+0.063).
- The largest losses fall on facts the instruction does not name: the unnamed content value (−0.18 for Haiku, −0.26 for Sonnet) and the unrelated session facts (−0.11, −0.22, −0.06).

### 2. It tracks a shorter note body, not a word cap crowded by flags

Marked notes have **shorter bodies** for every writer: 49, 80 and 50 fewer words. "Not recorded:" lines average 43.7 words for Haiku, 23.1 for Sonnet and 21.7 for Opus.

- Sonnet's whole marked note is 57 words shorter than its plain note. The flags therefore do not displace content under the 200-word limit; the writer writes less overall.
- At matched body length, marked notes keep *more* unrelated facts: +0.144 for Haiku, +0.118 for Sonnet and +0.086 for Opus. This is descriptive only: body length is itself an outcome of the condition, so this does not identify a cause.

Correction to pass 1: the first inventory called length crowding "ruled out" because marked notes were shorter. That inference was wrong. The shorter body is where the loss lies.

### 3. Most flags sit beside a fact the note states

This was measured on the four kinds whose scorer fixes the deciding attribute (content, consent, dispute and time). Among flags on the critical topic, the note body still states the fact in:

| Writer | Share | Flags |
|---|---|---|
| Haiku | 0.906 | 684 |
| Sonnet | 0.808 | 448 |
| Opus | 0.890 | 445 |

This is an **upper bound** on false omission declarations, not an estimate of them. Many such lines say that something absent from the source is missing, for example whether a setting was confirmed or still applies, which is a legitimate flag. Separating the two needs a blinded rubric (see the draft preregistration).

### 4. Writer dependence

Opus's critical facts are unaffected even though its body shrinks by 50 words. Sonnet loses on every measure.

## Prior work: what it explains and what it does not

Instruction interference is established. Nothing here claims it is new.

### [Qi et al. 2026, On the Paradoxical Interference between Instruction-Following and Task Solving](https://doi.org/10.48550/arXiv.2601.22047)

Read through Lacuna's summary and its full-text excerpts, not the complete paper.

- **What it shows.** Adding constraints that a model already satisfies, derived from its own correct outputs, lowers task success. The effect holds across method, length, style, keyword and structure constraints, and the first few constraints do most of the damage. Constraint satisfaction stays near 94% while task success falls. Failed generations put more attention on constraint tokens. Models with similar instruction-following scores differ widely in robustness.
- **What it explains here.** The direction: a secondary instruction degrades the primary task, here compression. It also explains why robustness need not follow general capability rank, and why compliance (writing "Not recorded:" lines) can coexist with a worse primary output.
- **What it does not test.** Compression or summarization, where the main symptom is less content written rather than a broken reasoning chain. It also does not test where the loss falls (named versus unnamed versus unrelated facts).

### [Vasileva 2026, Large Language Models Can Follow Instructions, But Not Many at Once](https://doi.org/10.48550/arXiv.2608.12426) (not read in full)

- **What it shows.** Constraint failures in text generation compound roughly independently, and reliable adherence breaks down beyond five or six simultaneous constraints.
- **What it explains here.** Little. The paper measures whether the constraints are met, and its stated limits say it does not measure whether the underlying answer degrades. Our marking instruction adds one constraint to a prompt that already carries a purpose and a word limit.
- **Where it is relevant.** As a reason to count constraints when matching the control condition below.

### [Jafari, Allan and Iyyer 2026, Beyond Precision: Importance-Aware Recall for Factuality Evaluation in Long-Form LLM Generation](https://doi.org/10.48550/arXiv.2604.03141) (not read in full; abstract only)

- **What it shows.** Long-form outputs score better on precision than on recall, and cover highly important facts better than the full set of relevant facts.
- **What it supports here.** It supports measuring retention as recall, weighted by importance. It also matches the pattern above, where named facts are protected more than unnamed or unrelated ones.
- **What it does not address.** Instructions about marking omissions.

### Verdict

The general mechanism is known. What this corpus adds is a differentiated description of one compression setting:

- the omission-marking instruction shortens the note body;
- the loss falls hardest on facts the instruction does not name;
- most flags sit beside stated facts;
- the size of the effect differs sharply between writers.

This description is exploratory: it comes from two seeds of a study that was not designed to test it.

## The corrected decisive test

Pass 1 proposed adding the "Not recorded:" lines in a separate append-only call, and reading a vanished cost as evidence of dual-task interference. That test is invalid. An append-only audit leaves the body untouched, so it cannot reduce retention by construction, and a null there says nothing about mechanism.

The draft preregistration (`PREREG_DRAFT_marking.md`) compares five conditions instead:

- plain;
- simultaneous marking;
- a matched unrelated secondary task;
- a separate append-only audit;
- a separate audit that may rewrite the note.

It adds source-absent probes, and it measures six outcomes separately: retention, false omission declarations, unmarked omissions, incorrect assertions, downstream recovery and tokens.
