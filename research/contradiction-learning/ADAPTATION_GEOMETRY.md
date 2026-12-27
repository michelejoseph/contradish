# The adaptation-geometry diagnostic (Step 3)

Working note, contradish-lab (now public), 26 December 2026. Rebuilt from scratch: the earlier note was not in the repo or the chat.

## What it claims

Two representations can agree on everything about the present and still differ greatly in how costly a future capability is to learn. They can match on:

- **current competence**: the same task solved, the same way;
- **storage**: the same number of bits;
- **information**: the same mutual information with every future target;
- **statistics**: an identical distribution of the representation itself.

So no measure of a learner's current state predicts what it will cost to acquire something new. The cost depends on how the representation lines up with the future target, which this note calls its alignment.

This is a diagnostic, not a discovery. It restates two known results in a form suited to this study:

- invertible reparametrization preserves information;
- learning a parity of degree k by gradient methods costs roughly n^(k−1) samples (statistical-query hardness).

It is also close to the observation in [Bengio 2019](https://doi.org/10.48550/arXiv.1901.10912) that two factorizations of equal likelihood adapt at different speeds.

## Construction

- **Inputs.** x is uniform on {0,1}^n.
- **Current task.** y0 = x0.
- **Future task.** y1 = x1 ⊕ x2.
- **Representations.** For k = 1…6, R_k sets z = M_k x over GF(2). M_k is the identity except that z1 = x1 ⊕ x2 ⊕ … ⊕ x_(k+1).
- **The future target in each representation.** In R_k it becomes a parity of exactly k coordinates: z1 alone for k = 1, and z1 ⊕ z3 ⊕ … ⊕ z_(k+1) for k ≥ 2. The plain representation z = x makes it a parity of 2 coordinates, like R_2.

## Exact checks

These were run over all 4,096 inputs at n = 12 (`results/adaptation_geometry/exact_checks.json`). For every k from 1 to 6:

- M_k is a bijection. So z is uniform, every statistic of z alone is identical across representations, storage is n bits, and I(z; y1) = 1 bit.
- The current task is coordinate z0 in every representation.
- The future target equals the stated parity of degree k.
- Its correlation with every parity of fewer than k coordinates is exactly 0.

At n = 30, M_k has full rank over GF(2) for every k from 1 to 5.

## Learning cost

**Learner.** A one-hidden-layer ReLU network (256 units, Adam, learning rate 3e−3, batches of 64 fresh samples).

**Measure.** Samples seen until accuracy reached 90% on 4,000 held-out inputs, over 5 seeds.

**Input size.** n = 30. At this size the 2^30 inputs cannot be memorized; at n = 12 they could be, and those runs are not used.

| target degree k | samples to 90% (5 seeds) |
|---|---|
| 1 | 3,200 for every seed |
| 2 (= plain x) | 6,400 for every seed |
| 3 | 38,400–44,800 |
| 4 | 32,000–38,400 |
| 5 | 80,000–156,800 |

Data: `results/adaptation_geometry/samples_to_90_n30.csv`.

**Size of the gap.** The median at k = 5 is 140,800 samples:

- 44 times the cost at k = 1;
- 22 times the cost of the plain representation.

All of these representations are identical on every present-tense measure above.

**Ordering.** Cost does not rise strictly with k: degree 4 was slightly cheaper than degree 3, and the same even/odd pattern appeared at n = 12. The likely cause is that even parities correlate with symmetric ReLU features of ±1 inputs. That is a property of this learner, not of the representations, and it was not investigated further.

## What this means for the mechanism (Steps 4–6)

1. **No state measure can be the target.** Competence, compression, information and statistics are all blind to acquisition cost. What the mechanism must change is alignment: whether future targets are low-degree in the features it keeps.
2. **The witness pair is the natural signal.** Two inputs that agree on every kept feature but disagree on the target show that a feature is missing. For a parity, flipping one support bit always flips the label, so pairs that differ in a single bit locate the support with about n queries instead of n^(k−1) samples.
3. **That is a strong existing baseline, not something new.** Learning parities from designed queries (membership queries plus Gaussian elimination) is classical. It matches the AUDIT finding that deliberate experiments beat self-taught structure by 2.0–10.7 times. The mechanism therefore has to beat the designed-query learner from Step 6 at matched queries, not just gradient descent. Its only possible advantage is reuse: a feature found for one task lowers the cost of other tasks built on the same hidden variables.
4. **The success test must hold mechanisms out.** If the test tasks reuse the exact features found in training, a library "wins" trivially. Step 4's worlds must give test tasks new combinations of shared hidden variables, plus some hidden variables never used in training, so that the transfer and no-transfer cases can be told apart.
