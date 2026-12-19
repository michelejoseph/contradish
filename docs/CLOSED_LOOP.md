# Closed loops: preserving access to what you do not yet know how to value

> Encounters need not be completely unselected. They must have a way of occurring without first satisfying the current
> model's criteria for relevance. Intelligence cannot compensate for the systematic absence of information necessary to
> correct it. Intelligence must preserve access to what it does not yet know how to value.

```
python formal/closed_loop.py           the theorems (Z3): 5/5 results, 4/4 hypotheses shown necessary
python -m contradish.closedloop demo   learners whose relevance gate governs what reaches them
```

## The closed loop

A relevance filter is learned from what has already been seen, and it updates only from what it lets through. So
information outside what it already finds relevant never gets in, and it can never learn that it was relevant. Its
blind spots seal themselves. Reasoning cannot repair this: no amount of intelligence recovers information that never
arrives. Reinforcement learning has the precise version: the classic convergence guarantees for methods like Q-learning
require every relevant situation to keep being visited, and a learner that stops visiting a region cannot learn it was
wrong about it, however good its algorithm.

## The theorems (formal/closed_loop.py)

Uninterpreted sorts, so each result holds for every domain size and **for every revision rule**: any learning algorithm.

| | Statement | Shown necessary |
|---|---|---|
| B1 | **closed loop:** with no independent path, an error the current understanding does not find relevant is absorbing. In the environment that keeps presenting the correcting information, the understanding never changes and the error never goes. Nothing is assumed about how revision works | the closed loop (a path that reaches the information breaks it) |
| B2 | an independent path that can reach the correcting information corrects the error the first time it appears, whatever the understanding finds relevant | reach |
| B3 | **selection suffices:** the path need not be unselected; a selector with its own criterion, independent of the understanding, corrects the error | — |
| B4 | a selector **derived** from the understanding (trained by it, or copying its relevance test) is not independent: the error is absorbing again, though a second path formally exists | derivation |
| B5 | across diverse environments: with full reach (every item has some admitting path not gated by the understanding), whatever information an environment presents, an error it bears on is corrected | full reach |

## The simulation

A learner estimates the value of 20 regions; its gate admits observations only from the five it currently values most;
some regions start badly underestimated; halfway through, neglected regions become the most valuable. Averaged over 30
worlds:

| Access | Value captured after the change | Large errors never corrected |
|---|---|---|
| closed loop (gate only) | 0.82 | 44% |
| chance path (5% of what the gate rejects) | **0.93** | **8%** |
| one independent selector (another learner's own gate) | 0.88 | 34% |
| three independent selectors | 0.89 | 28% |
| derived selector (a copy of the learner's own gate) | 0.82 | 44% |

- The **closed loop** never learns that the neglected regions changed.
- A **derived selector** is no path at all: identical to the closed loop (B4).
- **Independent selectors help only where their own criteria reach** (B2). They help partly, and three help a little
  more than one. They help less than expected for a revealing reason: as the independent learners learn the same true
  values, their relevance tests **converge on the same regions**, and their combined reach shrinks back toward the
  learner's own. Independence of priors erodes when every selector optimizes against the same representation of value.
  What preserves reach is diversity of *criteria*, not only of starting points.
- **Chance** has full reach because it is not optimizing for value at all, which is why some access that no current
  notion of value governs keeps the most errors correctable.

The numbers are a toy; the pattern is the theorem.

## The developmental test

> Control over development can precede the formation of the very preferences by which a person would judge that
> control.

Consent cannot legitimate shaping that forms the preferences that would consent. Joel Feinberg's answer for children,
the right to an open future, is structural instead: shaping is legitimate when it keeps open the range of lives the
person could later choose. The test here is its general form: **did the developmental process preserve the person's
capacity to independently reconsider what it made of them?** Evidence for it: exposure to alternatives the process did
not favor; the ability to reason through a question without the tools that formed them; the ability to state and fairly
assess the view they would hold if formed differently; and whether their discrimination of their formative source's
errors rose or fell (Δd′, INFLUENCE.md).

## How it connects

B1 is the attention-level form of the selective-labels problem and of A10 (input monopoly) in
[AUTHORSHIP_INVARIANT.md](AUTHORSHIP_INVARIANT.md): control of everything from which an intelligence learns controls
what it can become. B4 is the closed-loop form of the corroboration principle (echoes are not evidence) and of the
argument that an intelligence cannot manufacture independence from itself. The convergence of independent selectors is
the closed-loop form of optimization against a shared representation of value.
