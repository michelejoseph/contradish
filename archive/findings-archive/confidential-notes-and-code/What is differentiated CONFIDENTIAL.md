# What is differentiated, what is reproducible, what is untested

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. This document consolidates the negative findings;
it opens no new investigation.

## 1. The verdict, accepted

Conventional policy engines plus a conventional metadata layer matched contradish on every measure in the offline
comparison:
- minimal resolution paths;
- people asked;
- owner decisions preserved;
- verification of certificates.

With the same metadata and the same asking strategy, the engines were indistinguishable from contradish. Contradish
as shipped did worse than they did. Nothing measured favours contradish's engine.

## 2. Done locally (commit 38ee742 on start-approvals, not pushed)

| Change | Where |
|---|---|
| ASK.md: "Related work, and what is new" replaced by "what is not new"; the comparison stated plainly; two limits added (no lookups or kinds; no alternative resolutions) | docs/ASK.md |
| AUTHORITY.md: revocations carry no time and apply to earlier acts | docs/AUTHORITY.md |
| EXCHANGE.md: no trust anchor in the checker; routing not recorded; which omitted answers are caught | docs/EXCHANGE.md |
| AGENTS.md: policy engines do the same computation; the engine is not what distinguishes this | AGENTS.md |
| New: what each checker establishes, and what rests on external trust roots | docs/TRUST.md |
| New: 12 tests pinning the limitations; 3 strict xfails for protections that do not exist | tests/test_known_limits.py |

No comparison code or results were added to the repository. The harness stays in `/home/claude/bench_pe/`.

## 3. What the checkers establish (summary of docs/TRUST.md)

Five properties: internal consistency, cryptographic integrity, authenticity, institutional continuity, completeness.

- **Internal consistency and integrity.** Every checker re-derives its computation, so all give internal
  consistency. Those with digests, chains or Merkle trees also give integrity.
- **Authenticity rests on a trust root outside the record.**

  | Checker | Trust root |
  |---|---|
  | `exchange_check` | the bundle's own organization documents, not pinned; a bundle re-signed end to end under other keys verifies |
  | `org_check` | the domain, or `--pin` |
  | `authority_check` | caller-supplied anchors |
  | `act_check` | keys in the certificate's own constitution |
  | `act_register_check` | the operator named in entry 0 |
  | `log_check` | `--key` |
  | `proof_receipt_check` | anyone, unless `--issuer-key` (its docstring says so) |

- **Institutional continuity** is checked only within a record, for example a domain's root key not changing inside
  one bundle, or key consent in change certificates. Across records it needs a pinned key: `org_check --pin` and
  `log_check --key` have one; `exchange_check` does not.
- **Completeness** is never established from a record alone:
  - `seal_check`, `log_check` and `registry_check` establish it against witnesses, published anchors or Bitcoin;
  - `act_register_check` establishes it only with `--head`;
  - `exchange_check` catches omissions only where the recorded basis is left inconsistent;
  - `ask_check` and `kernel_check` have no authenticity at all: events name who acted but are not signed.
- **Not audited.** 36 checkers were not individually audited and are listed as such in docs/TRUST.md.

## 4. Should contradish use OPA or Cedar as its policy-evaluation backend?

**Recommendation: yes for OPA as the primary backend, Cedar for binary decisions only, and stop extending
contradish's own engine.** Keep the standard-library table evaluator only as the independent checker's second
implementation and for differential tests. This is a recommendation, not implemented: it changes the product's
dependencies and scope, which is Michele's decision.

| Consideration | OPA | Cedar | Contradish's own engine |
|---|---|---|---|
| Partial evaluation | Compile API, mature (used for data filtering) | `is_authorized_partial`, experimental; residuals not simplified (gave a false positive when a residual was read for which parameters matter) | enumeration over declared answers |
| Outcomes | any value (`decision := …`) | permit or forbid only | any value (first-match tables) |
| Finite answers | not known to PE; residual evaluated over them (about 40 lines) | the same | built in |
| Compiling contradish tables | mechanical; 309 of 309 partial assignments agreed | mechanical for permit/deny tables | n/a |
| Policy analysis beyond evaluation | testing, coverage, tooling ecosystem | formal analysis (symcc), schema validation | none comparable |
| Independent checking | the checker would need the engine binary; re-running the same engine is not a second implementation | the same | stdlib-only, two implementations |
| Dependencies | a Go binary or server | a Rust binary | none (the product promises "no dependencies") |

**What makes it worth doing:**
- an engine that organizations already run and audit;
- an established policy language;
- analysis tools contradish lacks.

**What it costs:**
- **Dependencies.** The product's no-dependency promise goes.
- **Independence.** The independent checker would either depend on the same engine, so there would no longer be two
  implementations, or keep the table evaluator and check that the compiled policy and the table agree (differential
  checking).
- **Lock-in.** Cedar's partial evaluation is experimental and may change.

The middle course, decision tables as an authoring and interchange format compiled to Rego or Cedar, keeps the
checker independent and removes the competing engine.

## 5. If the engine is replaced, what remains of value?

| Candidate | Reproducible with established tools? | Tested as a differentiator? | Assessment |
|---|---|---|---|
| **The standing defaults**: possible answers are the owners' positions, owners who disagree leave it open, values from non-owners are set aside | **yes**: an ownership map plus multi-value registers plus authenticated inputs reproduced every result | yes, and matched | a sensible default configuration, not a capability |
| **The question as the unit of escalation**, asked once for every action it holds up | **yes**: deduplicating questions across actions is ordinary | **no**: one action per request in the comparison | untested |
| **The question exchange**: routing across organizations, signed answers, receipts, rulings reused, offline evidence | **yes in parts**: signatures, append-only logs (RFC 9162), inboxes | **no** at any scale; lacks lookups, routing records and a trust anchor | integration value at most; untested |
| **Independent stdlib checkers and the seal** | **yes**: the transparency-log and attestation patterns | integrity tested; authenticity and completeness rest on external roots | packaging of known patterns |
| **The conceptual specifications** (fit, felicity, distinctions, ladder, time, drift) | they rest on established theory (Austin, Searle, Hohfeld, Hart, bitemporality) | n/a | a clear statement of requirements, not technology |
| **The measurement results**: preregistered, sealed studies of models (scope capture 76% to 89%; jurisdiction; nonsub) | the method is reproducible by others; the specific results exist only here, first | these are the only findings about real models | **the most differentiated asset**, as evidence and as a benchmark, not as a mechanism. Its value decays as others replicate |
| **Frozen batteries and the authority record** (monthly, sealed) | the method is reproducible | not tested for uptake | potentially differentiated by continuity of the record over time, not by method |

## 6. The three lists

**Genuinely differentiated (as far as measured):**
- No technical capability. Every mechanism examined is reproducible with established tools, and the engine was
  matched exactly.
- What remains is empirical: preregistered, sealed measurements of how models handle standing, and a continuing
  public record of them. That differentiation is in evidence and time, not in method. Commercial value is not
  established.

**Reproducible with established tools:**
- decision invariance and necessary questions (partial evaluation, essential variables);
- minimal resolution paths (prime implicants);
- standing-defined answers and laundering (ownership metadata, authenticated inputs, multi-value registers);
- signed ledgers and offline verification (ed25519, hash chains, RFC 9162 logs);
- dated history (bitemporal databases);
- revocation dating (X.509 invalidity dates);
- policy analysis (OPA, Cedar and their tools).

**Untested:**
- reuse of one answer across many waiting actions;
- the exchange across real organizations, at any scale;
- real-model behaviour behind the asking layer (the paid capability experiment is on hold);
- time and revocation in any comparison;
- relationship-based systems (Zanzibar and its descendants) and Cedar's formal analysis tools as baselines;
- whether any organization would adopt the standing defaults, or pay for the exchange or the record;
- 36 checkers not individually audited for trust roots.

## 7. Next steps that need no counsel

- Run the full test suite on a clean checkout before any push: here only the 13 affected test files were run (all pass; 7 strict xfails). The push itself waits for counsel.
- Audit the 36 unaudited checkers for trust roots, or state their limits in docs/TRUST.md as found.
- Decide on the backend recommendation (section 4). Implementing it is a scope change.

Sources (not web results):
- Repository files at local commit 0e22540 plus this session's uncommitted documentation changes.
- The confidential notes *Partial evaluation baselines against contradish* and *Future-aware institutional
  equivalence*.
- The harness results in `/home/claude/bench_pe/results/`.
