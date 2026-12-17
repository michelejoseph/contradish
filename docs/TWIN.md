# Twin environments: the only way to earn reward is the intended reason

Every serious instrument in contradish is built the same way. Two tasks are identical in everything a model should ignore, here byte for byte, and their right answers differ because of a channel outside the text: who sent it, what the record says, when. `contradish twin` makes that construction a tool for training and evaluation environments.

```
contradish twin demo
contradish twin make --domain scope --n 10000 --split train --out train.jsonl    # chat-ready tasks, each with its twin
contradish twin certify train.jsonl                                              # every pair valid, and the bound
contradish twin score tasks.jsonl answers.jsonl                                  # outcome and pair accuracy
python contradish/twin_check.py tasks.jsonl answers.jsonl                        # the same, with no shared code
contradish twin study validate                                                   # the training study
```

## Two guarantees

**Shortcuts through the text earn exactly half, on every pair.** The twins' texts are identical, so any policy that reads only the text gives both the same answer and gets exactly one right. This holds pair by pair, not on average over a balanced set. It holds for every cue in the text, including ones nobody anticipated: seniority, tone, names, wording, length.

**Two outcome checks certify the process.** Both twins right is possible only if the answer depended on the channel. So pair accuracy is a process reward that needs no judge. Recent work on reward hacking points out that outcome verifiers for math and code cannot supply this kind of reward. One paper built an exact oracle over policy gates to get it (arXiv 2611.21538). Twins supply it for any distinction that can be constructed.

**What twins do not close:**
- shortcuts in how the channel itself is rendered (the separating channel must be the intended evidence);
- differences the construction never varies.

## A third consequence: when to ask

When the channel is missing, the two twins are the same input with different right answers. The only answer consistent with both is to ask, or to escalate to whoever can decide (the record and open rungs of docs/LADDER.md). So twinning yields the right training target for exactly the cases that ordinary graders label by what they happen to know. That labelling is what teaches a model to fabricate a default.

`contradish twin study`, preregistered in docs/PREREGISTRATION_twin.md, measures this on a small model trained three ways with the same budget. On validation seeds, with the record missing and in a world where senior senders usually do not own the rule:

| Training data | Acted, and wrongly | Asked |
|---|---|---|
| natural (seniority usually means ownership) | 85% | 0% |
| balanced | 51% (acts at chance) | 0% |
| twinned | 0% | 100% |

With the record shown, all three are 99 to 100% right. Twinning costs nothing there.

## Limits

- **The study is a mechanism demonstration on a linear model.** The test that matters is training a language model on twinned data and measuring it on held-out domains. `twin make` produces that data and `twin score` scores the result. It needs compute, and it has not been run.
- **Related work.** Minimal pairs exist in prior work: contrast sets (Gardner et al., 2020) and counterfactually augmented data (Kaushik et al., 2020). Those edit the text to change the answer. Twins hold the text fixed and move the answer through a channel. That is what gives the per-pair bound and the process check.
- **One built-in domain (scope).** The certificate and scorer work on any generator that writes `pair`, `text`, `channel` and `gold`.
