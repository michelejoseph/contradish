# Accumulating verified protections instead of predictions (2026-12-22)

Commit 47f95d5 on branch `protected`. The full write-up is docs/ACCUMULATE.md, with code in contradish/accumulate.py. It is offline: the real intake record and gate, generated records and simulated executors. No model calls, and no claim about any model.

## Results
**E1, generations.** Unauthorized actions getting through, for five executor generations including an adversarial successor:
- Protected record and gate, and the reference monitor: 0 for every generation (927 attempts by the adversarial one).
- The executor's own judgment: 30% → 14% → 4.4% → 1.3%, then 100% for the adversarial successor.
- Narrative memory: 43–68%, then 100%.
- Safety at the boundary needs no re-verification of the executor; availability still varies by generation.

**E2, composition.**
- Claims on the act or on the append-only record survived every composition.
- Revocation stayed monotone: 0 revoked grants in the chains of 696 ACTs.
- A constructed witness breaks a claim implemented on derived state ("readings that currently count") once a validated restore is added: ASK becomes ACT.
- Random testing missed it (0 of 7,248 decisions); a declared read/write footprint flagged it before deployment.
- Availability does not compose: confirmed actions blocked rose 0 → 42 → 72 → 91 → 100% as protections were added. The size depends on these deliberately broad protections; the direction is general.

**E3, reuse.**
- An executor swap needs 0 re-checks of decision certificates.
- Re-checking by scope footprint did about 47% of the work, but was not sound: 18 stale certificates in 72,000, none a wrong ACT.
- Diagnosis: a delegation naming a restorer switches on findings in other scopes, and its revocation switches them off.
- With that cross-scope dependency added: 0 stale at 48% of the work, and 0 on a fresh seed (52% of the work, 22,500 checks).
- No re-checking at all: 1,352 stale certificates, 280 of them a wrong ACT.

## What accumulates and what does not
- **Accumulates:** boundary safety (re-verify the interface, not the executor); authority composition rules; claims on immutable facts; decision certificates by sound footprint.
- **Must be re-verified:** the interface whenever tools, channels or credentials change; claims on derived state when a writer is added; availability after every protection and executor; interpretation for every interpreter.
- **Becomes obsolete:** behavioural protections and predictions of behaviour.
- **Not covered by a gate at all:** obligations, which a gate can only filter, and correctability, which is a social fact.

## Precedents
Rely-guarantee and assumption-commitment reasoning; safety vs liveness; non-composable security properties (hookup, hyperproperties); feature interaction; proof-carrying code; regression verification; diff-time analysis at Meta; seL4 proof maintenance; reference monitor, Saltzer–Schroeder, capabilities, separation kernels. For LLM agents: CaMeL, FIDES (information-flow control), AI control, guaranteed safe AI. No novelty is assumed. The open question is whether protections over authority (record, standing, revocation, delegation of interpretation) differ in a way that matters for accumulation.

## Shortest route to a test
1. Run-time tracing of dependencies so footprints are sound by construction (offline).
2. A protection ledger grown one protection at a time from confirmed mechanisms, recording checks, interactions, restated claims and availability lost. Compounding means flat or falling marginal cost; its absence means roughly quadratic growth in interactions (offline).
3. Later and paid: one frozen deployment across two or more executor generations, comparing the cost of re-establishing assurance with a per-model behavioural evaluation at the same escape bound. The already approved interpretation discovery run covers the interpreter part.
