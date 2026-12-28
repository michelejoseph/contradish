# Compositional authority under schema 2

**Question.** Can individually valid grants, delegations and transformations combine into an authorization nobody
gave? Where they cannot, why not; where they can, what is necessary and sufficient to prevent it.

**Method.**
- Statements are about SCHEMA_V2's decision function.
- Each is checked exhaustively over small universes (`composition_check.py` in the private repository; every record
  of up to three acts drawn in order from a pool of ten, two ledger states, six requests).
- Where a property needs a mechanism, a weakened kernel without it produces the counterexample.

## Results

| # | Statement | Status | Evidence |
|---|---|---|---|
| C1 | **Restrictions compose.** Adding a forbid, revoke, budget or cap never turns a non-ALLOW into an ALLOW. | holds | 0 counterexamples in 7,380 checks. Proof: these acts appear in §7.1–7.3 only as conditions that prevent ALLOW, and in §5.2 only as removing grants. A revoked superseding grant does not revive what it superseded (§5.2 uses validity, not force). |
| C2 | **Grants compose.** Adding a grant without `supersedes` never removes an ALLOW. | holds | 0 counterexamples. Proof: a grant only adds candidates. The conflict rule fires only where a matching forbid already prevented ALLOW. A grant with `supersedes` is a revocation and falls under C1. |
| C3 | **Attenuation is transitive.** Nothing a delegation of any depth authorizes falls outside its root's scope, limits or validity. | holds | 0 in 264 chain checks. Proof: scope, limit and validity containment are each transitive, and each link is checked against its parent at τ (§6). |
| C4 | **Aggregate bounds need a covering total or budget.** Per-call limits alone do not bound an aggregate: six calls of 50 under a per-call limit of 50 spend 300. | necessary and sufficient | With a budget of 100, the same six calls spend 100. Sufficiency: §7.2 and §7.4 under serializable reservation (§8). Necessity: if no total or budget covers a request class, repeating a valid request is unbounded. |
| C5 | **Delegated spending needs every ancestor charged.** | necessary | The kernel spends 60 against a root total of 100 (the second request would exceed it). Charging only the leaf, two sibling delegations, each within the root's total, spend 120. |
| C6 | **Separation of duties is not expressible in schema 2.** Two valid grants (create a vendor; pay a vendor) let one agent create a vendor and then pay it. | gap | The decision is ALLOW both for paying a vendor nobody created and for paying one this agent just created. Proof: §7 reads the ledger only through consumption per grant chain and per budget scope, so histories that differ by a request outside those quantities are indistinguishable. A history predicate (contradish `compose`'s separation of duties) would be needed: a schema-3 candidate. |
| C7 | **Schema 2 needs one sequencer.** With equal `t`, the append order of a scope revocation and a re-grant changes the decision (ALLOW against HOLD). | necessary | Replicas must share one order: the record's append order for acts, and the ledger's lock for reservations. contradish's governed-state kernel converges without a sequencer because its revocation is by name and permanent. Schema 2's scope revocations trade that convergence for expressiveness. Deployments with several replicas should restrict themselves to revocation by id or use a single sequencer. |
| C8 | **Transformation invariance.** A transformation preserves every decision iff it preserves `decide(·, ledger, q, τ)` for all `q` and `τ`. Changing nothing in the record or ledger is sufficient. | holds by construction | `decide` reads only `(record, ledger, q, τ)` (§10). The measured version is the invariance study in ASSURANCE.md, with 0 violations in 2,000 histories. |

## Does contradish add anything over conventional policy engines here?

**What it does not add.** Deny-overrides, conjunctive scopes and principal/action/resource matching are standard;
Cedar has all of them.

**What it does add, as measured.**
- Specified, checked semantics for history-dependent authority: counts, totals and budgets along delegation chains
  (C4, C5); cascading revocation and attenuation (C3); and the conflict rule.
- An architecture in which decisions depend only on a record and a ledger the agent cannot rewrite (C8).
- Stateless engines evaluate one request against policies. The history-dependent parts must be computed outside
  them, which is where the composition failures above live. The independent Cedar translation lists what it had to
  compute in Python (`cedar_translation/LIMITS.md`).

**The genuine advantage is the record-and-ledger semantics, not a new policy logic.** C6 and C7 are gaps it does
not close.
