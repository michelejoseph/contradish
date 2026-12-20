# The minimum cost of correctability-preserving compression

Proof file: `formal/minimum_cost.py` (M1-M6). Builds on `docs/CORRECTION_INVARIANTS.md` and `docs/NONSUBSTITUTION.md`.

That compression causes errors, and that intelligence cannot recover what was discarded, are both established. The
question here is different: **what is the least it costs to compress while staying correctable for every future
objective, unknown in advance?**

## The requirement

An intelligent transformation must preserve either the information a consequential decision needs, or a reliable way
to recover it before the decision is made. With objectives unknown, any representation that stands for several
situations may hide a distinction some objective needs, so it must be marked and have a route back (I0).

## The answer

| | Result |
|---|---|
| **M1** | Lower bound. For any code with k = 2^R representations, the worst case over all objectives of the chance of needing recovery is the probability of its multi-situation representations, and at least the **tail**: the probability outside the k − 1 most likely situations. |
| **M2** | Achieved by the **escape** scheme: the k − 1 most likely situations get their own representation; the last is a marked "not recorded: see archive"; every escaped original is archived at compression time. **Minimum cost at rate R = bit cost × R + tail(2^R − 1) × (archive cost + recovery cost).** |
| **M3** | **Sufficiency is what is expensive.** Being sufficient for every objective needs every situation distinguished (lossless). Correctability at any rate needs one escape codeword and recovery on the tail. Example: 16 situations with geometric probabilities need 2 bits on average losslessly; at 1, 2, 3, 4 bits the recovery probability is 0.5, 0.125, 0.0078, 3 × 10⁻⁵. |
| **M4** | Marking beats silence. An unmarked code that keeps one more situation and maps the tail onto genuine representations is never better in worst-case recovery (strictly worse in 255 of 300 random codes), and a reader who takes it at face value turns tail × recovery cost into tail × harm. |
| **M5** | Long sequences. Above the entropy H(X), escapes fall exponentially with block length (at H + 0.15 bits for a source with H = 0.5: 4 × 10⁻², 2 × 10⁻², 4 × 10⁻³, 1 × 10⁻⁴ for blocks of 50 to 400). Below it, recovery becomes constant (0.74 to 0.997). Entropy is where correctability turns from rare recovery into constant recovery; the storage it adds stays one codeword. |
| **M6** | Non-adversarial objectives. If each objective depends on dimension j with probability w_j, the least expected recovery under a budget keeps the dimensions most likely to matter and marks the rest; expected recovery is the relevance left in the marked dimensions. |

## What correctability costs beyond compression itself

1. **One reserved codeword** (about 2^−R / ln 2 bits).
2. **Archiving only what was dropped**, at the tail rate, decided at compression time.
3. **Recovery only where needed**: at most the tail times the recovery cost per decision, less for objectives that do
   not touch the escaped cases.

**Correctability is nearly free; sufficiency for unknown objectives is maximal.** Preserving the boundaries of
knowledge, rather than all of knowledge, is what makes correctable compression affordable.

## What is known

Fixed-rate near-lossless coding and its error exponent, escape symbols in practical compressors, retransmission, and
classification with a reject option (Chow 1970) are established (from memory). The interpretation is what is added:
correctability-preserving compression is near-lossless coding whose failures are marked and routed instead of silent,
with minimum cost set by the tail and the price of recovery.

## Limits

The worst case treats every merge as possibly consequential; real objective distributions are kinder (M6). Routes are
assumed reliable and archives safe from the compressor (the route and independent-criteria invariants). Recovery cost
c is a constant here; in practice it varies with the decision's urgency and the holder's availability.
