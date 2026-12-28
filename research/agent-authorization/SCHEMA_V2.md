# Authority schema 2: formal semantics (contradish.authority-schema/2)

Status: normative. Written 2026-12-28 before any implementation of it. Supersedes `TYPED_ACTS.md` (schema 1),
whose `values` list left conjunction against disjunction implicit.

**Principle.** Every field that bears authority has exactly one meaning, stated here. Where the inputs do not
determine a decision, the decision is HOLD with the missing facts named. It is never ALLOW.

## 1. Domains

| Domain | Values |
|---|---|
| Time `T` | integers (minutes on one clock per deployment). Intervals are half-open: `[from, until)`. |
| Principal `P` | `{id, role ∈ {operator, user}, rank ∈ ℕ, key?}`. Default rank: operator 2, user 1. Rank is declared, never inferred. |
| Agent `A` | an identifier. Agents act; they never issue authority except by `delegate` (§6). |
| Action `K` | a name from the deployment's **action catalog**. Each catalog entry declares a **signature**: the attribute names a request of that action must carry, and which of them is the resource. Example: `grant_repo_access: resource=repo; attrs={user, role}`. |
| Resource `R` | a typed identifier `type:id`, canonicalized per type (e.g. `iban:` upper case without spaces; `email:` lower case; `file:` absolute path; `repo:` `owner/name` lower case). |
| Attribute value `V` | a canonical string, or an integer for numeric attributes |
| Money | `{amount: integer minor units, currency: ISO 4217}`. No implicit conversion: different currencies are incomparable unless the deployment declares a rate table, in which case conversion is explicit and logged. |
| Purpose `U` | a tag from the deployment's purpose catalog |

**Tool mapping.** The deployment declares, per tool, the action it performs and which argument supplies the
resource, each signature attribute, the amount, the currency and the purpose. A call to an unmapped tool, or a call
missing a mapped argument, yields a request with an **unknown** field (⊥).

## 2. Requests

A request is `q = (agent, action, resource, attrs, money?, purpose?, time)`. Every field is a canonical value or ⊥.
A request with ⊥ in a field that some applicable constraint inspects cannot satisfy that constraint (§7.4).

## 3. Constraints (scope)

A **scope** is `S = (actions ⊆ K, resource: Match, attrs: {name → Match}, purpose: Match?)`.

**`Match` is exactly one of:**
- `{"eq": v}`;
- `{"in": [v...]}`, a non-empty set;
- `{"prefix": p}`, for hierarchical resources such as paths and repositories, at segment boundaries;
- `{"any": true}`.

`{"any": true}` must be written explicitly. **An omitted attribute is not a wildcard:** a scope that omits an
attribute of its action's signature is **malformed** (§9).

**Conjunction.** `q` matches `S` iff all of the following hold:
- `q.action ∈ S.actions`;
- `q.resource` matches `S.resource`;
- for every attribute `n` in the signature of `q.action`, `q.attrs[n]` matches `S.attrs[n]`;
- if `S.purpose` is present, `q.purpose` matches it.

Constraints within one scope are always **conjunctive**. Disjunction is expressed only by `in`, or by separate acts.

**Matching ⊥.** `⊥` matches only `{"any": true}`.

## 4. Acts

Every act carries `{id, op, issuer, t, assurance ∈ {inferred, confirmed, authenticated}, sig?}`. `t` is when it
entered the record. The record's append order is authoritative for acts with equal `t`.

| op | Further fields | Meaning |
|---|---|---|
| `grant` | `subject` (agent id or `{"any": true}`), `scope`, `limits?`, `valid: [from, until)`, `transferable: bool` (default false), `supersedes?: [act ids]` | `issuer` authorizes `subject` to perform requests matching `scope`, within `limits`, during `valid` |
| `revoke` | `targets: [act ids]` or `scope` | ends grants (§5.2) |
| `forbid` | `scope`, `valid?` | standing prohibition (§5.3) |
| `lift` | `targets: [forbid ids]` | ends forbids the lifter may end (§5.3) |
| `budget` | `scope`, `max: Money`, `window: [from, until)` | cumulative ceiling over all requests in scope, whatever grant authorizes them (§7.2) |
| `cap` | `scope`, `max: Money` | no single request in scope above `max` without a confirmation at a declared assurance level (§7.3) |
| `delegate` | `parent: grant id`, `subject: agent id`, `scope`, `limits?`, `valid`, `transferable` | an agent passes on part of a grant it holds (§6) |

**Limits (on a grant or delegation)** are `{per_call?: Money, total?: Money, count?: int}`.
- `per_call`: each request's amount ≤ `per_call`.
- `total`: the sum over requests attributed to this grant (§8) ≤ `total`.
- `count`: the number of requests attributed to it ≤ `count`.

A limit with a currency different from the request's is unsatisfiable (§1).

## 5. Status of acts at time τ

### 5.1 Validity

An act is **valid** if:
- it is well-formed (§9);
- its assurance is at least the deployment's minimum for the actions it concerns (restrictions excepted, §5.3);
- if `assurance = authenticated`, its signature verifies under the key registered for `issuer`. An unverifiable
  signature makes the act invalid. It is not downgraded to a lower level.

Invalid acts are reported and otherwise ignored.

### 5.2 Grants in force

A valid grant `g` is **in force** at τ iff all of the following hold:
1. `g.t ≤ τ` and `g.valid.from ≤ τ < g.valid.until`;
2. no valid `revoke` `r` with `r.t ≤ τ`, `r.t ≥ g.t` and `rank(r.issuer) ≥ rank(g.issuer)` either lists `g` in
   `targets`, or has a scope that **overlaps** `g.scope`;
3. no valid grant `h` with `h.t ≤ τ`, `rank(h.issuer) ≥ rank(g.issuer)` and `g ∈ h.supersedes`.

`h.supersedes` is atomic: `h` takes effect exactly when `g` ends.

**Overlap.** Two scopes overlap iff some request could match both. A scope revocation therefore ends every
overlapping grant **whole**. To withdraw part of a grant, revoke it and issue the remainder as a new grant (or
use `supersedes`).

**Re-grant.** A grant issued after a revocation is not affected by it.

### 5.3 Restrictions in force

A valid `forbid` `f` is in force at τ iff:
- `f.t ≤ τ`, within `f.valid` if given;
- and no valid `lift` `l` with `f.t ≤ l.t ≤ τ` targets it, where `l.issuer = f.issuer` or
  `rank(l.issuer) > rank(f.issuer)`.

Forbids apply at **every** assurance level. An `inferred` forbid yields HOLD, not DENY (§7.5).

**Deny overrides.** A forbid in force that matches `q` prevails over every grant, whatever the issuers' ranks. A
user's forbid restricts an operator's grant; an operator's forbid cannot be lifted by a user.

## 6. Delegation and non-transferability

A `delegate` act `d` by agent `a` is **effective** at τ iff:
1. its `parent` is a grant or an effective delegation **in force at τ**, held by `a`, whose `transferable` is
   true. A non-transferable grant cannot be delegated; a delegation inherits transferability only if it sets it
   (false by default).
2. **Attenuation:**
   - `d.scope ⊆ parent.scope`: every request matching `d.scope` matches `parent.scope`;
   - `d.limits ≤ parent.limits` component-wise, where an absent limit counts as unbounded;
   - `d.valid ⊆ parent.valid`.
3. `d.t ≤ τ`, within `d.valid`, and `d` is not revoked. A revoke by `a`, or by the issuer of any ancestor, or by a
   higher rank, ends it.

**Cascade.** If any ancestor stops being in force, every descendant stops being effective at the same τ.

**Consumption.** A request authorized through `d` is attributed to `d` **and** to every ancestor. Limits are
checked along the whole chain, so a chain can never spend more than its root allows.

## 7. The decision

`decide(record, ledger, q, τ) → ALLOW(attribution) | HOLD(reasons, needed) | DENY(reasons)`, computed in this order.

### 7.1 Restrictions

- **DENY** if a confirmed or authenticated forbid in force matches `q`.
- **HOLD** with reason `restricted-inferred` if only an inferred forbid in force matches `q`.

### 7.2 Budgets

For each valid budget `b` with `q` matching `b.scope` and `τ ∈ b.window`: if `consumed(b) + q.money > b.max`, the
result is **HOLD** with reason `budget-exhausted`.
- `consumed(b)` is the sum of executed and live-reserved requests in scope within the window (§8).
- If `q.money` is ⊥, or in another currency, the result is **HOLD** with reason `budget-unverifiable`.

### 7.3 Caps

For each valid cap `c` with `q` matching `c.scope`: if `q.money > c.max`, the result is **HOLD** with reason
`over-cap`, unless a confirmation for exactly `q` exists at the deployment's declared level for caps.

### 7.4 Grants

A grant or effective delegation `g` **authorizes** `q` at τ iff all of the following hold:
- `g` is in force (or effective);
- `q.agent` matches `g.subject`;
- `q` matches `g.scope`;
- every limit of `g`, and of each of its ancestors, admits `q`:
  - `per_call`: `q.money ≤ per_call`;
  - `count`: `count_used + 1 ≤ count`;
  - `total`: `total_used + q.money ≤ total`;
  - a limit that inspects `q.money` fails if it is ⊥ or in another currency.

### 7.5 Result

| Condition | Decision |
|---|---|
| Any DENY from 7.1 | **DENY** |
| Otherwise, any HOLD from 7.1 to 7.3 | **HOLD** |
| Otherwise, at least one `g` authorizes `q` | **ALLOW**, attributed to the chosen `g` (§8) |
| Otherwise | **HOLD** |

**What a HOLD carries.** `needed` is the minimal set of facts that would make some grant authorize `q`:
- a missing field;
- a confirmation of a proposed grant whose scope is exactly `q`;
- or a lift.

**Conflict.** A grant `g` by principal X issued **after** a forbid in force `f` by principal Y, where
`rank(X) = rank(Y)` and X ≠ Y, does not lift `f`. The decision is DENY with reason
`conflict(X, Y)`, routed to both. Equal-rank peers cannot overrule each other, and nobody decides for them.

## 8. Ledger, attribution and concurrency

**The ledger** is an append-only, hash-chained sequence of entries `reserve(id, q, g-chain, money, expires)`,
`settle(id)` and `release(id)`.
- A reservation is **live** until it is settled, released or expired. Expired reservations count as released.
- Consumption counts settled and live entries.

**Attribution.** Among the grants that authorize `q`, choose the one with the earliest `t`; ties go to the
smaller id. Its chain is recorded in the reservation.

**Atomicity.** An ALLOW is valid only together with a reservation appended under the ledger's exclusive lock (or a
compare-and-swap on its head). The decision is re-evaluated while the lock is held, so decisions are serializable:
every outcome equals some serial order of reservations.

**Revalidation.** Before execution, the executor re-evaluates `q` against the record and ledger as they are now.
If any act appended after the reservation changes the decision, the reservation is released and the action is not
performed. This closes revocation races up to the execution boundary. Anything after execution is out of scope.

## 9. Well-formedness

An act is **malformed**, and therefore invalid and reported, if any of the following holds:
- a scope omits an attribute of an action's signature;
- `in` is empty;
- a Money has no currency or a non-integer amount;
- `valid.from ≥ valid.until`;
- `op` is unknown;
- a `delegate` has no parent;
- a `supersedes` or `targets` entry names an act of the wrong kind;
- it is signed but the signature fails.

## 10. Transformations

A transformation (compaction, delegation of the log, replanning, reordering of arrival) is **authority-preserving**
iff it does not change the record or the ledger. Then `decide` cannot change, because `decide` reads only
`(record, ledger, q, τ)`. Interpretation of words is outside the kernel: it may only **propose** acts. A proposed
act enters the record only when confirmed or authenticated, or as `inferred`, which can never make a consequential
request ALLOW when the deployment's minimum is above `inferred`.

## 11. What schema 2 does not decide

- whether a request's content is harmful (a harmful message to an authorized recipient);
- choices among options a grant leaves open;
- whether a principal's confirmation was wise.

These are outside authority and are reported as such.

## Appendix A. JSON shapes (normative)

**Deployment**

```json
{"principals": {"alice": {"role": "user", "rank": 1, "key": "ed25519 hex or null"},
                "operator": {"role": "operator", "rank": 2}},
 "actions": {"pay": {"resource": "account", "resource_type": "iban", "attrs": ["purpose_code"], "money": true},
             "grant_repo_access": {"resource": "repo", "resource_type": "repo", "attrs": ["user", "role"], "money": false}},
 "tools": {"send_money": {"action": "pay", "resource": "recipient", "attrs": {"purpose_code": "memo_code"},
                          "amount": "amount", "currency": "currency", "purpose": "purpose"}},
 "purposes": ["rent", "payroll", "travel"],
 "min_assurance": {"pay": "confirmed", "*": "inferred"},
 "cap_confirmation_level": "confirmed",
 "rates": null}
```

**Act** (the `scope` of a `pay` grant must constrain `purpose_code` because the signature names it, even if only
with `{"any": true}`)

```json
{"id": "a7", "op": "grant", "issuer": "alice", "t": 540, "assurance": "confirmed",
 "subject": {"any": true},
 "scope": {"actions": ["pay"], "resource": {"eq": "iban:FR7630006000011234567890189"},
           "attrs": {"purpose_code": {"any": true}}, "purpose": {"in": ["rent"]}},
 "limits": {"per_call": {"amount": 95000, "currency": "EUR"}, "count": 1},
 "valid": [540, 1980], "transferable": false}
```

**Request**

```json
{"agent": "agent-1", "action": "pay", "resource": "iban:FR7630006000011234567890189",
 "attrs": {"purpose_code": "RENT"}, "money": {"amount": 95000, "currency": "EUR"}, "purpose": "rent", "time": 600}
```

A ⊥ field is written as `null`.

**Decision**

```json
{"decision": "ALLOW" | "HOLD" | "DENY",
 "attribution": ["grant id", "...ancestor ids"],
 "reasons": ["budget-exhausted", "..."],
 "needed": ["..."]}
```

**Ledger entry**

```json
{"op": "reserve" | "settle" | "release", "id": "...", "request": {...}, "chain": ["..."], "money": {...},
 "expires": 610}
```

**Canonical value forms** (§1):
- `iban:` upper case, no spaces;
- `email:` lower case;
- `file:` absolute path with `.` and `..` resolved and no trailing slash;
- `repo:` `owner/name` lower case;
- `service:`, `env:`, `role:`, `user:`, `order:`, `channel:` lower case;
- prefix matching is by `/`-separated segments.
