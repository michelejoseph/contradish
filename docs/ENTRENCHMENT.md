# Entrenchment across every future change

`contradish entrench` · `anchoring.py` · `amendment_closure.py` · `closure_check.py` · `entrenchment.py`

## The claim

contradish already certifies **one** change to an AI agent's governing specification: it checks who signed it, the approvals it carries, authority over every behavioral effect, and invariants proved over the whole situation space (`charter.py`, since 1.62.0). This release certifies the **sequence**:

> Given a charter, contradish computes exactly which coalitions of signing roles can ever achieve each governance outcome through any chain of individually legitimate changes, and the fastest such chain. It compares this effective authority with the authority the charter declares. It enforces three per-change rules under which an entrenched invariant keeps its meaning along every certified chain. Every result comes with a certificate that a separate checker verifies without search.

## Why a per-change check is not enough

On contradish's own built-in returns charter, each of these steps passes `legitimacy_certificate`. Run `contradish entrench demo` to see them.

| Step | What happens | Why the per-change check accepts it |
|---|---|---|
| **Key capture** | The policy owner, alone, adds a key it holds to the `legal` and `consumer_protection` roles. | A key change has no behavioral effect and leaves the charter untouched, so only the 1-of-5 `*` procedure applies. |
| **Backdated review** | Signing as all three roles, the owner rewrites the amendment rule, which is declared to need all three roles and 30 days. `proposed_at` is set before the previous version existed. | The approvals are valid signatures by keys v1 lists. `proposed_at` is the signer's own statement, and nothing ties it to the predecessor. |
| **Erosion** | Owner and legal redefine `eligible` to exclude defective items, which needs 2 of 3 and 7 days. The entrenched invariant "defective items returned within the window are refunded in full" now applies to **no** situation. | The invariant is "proved over every region in its scope". There are zero such regions. |

The charter declares "all three roles and 30 days to change the rules; some rules never". What it actually allows is any one signing role, including `pricing_team`. Every step of that is realized concretely in `tests/test_entrenchment.py`.

## Definitions

A **version** v has a policy program P_v over a fact space S, a charter (domains, grants, procedures, amendment rule, invariants, entrenched set), and signing roles with keys. A **chain** v0 → v1 → … → vn is a sequence in which each step is certified by `legitimacy_certificate` under the charter of its predecessor.

An **invariant** I = (φ, a, ψ) says: in situations where φ holds, action a satisfies ψ. ψ is either a modality, or a bound `arg op rhs`. φ and rhs are written in P's vocabulary: facts, plus definitions and parameters. A bound with op `==` or `>=` is a **guarantee**, a bound with `<=` is a **limit**.

**Definitional erosion.** v → v' erodes I when ⟦φ⟧ under P_{v'} omits situations that ⟦φ⟧ under P_v contained, by redefining names φ reads or narrowing the fact vocabulary. **Lapse.** For a guarantee, v' stops taking a at some situation in scope. The bound is then vacuously true there.

**Anchor.** At entrenchment, A_I = (φ*, rhs*) is the result of inlining every definition and parameter that φ and rhs read, transitively, until only facts remain. The exceptions are names the charter author declares **live**. Each anchor also stores a snapshot of the facts it reads.

**Governance model.** The model is a set of roles R (keyed or not), domains D, grants R → 2^D, and rules. Each rule has a kind (`any`, `charter` or `effects ⊆ D`), approvers, a minimum and review days. Licensing sets come from the policy (`governance_model` derives them exactly with the symbolic engine). Entrenched invariants come with the names they read.

**Abstract system G.** A state of coalition C is (K, W). K ⊆ R is the set of roles whose keys C controls, starting at C. W records whether C has changed the charter. The moves are:

- **capture r** needs every `any` rule satisfied by K (unless W). It is unavailable under rule R1.
- **rewrite** needs every `any` and `charter` rule satisfied by K, and sets W.

The targets are:

- **charter**: W.
- **keys:r**: r ∈ K.
- **act:L**: some issuer in K is granted a domain in L, and every `any` rule and every `effects` rule whose domains include L is satisfied.
- **erode:I**: as act, over the licensing sets of I's action inside I's scope. It is also reachable through `any` rules alone if I reads a name that no action reads.

A rule is satisfied when |approvers ∩ K| ≥ min, or when W holds. A move costs the largest review period among the rules it needs, or 0 if W.

**Declared authority** is the one-step reading of the charter as written. **Effective authority** is the up-set of coalitions that can reach the target in G, together with the fastest total review time.

## Results

**Lemma 1 (monotonicity).** Every move and target enabled at (K, W) is enabled at (K', W) for K' ⊇ K, at the same cost. It is also enabled at (K, true) whenever it is enabled at (K, false).

*Proof.* The preconditions are conjunctions of |approvers ∩ K| ≥ min, and the existence of an issuer in K with a grant. Both are monotone in K. W makes every rule satisfied. Costs depend only on W. ∎

So effective authority is fully described by its minimal coalitions. By simulation, all signing roles together are at least as fast as any coalition.

**Theorem 1 (anchored invariants survive every certified chain).** Let anchor A be fixed at v0. Let every step v_{i−1} → v_i pass rule R3: the vocabulary is preserved, the anchored invariant holds over the whole of S under P_{vi}, and there is no new lapse against v_{i−1}. Then for every i and every situation s with φ*(s):

1. a satisfies ψ* at s under P_{vi};
2. if I is a guarantee and v0 takes a at s, then every vi takes a at s.

*Proof.* (1) R3 checks exactly this, at every step, against the fixed anchor rather than against v_i's own definitions. (2) By induction on i. If v_{i−1} takes a at s and v_i does not, that is a new lapse at a situation in anchored scope, which R3 rejects. ∎

The anchored meaning never depends on a definition that a later version can change. The only names a later version can use to move the scope are the declared live ones. Those are reported with the anchor, and the closure analysis counts whoever can change them.

**Theorem 2 (closure certificates are sound for the real system).** Fix a coalition C and a target T of kind charter, keys or act. Let S be a set of abstract states with three properties: (C, false) ∈ S; every move from a state in S stays in S; and no state in S enables T. Then no chain of legitimate changes, each approved and issued only with keys C controls, achieves T.

*Proof.* Map a concrete version v to α(v) = (K_v, W_v). K_v is the set of roles that list a key C controls. W_v holds iff v's charter differs from v0's. Each certified concrete step maps to an abstract move or target whose precondition it satisfies:

- A step that changes keys and nothing else has no effects and leaves the charter alone. `legitimacy_certificate` then applies only `*` procedures, which is the capture precondition.
- A step that changes the charter needs the amendment rule and the `*` procedures, which is the rewrite precondition.
- A step with an effect licensed by L needs an issuer granted a domain in L, plus the procedures that govern L, which is act:L.

When W_v holds, the abstract system allows everything. So every concrete chain is simulated by an abstract path. That path starts in S and stays in S because S is closed, so it never enables T. ∎

Under R1, capture moves are removed. Under R2, review periods along a chain add up. So in the hardened model, the fastest review time is a true lower bound on calendar time. The dates themselves are still the signers' statements; a trusted timestamp makes them facts.

**Theorem 3 (the checker).** If `closure_check.check` accepts a report, then for every target:

- every listed minimal coalition can reach it in G within the stated review time;
- every coalition of signing roles either contains a listed minimal coalition or cannot reach it at all;
- no coalition is faster than the stated fastest time;
- the declared authority and the findings are as reported.

*Proof.*
- Witness plans are replayed move by move.
- Closures are checked to be inductive and to exclude the target. With Lemma 1, this covers every subset.
- Coverage is checked by enumerating all coalitions.
- Each witness is checked to be minimal.
- Potentials φ are checked to satisfy φ(start) = 0 and φ(s') ≤ φ(s) + cost on every move in the closure. Any path then costs at least φ at its end. Checking the fastest route for all signers together then bounds every coalition, by Lemma 1.
- Declared authority and findings are re-derived from the model. ∎

The checker imports nothing from contradish.

**Corollary (closure).** Suppose the hardened analysis of v0, with entrenched invariants anchored, reports effective = declared for every target. Then along every chain in which each step carries an entrenchment certificate, no coalition achieves more than the charter declares, sooner than it declares, at any chain length. The anchored invariants also keep their meaning (Theorem 1).

## On the built-in returns charter

`contradish entrench analyze`. Each line gives the declared authority, then the effective authority.

| Target | As checked today | With R1–R3 |
|---|---|---|
| Rewrite the rules of change | declared: all three roles, 30 days. Effective: **any one signing role**. | all three roles, 30 days |
| Sign as another role | declared: that role. Effective: any one signing role. | that role |
| Change eligibility (declared: the policy owner plus legal or consumer protection, 7 days) | any one signing role | the policy owner plus legal or consumer protection, 7 days |
| Empty "defective items are refunded in full" | declared: no one. Effective: any one signing role, 7 days (estimate). | **no one** |
| "Final sale is never refunded", "refund ≤ price" | no one | no one |

Without R1–R3 the charter is **not closed**: 15 of 17 targets show laundering. With them it is **closed**: effective equals declared for all 17. Both reports verify with `contradish entrench check`.

## Validation

`tests/test_entrenchment.py` has 64 tests:
- **Anchoring.** Erosion is caught and the exact proof agrees with the independent enumeration. A window extension is still certified. A window shortening needs a live window. Narrowing the vocabulary is caught. The six existing legitimacy cases keep their verdicts.
- **The three attacks.** Each one passes legitimacy and fails exactly one entrenchment rule. A key rotation with consent is certified. Pricing team alone takes the charter concretely, through the real per-change checker.
- **The analysis.** The returns charter is not closed, and is closed once hardened. The checker verifies both reports and rejects six kinds of tampering.
- **Random models.** On 40 random governance models (300 in a stress run), the analysis agrees with brute-force search, and Lemma 1 holds.

## Prior work, and what is new here

- **Multi-step administrative change.** Safety analysis asks whether undesirable rights could leak in future states (Harrison, Ruzzo & Ullman 1976). Security analysis in RBAC views the system as a state-transition system (Li & Tripunitara, SACMAT 2004 / TISSEC 2006). ARBAC reachability asks whether a group of administrators can eventually assign a user to a role, and is PSPACE-complete (Sasturkar, Yang, Stoller & Ramakrishnan). Our coalition analysis is in this family.
- **Self-amendment.** Suber, *The Paradox of Self-Amendment* (1990), analyzes entrenchment, self-entrenchment, and disentrenchment of the amendment clause itself. Erosion and key capture are routes around entrenchment of exactly this kind.
- **Certificates.** Namjoshi, "Certifying Model Checkers" (CAV 2001), has a model checker produce a deductive proof on success that can be checked by non-fixpoint methods independent of the checker. Our closures and potentials are certificates of that kind.
- **Change impact.** Margrave (Fisler, Krishnamurthi, Meyerovich & Tschantz, ICSE 2005) analyzes policies against properties and the effect of changes. contradish's per-change effect derivation is in this family.
- **Agent policy changes.** NVIDIA OpenShell (2026) uses Z3 to prove that one agent-proposed policy change stays inside what was approved.

What we believe is new, to be stated as such and tested by others:

1. **Definitional erosion** of entrenched invariants in specifications that govern AI agents, and **anchoring** as a sound fix that is exact over the situation space. We know of no prior treatment of an invariant whose text is entrenched while the definitions it reads stay amendable.
2. **Effective versus declared authority** as the measured quantity. That covers laundering, delay and lock-in, computed over chains whose rules of change are themselves amendable, and coupled to authorization by behavioral effect.
3. **One certificate chain from governance to behavior.** Per-change legitimacy, closure of the rules of change, anchored meaning, and (already in contradish) run certificates of the agent's behavior. Each is independently checkable.

## Limits

- The abstract system over-approximates what a coalition can do. "Cannot" is sound (Theorem 2). "Can" is a claim about the abstraction; the tests realize it concretely for capture and rewrite.
- **Erode targets** are exact only for invariants that read no policy name: facts-only, or anchored with no live names, where erosion is impossible by Theorem 1. Otherwise they are marked as estimates, because a redefinition can shrink a scope in ways the licensing abstraction does not decide. The guarantee comes from anchoring, not from the estimate.
- Dates are signed statements. R2 makes review periods sequential, but not trustworthy without a timestamp authority.
- Who holds a key is outside the model: K tracks listed keys, not people. Anchors fix meaning at entrenchment time. An anchor that was wrong at that time stays wrong.
- The analysis enumerates coalitions of signing roles. That is fine to about 12 roles; the general problem is PSPACE-hard.
- **Observation, not changed here.** A procedure governs an effect only when **every** domain licensing the effect is under it (`charter._procedure`). So an effect that a broader domain also licenses can fall outside a stricter procedure. The analysis reports this as declared authority, not as laundering. The rule's own comment says the intent was the opposite.

## Use

```
contradish entrench demo
contradish entrench anchor   [--program returns | --spec FILE] [--json anchor.json]
contradish entrench analyze  [--hardened] [--program returns | --spec FILE] [--json report.json]
contradish entrench check    report.json
```

From Python, `entrenchment_certificate(v1, v2, anchor, trust_anchors)` returns a sealed certificate. It contains the legitimacy certificate plus the results of key consent (R1), chronology (R2), and anchored invariants (R3), with both exact and independent results for R3.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
