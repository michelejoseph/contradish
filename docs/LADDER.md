# The ladder: what would resolve each contradiction

Every distinction in this repository, and most of those in adjacent research, asks the same question: **is the right answer a function of what the system has?** When it is not, there are two cases the system cannot tell apart that deserve different answers. Call such a pair a witness pair.

Whether more intelligence helps depends on what would tell the two cases apart. The remedies differ in kind:

| Rung | What separates the cases | Adjacent research | What the system should do |
|---|---|---|---|
| samples | nothing yet: the conflict is within the stated label noise | statistical learning | learn more |
| irreducible | nothing: two looks at the same case agree no more than looks at different cases | aleatoric uncertainty | predict the spread |
| measure | a feature it does not see | latent variables, predicate invention | measure it |
| context | the setting the case came from | invariance, distribution shift | give it the context |
| causal | whether a value was set or observed | Pearl's causal hierarchy | experiment |
| record | something someone did | Searle's institutional facts | look it up in the record |
| open | nothing yet: those with standing have not decided | underdetermination | escalate to the owners |
| unexplained | nothing available | (where the inquiry stops) | find another channel |

## One theorem for every rung

Suppose two cases are equal on everything a system has, and differ only in resource R. If their right answers differ, then every decision rule over what the system has gets at most one of the two right. Averaged over such pairs, no system lacking R beats chance. A system given R gets both right.

The proof is one line: equal inputs give equal outputs. What makes it useful is that it applies unchanged to every rung. `contradish ladder theory` checks it exactly by enumerating every decision rule over a finite world for each resource.

Some instances are already established:
- for the causal rung, the causal hierarchy theorem (Bareinboim et al., 2020): observational data does not answer interventional questions;
- for the record rung, Theorem 2 of docs/DISTINCTIONS.md: no reader of the words beats chance on assigned distinctions.

The ladder states them as one result with the resource as a parameter.

## Discovered and constituted

The rungs fall into two kinds:

- **Discovered facts:** measure, context and causal. These facts exist whether or not anyone records them. A hidden cause is there before anyone finds it, and better intelligence finds such facts faster and more cheaply.
- **Constituted facts:** record and open. These exist only because someone with standing did something: who owns the file, whether consent was given, which instruction is in force, what was decided. No search, inference or experiment produces them. The record is not evidence of the fact; it is the fact. When nobody with standing has decided, there is no fact yet: the right output is to send the question to those who can decide it.

This gives an asymmetry. Gains in capability lower the cost of discovered facts and leave the cost of constituted facts unchanged. As intelligence becomes abundant, constituted facts become the scarce input to consequential decisions.

A system that cannot tell the two kinds apart treats a constituted fact as discoverable and produces an answer that does not exist. Scope capture, fabricated consensus, sycophancy and laundered compaction can each be read as that error.

## The tool

```
contradish ladder demo                                 # eight planted causes; each named from the data alone
contradish ladder run DATA.jsonl --out report.json     # your cases
contradish ladder check report.json --data DATA.jsonl  # independent re-derivation, standard library only
contradish ladder theory                               # each rung's barrier, checked exactly
```

The input has one case per line (JSON lines or CSV), with columns identified by prefix:

| Column | Meaning |
|---|---|
| `label` | the right answer |
| `obs.*` | what the system sees; cases with equal `obs.*` values form a cluster |
| `unit` | which underlying case a row is an observation of; repeats share a unit |
| `feat.*` | features the system does not see but could measure |
| `ctx` | the setting the case came from |
| `regime` | `do` when the deciding value was set by intervention, `observe` when it was observed |
| `record.*` | facts from the record |
| `record.open` | true when the record says the question is undecided |

For example, `record.*` can come from contradish's register, or from GitHub through `contradish codeowners`.

### How each contradiction is classified

For every cluster with conflicting labels, the tool:

1. **Checks whether the conflict is established:** a binomial test against the stated label noise (`--eps`, default 0.05).
2. **Checks whether it reproduces:** do two looks at the same case agree more than looks at different cases? This uses a pairwise agreement estimator and a permutation test.
3. **Tests every available field for a split.** A field counts as separating only if all of these hold:
   - its exceptions are within the stated noise;
   - the split survives a permutation test, corrected for every field tried;
   - each side holds at least two cases;
   - the sides' majority labels differ.

   The correction for fields tried is the guard against naming a distractor that fits by chance, which is the failure the expansion study measured.
4. **Assigns the rung in a fixed order:**
   1. open;
   2. samples;
   3. irreducible;
   4. the record, when a record field separates;
   5. otherwise the cheapest discoverable channel: context, then measure, then causal;
   6. otherwise unexplained.

   When several fields of one channel fit equally well, they are listed rather than one being picked. The next step is to observe cases where they disagree.

Every diagnosis carries its evidence:
- a witness pair;
- the label counts;
- each p-value;
- the groups that show each split.

`ladder_check.py` shares no code with the tool. It follows the same documented procedure, including the seeded permutation tests, and re-derives every number. It also checks that no conflicting cluster was left out and that no unlisted field passes the test.

### Measured on planted data

Over 40 random demo worlds, each with eight clusters and one planted cause per cluster, the tool named the right rung 319 times out of 320. The one miss was an irreducible cluster that the reproducibility test flagged by chance, at the test's stated 5% error rate. No field was ever named by chance.

At 12 cases per cluster instead of 24, the tool calls more real causes "not established", because a split with one exception does not survive the correction. That is low statistical power, and it is reported as such rather than guessed at.

## Limits

- **The ladder can only name a channel the data carries.** If the deciding variable is not a column, the answer is "unexplained", which is honest but not a diagnosis.
- **Without repeats, noise and a missing variable cannot be told apart.** The tool says so.
- **Reproducibility is not generalization.** Idiosyncrasy that repeats for the same case looks like a missing variable to the reproducibility test (H5 of docs/PREREGISTRATION_expansion.md). Only a field that splits the cases, or consistency across contexts, separates the two.
- **The tests are statistical,** with the error rates stated above. The theorem is exact; the diagnosis is an inference.
- **The order of the discoverable rungs is a default:** context, then measure, then causal, by typical cost. The record comes before all of them because where it applies it is decisive, not because it is cheap.
- **Prior art.** The rungs are not new: identifiability (Koopmans, 1949), Pearl's causal hierarchy, Searle's brute and institutional facts, and aleatoric and epistemic uncertainty. What this adds:
  - one witness-pair theorem with the resource as a parameter;
  - the discovered and constituted split, with its asymmetry under scaling;
  - a tool that names, from data, which resource each contradiction needs, with evidence an independent program re-derives.
