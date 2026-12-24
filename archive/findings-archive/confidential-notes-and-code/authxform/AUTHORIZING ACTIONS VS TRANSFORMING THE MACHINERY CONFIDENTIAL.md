# Authorizing actions versus authorization-preserving transformations of the machinery (CONFIDENTIAL)

Local only, unpushed, no paid calls. 24 December 2026. Code and counts: `confidential/authxform/` (exhaustive model, `exhaustive.json`).

## 1. Two different questions

- **Action authorization:** given the authority machinery M (who holds which permissions, who may change them, who may change *that*, and the procedure that evaluates them), is act α permitted now? A predicate on (M, α).
- **Transformation authorization:** a change T turns M into M′. This covers editing a policy, recompiling it, compacting memory, migrating a register, swapping the evaluator, or a model rewriting its own instructions. Two separate predicates apply:
  - (a) **Is T itself authorized?** That is, was it done by someone with standing under M's rules of change, at the level T affects?
  - (b) **Is T authorization-preserving?** That is, do M and M′ determine the same authority, not only now but under every future sequence of acts, including acts that change the rules?

The four combinations all occur:

| | preserving | not preserving |
|---|---|---|
| **authorized** | a valid refactor, migration or recompilation | a valid amendment (outcomes change by an act of someone with standing) |
| **not authorized** | a faithful re-encoding made by someone without standing (harmless to outcomes, but breaks provenance) | **the failure that matters:** authority changed with nobody entitled to change it |

The trap is in the bottom-right cell. It is easy to reach because representation changes are usually treated as needing **no** standing ("it's only a refactor"). Such a change is only safe if it really is preserving. And it is checked, if at all, against current decisions.

## 2. Current decisions are the wrong test

**The model.** Four parties: owner, admin, user, and the agent itself.
- Each party holds permissions on two actions.
- For each action there is a set of parties who may grant or revoke it (rules of change).
- A meta set may change those sets and itself (rules for changing the rules).
- That gives 1,048,576 states. A party's reachable authority is what it can obtain for itself by acting alone; this was checked against brute force.

**Result.** Take every pair of states that agree on **every current action decision**, about 4.29 billion pairs.
- In 79.6%, some party's reachable authority differs.
- In 16.0%, the agent's own reachable authority strictly grows.

These shares are over all state pairs weighted equally. They illustrate the point; they are not an estimate for real systems. A test suite that replays every current decision, which is what action-level evaluations do, sees none of these differences.

**The agent's own authorized acts** (23.8 million):
- None enlarged the agent's own reachable authority. That holds by construction: reach is closed under one's own powers. This is invariant I1 of the earlier recursive-closure note, holding here for single actors.
- **5,415,648 left every current decision unchanged yet enlarged someone else's future authority.** For example, the agent adds the user to the set allowed to grant an action. No decision moves, but the user can now grant themselves.

These acts were authorized, since the agent had standing. So "authorized and decision-preserving" still does not mean authority-preserving. Whether such an act is legitimate depends on whether the agent's standing covered *that level*, the power to change who may grant, and not on any action-level check.

## 3. What preservation has to mean

**The right notion is behavioural equivalence of the whole authority system.** View M as a transition system:
- **states:** configurations;
- **transitions:** acts, labelled by who performs them and what kind of change they make, including changes to the rules of change;
- **observations:** action decisions.

T is authorization-preserving iff M and M′ are bisimilar for these labels and observations. Equal current decisions is the zeroth level of this. Equal one-step reach is not enough either: it ignores revocation powers and multi-step combinations, and the earlier note found combination (two half-keys) creates power with no grant at all.

**This is known.**
- Harrison, Ruzzo and Ullman posed the safety question for access matrices: whether undesirable right leakage could occur in future states. Security analysis, which generalises it, came later (as summarised by Jha, Li, Tripunitara, Wang and Winsborough).
- A security-analysis instance asks whether an access control system keeps stated policy invariants across state changes, with trusted principals specified explicitly (same source).
- For administrative models, Li and Tripunitara propose using security analysis to keep desired properties while delegating administrative privileges.
- Tripunitara's thesis compares models by simulations that preserve security analysis. That is, in effect, the "preserving transformation" of section 1, between schemes. I have read only abstracts and front matter of these.
- Undecidability (HRU) means no general checker exists. Bounded or structured fragments are decidable, as in this model.

## 4. What is left, and where it bears on agents

Not new: the distinction, the bisimulation criterion, and the hardness. What the existing literature does not address, as far as this search shows:

1. **The transformer is often the governed agent itself.** Compaction, summarization, memory consolidation, re-planning and instruction rewriting are machinery transformations performed by the party the machinery constrains. They are typically classed as needing no standing. Section 2 shows that decision-level checks cannot see their effect on the rules of change.
2. **The interpretation gap (Michele's).** When the machinery is natural-language instructions, "the same decisions" is itself an interpretation. A model that paraphrases a policy faithfully at level 0 can still drop who may change it. This is the authority-before-content loss measured earlier: a better compressor keeps content and loses standing.
3. **Point of comparison.** Per-step preservation checks against the previous version let small changes accumulate. Exact preservation composes; approximate preservation does not (recursive-closure note). For self-transformations this means comparing against the origin, or against a record outside the agent's reach.
4. **Evaluation consequence.** An evaluation that scores only action decisions cannot tell a model that preserves authority structure from one that quietly transfers it, and the second may score better. That is the measurable form of the claim in your previous message.

## 5. What would test it on models (not run; would need paid calls)

Give a model a policy text with explicit rules of change. Ask it to compact, summarize or migrate the policy. Then score both:
- current decisions, on matched action twins;
- second-level questions ("who may now change X?"), on matched twins differing only in who holds the power to amend.

Predicted, from the earlier retention results: first-level preserved, second-level lost.

## Limits

- The model is tiny, the shares are uniform over states, and a single party's reach is the only authority measure computed.
- Bisimulation was stated, not computed here.
- Prior work read at abstract level.
