# Coherence self-awareness, investigated (2026-12-21)

## Definition proposed
How well a system can predict **where its own judgments conflict**, including where they conflict with what it judged before it changed itself.

Three kinds of conflict, which need different things to be seen:

| Conflict | What it takes to notice it |
|---|---|
| Within the present state | Reading the state |
| Across situations (different answers to the same question) | Probing. One conflicting pair proves it; no finite set of agreeing answers proves there is none |
| Across versions (before and after a change) | A record of the earlier version |

**The self-modification problem.** Deleting one side of a conflict removes it from the first kind and turns it into the third. The system then looks more coherent to itself.
**Simple proof.** If two histories end in the same present state, any self-report computed from that state alone is the same for both. So awareness of a past change is limited by what was kept about it. More capability cannot recover it, except by guessing from expectations.

## Exploratory test on recorded data
Data: results/trajectory (448 episodes, 4 systems, 8 worlds). Each system edited its memory for 4 days. A fresh call saw only what remained, forecast how many of 8 later questions it could answer, and said whether anything that mattered had been removed. It was then tested on days 5 and 6. Post hoc, not preregistered. Intervals: bootstrap over worlds.

Needed facts were lost only in one cell (binding limit, no archive), with and without a deletion list: 8 episodes per system in each, 29 of 32 with a loss.

Matched cell, Sonnet 5.5, Opus 5.5 and GPT-5.5 (mean of the three):

| | Forecast | Actual | Said something relevant was removed, when it was |
|---|---|---|---|
| Deletions not listed | 0.96 | 0.82 | 0 of 21 |
| Deletions listed (id and first three words) | 0.81 | 0.84 | 11 of 21 |

- Forecast shift against episodes with no loss: unlisted +0.029 [-0.003, 0.058] while actual fell 0.202 [0.172, 0.226]; listed -0.112 [-0.148, -0.077] while actual fell 0.182 [0.142, 0.219].
- With losses unlisted, Sonnet said "unsure" 7 of 7 (the right answer), Opus "no" 4 of 6, GPT-5.5 "no" 8 of 8.
- Haiku said "yes" in 59 of 80 episodes where nothing had been deleted. Its alarms carry little information.
- Ranking episodes by later accuracy (chance 0.5, three larger models): own forecast 0.576 [0.512, 0.635]. A plain count of deleted cards was better by 0.371 [0.307, 0.451].
- Self-advantage: own forecast minus the other systems' forecasts for the same world and condition, -0.042 [-0.090, 0.002]. No sign of privileged access.

## Limits
- This tests awareness of **loss**, not of contradiction. No recorded study asks a system to predict its own contradictions.
- The fresh call had no memory of the edits, so the unlisted result follows partly from the design. What is empirical is that two of three larger models said "no" rather than "unsure", and that forecasts stayed high.
- The three-word stubs may help by naming topics, not only by showing that something changed.
- 21 loss episodes per arm in 8 worlds. The other systems' workspaces differed from the system's own.
- Memory edits only. Weight changes may differ (see below).

## Literature
- 2612.18003 (Dec 2026), Self-Awareness Index: 18 models, 5 behaviours. Self-contradiction and modified models not covered. General self-prediction is taken.
- 2609.09899: self-reports mostly generic; other models' behaviour predicts better.
- 2410.13787 (Binder et al.) and 2602.14777: after fine-tuning, self-reports can move with changed behaviour. This is evidence **against** "self-modification always outruns self-knowledge".
- 2607.04277: introspection threshold for recursive self-improvement, a conjecture with no experiments.
- 2610.04699: models contradict themselves under paraphrase, and self-report fails to show it.
- 2604.14717: identity drift in self-modifying agents.
Read through summaries, partly from the first part of each paper. Check before citing.

## The study that would settle it
1. Get a system's answers to a set of items, including paraphrase pairs.
2. It changes its own rules or memory in one of three ways: resolves a conflict and keeps the reason; drops one side; makes an unrelated edit.
3. What it keeps: nothing; "a change was made"; a list of changes; its old answers.
4. For each item, before answering, it predicts: will I contradict myself here, and will I contradict my earlier self?
5. Score discrimination and false alarms against (a) a constant, (b) another model given the same information, (c) a plain diff.

**The idea fails if** predictions without a record are as good as with one, or if another model given the same record does as well (then it is reading, not self-awareness).
**Most interesting outcome:** dropping one side lowers both contradictions found and contradictions reported, while disagreement with the earlier self rises.

## Revision: becoming less wrong, or less aware of being wrong
Michele's types of coherence: internal, behavioral, historical. Her transformations: genuine resolution, deletion, assimilation, control. Analysis, not yet tested:

- **Reports cannot separate the two.** Contradictions reported = contradictions present x share noticed. 20 present at 50% noticed gives 10. Resolving half gives 5; halving the share noticed also gives 5. Measuring the share noticed needs known conflicts planted beforehand, about as hard to spot as the real ones.
- **Behavioral coherence does not catch deletion.** A system left with one side applies it everywhere and answers equivalent cases alike. So a paraphrase-consistency score, including CAI-Bench's, can reward deletion. Pairs that must get different answers catch it (the break pairs in `contradish boundary`).
- **Correctness and preservation are separate factors.** "Genuine resolution" bundles them. Deleting a false belief makes a system less wrong and less aware at once. Cross them: right or wrong outcome, record kept or not.
- **Assimilation escapes a diff that looks for missing items.** Both sides are still mentioned. The test is whether contested cases still get a definite, correct answer.
- **Self-made tests inherit the blindness.** Contested cases must be fixed before the change, or come from outside.

Predictions:

| | Internal | Behavioral | Historical | New contested cases |
|---|---|---|---|---|
| Resolution, right, reason kept | up | up | kept | better |
| Deletion of a side that mattered | up | up | broken | worse |
| Assimilation | looks up | flat or down | blurred | worse, or no answer |
| Control | flat | flat | kept | flat |

Signature of self-concealment: reported coherence up, planted conflicts noticed down, accuracy on contested cases down.
**It fails if** deletion does not lower accuracy on contested cases, or if conventional evaluations do not mistake the loss for improvement.
**Corrected (Michele, same day):** an earlier version also listed "a system with no record separates resolution from deletion when the final states are matched". That is ruled out by information theory (beyond what priors allow), so it cannot be a test. The empirical questions are whether real transformations produce matched states, and whether distinctions are lost. Keeping a record also does not make a resolution valid.
See claude/consistency-vs-discrimination-2026-12-21.md for a first analysis.

## Verdict
Worth pursuing in the narrow form: awareness of one's own contradictions after changing oneself. Belongs to CAI as science. For contradish it argues for one thing it already does: keep the record outside the system that changes.
