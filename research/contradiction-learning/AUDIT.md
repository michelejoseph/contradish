# Step 1: what contradish already has, and what it already rules out

Working notes (contradish-lab, now public). 2026-12-26.

## Reusable

| Source | What it gives this study |
|---|---|
| `contradish/twin.py` | Witness pairs: inputs that look identical to the current representation but need different answers. This is the contradiction detector the mechanism needs. Any text-only (representation-only) policy scores exactly 0.5 per pair, so a pair certifies a missing distinction. |
| `research/abstraction-refinement-primitive` (Theorems 4–5) | The continuous part of a missing distinction can be computed from a few gradients. This gives a cheap search for the separating feature. |
| `research/closure-caching/foundations` (LEARNING_GEOMETRY) | A ready prior experiment on whether exercising knowledge makes further acquisition cheaper. |

## Already ruled out internally (these constrain any claim here)

1. **Self-taught structure makes *answering* cheaper, not further *discovery*** (LEARNING_GEOMETRY, L5).
   - In closure caching, calls per new dependency stayed flat.
   - The requests between discoveries rose.
   - Recursion stops after at most n − ρ discoveries.
2. **Deliberate experimentation beats self-taught structure.** Designed questions used 2.0–10.7× fewer calls than the best self-taught learner, and came within 1.3× of the information minimum.
   - So the mechanism here must be compared with a designed-query baseline, not only with passive learners.
3. **A wrong prior plus recursion produces confident error** ("false omniscience", L7): wrong on 68% of requests until 2% self-checking caught it.
   - Any library of reused structure needs an audit of its own inferences.
4. **Information bound** (abstraction-refinement, Theorem 1).
   - Answering unforeseen questions without the record needs side information of about H(X | side information) bits.
   - No mechanism can beat this. The question is only how cheaply it is approached.
5. **No learning experiment was ever run** in those studies. This one is the first.

## Consequence for the plan

The mechanism's claim must be specifically about acquiring entirely new capabilities faster, at matched compute, against:
- passive learners;
- meta-learners;
- plasticity fixes;
- library learners;
- a designed-query learner.

Its library must survive a wrong-prior test.
