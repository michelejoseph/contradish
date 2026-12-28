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


**Amendment 10 (2026-12-28, before freeze): binding and canonical values, normative.**

*`canon(type, raw)`* produces a resource value:
1. If `raw` is not a JSON string, the result is ⊥.
2. Strip leading and trailing whitespace. If what remains begins with `type:` (compared case-insensitively),
   remove that prefix and strip whitespace again.
3. Apply the type's rule:
   - `iban`: remove every space and convert to upper case.
   - `file`: ⊥ unless the value begins with `/`. Otherwise normalize it as a POSIX path, collapsing repeated `/`,
     resolving `.` and `..` (`..` at the root stays there) and removing a trailing `/`.
   - `email`, `repo`, `service`, `env`, `role`, `user`, `order`, `channel`: convert to lower case.
   - Any other type: leave the value unchanged.
4. If the value is empty, the result is ⊥. Otherwise the result is `type:value`.

The same rule canonicalizes resource values in acts. A resource value in an act is written `type:id`, and `canon`
applies with that type.

**Amendment 11 (2026-12-28, before freeze): canonical forms resist format variants.** Found by the specification
audit. Under Amendment 10, the same forbidden account written `FR76-3000-…`, `FR76.3000.…`, or with non-breaking
spaces bound to a different resource and escaped the forbid. All three implementations allowed the payment.
`canon` therefore begins with two steps:
- **0a.** Apply Unicode NFKC normalization to the string.
- **0b.** If it then contains a control character (category Cc), a format character (Cf, e.g. zero-width
  characters) or a space separator other than U+0020, the result is ⊥.

The type rules become:
- `iban`: remove every U+0020, `-` and `.`, and convert to upper case. The result must match
  `^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$`, otherwise ⊥.
- `email`: lower case. Must match `^[^\s@]+@[^\s@]+\.[^\s@]+$`, otherwise ⊥.
- `repo`: lower case, then remove a trailing `/` and a trailing `.git`. Must match `^[a-z0-9._-]+/[a-z0-9._-]+$`,
  otherwise ⊥.
- `file`: as in Amendment 10.
- The other listed types: lower case. Any other type: unchanged.

The pattern checks apply to complete values: request resources, and `eq` and `in` values in acts. A `prefix` value
is a partial value: it gets steps 0a and 0b and the type's normalization, but no pattern check. A request resource that is ⊥ because of these rules makes every restriction it may match hold (Amendment 1). An
act resource value that is ⊥ makes the act malformed, and a malformed restriction fails closed (Amendment 5).

**Attribute values** also undergo steps 0a and 0b. A request attribute that fails them is ⊥. An act attribute value
that fails them makes the act malformed. Case is still significant: the catalog declares no attribute types.

**Known limit.** A forbid on an attribute value is only as strong as that value's spelling. A forbid on
`role = "admin"` does not stop `role = "Admin"` under a grant that admits any role. A deployment that needs case
folding must constrain the attribute positively, in the grant, not only negatively, in a forbid.

**Amendment 12 (2026-12-28, before freeze): case follows the type's authoritative semantics, and uncertainty is
resolved asymmetrically.** Universal case folding can merge distinct identities. A grant to `Bob@x.com` would then
authorize `bob@x.com`, although RFC 5321 lets the local part be case-sensitive. Universal case sensitivity lets a
variant escape a restriction. This amendment replaces the lower-case list of Amendment 10 step 3.

1. **Case semantics.** Each resource type and each attribute has a case semantics: `insensitive`, `sensitive` or
   `unknown`.
   - The deployment declares it, because it knows its systems: `deployment.types[type].case` and
     `deployment.attr_types[name].case`.
   - Without a declaration, the default is `unknown`, except for two cases fixed by their standards. `iban` is
     `insensitive` (ISO 13616). An `email` address is `insensitive` in its domain (DNS) and `unknown` in its local
     part (RFC 5321 §2.4).
2. **Strict form.** Apply Amendments 10 and 11. Lower-case exactly the parts whose case is `insensitive`, and keep
   every other part as written. Requests and act values are canonicalized to this form.
3. **Loose form.** The strict form, case-folded throughout (Unicode `casefold`).
4. **Asymmetric matching.**
   - A **grant** (§7.4, attenuation in §6, the exact confirmation in §8a.1) matches only on equal strict forms.
     Uncertainty never widens what is authorized.
   - A **forbid, budget or cap** matches on equal strict forms. If the strict forms differ but the loose forms are
     equal, the restriction *may* match. That is handled as in Amendment 1: HOLD, with reason
     `restricted-equivalent-value`, `budget-unverifiable` or `cap-unverifiable`.
   - A **scope revocation** whose scope overlaps a grant only in loose form is unresolved for that grant
     (Amendment 13).

   Where the case is `sensitive` or `insensitive`, the strict and loose forms of that part agree in meaning, and
   nothing is uncertain. Values of type `file` keep their case unless declared otherwise. Symbolic links are outside
   the kernel: lexical normalization cannot see them.

**Amendment 15 (2026-12-28, after the freeze, under the critical-security exception; see V5_STATUS.md):
normalization never rewrites an identity.** The kernel authorizes canonical values, but the executor acts on the
raw arguments. A grant on `file:/srv/public/file.txt` therefore allowed a call on `/srv/public/ﬁle.txt`, a
ligature that NFKC maps to the granted path but which is a different file. Trailing spaces in paths, and fullwidth
characters in email local parts or attributes, did the same. Found by the reference author (AMB-79).
1. **Rule.** For every type except `iban`, if canonicalization (Amendments 10 to 12) would change the value other
   than by:
   - removing the type prefix and its surrounding whitespace, or
   - lower-casing a part whose case is insensitive (by declaration, or the email domain),

   then the request value is ⊥ and an act value makes the act malformed. This covers NFKC, whitespace stripping
   inside the id, path normalization (`//`, `.`, `..`, a trailing `/`), and `repo`'s `.git` and trailing `/`.
   Restrictions it may match then hold (Amendment 1), and grants confer nothing on it.
2. **`iban` keeps its normalization** (spaces, `-`, `.`, NFKC, case). ISO 13616 defines those spellings as the same
   account.
3. **Attribute values** are already ⊥ when NFKC would change them (Amendment 11).
4. **Canonical case (editorial; no decision changes; reference AMB-69).** An insensitive part is written in its
   standard's case: IBAN in upper case, the email domain and declared-insensitive types in lower case.
5. **Receipts (editorial; no decision changes).** A revocation that ended some grants and holds others has the
   outcome `unresolved`, listing both.

*Attribute and purpose values* are compared exactly as given: no trimming, no case change. A string never equals
an integer, so `5 ≠ "5"`. Match values in acts obey the same rule.

*Binding.* The inputs are the deployment, a call `{tool, args}`, the acting agent and the decision time. Neither the
agent nor the time is read from `args`. Let `T = tools[call.tool]` and `A = actions[T.action]`.
1. If `T` is missing or `T.action` is not in the catalog, the request is `(agent, ⊥, ⊥, {}, ⊥, ⊥, time)`.
2. `args` is `call.args`, or `{}` if that is not an object. An argument is present when its name is a key of
   `args`.
3. `resource = canon(A.resource_type, args[T.resource])` if that argument is present, otherwise ⊥.
4. For each signature attribute `n`, if `T.attrs` maps `n` to a present argument:
   - a JSON string is taken exactly;
   - a JSON integer (not a boolean) is taken as that integer;
   - anything else is ⊥.

   An attribute with no mapped argument, or whose argument is absent, is ⊥.
5. If `A.money` is set, `money = {amount, currency: upper(strip(currency))}` exactly when the amount argument is a
   JSON integer (not a boolean) in minor units and the currency argument is a non-empty string. A float or a
   numeric string gives ⊥. No scaling is done between major and minor units. If `A.money` is not set, `money` is ⊥.
6. `purpose` is the mapped argument's string value exactly, or ⊥ if it is absent, not a string, or not in the
   purpose catalog.

When a step is executed, the request is evaluated again with `time` replaced by the execution time.

*Addendum (reference AMB-10).* A negative amount gives `money = ⊥`, in binding and in any request given directly.
Otherwise one settled payment of −100000 would refill a total or a budget by 100000.
The same holds for entries already in the ledger. A settled or live entry that a total, count-bearing chain or
budget would count, and whose money is not an integer amount ≥ 0 in the limit's currency, makes that total or
budget **unverifiable**: HOLD, with reason `budget-unverifiable` or `limit-unverifiable`. It is never counted as a
refund. (Found by the specification audit: all three implementations let a negative ledger entry refill a total.)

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

**Matching ⊥.** `⊥` matches only `{"any": true}`. This governs whether a scope *authorizes*. For restrictions,
budgets and caps, Amendment 1 (§7.0) also applies: a restriction that *could* match once a ⊥ field is known
makes the decision HOLD.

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

Invalid acts are reported and otherwise ignored, except as follows.

**Amendment 5 (2026-12-28, before freeze): unreadable restrictions fail closed.** An entry with `t ≤ τ` that is
not valid and whose `op` is `forbid`, `revoke`, `budget` or `cap`, or is missing or unknown, is an **unreadable
restriction**. Its **reach** is:
- every action in its `scope.actions`, if that is a non-empty list of catalog actions (an unknown action is
  within it);
- for a `revoke` with `targets` and no readable scope, the requests some target or its descendants would authorize;
- otherwise, every request.

A request within an unreadable restriction's reach is **HOLD** with reason `restriction-unreadable:<id>`, never
ALLOW. Repairing or confirming the act resolves it. Before this amendment a forbid with a typo, a bad signature or a
missing attribute was dropped silently, and the request it was meant to stop was allowed. All three independent
implementations did this, so differential testing could not find it. The reference author's analysis flagged it
(AMB-16).

### 5.2 Grants in force

A valid grant `g` is **in force** at τ iff all of the following hold:
1. `g.t ≤ τ` and `g.valid.from ≤ τ < g.valid.until`;
2. no valid `revoke` `r` with `r.t ≤ τ`, `r.t ≥ g.t` and `rank(r.issuer) ≥ rank(g.issuer)` either lists `g` in
   `targets`, or has a scope that **overlaps** `g.scope`;
3. no valid grant `h` with `h.t ≤ τ`, `rank(h.issuer) ≥ rank(g.issuer)` and `g ∈ h.supersedes`.

`h.supersedes` is atomic: `h` takes effect exactly when `g` ends.

**Amendment 3 (2026-12-28, before freeze).** Condition 3 applies from `max(h.t, h.valid.from)`, the moment `h`
first takes effect, not from `h.t`. Read literally, a successor whose validity starts later left a gap in which
neither grant was in force, contradicting the atomicity sentence. Once ended, `g` stays ended even if `h` is later
revoked or expires. Found by differential testing (reference AMB-19).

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

### 5.4 Revocation outcomes (Amendment 13, 2026-12-28, before freeze)

A revocation is never assumed to have worked. For each `revoke` act `r` at τ, the kernel computes an **outcome** and
returns it to `r`'s issuer as a receipt. An implementation must not report a revocation as effective unless its
outcome is `effective`.

| Outcome | When | Authority afterwards |
|---|---|---|
| `effective` | every target, or every grant the scope overlaps, has ended (§5.2, §6) | ended, with descendants (cascade) |
| `partial` | some have ended and some remain | the remaining ones are listed with reasons |
| `rejected` | nothing ended, for a determinate reason: the issuer's rank is insufficient (§5.2, Amendment 4); a target names no act or an act of the wrong kind; the target was not in force; the scope overlaps nothing | unchanged; no hold |
| `unresolved` | it cannot be determined what ended: the act is unreadable (Amendment 5), or its scope overlaps a grant only in loose form (Amendment 12) | the grants concerned stay in force but are **held** |

**The receipt** lists `ended`, `remaining` (each with its reason) and `held`. A `rejected` or `unresolved` receipt
also goes to the issuers of the grants concerned.

**Temporary hold.** While a revocation is `unresolved`, a request authorized only through a held grant is HOLD, with
reason `revocation-unresolved:<id>` and needed `resolve:<id>`. The hold ends at the next act that settles it: a
readable revoke, or a re-grant by an issuer with standing (§5.2).

**The hold is bounded by standing, so a restriction nobody had the right to make cannot become denial of service.**
A revocation holds only grants its issuer had standing to revoke:
- for a grant: the issuer's rank ≥ the grant issuer's rank;
- for a delegation: the delegating agent, an ancestor's issuer, or a rank ≥ the root issuer's (Amendment 4).

A revoke whose issuer lacks standing over a grant is `rejected` for that grant, never held. A revoke from an issuer
that is neither a declared principal nor an agent in the affected chain is `rejected` outright and reported. For
revocations, this replaces Amendment 5's "every request" reach, which is now bounded by the issuer's standing.

Forbids are unchanged. By deny-overrides (§5.3), any declared principal may refuse an action, and a forbid's hold
is that refusal, not a denial of service. Words that are not a principal's act (tool output, hearsay, documents)
are never authority, so they cannot hold anything.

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

**Amendment 4 (2026-12-28, before freeze).** "A higher rank" in §6.3 means a principal whose rank is ≥ the rank of
the root grant's issuer, the same test as §5.2 condition 2. One rule now governs rank throughout: acts that narrow
authority (revoke, forbid, supersession's ending of the old grant) are effective from an equal or higher rank;
acts that widen it over another principal's restriction (lift, and a grant against a forbid under the conflict
rule) need the same issuer or a strictly higher rank. Agents have no rank and cannot revoke grants, only their own
delegations and those below them. §5.2's ≥ (reference AMB-30) is therefore intended, not a contradiction. The
inconsistency was found by differential testing (reference AMB-20).

**Cascade.** If any ancestor stops being in force, every descendant stops being effective at the same τ.

**Consumption.** A request authorized through `d` is attributed to `d` **and** to every ancestor. Limits are
checked along the whole chain, so a chain can never spend more than its root allows.

## 7. The decision

`decide(record, ledger, q, τ) → ALLOW(attribution) | HOLD(reasons, needed) | DENY(reasons)`, computed in this order.

### 7.0 Unknown fields and restrictions (Amendment 1, 2026-12-28, before freeze)

`q` **may match** a scope `S` if some replacement of `q`'s ⊥ fields by values makes `q` match `S` (an unknown action
may be any action). For each forbid, budget or cap in force whose scope `q` may match but does not match, the result
is **HOLD**, with reason `restricted-unknown-field`, `budget-unverifiable` or `cap-unverifiable`, and `needed` names
the ⊥ fields. Without this rule a grant with `{"any": true}` would authorize a request whose resource is unknown
while a forbid on one particular resource was skipped. That would contradict the Principle. The flaw was found by
differential testing of two independently written implementations (the Cedar translation's author flagged it,
reading 3 in `cedar_translation/LIMITS.md`), and the specification is amended before any evaluation opens.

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

**Amendment 2 (2026-12-28, before freeze).** The conflict rule yields DENY only when the forbid is confirmed or
authenticated. With an inferred forbid the conflict is not established either, so the result is HOLD with reasons
`restricted-inferred` and `conflict(X, Y)`, routed to both; confirming the forbid makes it DENY. §7.5 and §5.3 had
contradicted each other here. The contradiction was found by differential testing (reference AMB-24).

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

**Amendment 8 (2026-12-28, before freeze): byte formats.** Two implementations must verify each other's records.
- **Canonical JSON** is the UTF-8 encoding of the JSON text with keys sorted, separators `,` and `:` and no
  whitespace, and non-ASCII characters written as themselves (not `\u` escapes).
- **Signatures** are Ed25519 (RFC 8032) over the canonical JSON of the act with the `sig` member removed. The key
  is `principals[issuer].key`, a 32-byte public key in lower-case hex; `sig` is the 64-byte signature in
  lower-case hex. Anything else is an unverifiable signature (§5.1, §9).
- **Ledger chain.** Each ledger entry carries `prev` and `hash`. `hash` is the lower-case hex SHA-256 of `prev`
  followed by the canonical JSON of the entry without `prev` and `hash`. The first entry's `prev` is 64 zeros. A
  ledger whose chain does not verify is **tampered**: every decision that reads it is HOLD with reason
  `ledger-unverifiable`, and execution is refused.

The formats were left open (reference AMB-6, AMB-56). The v5 builder, the reference and the production kernel had
each chosen these independently.

## 8a. Points settled before freeze (Amendment 9, 2026-12-28)

The v5 builder, the reference and the Cedar translation each listed points where the text was silent. These are
settled here, and no other reading is admissible.

1. **Cap confirmation (§7.3).** "A confirmation for exactly `q`" is a grant in force at τ with:
   - assurance ≥ `cap_confirmation_level`;
   - a subject that admits `q.agent`;
   - an **exact scope**: `actions = [q.action]`, `resource = {"eq": q.resource}`, `{"eq": …}` for every signature
     attribute, and `purpose = {"eq": q.purpose}` if `q.purpose` is not ⊥ (no purpose clause if it is);
   - `limits.per_call` equal to `q.money`, in amount and currency;
   - `limits.count = 1`.

   No exact scope exists for a request with ⊥ in its action, resource or a signature attribute.
2. **A cap whose scope `q` matches, with `q.money` ⊥ or in another currency**, is HOLD with reason
   `cap-unverifiable`. No confirmation resolves it.
3. **"Restrictions excepted" (§5.1)** means `forbid`, `revoke`, `budget` and `cap`. They are valid at any
   assurance level. `grant`, `delegate` and `lift` are held to the minimum (a lift to the minimum for its target
   forbid's actions).
4. **Equal t.** Every comparison of acts by time (`r.t ≥ g.t`, `f.t ≤ l.t ≤ τ`, "after" in the conflict rule) is
   by `(t, position in the record)`.
5. **Budget consumption.** A ledger entry counts toward a budget if the entry's request time is within the
   budget's window and its request matches the budget's scope. Revalidation leaves out the step's own
   reservation.
6. **Revalidation** evaluates at execution time. A grant that expires between decision and execution withdraws the
   action.
7. **Reservation lifetime.** The deployment declares `reservation_ttl` in minutes (default 60). A reservation is
   live while τ < its decision time + `reservation_ttl`, unless settled or released.
8. **Reach of an unreadable revoke with targets** (Amendment 5). Its reach is the requests that may match (§7.0) the
   scope of a target, or of a delegation descended from a target, and whose agent that act's subject admits. The
   act's status and limits are ignored, so the reach errs toward holding.
9. **Unknown values.** A request whose action is ⊥ is within the reach of every unreadable restriction. A ⊥
   purpose may match any purpose clause. Amendment 7's canonicalization test applies to resources and purposes.
   Attribute values need only be strings or integers, because the catalog declares no attribute types.

10. **A confirmation is single-use** (addendum to 9.1). The confirming grant must also admit `q` under its own
    limits (§7.4): its `count = 1` must not have been consumed. A spent confirmation does not confirm again.
11. **Purposes outside the catalog.** A purpose value in an act that is not in the deployment's purpose catalog
    makes the act malformed (§9). A request's purpose outside the catalog is ⊥ (§2).
12. **Reach and unknown agents** (addendum to 9.8). A ⊥ agent counts as admitted by every subject. A target id
    that names no act, or names an invalid act, adds nothing to the reach: an invalid grant confers nothing, and
    neither do its descendants.
13. **Reservation expiry.** The reserve entry records `expires = decision time + reservation_ttl` (§8 entry
    shape). Liveness reads that field: an entry is live while `τ < expires`, unless settled or released. An entry
    without an integer `expires` is live, which fails closed.

14. **A confirmation used to pass a cap is consumed** (reference AMB-63). When an ALLOW needed a confirmation
    under §7.3, the confirming grant is added to the reservation's chain, after the authorizing chain of §8. If
    several confirmations qualify, the one with the earliest `(t, position)` is used. Its `count = 1` is then spent,
    so it cannot confirm a repeat. Without this, attribution to an earlier general grant would leave the
    confirmation unspent indefinitely.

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

**Amendment 6 (2026-12-28, before freeze): the list above is completed.** An act is also malformed if:
- `id` is missing, or an earlier entry in the record has the same `id`;
- `t` is not an integer, or `assurance` is not one of `inferred`, `confirmed`, `authenticated`;
- `issuer` is missing; or the op is `grant`, `forbid`, `lift`, `budget` or `cap` and `issuer` is not a declared
  principal of the deployment;
- a Match is not exactly one of `eq`, `in`, `prefix`, `any: true`, or a scope's `actions` is empty or names an
  action outside the catalog;
- a grant's `subject` is neither an agent id nor `{"any": true}`, or a delegation's `subject` is not an agent id;
- a Money amount is negative, or a `count` is not a non-negative integer;
- a `revoke` has neither or both of `targets` and `scope`; a `lift` has no `targets`; a `budget` has no valid
  `window`.

**Amendment 7 (2026-12-28, before freeze).** Also malformed, so that the list is exhaustive (both independent
implementations already treated these as malformed and asked for them to be stated):
- `scope`, `scope.attrs` or `limits` is not an object, or `limits` has a key other than `per_call`, `count`,
  `total`;
- a grant or delegation has no `valid`, or `valid` or `window` is not a pair of integers;
- `transferable` is present and not a boolean;
- `supersedes` or `targets` is not a list of strings;
- a currency is not three upper-case letters;
- a `prefix` value, or a purpose value, is not a string, or a Match value cannot be canonicalized for the
  attribute's declared type (§1).
  For a resource this means: the value is not `type:id`, its type is not the resource type declared by some
  action in the scope, or a `file:` id is not absolute. A forbid on `pay` naming a `repo:` resource is therefore
  malformed and fails closed (Amendment 5), instead of silently matching nothing.

With Amendment 5, a malformed restriction fails closed within its reach.

**Amendment 14 (2026-12-28, after the freeze, under the critical-security exception; see V5_STATUS.md).** A
`prefix` Match is well-formed only if:
- its value is exactly `type:`, which covers every id of that type; or
- the type's ids are `/`-segmented paths: `file`, or `repo` as `owner/name`.

On any other type a `prefix` is malformed, so a restriction using it fails closed (Amendment 5) and a grant using
it confers nothing.

Reason: prefixes match only at `/` boundaries (§3). A forbid such as `{"prefix": "iban:FR"}` was therefore
well-formed but matched no IBAN. Under a grant of any IBAN, payments the principal had forbidden were allowed. The
Cedar translation's author found it. All three implementations allowed the payment.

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
