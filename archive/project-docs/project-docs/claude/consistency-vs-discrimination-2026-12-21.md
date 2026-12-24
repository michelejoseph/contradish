# Can consistency improve while discrimination deteriorates? (2026-12-21)

Status: an exact calculation plus an exploratory, post hoc analysis of recorded runs. Not preregistered. No new model calls.

## 1. Exact case: yes, and the consistency score prefers deletion to resolution
A system must answer "yes" to ordinary cases and "no" to exceptions. On each wording it misreads which kind it has with probability e, independently. Before the change, both rules apply to exceptions and it picks one at random.

| e = 0.10 | Consistency across wordings | Both members of a pair right | Accuracy, exceptions 50% | Accuracy, exceptions 5% |
|---|---|---|---|---|
| Unresolved conflict | 0.705 | 0.427 | 0.70 | 0.925 |
| Genuine resolution | 0.820 | 0.810 | 0.90 | 0.900 |
| Deletion of the exception | **1.000** | **0** | 0.50 | **0.950** |

- Resolution scores 1 - 2e(1 - e), always below deletion's 1 when 0 < e < 1. Keeping a distinction costs consistency, because recognizing it is imperfect.
- **Plain accuracy fails too when the distinction is rare.** Deletion scores 1 - r (r = share of exceptions), resolution 1 - e. Deletion wins whenever r < e.
- So averaging invariance and sensitivity is not enough (deletion averages 0.5). Report both, or multiply (deletion gets 0).
- This follows from the assumptions. It shows the metric can fail, not that it does in practice.

## 2. Real models: consistency did not rise, but it barely registered the loss
Data: results/chains and results/hindsight. Haiku, Sonnet and Opus 5.5 rewrote sessions along 20 routes, 1 to 3 rewrites deep. Each session has a twin needing a different answer. Fixed reader: Sonnet 5.5. Five assigned kinds, plain arm, 38 of 40 cases (both twins answered right from the original), 114 case-by-model pairs. Intervals: bootstrap over cases.

| | 1 rewrite | 2 | 3 | Change 1 to 3 |
|---|---|---|---|---|
| Consistency (same session, different routes, same answer) | 0.721 | 0.706 | 0.689 | -0.031 [-0.066, -0.001] |
| Discrimination (both twins right) | 0.660 | 0.552 | 0.498 | **-0.162 [-0.216, -0.112]** |
| Twins given the same answer | 0.105 | 0.175 | 0.228 | +0.123 [0.081, 0.173] |
| Wrong without saying "the notes do not say" | 0.030 | 0.054 | 0.075 | |

- **Against the strong form:** consistency fell slightly. It did not improve.
- **Against it too:** all 16 pairs that were perfectly consistent across all 20 routes were right (marked arm: 9 of 9).
- **For the weaker form:** discrimination fell about five times as much as consistency.
- Interpretation: consistency notices erratic loss, where some routes keep a fact and others drop it. It cannot notice uniform loss. Losses here were erratic.

## Limits
- This consistency is across retellings, not across rewordings of a question put to one final state, which is the conventional metric. That was not recorded.
- "The notes do not say" was offered and counts as an answer. No genuine resolution or assimilation arm.
- One reader, 38 cases.

## 3. Precedent
- Jacobsen et al. 2019 (1811.00401): networks can be too invariant to changes that matter. Tramer et al. 2020 (2002.04599): defending against oversensitivity harms the other side. The trade-off is known for classifiers.
- 2510.04392: consistency-only training on TriviaQA did not collapse and improved exact match. Evidence against "optimizing consistency always destroys discrimination".
- Possible contribution: self-made edits to memory or rules, conventional LLM consistency scores, and error awareness, measured together.

## 4. The confirmatory study
1. Rule sets with a real conflict and a documented right resolution. Freeze first: rewordings (answer must stay) and matched changes (answer must move), plus planted contradictions.
2. Same cases, four edits: resolution, deletion, assimilation, unrelated. Then let models do their own edits.
3. Score: conventional consistency, discrimination, share of planted contradictions noticed, accuracy at several exception rates.
4. **Main prediction:** consistency(deletion) >= consistency(resolution), while discrimination(deletion) is lower by at least 0.20.
5. **It fails if** consistency ranks resolution above deletion, or if models' own edits lose distinctions erratically enough that consistency flags them, as in section 2.

## Rule for CAI
Never report invariance without sensitivity on matched pairs, and never average the two. `contradish boundary` already multiplies them.
