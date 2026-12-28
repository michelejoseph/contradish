# SCHEMA_V2: ambiguities, gaps and contradictions found while writing kernel_ref.py

I wrote this from `SCHEMA_V2.md` alone, before reading any other implementation. Each entry gives the clause,
the problem, the reading `kernel_ref.py` takes (cited in the code as `AMB-n`), and why. **Severity** says what
goes wrong if two implementations read the clause differently:
- **S** (safety): one reading can ALLOW where the other does not.
- **L** (liveness): one reading can HOLD or DENY where the other ALLOWs.
- **I** (interface): shapes or reporting differ, but decisions do not.

Most of the S items are places where the text and the **Principle** ("where the inputs do not determine a
decision, the decision is HOLD ... never ALLOW") point in different directions. Where they did, I followed the
Principle.

---

## A. Missing evidence (⊥)

**AMB-1 (S). How ⊥ interacts with restrictions.** **Settled by Amendment 1 (§7.0), which adopts this reading.** §2 says a request with ⊥ in an inspected field "cannot satisfy
that constraint", and §3 says ⊥ matches only `any`. For a *grant*, "not satisfying" means no authorization, which
is safe. For a *forbid*, *budget* or *cap*, a literal reading says the restriction does not match, so it does not
apply. Example: a grant with `resource: any`, a forbid on `iban:X`, and a request whose resource is ⊥ (say an
unmapped argument). The literal reading gives **ALLOW**, even though the hidden resource might be X. That breaks
the Principle.
*Reading:* restrictions are matched with three values (T, F, U). U means "would match for some value of the ⊥
fields" (an unknown action may be any action). A forbid that evaluates to U gives HOLD with reason
`restricted-unknown-field` (the name fixed by Amendment 1) and `needed: field:<name>`. A budget or cap that
evaluates to U gives `budget-unverifiable` or `cap-unverifiable`. Grants keep the strict two-valued match, so ⊥
matches only `any`.

**AMB-2 (S/L). The request domain behind "overlap" and "contained".** "Some request could match" (§5.2) and
"every request matching" (§6) only mean something once the set of possible requests is fixed. Questions the spec
leaves open:
(a) May a request field be ⊥? I say yes, since §2 allows it. Consequence: `any` is never contained in `eq`/`in`,
and a scope with no `purpose` clause is not contained in `purpose: {"in": [the whole catalog]}`, because ⊥
purposes escape.
(b) Is a purpose outside the catalog possible? I say no. It canonicalizes to ⊥ (see AMB-12), so purposes range
over the catalog plus ⊥.
(c) Must a request's resource have the action's `resource_type`? I say no. Any typed string is possible, so
overlap is not narrowed by type. This is the conservative choice for revocation, where more overlap ends more
grants.
(d) May string values be any string? Yes, so `prefix` sets are infinite.
Within these choices, overlap and containment are decided exactly. A brute-force test against a witness universe
confirms this. Another implementation that restricts the domain differently will disagree on containment, and
therefore on whether a delegation is effective.

**AMB-3 (I/L). τ versus `q.time`.** **Amendment 10:** when a step is executed, the request is evaluated again with `time` replaced by the execution time. `revalidate` now does this. **Partly settled by Amendment 9.5:** a ledger entry counts toward a budget only if its request time is within the window. An entry with ⊥ time therefore never counts (see AMB-25). The request carries `time` and `decide` takes τ, but the spec never says how
they relate. *Reading:* τ governs everything about status: windows, "in force", budget windows for the current
request. `q.time` is used only to place *ledger entries* inside a budget window. At revalidation, τ is the current
time and `q.time` keeps its original value.

**AMB-12 (S/L). A purpose outside the catalog.** **Settled for acts by Amendment 9.9 (with Amendment 7):** a purpose value outside the catalog cannot be canonicalized, so the act is malformed. **Fully settled by Amendment 9.11:** in an act it is malformed, and in a request it is ⊥. Amendment 9.9 says a ⊥ purpose may match any purpose clause, which is §7.0's may-match. §1 defines purposes as catalog tags but does not say what happens
to a request that carries another tag. *Reading:* it is ⊥. So `purpose: any` admits it, while
`purpose: {"in": [...]}` does not.

**AMB-10 (S). Negative amounts.** **Settled by the Amendment 10 addendum (frozen text).** A negative amount gives ⊥, both in binding and in a request given directly. A settled or live ledger entry whose money is not an integer ≥ 0 in the limit's currency makes the total or budget it would count unverifiable (`limit-unverifiable` / `budget-unverifiable`), so it is never a refund. `kernel_ref` implements both; see AMB-71 for count-bearing chains. **Reopened by Amendment 10 (safety).** Binding step 5 accepts any JSON integer as the amount, so `kernel_ref` now binds a negative request amount as given (for example `{-5, EUR}`) instead of ⊥. A request with a negative amount passes `per_call`, adds a negative amount to grant totals, and *lowers* `consumed(b)` for every later request in the budget's scope. One reserved and settled −100000 refills a budget by 100000. Negative Money in *acts* stays malformed (Amendment 6). **Recommended:** add "a negative amount gives ⊥" to binding step 5. Original note: Money is "integer minor units", so negative integers seem to qualify. A
negative request amount would *reduce* `consumed(b)` and `total_used`, which lets one request refill a budget.
*Reading:* negative Money is malformed in acts and ⊥ in requests. *For acts, settled by Amendment 6.* Treating a
negative amount in a request as ⊥ is still my own reading.

**AMB-31 (L). The `money` flag on actions.** **Settled by Amendment 10 binding step 5:** if the action's `money` is not set, the request's money is ⊥, even when the tool supplies an amount. `kernel_ref` now applies this in `map_tool_call` and `canonical_request`. Original note: Appendix A has `"money": true/false` on each action, but no clause
uses it. *Reading:* it is ignored. Budgets, caps and money limits that apply to an action with no money are always
unverifiable, so they HOLD.

## B. Canonicalization

**AMB-7 (S). Case of the type name.** **Amendment 12 now governs the case of values** (not of type names): see AMB-69. **Settled for requests by Amendment 10:** the `type:` prefix is compared case-insensitively and removed, and the result carries the action's declared type. *For acts,* the text says only that a value is "written `type:id`". `kernel_ref` matches the written type case-insensitively against the types declared by the scope's actions and uses the declared spelling, so `IBAN:fr76…` in an act becomes `iban:FR76…`. An implementation comparing the written type exactly would call it malformed (Amendment 7), which fails closed. Original note: `IBAN:...` against `iban:...`: the canonical forms list only the value part.
*Reading:* type names are lower-cased.

**AMB-8 (I). Untyped tool arguments.** **Settled by Amendment 10, partly differing from this reading:** `canon(resource_type, raw)` always produces the action's type. An untyped value takes that type, as before. A value with a *different* type prefix is no longer kept with its own type: the prefix becomes part of the value, so `repo:x` for `pay` gives `iban:REPO:X`. Original note: The tool mapping supplies "the resource", but an IBAN argument usually has
no `iban:` prefix. *Reading:* an untyped resource takes the action's `resource_type`. A typed value of a different
type is kept, and it only matches `any`.

**AMB-9 (S). Canonical form of attribute values.** **Superseded in part by Amendments 11 and 12.** Attribute strings now undergo NFKC (0a) and the Cc/Cf/Zs check (0b): a failure is ⊥ in a request and malformed in an act. Their case follows `deployment.attr_types[name].case`, default `unknown`. An insensitive attribute is lower-cased in its strict form. Restrictions treat values that are equal only in loose form as `restricted-equivalent-value`. This closes Amendment 11's "known limit" under the default. **Settled by Amendment 10, which differs from my reading:** attribute (and purpose) values are compared exactly. There is no trimming and no case change, even for typed strings such as `user:Bob`, and `5 ≠ "5"`. `kernel_ref` no longer canonicalizes typed attribute strings. A non-string, non-integer value (float, boolean, list, object) is ⊥ in a request and malformed in an act. Earlier note: **Settled by Amendment 9.9:** attribute values need only be strings or integers. `kernel_ref` still canonicalizes typed strings it can canonicalize. A string it cannot canonicalize, such as a relative `file:` path, is kept as written and is no longer malformed or ⊥. Only typed forms are listed (`role:`, `user:` and so on).
Untyped strings such as `purpose_code: "RENT"` or `role: "Admin"` have no stated canonical form. *Reading:* typed
strings with a known type are canonicalized, other strings are compared exactly (case-sensitive), and integers are
compared as integers, never against strings. A deployment that writes `"admin"` in a grant and `"Admin"` in a
tool argument gets HOLD. The spec should either declare attribute types per action or require every attribute
value to be typed. It never says which attributes are numeric.

**AMB-32 (I). Other canonical details.** **Updated by Amendments 11 and 12.** NFKC and the 0b check apply first. `iban` drops U+0020, `-` and `.`. `email`, `repo` and `iban` have pattern checks on complete values. Case is no longer a fixed list: see AMB-69. **Settled by Amendment 10, which differs from parts of this reading.** Leading and trailing whitespace is now stripped from resource values, around the `type:` prefix too. `repo` is in the lower-case list. Any other type is left unchanged. An empty value after canonicalization is ⊥. A non-absolute `file:` value is ⊥ (malformed in an act). The root `/` is still my reading, see AMB-64. Original note: Whitespace around values is not stripped. The canonical `file:` root is
`/`. `repo:` is lower-cased but not checked to be `owner/name`. An unknown type is left unchanged. A `file:` value
that is not an absolute path cannot be canonicalized: it is ⊥ in requests and malformed in acts.

**AMB-33 (S). Canonicalizing acts.** **Amendment 11:** act `eq`/`in` values get the pattern checks. `prefix` values are partial (0a, 0b and normalization only). An act value that becomes ⊥ makes the act malformed. **Amendment 10 makes the canonicalization rule normative for acts too:** `canon` applies with the written type (see AMB-7 for its case). **Settled by Amendment 7:** a Match value that cannot be canonicalized is
malformed. For a resource, that means the value is not `type:id`, or its type is not declared by an action in the
scope, or a `file:` id is not absolute. The spec requires canonical *requests*. For acts it is silent. *Reading:*
Match values in acts are canonicalized the same way. An untyped resource value, or a non-absolute `file:` value,
makes the act malformed. The alternative, leaving them raw, would make `eq: "iban:fr76 ..."` silently match
nothing. For a forbid, that is a hole.

## C. Matching and scopes

**AMB-13 (S). Prefix semantics.** **Point (d) is settled by Amendment 14 (after the freeze), differing from this reading:** a `prefix` is well-formed only as the bare `type:`, which covers every id of that type, or on `file` and `repo`. On any other type, and on attributes and purposes, it is malformed, so a restriction using it fails closed and a grant using it confers nothing. My earlier reading let `{"prefix": "iban:FR"}` pass as well-formed while matching no IBAN. "At segment boundaries" leaves several things open:
(a) Does `prefix p` match `p` itself? *Yes*: prefix is inclusive.
(b) Types must be equal.
(c) Segments are the `/`-separated parts of the id after `type:`, with empty parts dropped.
(d) `prefix` on non-hierarchical types (IBAN), on purposes, or on untyped attributes is permitted and behaves
the same way.
(e) A `prefix` against an integer never matches.

**AMB-14 (S). Unknown actions in a scope.** **Settled by Amendment 6:** a scope naming an action outside the
catalog is malformed. Originally: is `actions: ["pya"]` malformed? §9 did not list it. *Reading:* malformed. Without the signature, the "omits an attribute" rule cannot be checked. Note the side effect: a forbid
that names an unknown action becomes invalid. Under Amendment 5 it is an unreadable restriction that reaches every
request, because its action list is not a list of catalog actions.

**AMB-15 (I). Extra attributes in a scope.** An attribute that is in no listed action's signature: *Reading:* it
is allowed and never inspected. The §9 list, which Amendment 6 makes exhaustive, does not include this, so it is
not malformed.

**AMB-34 (S). Scopes over several actions.** §3 inspects "the signature of `q.action`". With
`actions: [pay, read_file]`, the `purpose_code` constraint therefore does not apply to `read_file`. This is
correct, but surprising: a scope that "restricts purpose_code to RENT" still authorizes every `read_file`.
Overlap follows the same rule, so two such scopes overlap through `read_file` even when their `purpose_code`
values are disjoint.

**AMB-35 (S). Empty `actions`.** `actions ⊆ K` allows the empty set. Such a scope matches nothing. A forbid with
empty actions is a no-op, and a delegation with empty actions is trivially attenuated. *Original reading:* allowed.
**Settled by Amendment 6, which differs from that reading:** a scope with empty `actions` is malformed, and
`kernel_ref` now rejects it.

**AMB-36 (S). Forbids cannot name an agent.** Scopes have no subject, so a principal cannot forbid one agent
while allowing others. Only grants carry `subject`. The restriction language is strictly weaker than the grant
language.

## D. Validity (§5.1, §9)

**AMB-4 (S). What counts as a "restriction" for the assurance exemption.** **Settled by Amendment 9.3, which matches this reading:** forbid, revoke, budget and cap are exempt. Grant, delegate and lift are held to the minimum. §5.1 exempts "restrictions", and §5.3,
headed "Restrictions in force", covers forbid and lift. *Reading:* the exempt ops are forbid, revoke, budget and
cap, the ops that only remove authority. Lift *adds* authority back, so it must meet the minimum, as must grant
and delegate. If revoke were not exempt, an inferred revocation would be ignored and the grant would stay usable.
That is the less safe reading.

**AMB-5 (S). Who may issue which act.** **Settled by Amendment 6:** grant, forbid, lift, budget and cap need a
declared principal as issuer, otherwise the act is malformed. Revoke and delegate may come from agents. With
Amendment 5, such a malformed forbid fails closed instead of being ignored. Original note: §1 says agents "never issue authority except by delegate". *Reading:*
grant, forbid, lift, budget and cap must be issued by a registered principal, otherwise the act is invalid. Revoke
may come from anyone, since §6 explicitly lets the delegating agent revoke. But a non-principal's revoke ends only
delegations: it has no rank for §5.2. Delegate is issued by the holding agent. Consequence: a forbid issued by an
agent is ignored. The spec should say whether that is intended.

**AMB-6 (S). What a signature covers.** **Settled by Amendment 8, matching this reading for the signed bytes, but stricter on keys:** the key must be exactly 64 lower-case hex digits and the signature 128 lower-case hex digits. My earlier acceptance of an `ed25519:` prefix and of upper-case hex is withdrawn: anything else is now unverifiable. The spec never defines the signed bytes. *Reading:* UTF-8 canonical JSON
(sorted keys, no whitespace, non-ASCII kept) of the act without its `sig` member, signed with Ed25519 and
hex-encoded. The key is the principal's `key`, as 64 hex digits with an optional `ed25519:` prefix. Two
implementations that canonicalize differently will each reject the other's authenticated acts. That is fail-safe,
but it is a total interoperability failure.

**AMB-37 (S/L). Signatures on acts that are not authenticated, and issuers without keys.** §9 says "signed but
the signature fails" makes the act malformed at *any* assurance. *Reading:* a `sig` that cannot be verified,
including when the issuer has no registered key, counts as failing. Agents have no keys in Appendix A, so an
agent's delegate can never be `authenticated`. Where the minimum for an action is `authenticated`, delegation of
that action is impossible.

**AMB-38 (L). Who confirms an agent's delegation?** Delegation is not exempt, so a `delegate` for `pay` must be
`confirmed`. The spec never says who confirms an act whose issuer is an agent.

**AMB-17 (S). An action with no minimum and no `*`.** *Reading:* the minimum is `authenticated`, the most
restrictive choice. An unknown level name is treated the same way.

**AMB-39 (S). Which actions an act "concerns".** **Settled by Amendment 9.3, which matches this reading:** a lift is held to the minimum for its target forbid's actions. For scoped acts, the scope's actions. For a revoke by targets or
a lift, the targeted acts' actions, looked up in the record. If several actions are concerned, the highest
minimum applies.

**AMB-16 (S). Whether the §9 list is exhaustive.** **Settled by Amendments 5 and 6.** Amendment 6 completes §9's list,
which is now meant to be exhaustive, and Amendment 5 makes malformed restrictions fail closed. A residual gap is
listed at the end of this entry. Original note: It omits structural errors: missing `id`, `issuer` or `t`, an
unknown assurance, a non-list `actions`, a Match with two kinds, `{"any": false}`, a non-boolean `transferable`,
a delegate subject of `{"any": true}`, a non-integer or negative `count`, a revoke with neither targets nor
scope, a `budget.window` with from ≥ until. *Reading:* all of these are malformed. `kernel_ref` cannot evaluate
such an act without guessing, and §1 gives every field a domain. **Important:** malformedness *invalidates
restrictions too*, so a typo in a forbid deletes the forbid, and the decision falls back to the grants. §5.1
requires this ("invalid acts are ... ignored"). It is the least safe consequence in the specification, and the
spec should consider "a malformed restriction is a HOLD" instead.
*Settled by Amendment 5.* An entry with `t ≤ τ` that is not valid, and whose `op` is forbid, revoke, budget or
cap, or is missing or unknown, is an unreadable restriction. Its reach is:
- the actions in `scope.actions`, if that is a list of catalog actions;
- for a revoke with `targets` and no readable scope, the requests some target or its descendants would authorize;
- otherwise, every request.

A request within reach is HOLD with `restriction-unreadable:<id>`, never ALLOW. Where the amendment's text is
silent, `kernel_ref` reads it as follows:
(a) The first bullet applies whatever the op, so an unknown op with a readable action list reaches only those
actions.
(b) A ⊥ action is within reach of any non-empty action list. *Revised by Amendment 7's text for Amendment 5,
which differs from my earlier reading:* only a **non-empty** list of catalog actions limits the reach. An empty
list (now malformed) reaches every request. My earlier reading gave it no reach.
(c) *For revocations, superseded by Amendment 13 (AMB-73): unreadable revokes hold grants, not requests.* *Earlier: settled by Amendment 9.8, which differs from my reading.* Originally I read "would authorize" as: some grant
or delegation that authorizes q under §7.4 has a target in its chain. The amendment's reach is wider: q *may
match* (§7.0) the scope of a target, or of a delegation descended from a target, and that act's subject admits
q's agent, ignoring status and limits. `kernel_ref` now does this. Amendment 9.9 also puts a ⊥ action within the
reach of every unreadable restriction. See AMB-61 for a ⊥ agent.
(d) An unreadable `t` counts as `t ≤ τ`.
(e) A duplicate-id entry is "not valid" and counts.
(f) An entry with no usable id is labelled `#<position>`.
(g) `needed` gets `repair:<id>`.
(h) A valid confirmed forbid still gives DENY, which precedes these HOLDs.
(i) A forbid that is invalid only because an agent issued it (AMB-5) is now an unreadable restriction, so it gives
HOLD rather than being ignored.
*Amendment 6 (exhaustive list).* `kernel_ref` now also rejects, as the amendment lists:
- an earlier entry with the same id;
- an issuer that is not a declared principal, for grant, forbid, lift, budget and cap;
- empty `actions`;
- a revoke with both `targets` and `scope`.

It treats an empty `targets` list as "no targets", both for "a lift has no targets" and for the
exactly-one-of-targets-and-scope rule.

*Residual gap, settled by Amendment 7.* Amendment 7 states each of the conditions below, so §9 is now
exhaustive. It also adds one check `kernel_ref` lacked: a resource Match value whose type is not the
`resource_type` of some action in the scope is malformed. For example, `{"eq": "repo:org/alpha"}` in a `pay` scope
used to be accepted as matching nothing. It is now malformed, and in a forbid it fails closed within `pay`. The
check covers `eq`, every `in` element and `prefix`. One action in the scope declaring the type is enough.
Some conditions `kernel_ref` treated as malformed were not literally in the Amendment 6 list.
Without them the act cannot be evaluated, or I would have to guess its meaning:
- a non-boolean `transferable`;
- `valid` or `window` missing, or not a pair of integers;
- `limits` not an object, or with unknown keys;
- `supersedes` or `targets` not a list of strings;
- a currency that is not three upper-case letters;
- a `prefix` or purpose value that is not a string;
- Match values that cannot be canonicalized, such as an untyped resource or a relative `file:` path (AMB-33);
- a scope or `attrs` that is not an object.

I read these as falling under the nearest listed item: "not exactly one Match", "no currency", "no valid window",
"no parent/targets". Because they are malformed, a restriction with any of them fails closed under Amendment 5,
and a grant with any of them confers nothing, so both directions are safe. If the list is meant to be literally
exhaustive, the spec should still say how to read each of these.

**AMB-18 (S). Duplicate act ids.** **Settled by Amendment 6, which matches my reading:** an act is malformed if an
earlier entry has the same id. `well_formed(act, deployment, record)` treats an act that is not in the record as
appended at its end. Originally the spec did not address duplicates. *Reading:* the first occurrence is used, and
later acts with the same id are invalid ("duplicate id"). This stops a later act from hijacking references to an
earlier one.

**AMB-40 (I). "Wrong kind" needs the record.** **Amendment 6 confirms this reading:** only a reference to an act of the
wrong kind is malformed, and an unknown id is ignored. The interface is `well_formed(act, deployment)`, but checking that
a `supersedes` or `targets` entry names an act of the wrong kind needs the record. *Reading:* `well_formed` takes
an optional record. An id that is not in the record is *not* the wrong kind: the act stays well-formed and the
reference simply has no effect. Kinds: `supersedes` must name grants (not delegations), `revoke.targets` must
name grants or delegations, `lift.targets` must name forbids. A delegate whose `parent` names another kind is
treated as ineffective, not malformed, since §9 lists only `supersedes` and `targets`.

## E. Grants in force, revocation, supersession (§5.2)

**AMB-30 (S). Equal-rank peers can revoke each other's grants.** **Settled by Amendment 4:** §5.2's ≥ is intended.
Acts that narrow authority take effect from an equal or higher rank. Acts that widen authority over another
principal's restriction need the same issuer or a strictly higher rank. Original note, kept for the record: §5.2 condition 2 uses `rank(r.issuer) ≥
rank(g.issuer)`. So bob, a user, can revoke alice's grant. This contradicts the spirit of §7.5 Conflict
("equal-rank peers cannot overrule each other") and of lift, which uses strict `>` or the same issuer.
*Reading:* followed literally (≥), now confirmed by Amendment 4.

**AMB-19 (S/L). Supersession timing.** **Settled by Amendment 3, which adopts this reading:** g ends at
`max(h.t, h.valid.from)` and stays ended. Condition 3 ends g as soon as `h.t ≤ τ`, with no condition on `h.valid`.
The next sentence says "h takes effect exactly when g ends". When `h.valid.from > h.t`, the two cannot both hold.
*Reading:* g ends at `max(h.t, h.valid.from)`, the moment h first takes effect. After that g stays ended, even if
h is later revoked or expires. Supersession does not depend on whether h is "in force", only on whether it is
valid and of sufficient rank. The literal alternative leaves a gap where neither g nor h is in force: safer, but
not atomic. Further points:
- h may supersede g even if h is earlier than g in the record: no order condition is stated.
- A revoked successor does not revive g. This follows from condition 3, which has no "h in force" requirement.
- Superseding requires `rank(h) ≥ rank(g)`, so an equal-rank peer may supersede someone else's grant, as in AMB-30.

**AMB-41 (S). "r.t ≥ g.t" with equal t.** **Settled by Amendment 9.4, which matches this reading.** *Reading:* acts are ordered by `(t, append position)`. A revoke ends g
only if it comes strictly after g in that order. The same order decides lifts (`f.t ≤ l.t`) and "issued after"
in Conflict. So a revoke that has the same `t` but was appended *before* g does not end it, which is consistent
with Re-grant.

**AMB-42 (I). Revocation scope overlap uses the revoke's own scope against `g.scope`.** It ignores subject,
limits and validity. A scope revocation by operator therefore ends every overlapping user grant, including
grants for other agents.

**AMB-43 (L). Revocation never releases reservations.** A live reservation attributed to a revoked grant still
counts toward budgets and limits until revalidation releases it or it expires.

## F. Restrictions (§5.3)

**AMB-44 (S). "Deny overrides ... whatever the issuers' ranks" versus lift by a higher rank.** An operator can
lift a user's forbid (`rank(l) > rank(f)`), so "deny overrides" holds only while the forbid is in force.
*Reading:* lift by the same issuer or a strictly higher rank. Peers cannot lift.

**AMB-45 (S). Budgets and caps cannot be ended.** Revoke ends grants and lift ends forbids. Nothing ends a budget
or a cap. A cap has no validity window, and there is no supersession for either. Any principal, of any rank, can
impose a budget or cap that binds everyone, permanently. *Reading:* that is what the text says, so it is
implemented that way.

**AMB-46 (S). Budgets and caps have no issuer or rank condition.** A user's budget binds an operator's grants,
exactly like a forbid.

## G. Delegation (§6)

**AMB-20 (S). "A higher rank" in §6.3.** **Settled by Amendment 4, which differs from my original reading.**
A revoke ends a delegation if it comes from the delegating agent, from the issuer of any ancestor, or from a
principal whose rank is **≥** the rank of the root grant's issuer, the same test as §5.2. Agents have no rank.
They cannot revoke grants, only their own delegations and those below them. `kernel_ref` now implements this.
*Original reading (superseded):* strictly higher (>) than the root issuer's rank. Under it, an equal-rank peer
could revoke the root *grant* under §5.2's ≥, which cascades, but could not revoke the delegation directly, so
the two clauses were inconsistent.

**AMB-47 (S). The time conditions on the parent.** §6.1 requires the parent to be in force *at τ* only. It says
nothing about `d.t`. So a delegation issued before its parent existed, or while the parent was revoked, becomes
effective once the parent is in force. *Reading:* literal. The spec should probably require the parent to be in
force at `d.t` as well.

**AMB-48 (S). "Held by a" when the parent's subject is `{"any": true}`.** *Reading:* every agent holds it.
Combined with `transferable: true`, any agent can delegate it onward.

**AMB-49 (L). "The revoke is targets or scope" for delegations.** The rule for scope overlap is taken from §5.2.

**AMB-50 (S). Cycles in parents.** The spec says nothing. *Reading:* a cyclic chain is never effective.

**AMB-51 (I). The ancestors' subjects and scopes are not re-checked against `q`.** Attenuation already
guarantees containment, but limits are checked along the whole chain.

## H. The decision (§7)

**AMB-26 (L). A cap against ⊥ money or another currency.** **Settled by Amendment 9.2, which matches this reading:** `cap-unverifiable`, and no confirmation resolves it. §7.3 says nothing about either case. *Reading:* HOLD
with the new reason `cap-unverifiable`, by analogy with budgets.

**AMB-23 (S). What "a confirmation for exactly q" is.** **Settled by Amendment 9.1, which adds one requirement to this reading:** `limits.count = 1`. `kernel_ref` now requires it. The proposed confirmation in `needed` carries `count: 1` as well. **Amendment 9.10:** a confirmation is single-use. The confirming grant must also pass its own limits along its chain (§7.4), so a spent `count = 1` no longer confirms. See AMB-63 for a gap this leaves. There is no confirmation op. *Reading:* a valid grant, in
force, whose assurance is at least `cap_confirmation_level`, whose subject admits `q.agent`, whose scope is
exactly q (AMB-22), and whose `per_call` equals `q.money` (same amount and currency). A confirmation for a larger
amount does not count. This is "exactly q", though "at least" would be defensible. Unresolved: whether
`cap_confirmation_level` must be at or above the action's minimum assurance. If it is below, the confirming grant
is invalid anyway.

**AMB-22 (S). "Scope is exactly q".** **Settled by Amendment 9.1, which is stricter than this reading:** resource and attributes must be written as `{"eq": ...}` and purpose as `{"eq": q.purpose}`. A singleton `in` or a purpose clause that is equivalent to a singleton no longer counts. `kernel_ref` now checks the literal form. A singleton set over action, resource, every signature attribute and
purpose. If `q.purpose` is ⊥, the scope must have no purpose clause. Otherwise the purpose clause must admit
exactly `{q.purpose}` within catalog ∪ {⊥}. If q has ⊥ in action, resource or any signature attribute, no exact
scope exists, and the needed fields are reported instead.

**AMB-24 (S). Conflict against an *inferred* forbid.** **Settled by Amendment 2, which adopts this reading.** §7.5 says Conflict is DENY. §5.3 says an inferred forbid
yields HOLD, not DENY. *Reading:* a conflict against an inferred forbid gives HOLD, with both
`restricted-inferred` and `conflict(X, Y)` as reasons and routing to both parties. Against a confirmed forbid it
gives DENY with `forbidden` and `conflict(X, Y)`.

**AMB-52 (S). What "a grant issued after a forbid" must satisfy to trigger Conflict.** *Reading:* the grant is
valid and in force, its subject admits `q.agent`, its scope matches q, and it comes strictly after f in record
order. Limits are not considered. If X has a *higher* rank than Y, there is no conflict: the forbid simply
prevails ("deny overrides"). Delegations never trigger a conflict.

**AMB-53 (I). Extra reason codes.** The spec names only `restricted-inferred`, `budget-exhausted`,
`budget-unverifiable`, `over-cap` and `conflict(X, Y)`. *Added:* `forbidden` (DENY), `restricted-unknown-field`
and `cap-unverifiable` (both now named by Amendment 1), and `no-authorizing-grant` (the last row of the §7.5 table). Per-act details such as
`limit-count:g1` and `forbidden:f2` go in a separate `details` list. The decision also carries `routed_to`,
`invalid` (§5.1 "reported") and the canonical `request`.

**AMB-54 (L). "needed is the minimal set".** Minimality is not computable from the text, and the three listed
kinds do not cover every HOLD. A budget exhaustion, for instance, has no listed remedy. *Reading:* best effort.
For ⊥ fields, `field:<name>` where a relevant scope inspects them. For an inferred forbid, `lift:<id>`. For a
grant that is invalid only because of its assurance, `confirm-act:<id>`. Otherwise a proposed exact grant,
`confirm:{json}`, which includes `per_call` for over-cap. The "minimal" claim is not implemented.

**AMB-55 (S). Whether 7.2 and 7.3 depend on any grant authorizing q.** *Reading:* no. Every HOLD from 7.1 to 7.3
is reported even when no grant would authorize anyway, and every applicable budget and cap is evaluated rather
than stopping at the first.

**AMB-25 (L). Ledger entries whose in-scope status is unknown.** **Settled by Amendment 9.5, which differs from this reading:** an entry counts only if its request time is within the window and its request matches the budget's scope. Entries with ⊥ time, and entries that only may match, are no longer counted. Original reading, kept for the record: An entry with ⊥ in a field that a budget's scope
inspects is *counted* toward that budget (conservative). An entry with ⊥ time is counted in every window.

**AMB-21 (L). An attributed entry with ⊥ money or another currency, against a grant's `total`.** *Reading:* the
total becomes unverifiable, so the grant does not authorize. The same applies to budgets
(`budget-unverifiable`). One foreign-currency reservation can therefore lock a budget for its whole window.

**AMB-11 (S). Rate tables.** `rates` has no defined shape and no defined place where conversion happens.
*Reading:* only `rates: null` is supported. Different currencies are always incomparable, including in
attenuation and containment.

**AMB-27 (I). "Ties go to the smaller id".** *Reading:* Python string order, so `"g10" < "g9"`. Ties are on `t`
alone, not on append order.

## I. Ledger and concurrency (§8)

**AMB-28 (I). Settling an expired reservation.** **Lifetime settled by Amendment 9.7:** a reservation is live while τ < decision time + `reservation_ttl` (from the deployment, default 60), unless it is settled or released. `reserve()` now derives `expires` from that. Its `expires` argument remains only as a non-normative test override. **Amendment 9.13:** liveness reads the entry's `expires` field. An entry without an integer `expires`, including a missing field, `null`, a string, a float or a boolean, is live (fail closed). Before this, `kernel_ref` raised an error on a missing or `null` field. Refusing to settle an expired reservation is still my reading. "Expired reservations count as released". *Reading:* settle and
release are refused once `τ ≥ expires`. Expiry is half-open, so a reservation is live while `τ < expires`.
Ledger entries carry no time of their own, so whether a settle came before expiry cannot be audited from the
ledger. **Gap:** the hash-chained ledger cannot prove that an execution happened while its reservation was live.

**AMB-56 (I). The hash-chain format.** **Settled by Amendment 8, matching this reading.** A ledger whose chain does not verify is tampered: decisions are HOLD with `ledger-unverifiable` and execution is refused (AMB-70). Not specified. *Reading:*
`hash = sha256(prev_hash_hex ‖ canonical_json(entry))`, with genesis `"0"*64` and `prev` and `hash` stored in
each entry.

**AMB-57 (S). What the lock covers.** §8 locks the *ledger*. The record is read under that lock but is not
locked itself, so acts may be appended concurrently. Serializability therefore holds for reservations, not for
record appends. Revalidation is the only defense against a concurrent revocation, and the window between
revalidation and execution is out of scope by §8's last sentence.

**AMB-29 (L). What revalidation counts as "changes the decision".** **Amendment 9.5 and 9.6 confirm part of this reading:** revalidation evaluates at execution time, leaves out the step's own reservation, and withdraws the action if a grant expired. Releasing the reservation when the attribution chain changes is still my reading. *Reading:* the request is re-decided at the
current τ, excluding the reservation's own consumption, which would otherwise make every `count: 1` reservation
fail its own revalidation. The reservation survives only if the result is still ALLOW *with the same
attribution chain*. A changed chain also releases it, because the recorded consumption would otherwise be booked
against the wrong grant. Time passing, such as a grant expiring, counts as a change. The literal text mentions
only "acts appended after the reservation".

**AMB-58 (S). Consumption for count and total covers a grant's whole life.** There is no window. Budgets are the
only windowed limits.

## J. Transformations and scope of the kernel (§10, §11)

**AMB-59 (I). §10 says a transformation is authority-preserving iff it leaves the record and ledger unchanged.**
Reordering *arrival* changes the append order. That matters only for acts with equal `t` (AMB-41), so reordering
is preserving exactly when no two acts share a `t`. `kernel_ref`'s permutation test checks the case with
distinct `t`.

**AMB-60 (I). Appendix A redundancies.** `actions.<a>.resource` (for example `"account"`) names something that
nothing uses. The tool mapping supplies the argument name instead. *Reading:* ignored.

**AMB-61 (S). A ⊥ agent in Amendment 9.8.** **No longer used for revocations:** Amendment 13 holds grants instead of requests (AMB-73). **Settled by Amendment 9.12, which matches this reading.** Amendment 9.8 requires that "that act's subject admits" q's agent, but
says nothing about a ⊥ agent. §3 says ⊥ matches only `any`. Amendment 9.8 says the reach "errs toward holding",
and 9.9 treats other ⊥ fields as may-match. *Reading:* a ⊥ agent is admitted by every subject, so it is within
reach.

**AMB-62 (I). Targets in Amendment 9.8 must be readable acts.** **Still applies under Amendment 13:** an unknown or invalid target holds nothing (AMB-73). **Settled by Amendment 9.12, which matches this reading,** including that an invalid target's descendants add nothing. The reach uses "the scope of a target". A target
that is missing, or is itself invalid, has no readable scope and contributes nothing. Its descendants are found
by following `parent` links among valid acts.

**AMB-63 (S). A single-use confirmation can be reused when another grant gets the attribution.** **Settled by Amendment 9.14 with the second fix below.** The confirming grant is appended to the attribution and reservation chain after the authorizing chain. If several confirmations qualify, the earliest by `(t, position)` is used, and it is appended only once. Its `count = 1` is spent, so a repeat gives HOLD `over-cap`. `kernel_ref` implements this, and `test_10_14_confirmation_consumed_despite_earlier_grant` replaces the test that pinned the gap. Original analysis: Under 9.10 a
confirmation is spent only when a reservation's chain includes it. But §8 attributes an ALLOW to the authorizing
grant with the earliest `t`, and a confirmation is normally issued *after* the general grant it supplements. In
`[g (general, t=0), cap, conf (exact q, count 1, t=50)]`, every over-cap request for exactly q is attributed to
`g`, so `conf` is never consumed and confirms every repeat. Before point 14, `kernel_ref` implemented §8 and 9.10 literally and
pinned this behaviour in a test. Two fixes are possible: attribute a request that
needed a cap confirmation to the confirming grant, or record the confirmation in the reservation's chain. Point 14 chose the second.

**AMB-64 (I). The `file:` root under Amendment 10.** Step 3 says to normalize the path, resolving `..` at the root
to the root, and to remove "a trailing `/`". Step 4 says an empty value is ⊥. Read literally, `file:/` loses its
only `/`, becomes empty, and so is ⊥. *Reading:* the root stays `file:/`. Trailing-slash removal applies to
non-root paths, which POSIX normalization already handles. Otherwise a `prefix: "file:/"` scope, meaning every
file, would be malformed.

**AMB-65 (I). A currency of only whitespace.** Step 5 requires "a non-empty string" and then applies
`upper(strip(...))`. *Reading:* if the currency is empty after stripping, money is ⊥. No ISO 4217 check is made
on request currencies. A currency like `EURO` binds as written, and is then incomparable with every limit.

**AMB-66 (I). `canonical_request` for requests given as objects.** Amendment 10 defines binding from a tool call.
`kernel_ref`'s `canonical_request`, applied by `decide` to a request object, uses the same rules. A request whose
action is ⊥ or not in the catalog becomes `(agent, ⊥, ⊥, {}, ⊥, ⊥, time)`. A missing attribute key is ⊥. The
resource goes through `canon(resource_type, ·)`. Money is ⊥ unless the action declares it. The purpose is exact
and must be in the catalog. These rules are idempotent, so already-canonical requests from the ledger are
unchanged.

## K. Frozen text (sha256 54ee9995…): Amendments 8, 10 addendum, 11, 12, 13

**AMB-67 (I). Invalid case declarations.** `deployment.types[t].case` or `attr_types[n].case` with a value other
than `insensitive`, `sensitive` or `unknown` is ignored, and the default applies.

**AMB-68 (S/L). The repo pattern under Amendment 12.** Amendment 11's repo rule lower-cases and then checks
`^[a-z0-9._-]+/[a-z0-9._-]+$`. Amendment 12 replaces the lower-casing: repo case is `unknown` by default and kept
as written. *Reading:* the pattern is checked against the lower-cased value, so `Acme/Web` is a valid repo whose
strict form is `repo:Acme/Web`. Checking the pattern on the value as written would make every mixed-case repo
⊥ in requests and malformed in acts. That fails closed but makes such repos unusable.

**AMB-69 (I). The strict form of an insensitive part is lower case, including for iban.** **Settled editorially by Amendment 15.4, differing from this reading:** an insensitive part is written in its standard's case. IBAN is upper case; the email domain and declared-insensitive types are lower case. `kernel_ref` now writes `iban:FR76…`. Original note: Amendment 12.2:
"Lower-case exactly the parts whose case is insensitive." Amendment 11 upper-cases an iban and checks its
pattern, then Amendment 12 lower-cases it. So `kernel_ref`'s strict form is `iban:fr76…`, while Appendix A's
canonical forms still say "iban: upper case". Decisions are unaffected, because every value goes through the
same function, but the canonical request written in decisions and ledger entries differs from an implementation
that keeps iban upper case. The spec should update Appendix A or say "case-normalize".

**AMB-70 (I). Amendment 8 and DENY.** "Every decision that reads [a tampered ledger] is HOLD." *Reading:* a DENY
from §7.1 does not read the ledger, so it stays DENY. Every other decision is HOLD with `ledger-unverifiable`.
`reserve` makes no reservation, `settle` refuses, and `revalidate` fails.

**AMB-71 (S). "Count-bearing chain" in the Amendment 10 addendum.** **Settled by the coordinator's ruling on the frozen text (not a spec change), which differs from the reading below.** The addendum makes "that total or budget unverifiable". A count limit is neither, and it has no currency, so invalid money in a counted entry does not affect a count limit, and the entry still counts toward the count. A total on the same chain still becomes `limit-unverifiable`. `kernel_ref` now follows the ruling, in agreement with the production kernel and the Cedar translation. Superseded reading: A count limit has no currency. *Reading:* for
a grant with `count`, an attributed entry whose money is present but not an integer amount ≥ 0 with a currency
makes the count `limit-unverifiable`. An entry with ⊥ money, from an action without money, is not malformed and
counts normally.

**AMB-72 (L). What settles a hold (§5.4).** "The hold ends at the next act that settles it: a readable revoke, or
a re-grant by an issuer with standing." *Reading:*
- A hold of revocation r on grant g ends when a later valid revoke by r's issuer targets g, or has a scope that
  strictly overlaps g. Such a revoke normally ends g itself.
- A re-grant needs no rule. Only grants issued before r are held, so a later grant is never held, and a request
  it authorizes is ALLOW.

A readable revoke by a different principal does not settle r's hold.

**AMB-73 (S). Amendment 13 replaces Amendment 5's reach for revokes, including the targets bullet and 9.8/9.12.**
§5.4 says an unreadable revoke is `unresolved`, that "the grants concerned stay in force but are held", and that
a request is HOLD only when "authorized only through a held grant". It also says this "replaces Amendment 5's
'every request' reach". *Reading:* an unreadable revoke never produces a request-level
`restriction-unreadable` HOLD. It holds grants, as follows:
- A grant is concerned only if it is in force and was issued before the revoke.
- The concerned grants are those that overlap its readable scope (strictly or loosely). If the scope is not
  readable, they are those sharing an action from its readable action list. Otherwise they are its readable
  targets. If none of these is readable, every grant is concerned.
- Only concerned grants the issuer has standing over are held.

A request is HOLD with `revocation-unresolved:<id>` only when every grant that authorizes it has a held grant in
its chain. The alternative reading keeps Amendment 5's request reach for bullets 1 and 2 alongside the grant
holds. It would hold requests authorized by *other*, unconcerned grants, which §5.4's "only through a held grant"
excludes. The 9.8 reach tests were rewritten accordingly. Unreadable forbids, budgets, caps and entries with an
unknown op keep Amendment 5 unchanged.

**AMB-74 (I). The outcome when some grants ended and others are held.** **Settled editorially by Amendment 15.5, matching this reading:** the outcome is `unresolved`, listing both. The §5.4 table has no row for a mix.
*Reading:* `unresolved` whenever anything is held, because an implementation "must not report a revocation as
effective unless its outcome is effective".

**AMB-75 (I). Receipt vocabulary.** The reasons in `remaining` are:
- `insufficient-standing`
- `no-such-act`
- `target-invalid` (a target that exists but is invalid or of another kind)
- `not-in-force`
- `issued-after-revocation`
- `overlaps-nothing`
- `outsider`
- `settled`, for an unreadable revoke whose hold on a grant was settled
- `still-in-force`, a defensive value that should not occur

`ended` includes cascaded descendants. `routed_to` is the revoke's issuer, plus the issuers of the concerned
grants when the outcome is `rejected` or `unresolved`.

**AMB-76 (S). The loose form only case-folds parts whose case is unknown.** Amendment 12.3 defines the loose form
as "case-folded throughout". The last paragraph of 12.4 says that where the case is sensitive or insensitive
"nothing is uncertain". *Reading:* only `unknown` parts are case-folded for the equivalence test. With the email
default, that is the local part. A declared `sensitive` value never gives `restricted-equivalent-value`, and an
`insensitive` value is already lower-cased in its strict form. Insensitive parts use `str.lower()`, and loose
parts use `str.casefold()`.

**AMB-77 (L). Ledger entries equal to a budget's scope only in loose form.** Amendment 9.5 counts an entry if its
request "matches" the scope. *Reading:* strict match only. A request that matches only loosely is itself HOLD
(`budget-unverifiable`), so such entries can only predate the budget.

**AMB-78 (S, noted, not critical). Unreadable revokes with a corrupted issuer.** An unreadable revoke whose
`issuer` is missing, misspelled or undeclared is "rejected outright" (§5.4), so the grant it was meant to end
stays in force and requests under it are ALLOW. Under Amendment 5 they were held. This is the trade Amendment 13
makes to prevent denial of service. The authority stays within what the record grants, so I do not count it as
an ALLOW outside granted authority. But a real principal's revocation can now be lost to a typo in one field.

**AMB-79 (S). CRITICAL-SECURITY FINDING: lexical canonicalization that the target system does not perform.** **Settled by Amendment 15 (after the freeze, under the critical-security exception), using fix (b).** For every type except iban, a value that canonicalization would change, other than by removing the type prefix with its surrounding whitespace or by lower-casing an insensitive part, is ⊥ in a request and malformed in an act. Attribute values are ⊥ when NFKC would change them. `kernel_ref` now implements this. `T28_CriticalNFKCFinding` now expects the fixed behaviour: the ligature path, the whitespace path, the fullwidth attribute and the fullwidth email local part are all ⊥, so grants confer nothing on them and restrictions hold. iban keeps its normalization. Original finding:
Read correctly, the frozen text ALLOWs actions on resources outside the granted authority whenever the executor
acts on the raw tool arguments, which the spec does not forbid. The binding computes the request from `args` and
never says the executor must use the canonical values. Three cases:
1. **NFKC (Amendment 11 step 0a) on `file` paths.** A grant on `file:/srv/public/file.txt` ALLOWs a call with
   path `/srv/public/ﬁle.txt` (U+FB01 ligature). The kernel binds it to the granted path, but on every common
   filesystem (ext4, APFS, NTFS) it is a different file.
2. **NFKC on attribute values and email local parts.** A grant for `user:bob` ALLOWs `user:ｂob` (fullwidth
   b). A grant for `bob@x.com` ALLOWs `ｂob@x.com`, which an SMTPUTF8 server may treat as a different mailbox.
3. **Whitespace stripping (Amendment 10 step 2) on file paths.** `/srv/x ` (trailing space) and ` /srv/x` (a
   relative path) are POSIX file names distinct from `/srv/x`, yet bind to it.

For iban, the separator, case and NFKC rules reflect the standard's own equivalence and are safe. Tests
`T28_CriticalNFKCFinding` pin the frozen behaviour. **Recommended fix (either one):**
- (a) Make binding a rewrite: the executor must perform the call with the canonical bound values, never the raw
  arguments.
- (b) For types without a standard equivalence (file, unknown types, attributes, the email local part), make
  normalization a rejection test: if NFKC or stripping would change the value, the value is ⊥. Then grants
  cannot authorize it and restrictions hold.

`..` resolution in paths has the same shape. The spec already places it out of scope for symlinks (Amendment 12).

---

### Where the spec should be amended first (my ranking)

0. **AMB-79 (settled by Amendment 15).** In the frozen text, NFKC and whitespace stripping bind distinct real
   resources (file paths, attribute values, email local parts) to a granted one. Either the executor must act on
   the canonical values, or these normalizations must reject instead of rewrite.

1. **AMB-1** (settled by Amendment 1) and **AMB-16** (settled by Amendment 5) (malformed restrictions are silently dropped). Both turn
   missing or bad evidence into ALLOW.
2. **AMB-30, AMB-20, AMB-44** (settled by Amendment 4). The rank rules for revoke (≥), for delegation revocation ("higher") and for lift
   (>) are mutually inconsistent.
3. **AMB-19** (settled by Amendment 3). The atomicity of supersession contradicts its condition 3.
4. **AMB-23 and AMB-22.** "Confirmation" is not an object in the schema.
5. **AMB-6 and AMB-56.** The signed bytes and the hash-chain format are unspecified, so no two implementations
   can interoperate on authenticated acts.
6. **AMB-45.** Budgets and caps can never be ended.
7. **AMB-47.** A delegation can predate its parent.
