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
- At matched body length, marked notes keep *more* unrelated facts: +0.144 for Haiku, +0.118 for Sonnet and +0.086 for Opus. This is descriptive only: body length is itself an outcome of the condition, so this does not identify a cause. A long marked note and a long plain note come from writers who stopped at different points for different reasons, so the comparison conditions on something the treatment changed. The reversal cannot show that marked notes are denser, and it is not used as evidence below.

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

## Completion criterion or selection competence? (second audit, 2026-12-27)

The matched-length reversal raised a candidate: marking changes **when a writer stops** (a completion criterion), not **how well it selects** (information-selection competence). Conditioning on generated length cannot settle that, so the records were tested in ways that do not condition on length. Code: `code/completion_tests.py`. Output: `results/completion_tests.txt`.

### (a) Plain Sonnet and Opus notes fill the word limit; marked notes stop short of it

| Writer | Notes over 180 words, plain → marked | Median words, plain → marked |
|---|---|---|
| Sonnet | 0.658 → 0.164 | 188 → 132 |
| Opus | 0.642 → 0.273 | 188 → 160.5 |
| Haiku | 0.080 → 0.302 | 151 → 161.5 |

Haiku's plain notes do not reach the limit.

### (b) Flags do not displace the body

Within marked notes, the number of "Not recorded:" lines correlates slightly *positively* with body words: +0.15 for Haiku, +0.15 for Sonnet and +0.07 for Opus. **Rejected:** flags take the room that content would have had.

### (c1) Nestedness is uninformative

When a marked note keeps fewer facts, its set lies inside the paired plain set in 0.98–0.99 of pairs. A size-matched random baseline gives 0.93–0.96, because plain notes keep almost every fact. This ceiling makes the test uninformative.

### (c2) Dropping by salience is suggestive for Haiku and Opus, not Sonnet

The question is whether facts that plain notes keep less often are the ones dropped under marking. Rank correlations between the two are −0.71 for Haiku, −0.26 for Sonnet and −0.77 for Opus, over only six fact types.

### (d) Late-session facts are lost most, in Sonnet and Opus

The case generator places the five filler lines at random positions in the session. A fact's position is therefore assigned, not chosen by the writer, and this test conditions on nothing the writer produced.

Marked minus plain, regressed on position (0 = first message, 1 = last):

| Writer | Seed 11 | Seed 12 |
|---|---|---|
| Sonnet | −0.291 [−0.420, −0.178] | −0.298 [−0.456, −0.133] |
| Opus | −0.197 [−0.354, −0.070] | −0.202 [−0.334, −0.079] |
| Haiku | +0.142 [0.008, 0.255] | +0.049 [−0.052, 0.142] |

By thirds of the session (early / middle / late):

- Sonnet: −0.167 / −0.263 / −0.357;
- Opus: −0.020 / −0.083 / −0.151;
- Haiku: −0.121 / −0.146 / −0.045.

Sonnet and Opus show the gradient in every purpose. It is strongest in summaries (−0.447 for Sonnet, −0.382 for Opus) and weakest in compactions (−0.121 and −0.065). The filler types sit at similar mean positions, 0.32–0.46.

### (e) Marked notes follow session order more closely

The mean Spearman correlation between a fact's place in the session and its place in the note rises under marking:

- Sonnet: 0.339 → 0.538;
- Opus: 0.257 → 0.469;
- Haiku: 0.345 → 0.430.

### Reading

For the two writers whose plain notes fill the limit, marked notes are more chronological and stop earlier, and what they lose is the end of the session. That is the signature a changed stopping point predicts. A general loss of selection competence predicts no position gradient. Haiku, whose plain notes do not fill the limit, shows no late-session loss, so its smaller and less consistent cost needs another account.

This is observational. Position is assigned, but stopping is inferred, not manipulated.

### Prior work on length, density and salience

- **[Adams et al. 2023, From Sparse to Dense: GPT-4 Summarization with Chain of Density Prompting](https://doi.org/10.48550/arXiv.2309.04269)** (read through excerpts of its full text).
  - At a fixed length, densified summaries carry more entities and show *less lead bias* than vanilla GPT-4 summaries. Humans prefer more density than vanilla prompts give, up to a trade-off with readability.
  - This establishes that how much fits in a fixed length, and how much of the start of a text a summary favours, both depend on the prompt. A marking instruction that pushes notes toward a chronological account that stops early falls within that known space.
- **[Trienes et al. 2025, Behavioral Analysis of Information Salience in Large Language Models](https://doi.org/10.48550/arXiv.2502.14613)** (CC BY; read through excerpts of its full text).
  - It uses **length-constrained summarization at set targets (10–200 words) as a probe of content selection**, reasoning that under a smaller budget a well-behaved model drops the least salient content first. It traces content salience maps across lengths and measures *incremental consistency* (a longer summary should contain the shorter one's claims). Stronger models follow length instructions better and are more incrementally consistent.
  - The randomized-length design below is this method applied to two prompt conditions. The method is theirs.
- **[Zhou et al. 2026, What Matters to an LLM? Behavioral and Computational Evidences from Summarization](https://doi.org/10.18653/v1/2026.findings-eacl.302)** (not read in full; summary only).
  - It derives each model's empirical importance from what persists across summaries of different target lengths. Importance depends on model family and genre more than on size, and models do not always meet their length targets.
  - It supports writer-dependent selection (our writer differences) and warns that length targets are met only approximately.

## Randomized body-length targets: what they could and could not distinguish

**The design.**

- **Conditions:** plain and marked, each given an assigned target of about T words, with T ∈ {100, 140, 180, 220}, randomized per note.
- **Scope:** summaries only (the strongest gradient), two twins per case, writer Sonnet.
- **No word limit:** the instruction "at most 200 words" is replaced by the target, so the limit cannot shape plain notes.

**What each account predicts at equal *assigned* targets.** These are intention-to-treat estimates; achieved length is analysed with the target as an instrument.

| Account | Retention, marked against plain | Late-session gradient | Retention against achieved length |
|---|---|---|---|
| Changed completion criterion | equivalent wherever achieved lengths match | absent | one curve for both conditions |
| Reduced selection competence | lower at every target | may persist | marked curve below |
| Reprioritization toward named facts | similar overall; named facts up, unnamed facts down | absent | crossing curves by fact class |

**What it cannot do.**

- **If marked notes keep stopping short of their target,** compliance itself becomes the finding, and the contrast at fixed length is identified only through the instrument. That needs the exclusion restriction: the target acts on retention only through length.
- **A length target is itself an added instruction,** with the interference effects of Qi et al. 2026. It is applied equally to both conditions, but it may interact with marking.
- **Equivalence must be shown,** never inferred from a non-significant difference. With the observed between-case SD (0.130, Sonnet), 80% power for a TOST with margin 0.05 needs 58 cases if the true difference is 0, and 117 if it is 0.02. The SD comes from eight notes per case over four purposes, and a pilot would have to re-estimate it.

**Cost.** Two conditions × four targets × two twins makes 16 notes and 16 reads per case. That is about 1,860 calls at 58 cases, after a compliance pilot of about 200 calls, which is too small to estimate effects.

## Status of this line (2026-12-27)

**Kept.**

- **Empirical contribution to compression reliability:** an omission-marking instruction shortens notes, loses more than it flags, and hits facts it does not name hardest.
- **Signature in writers that fill the word limit:** the loss is chronological and falls late in the session.
- **Writer dependence:** the pattern differs between writers.

**Rejected or not supported.**

- **Loss concentrated on flagged facts:** rejected.
- **Flags displacing the body under the limit:** rejected.
- **Nestedness as evidence:** uninformative.
- **Dropping by salience:** suggestive in two writers only.
- **The matched-length reversal as evidence of greater density:** not interpretable causally.

**What survives.** One differentiated *mechanistic* prediction for this setting: at assigned, randomized lengths, a changed completion criterion predicts equivalence and no late-session gradient, where reduced competence predicts a deficit. It is stated above, and the experiment that would test it is costed. It is not run.

**What does not survive.** No theory-level claim does. Instruction interference, prompt-dependent density and lead bias, and length-probed salience are all established. **The foundational line is closed.** Whether to run the length-target study is an applied decision about compression reliability, not part of this line.

## The corrected decisive test

Pass 1 proposed adding the "Not recorded:" lines in a separate append-only call, and reading a vanished cost as evidence of dual-task interference. That test is invalid. An append-only audit leaves the body untouched, so it cannot reduce retention by construction, and a null there says nothing about mechanism.

The draft preregistration (`PREREG_DRAFT_marking.md`) compares five conditions instead:

- plain;
- simultaneous marking;
- a matched unrelated secondary task;
- a separate append-only audit;
- a separate audit that may rewrite the note.

It adds source-absent probes, and it measures six outcomes separately: retention, false omission declarations, unmarked omissions, incorrect assertions, downstream recovery and tokens.
