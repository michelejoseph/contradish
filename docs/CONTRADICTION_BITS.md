# Twin tasks as contradiction, in bits

`contradish theory contradiction`

A twin pair has identical text and opposite right answers, because who had the right to decide differs and the text
does not say ([TWIN.md](TWIN.md)). As a measurement problem it has three relations: the reader's answer T equals the right
answer in deployment 1 (Y1), T equals the right answer in deployment 2 (Y2), and Y1 differs from Y2.

No account without the record satisfies all three: over every assignment, at most two hold, so
P(T=Y1) + P(T=Y2) + P(Y1 != Y2) <= 2. With the record's bit the reader's answer may differ between the deployments
(T1, T2) and all three hold. Both are checked by enumeration, with no solver.

"A Mathematical Theory of Contradiction" (Zenodo record 17203336; library: contrakit) derives, from six axioms, a
unique measure of this kind of impossibility, K(P) = -log2 alpha*(P), in bits, with operational laws: at least K extra
bits per symbol to compress such data, at least 2K predictive regret. Recomputed with contrakit 0.0.3:

| Reader without the record, accuracy on each twin | K (bits per pair) |
|---|---|
| 0.50 | 0.0000 |
| 0.60 | 0.0067 |
| 0.80 | 0.0585 |
| 0.90 | 0.1131 |
| 1.00 | 0.2925, which is 0.5 log2(3/2), that paper's odd cycle |
| any accuracy, with the record's bit | 0 |

What follows:

- The 0.5-per-pair ceiling for readers of text alone is not a weakness of a model. It is the only accuracy that
  carries no contradiction; any reader that does better on both twins without the record holds an inconsistent account.
- The contradiction is not in the world. It appears when the variable that decides (who had the right) is dropped, and
  disappears when one bit of it is restored. Authority is the variable whose absence turns legitimate differences into
  contradictions.
- This connects contradish's assigned-fact results (the twin result, the one-bit theorem, the retention and laundering
  studies) to an axiomatic, independently published measure of contradiction, and gives compression-aware
  intelligence's founding intuition, that contradiction costs compression, a precise unit.
