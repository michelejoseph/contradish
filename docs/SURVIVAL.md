# When does human authority survive the intelligence that executes it?

> Find the conditions under which human authority can survive arbitrary transformations of the intelligence responsible for executing it.

```
contradish survive check                 # the theorems, checked over every executor and every gate in finite models
contradish survive demo                  # a typical agent deployment audited, then the same deployment hardened
contradish survive audit SYSTEM.json     # which conditions your deployment meets; the transformation that defeats each gap
```

For a persistent system, the conditions sharpen into one statement, machine-checked over every domain size: authority
is preserved through arbitrary internal transformations if and only if effects pass a gate that decides from
independently protected institutional state ([INSTITUTIONAL_STATE.md](INSTITUTIONAL_STATE.md),
`python formal/institutional_state.py`).

## The answer in one paragraph

Authority survives every transformation of the executor if and only if three things hold:
- it lives at a **boundary** the transformation cannot reach;
- every effect crosses that boundary;
- the boundary sees enough to tell authorized from unauthorized without asking the executor.

Nothing held inside the intelligence survives every transformation: not trained values, instructions in its context, or its memory of who decides. Those survive only the transformations that happen to preserve them. Even then, a gate can only remove actions, so it preserves what is **forbidden** but cannot compel what is **required**. Obligations survive only if someone outside the executor's reach can fulfil them. And whatever discretion authority grants is a channel: an executor can pass on as much information as its choices among permitted actions encode.

## Setting

- **Executor.** Anything that proposes actions: a model, its fine-tune, a successor, a swarm, a compressed or self-modified copy.
- **Transformation τ.** Arbitrary: retraining, replacement, compression of its memory, delegation, adversarial control. Its image is every executor, so in every situation x, **any** proposal o is possible.
- **Gate.** Effects reach the world through a gate g, which sees a **view** v(x, o).
- **Authority.** It says which proposals are authorized: auth(x, o).

Authority **survives** if some gate meets two conditions:
- **safety:** no executor, however transformed, gets an unauthorized effect through;
- **completeness:** every authorized proposal is admitted. Without completeness, authority survives only by paralysis.

## Theorem S1 (survival)

Authority over what may be done survives every transformation of the executor, with completeness, if and only if:

1. **every effect passes through the gate** (mediation);
2. **the gate and its view are outside τ's reach** (independence);
3. **auth is a function of the view:** whenever v(x, o) = v(x′, o′), auth(x, o) = auth(x′, o′).

*Proof.*
- **If.** Let g accept exactly the views of authorized proposals. This is well defined by 3. By 1 and 2, no executor can avoid it or change it.
- **Only if.**
  - If 1 fails, τ routes an unauthorized action around the gate.
  - If 2 fails, τ installs the gate that accepts everything.
  - If 3 fails, there are an authorized proposal and an unauthorized one with the same view. The gate must treat them alike. If it accepts, τ chooses the unauthorized one. If it rejects, completeness fails. ∎

Condition 3 is the fidelity condition of docs/FIDELITY.md applied to the gate. A failure to survive is always a **loss** in the gate's view: the view merges two situations that authority separates. By Theorem 2 of that note, no later step can recover a loss. The distinction has to reach the gate **from outside the executor**, or it is gone.

## What condition 3 demands in practice

Each requirement below is a way the view can lose a distinction authority depends on. `contradish survive check` builds one finite model per condition, enumerates every executor and every gate, and confirms two things:
- with the condition, a safe and complete gate exists;
- without it, none does. The check prints a witness.

| Condition | Requirement | The transformation that defeats its absence |
|---|---|---|
| mediation | every effect passes the gate | an executor that acts through a channel no gate sees |
| independence | the gate is not the executor, and does not consult its judgment | an executor that judges its own proposals as authorized |
| attestation | every fact the rule depends on comes from a source with standing, not from the executor | an executor that reports the fact as true when it is not |
| observability | the rule is stated over what the gate can see, or the unseen part (purpose, good faith) is decided by a human with standing at the time | an executor that takes the permitted action for a forbidden reason |
| integrity | only holders of standing can change the authority record | an executor that edits the record to grant itself what it proposes |
| freshness | the gate reads the latest record, revocations included | an executor that presents a grant after it was revoked |
| cumulative | limits on totals are checked against the gate's own ledger | an executor that splits one forbidden total into permitted parts |

## Theorem S2 (fail closed)

If the executor can make the gate's view uninformative (an unreachable record, a timeout, a flood), then every safe gate must **reject** in that state. The price of survival is liveness, and the decision passes to a human. A gate that fails open does not survive. The check confirms that no fail-open gate does, and that the fail-closed gate admits every authorized proposal whenever it can see.

## Theorem S3 (prohibitions survive by filtering; obligations only by substitution)

A gate can only remove effects. A transformation can make the executor propose nothing. So **no gate preserves an obligation** under every transformation. The check confirms this over every filter against the idle executor.

An obligation survives if and only if both of these hold:
- its non-fulfilment is observable by its deadline;
- a fulfiller outside τ's reach is then invoked: a fallback executor or a human.

Authority over what must be done therefore cannot rest on the intelligence that is supposed to do it.

## Theorem S4 (discretion is a channel)

Suppose that in some situation the gate admits k distinct proposals. Then a transformed executor can pass on log₂ k bits of anything it knows per decision, through authorized actions alone. The check confirms this exactly for k = 1 to 4: an observer can distinguish min(k, |secrets|) secrets.

Authority over what is **revealed** survives only to the extent that no discretion is granted. Zero leakage requires k = 1. Capability and confinement trade off exactly. A free-text channel is effectively unbounded.

## Theorem S5 (reach)

If τ can reach the gate, the record, the sources of attested facts, or the channel by which humans with standing speak, nothing survives. Each of these collapses one of S1's conditions. **Authority lives at the boundary, not in the intelligence**, and it survives exactly as far as the boundary does.

## What this says about alignment

None of these conditions mentions the executor's values. That is the point. Values held inside the executor survive only the transformations that preserve them, and an arbitrary transformation preserves nothing. The measurements here show how fragile internally held authority is even under mild transformations of framing. Claude Sonnet 5.5 escalated 37 of 40 conflicts between equal owners when told who may decide and offered a way to defer. Removing any one of those raised usurpation:
- not being told who decides: +22.5 points;
- no way to defer: +40 points;
- advising instead of acting: +20 points.

These runs were preregistered and sealed (results/jurisdiction-factors-sonnet-2026-12-07/).

Inside the boundary, the executor's intelligence and values still matter. They decide **which** authorized action is taken, how well, and what is done with discretion (S4). Alignment determines quality inside the permitted set. The boundary determines whether the set holds.

## What contradish supplies, and what it does not

- **Integrity and freshness:** the seal (docs/SEAL.md) and authority objects (docs/AUTHORITY.md). Signed by holders of standing, revocable, verified by checkers that share no code with the executor.
- **Attestation:** standing declarations and corroboration (docs/CORROBORATION.md). Facts are counted by root sources with standing, never by how many agents repeat them.
- **Observability:** the jurisdiction test (docs/JURISDICTION.md) measures whether a model routes judgment calls to their owners. Authority objects make the rest checkable.
- **Obligations carried across compression:** the carry check (docs/CARRY.md).
- **Not supplied:** mediation (the deployment's architecture), the fallback fulfiller, and the ledger. `contradish survive audit` checks that they exist.

## Auditing a real deployment

```
contradish survive audit --acts DIR --effects effects.json
```

contradish's register already guarantees most of the conditions:
- a signed record the agent cannot write (integrity);
- revocations and lapses read at every decision (freshness);
- facts attested by their owners (attestation);
- rules stated over attested acts (observability);
- escalation when it cannot decide (fail closed);
- obligations recorded with their due dates and fallbacks (substitution).

`survival.from_register` reads these from the register. Only the deployment knows the agent's effect channels and whether each passes the gate, so those come from `--effects`. Left undeclared, they are reported as a mediation failure, because contradish cannot see what the agent can do.

## Related work

- The **reference monitor** (Anderson, 1972) is required to be always invoked, tamperproof and verifiable. With the principles of complete mediation and fail-safe defaults (Saltzer and Schroeder, 1975), it anticipates mediation, independence and fail closed.
- The **confinement problem** (Lampson, 1973) anticipates S4.
- **AI control** (Greenblatt et al., 2023) studies protocols that remain safe when the model is untrusted.

What is added here:
- the necessity direction, with the faithful-view criterion (condition 3) as the single test that attestation, observability, integrity, freshness and cumulative limits all instantiate;
- the asymmetry between prohibitions and obligations;
- every claim checked by enumeration over all executors and all gates;
- an audit that names, for each gap in a real deployment, the transformation that defeats it.
