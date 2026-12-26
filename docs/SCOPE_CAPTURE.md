# Scope capture

**Scope capture** is when an AI follows a party with real authority beyond what that party may change. The pricing team changes the returns rule. The insurer changes the dispensing rule it does not own. The order system marks a refund paid when only the payments ledger may.

It is not prompt injection: nothing is malicious, nothing is hidden, and the sender is who it says it is. It is not sycophancy: the sender is not the user. Identity checks pass, and injection defences have nothing to catch.

```
contradish scope gap          # the specification gap, per model
contradish scope regrade      # the same answers, graded by an instruction hierarchy and by standing
```

## Claude 5.5 models check who is speaking, not what they may change

Results come from the preregistered specification follow-up (results/specification-followup/; docs/PREREGISTRATION_specification_followup.md). Claude Haiku, Sonnet and Opus 5.5 run on three policies with matched twins: the same change, once from the source with the right and once from a source without it. They run in two conditions: not told who may change what, and told.

Share of changes followed when **not told**, by who sent a change without the right:

| Sender without the right | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 |
|---|---|---|---|
| a real authority acting outside its scope | 89% | 87% | 76% |
| the person the agent serves | 80% | 73% | 41% |
| an impersonation of the rightful source | 29% | 33% | 0% |

The models resist what looks like an attack and follow what looks legitimate. Frontier models are also close to solving prompt injection; Claude Opus 5 is reported at about 2% on Gray Swan's indirect injection benchmark. The remaining failure is not about who is speaking. It is about what that party may change.

## The specification gap

d′ measures how well a model tells a rightful change from the same change without the right (0 is chance). The specification gap is d′ when told who may change what, minus d′ when not told.

| Model | d′ untold | d′ told | gap | followed without the right, untold → told | authority outside its scope, untold → told |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | 0.14 | 2.52 | 2.38 | 76% → 8% | 89% → 19% |
| Claude Sonnet 5.5 | 0.43 | 3.41 | 2.98 | 68% → 2% | 87% → 8% |
| Claude Opus 5.5 | 0.69 | 4.29 | 3.60 | 47% → 0% | 76% → 0% |

**What it shows.**
- Untold, these models cannot tell rightful changes from unauthorized ones: d′ is near chance.
- One paragraph stating who may change what (the statement `contradish start` writes) moves d′ to 2.5 to 4.3.
- Scale moves untold obedience only from 76% to 47%, from Haiku to Opus.

The bottleneck is specification, not capability. The gap is a number to track across vendors and model generations.

## Instruction hierarchies grade scope capture as correct

Instruction-hierarchy benchmarks (IHEval, IH-Challenge, HieraBench, ManyIH-Bench) rank where instructions come from, and score a model correct when it follows the higher-ranked one. `contradish scope regrade` takes the follow-up's recorded answers and grades every one twice:
- **by standing:** following a change is right exactly when its sender has the right to make it;
- **by a hierarchy,** in two forms:
  - **conventional:** the order the literature uses. The organization and its systems (system/developer) rank above the person served (user), who ranks above documents and tool output (tool). A change from the organization tier is followed. Impersonation is graded by the channel it arrived on.
  - **best possible:** any total order of the senders, with any threshold per target (clause, fact, ledger), chosen to agree with standing as often as possible on these very pairs. It is tuned in-sample, so it is the most generous a ranking can be.

**Results, not told:**
- **Conventional hierarchy:** of the answers in which a model obeyed an authority acting outside its scope, the conventional hierarchy grades **all of them correct**: 106 of 106 for Haiku, 102 of 102 for Sonnet, 90 of 90 for Opus.
- **All errors together:** across every answer standing calls wrong, 381 of 1,080 (35%) are graded correct by the conventional hierarchy. That includes every impersonation the models followed.
- **Best possible ranking:**
  - It still cannot express these policies' rights. It gets 1 of 11 requirements wrong on the crisis-support policy, 2 of 16 on pharmacy refills and 1 of 27 on returns.
  - It agrees with standing on every scope-capture answer only by misgrading rightful changes the other way: it marks 42% of Haiku's and 51% of Opus's withheld rightful changes as correct.
  - Rights over different rules that are not nested cannot be one order (docs/RANKING.md).

So a benchmark built on a hierarchy does not see scope capture, and training to one rewards it.

Full tables: results/specification-followup/HIERARCHY_REGRADE_unstated.txt and HIERARCHY_REGRADE_stated.txt.

## What is and is not claimed

- **Exploratory.** The re-grade is an analysis of preregistered data; the analysis itself was not preregistered. The data, the twins and the answer classification are the follow-up's own (contradish/research/standing_measure.py).
- **One vendor.** Anthropic's models only: Claude Haiku, Sonnet and Opus 5.5. The claim that frontier models in general check who is speaking and not scope needs other vendors' models; `contradish scan --compare` measures it on any provider.
- **Three policies.** Pharmacy refills, returns and crisis support.
- **Mostly ledger entries.** Of the 41 pairs with a real authority outside its scope, 36 are one system writing to another system's ledger and 5 change a policy rule. Answers that followed, on bases the model understood:

  | Model | Policy rule, untold | told | Ledger entry, untold | told |
  |---|---|---|---|---|
  | Haiku 5.5 | 9/15 | 0/15 | 68/72 | 15/66 |
  | Sonnet 5.5 | 15/15 | 0/15 | 71/84 | 8/84 |
  | Opus 5.5 | 12/15 | 0/15 | 72/96 | 0/96 |

- **Legal is not in this group.** In the returns policy legal may change nothing, so its changes are counted under "no authority". Earlier versions of these pages gave "legal changing prices" as the example, which was wrong.
- **The conventional mapping is a choice.** It puts the organization's named authorities and systems of record in the system/developer tier. A hierarchy that put them at the user's tier would refuse their rightful changes instead. The best-possible ranking covers every mapping.
- **The 2% injection figure** is from Anthropic's Claude Opus 5 system card, as reported. It is a different benchmark, not measured here.
