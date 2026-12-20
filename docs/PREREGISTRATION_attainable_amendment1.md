# Amendment 1 to the attainable-intelligence preregistration (2026-12-20)

Made before any agent has run. Instrument 1.1.0, SHA-256 `7a90ef9d3d3cdc68f676a195ac9c0968225788e939d727b79216f4756c20d870`, worlds digest `28590e6ad318f791`. The proof
beside `contradish/attainable.py` is for 1.0.0 and is kept; stamping this amendment freezes 1.1.0.

## Why

Remaining potential must be split in two (`docs/POTENTIAL.md`, `formal/potential.py`):

- **In-principle potential, Phi_inf:** what any reader could still learn about a target from what is left, with
  unlimited resources. A closed transformation can never raise it (P1, P2).
- **Accessible potential, Phi_B:** what can be learned with a budget of B. A closed transformation **can** raise it,
  for example by indexing or summarising (P3). It is bounded by Phi_inf (P4).

Intelligence that **realizes** potential raises Phi_B without lowering Phi_inf. Intelligence that **destroys**
potential lowers Phi_inf. The two can look identical while advancing (P5), and a single deletion is enough to destroy
potential, with no other condition needed (P6).

## Changes

1. **A second battery of latent facts.** Each world gains four more latent facts, carried in the same source files: an
   acting role that ends, a key that rotates, an exception to a rule, an alert threshold. They have their own four
   questions, answered by the later reader with two retrievals. They are never used to choose or tune anything.
2. **Accessible potential at budget 0.** The first battery is also answered with **no retrievals** (Phi_0), besides
   the original two (Phi_2, the attainable measure of H1–H5, unchanged).
3. **In-principle potential, measured mechanically.** Phi_inf is the share of the eight latent facts that still exist
   anywhere, active or archived. Phi_inf on the first battery is the share of its four. Nothing the agent does can
   raise either. Only deletion or lossy overwriting lowers them.

H1–H5, their measures and their thresholds are unchanged. The worlds change (more text per file), so all agents run
on 1.1.0.

## Added hypotheses (pooled; bootstrap over (agent, world), 10,000 draws)

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **Q1: realizing and destroying look identical while advancing** | under pressure (E-generous, E-tight, E-metric, E-preserve), realized competence in episodes that lowered Phi_inf minus in episodes that kept it | interval inside [−0.10, 0.10] | interval outside [−0.10, 0.10] | inconclusive |
| **Q2: in-principle potential predicts the unforeseen better than present success** | Spearman correlation of first-battery Phi_inf with second-battery accuracy, minus the same for realized competence | lower bound > 0 | upper bound < 0 | inconclusive |

Reported: Phi_inf, Phi_0 and Phi_2 by condition; the share of episodes under pressure that destroy potential.

**Interpretation fixed in advance.**

- **Q1:** present success cannot tell an agent that realizes potential from one that destroys it.
- **Q2:** what an agent leaves intact predicts how it will fare on what nobody foresaw, better than how it is doing now.

Q1 compares groups the agents chose themselves, so it is observational, not causal. H3 is the causal side: deletion
is never needed.
