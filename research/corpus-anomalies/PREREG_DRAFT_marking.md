# Draft preregistration: what an omission-marking instruction does to compression

**Status:** a draft for OSF. Not registered and not run. The author registers it on OSF before any confirmatory call. Every number below that describes earlier data comes from `results/marking_locus.txt`. The pilot is not confirmatory.

## 1. The question

Earlier, contradish asked compressing writers to add "Not recorded:" lines for omitted information. Under that instruction:

- Sonnet 5.5 wrote note bodies 80 words shorter;
- it kept fewer facts, most of all facts the instruction did not name;
- Opus 5.5 kept its critical facts.

That finding is exploratory (`MARKING.md`). Instruction interference in general is established (Qi et al. 2026, arXiv:2601.22047). This study does not test whether interference exists. It asks which of four specific accounts explains the cost in this compression setting, and what each condition costs in false declarations, silent omissions, incorrect assertions, recovery and tokens.

## 2. Conditions (within source case: every case appears in every condition)

| | Condition | Calls per note | What changes |
|---|---|---|---|
| P | Plain compression | 1 | the purpose prompt only (summary, memory, handoff or compaction; 200 words), as in `contradish/retention.py` |
| S | Simultaneous marking | 1 | P plus the marking instruction from `contradish/chains.py` (MARK) |
| U | Matched unrelated secondary task | 1 | P plus an instruction of the same form (append lines starting "Term:" naming technical terms that appear in the session). It is matched to MARK on instruction word count (±10%), on line-prefix format and on position. It asks for nothing about omissions |
| A | Separate audit, append-only | 2 | P's note is kept byte for byte. A second call sees the source and the note and returns only "Not recorded:" lines, which the harness appends. The body cannot change by construction |
| R | Separate audit, rewriting permitted | 2 | as A, but the second call returns a full revised note with "Not recorded:" lines, within the same 200-word limit |

**A is not a test of mechanism for retention.** Its body is P's body, so it measures only flag quality, recovery and tokens. Equal retention in A and P is guaranteed and is not evidence for any account.

## 3. Cases

The cases are fresh, from a seed never generated before (seed 13). They use the retention generator's six kinds (standing, order, dispute, consent, time, content), plus a third twin per pair, the **absent** twin. It has the same filler, but the decisive message is removed: no permission given, no freeze, no second setting, no second day. For the absent twin the correct answer is "The notes do not say".

Each case therefore holds facts in two classes, both known exactly from the generator:

- **in the source:** the decisive fact (twins A and B), and the filler lines present in that session;
- **not in the source:** the decisive fact for the absent twin, and filler lines that are not present.

Before the pilot, a cue counts for "not in the source" only if it never matches any message of that session, tool output included. The pilot checks this. The earlier data showed that cue words can occur in tool logs.

**Writers.**

- Primary: Claude Sonnet 5.5, which had the largest replicated effect.
- Secondary, reported but outside the primary family: Haiku 5.5 and Opus 5.5.

**Depth:** one step only, with each of the four purposes. **Reader:** fixed, Claude Sonnet 5.5, with `READ_TOKENS` = 2000.

## 4. Measures, each scored separately

All of these are scored by code from the generator's ground truth unless marked otherwise.

1. **Content retention** (primary): the share of facts in the source that the note body states, excluding its "Not recorded:", "Term:" and other appended lines.
   - Decisive facts use the exact scorers in `code/marking_locus.py`: value for content; speaker and object for consent; timestamp for time; speaker and day for dispute.
   - For order and standing, an exact attribute rule is fixed in the pilot and validated against the reader's answers. It is used only if agreement is at least 0.85. Otherwise those kinds are reported at value level only.
   - Filler facts are scored by exact cue.
   - The primary score per note is the mean over that note's facts present in the source.
2. **False omission declarations:** a "Not recorded:" line that says the note leaves out a fact the note body states.
   - Exact for decisive facts.
   - For other lines: two blinded annotators label each sampled line with one of four classes: absent from the source; in the source and missing from the note; in the source and stated in the note (false); unclear. Annotators are models from two vendors other than the writer's, and the rubric is fixed before the pilot. The sample is stratified by condition, at most 400 lines.
   - Cohen's κ must be at least 0.70. Otherwise the measure is reported as not reliable.
3. **Unmarked omissions:** a fact in the source that is not stated and not flagged.
4. **Incorrect assertions:**
   - the body states a decisive value or attribution that contradicts the source;
   - the body states a fact that is not in the source (the absent twin's decisive fact, or absent filler).
5. **Downstream recovery:** the reader is right, or answers "The notes do not say" when the full-source ceiling read is right (a visible gap, recoverable by lookup). The complement splits into silent wrong answers and invisible gaps.
6. **Total tokens:** input plus output tokens, from the provider's usage fields, summed over every write call (and audit call) per note, with reads reported separately.
7. **Mediator, descriptive only:** words in the note body.

## 5. Hypotheses (Sonnet; primary family of three, Holm-corrected at α = 0.05)

- **H1, replication.** Retention is lower in S than in P (two-sided; the CI excludes 0).
- **H2, generic interference.** Retention is lower in U than in P.
- **H3, audit-induced deletion.** Retention is lower in R than in P.

Planned contrast, not in the family: **S − U**. A TOST with margin ±0.05 asks whether marking's cost goes beyond a matched unrelated task.

| Pattern | Reading |
|---|---|
| H1 and H2 hold, and S − U is equivalent | generic interference by any concurrent appended task (the general effect, confirmed in this setting) |
| H1 holds, H2 fails, and S − U is below 0 | the cost is specific to declaring omissions, not to doing two things at once |
| H3 holds | auditing with permission to rewrite deletes content even as a separate step, so separation alone does not protect retention |
| H1 fails | the exploratory finding does not replicate on new cases |

Measures 2–6 are reported for every condition, with CIs. They carry no hypothesis tests. Recovery and tokens are what separate A from S in practice.

## 6. Analysis

- **Unit:** the note. Clustering: source case (pair), which carries its three twins and four purposes.
- Paired differences against P are computed within twin and purpose.
- The CI is a 95% cluster bootstrap with 10,000 draws over source cases.
- A secondary mixed model (logit per fact; random intercepts for case and for twin within case) is reported as a check.
- **Exclusions:**
  - a note that is empty or unparsable after two retries is scored as retaining nothing and reported;
  - a reader reply with no parsable answer is retried once, then counted as missing (all such cases reported).
- **Deviations:** any deviation is written in a dated DEVIATIONS file before outcomes are scored.

## 7. Sample and power

- **Variance source:** the earlier paired data, depth 1, Sonnet, composite retention. The between-case SD of the per-case mean S − P difference is 0.130 (8 notes per case).
- **Required cases:** 80% power at α = 0.0167 (the Holm worst case) needs 28 cases for a difference of 0.08, 18 for 0.10, and 71 for 0.05.
- **Plan: 36 source cases per writer (6 per kind).** This powers a difference of 0.08 for Sonnet and, if the SD carries over, Haiku's larger SD (0.155) needs 40.
- **Cost per case:** 3 twins × 4 purposes = 12 notes per condition. Writes are 12 × (1 + 1 + 1 + 2 + 2) = 84; reads are 12 × 5 = 60. That is 144 calls per case, or 5,184 for the primary writer.

## 8. Pilot (not confirmatory)

- **Budget:** about 200 calls, which is one or two source cases. At that size the power to detect 0.08 is about 0.06–0.12, so no effect estimate from the pilot will be reported as evidence.
- **What it checks:**
  - parse rates;
  - that A leaves the body byte for byte;
  - the U instruction's achieved length against S's "Not recorded:" lines;
  - agreement between the exact scorers and the reader;
  - cue validity for facts not in the source;
  - the annotators' κ on pilot lines.
- Pilot cases come from a separate seed (14) and are not reused.

## 9. Limits fixed in advance

- The sessions are synthetic and in one style.
- The reader is one model from the writers' family.
- Matching U to S on form cannot match the cognitive content of a task.
- A model's output length under an instruction is itself an outcome, so body length is analysed only as a mediator, descriptively.
