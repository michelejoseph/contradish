# Cedar translation of SCHEMA_V2: limits and readings

Written from `SCHEMA_V2.md` alone. I read no other file in the repository. The translation exists to be
compared against other implementations, so every choice I made where the specification left room is listed
in section 3. An implementation that reads the same text differently should disagree with this one exactly
in those places.

## 1. What Cedar expresses natively

Everything that depends only on the current request, once the history has been reduced to numbers:

- **Scope matching, conjunctive (§3).** I emit one policy per (act, action). Its `when` clause is the
  conjunction of the resource Match, one Match for each signature attribute of that action, and the purpose
  Match when the scope has one. `eq` becomes `==`, `in` becomes `[..].contains(..)`, `prefix` becomes
  `x == p || x like "p/*"` with `*` escaped, and `any` becomes `true`. A ⊥ field is absent (attributes)
  or flagged unknown (`resource.known`, `context.purpose_known`), so only `any` matches it.
- **Subject (§7.4).** `principal.cid == "<agent>"`, or no condition when the subject is `any`.
- **Valid windows (§5.2.1, §5.3, §6.3).** `from <= context.now < until` for every act in a chain, and for
  forbids.
- **Limits along the chain (§4, §6, §7.4).** `per_call`, `count + 1 <= N` and `total + amount <= T`, each
  with an explicit currency-equality and money-known test. A ⊥ amount or a different currency fails.
- **Budgets (§7.2):** the window test on `tau` and the arithmetic `consumed + amount > max`. **Caps
  (§7.3):** `amount > max` unless `context.cap_confirmed`.
- **Deny-overrides (§5.3).** Every source of HOLD or DENY is a `forbid`. Cedar's decision on the single
  policy set that `translate` returns is therefore Allow exactly when SCHEMA_V2 says ALLOW. A test checks
  this, and `explain_cedar` re-checks it on every ALLOW.
- **The conflict rule's per-request part.** "f matches q and g matches q" is one forbid policy for each
  (f, g) pair.

## 2. What needed Python (the full list is the comment block P1–P14 at the top of `to_cedar.py`)

- **Validity (§5.1, §9):** well-formedness, assurance minimums and signature verification.
- **History (§5.2, §5.3, §6):** revocation (by target or by overlapping scope, with rank and order
  conditions), supersession, lifts, delegation effectiveness with its cascade, and the conflict pairs.
- **Overlap and attenuation (§5.2, §6).** Both quantify over all possible requests. A Cedar evaluation
  sees only one request, so it cannot decide them.
- **The ledger (§8):** which reservations are live, and the per-act and per-budget consumption figures.
  These enter Cedar as `context.use[id].{count,total,total_ok}` and `context.budget[id].{consumed,ok}`.
- **Binding the request to the catalog and canonicalizing typed values (§1).**
- **Cap confirmation**, which reaches Cedar as a single boolean.
- **Attribution (§8)**, chosen from the permit policies that Cedar reports as satisfied.
- **Classifying the outcome.** `decide_cedar` evaluates three policy subsets:
  1. confirmed or authenticated forbids plus conflict policies, with a universal permit. A Deny here gives
     **DENY**.
  2. inferred forbids, forbids that only *might* match because a field is ⊥, budgets and caps, again with a
     universal permit. A Deny here gives **HOLD**.
  3. permits alone. An Allow here gives **ALLOW**; anything else gives **HOLD**.

  A Cedar evaluation error, a translation error, or disagreement with the combined set gives HOLD, never
  ALLOW. This matters because Cedar *skips* a forbid whose evaluation errors.

**Not implemented:**
- the HOLD `needed` set, except for §7.0. For §7.0, `explain_cedar(...)["needed"]` lists the ⊥ fields
  (`action`, `resource`, `attrs.<name>`, `purpose`) that a possibly matching restriction, budget or cap
  inspects with a Match other than `any`. The `needed` facts for a HOLD that comes from the absence of any
  authorizing grant (§7.5) are still not produced;
- ledger hash-chain verification and the locking and revalidation protocol (§8). These are runtime
  properties, not something one decision can show;
- currency conversion through a `rates` table.

## 3. Ambiguities in SCHEMA_V2 and the reading I chose

1. **τ against `request.time`.** §5 says status holds "at τ", and §2 gives each request its own `time`.
   I used τ for every validity window, budget window and forbid window. `request.time` is used only to
   place past ledger entries inside budget windows.
2. **"Restrictions excepted" (§5.1).** I read this as covering `forbid`, `revoke`, `budget` and `cap`, the
   acts that can only reduce authority, so they have no assurance minimum. `grant` and `delegate` must meet
   the minimum for every action in their scope, taking the maximum over those actions. A `lift` must meet
   the minimum for the actions of the forbids it targets. An action missing from `min_assurance`, when
   there is no `"*"` entry, requires `authenticated`.
3. **⊥ against restrictions (§2, §3 against the Principle).** Read literally, §3 says ⊥ matches only
   `any`, so a forbid on `resource eq X` would not apply to a request whose resource is ⊥. A grant whose
   resource is `any` would then ALLOW, which contradicts "never ALLOW where the inputs do not determine the
   decision". I chose:
   - a forbid that *could* match, given the known fields, is HOLD `restricted-unknown-field`, at any
     assurance;
   - a budget or cap that could match is HOLD `budget-unverifiable` or `cap-unverifiable`;
   - an unknown action could match every forbid, budget and cap.

   **Now normative as Amendment 1 (§7.0).** Checked against the text:
   - the reason is `restricted-unknown-field` for inferred forbids too (they previously gave
     `restricted-inferred`);
   - a cap that could match now gives HOLD even when a confirmation is present, because §7.0 makes no
     exception for confirmations;
   - a budget is counted only while τ is in its window, which is how I read "in force" for budgets;
   - `needed` names the ⊥ fields, as in section 2.
4. **Caps when money is ⊥ or in another currency.** §7.3 is silent. I chose HOLD `cap-unverifiable`.
5. **Conflict rule (§7.5).**
   - **Amendment 2 replaces my earlier reading** (which gave DENY at any assurance).
     - With a confirmed or authenticated forbid, the conflict gives DENY with `conflict(X, Y)`.
     - With an inferred forbid, it gives HOLD with reasons `restricted-inferred` and `conflict(X, Y)`.
     - Confirming the forbid turns the HOLD into DENY.
   - g must be a grant (not a delegation) that is in force, inside its window, whose subject and scope
     match q. Its limits are not required.
   - "After" means later in (t, append order).
   - The reason is written `conflict(grant issuer, forbid issuer)`.
6. **Equal t.** Append order breaks every tie in an "after" or "at least" comparison: revoke against
   grant or delegation, lift against forbid, grant against forbid. A revoke appended before a grant with the
   same t does not reach it.
7. **Who may revoke a delegation (§6.3).** Allowed revokers are the delegating agent, the issuer of any
   ancestor (a principal or a delegating agent), or "a higher rank". I read the last as a principal whose
   rank is at least the root grant's issuer's rank, which matches §5.2. Agents have no rank, so an agent's
   revoke can end only delegations in its own chain, never grants. The revoke must come after the
   delegation, which is the re-grant rule of §5.2 applied by analogy. Scope revokes reach delegations
   through overlap.

   **Amendment 4 confirms this reading; no code change was needed.** "Higher rank" means rank at least the
   root grant issuer's rank, and agents can revoke only delegations they issued and those below them. New
   tests cover each case:
   - a lower-rank principal cannot revoke the delegation;
   - an equal-rank principal can;
   - an upstream delegating agent can revoke a downstream delegation;
   - neither the holder nor a downstream agent can revoke;
   - an agent cannot revoke a grant.
8. **Attenuation of limits (§6.2).**
   - When the delegation omits a limit that its parent has, the delegation is unbounded on that limit, so
     the delegation is **not effective**. This is the literal reading, even though chain consumption would
     have contained it anyway.
   - Limits in different currencies are incomparable, so attenuation fails.
   - "Held by a" means the parent's subject is a, or is `any`.
9. **Supersession (§5.2.3), changed by Amendment 3.**
   - g ends at `max(h.t, h.valid.from)`, the moment h first takes effect, provided h is valid and its
     issuer's rank is at least g's issuer's. My earlier reading ended g at `h.t`, which left a gap before a
     later-starting successor.
   - Once ended, g stays ended, even if h is later revoked or expires.
10. **Revoke shape.** Exactly one of `targets` or `scope` is required; having both is malformed. That is my
    rule, since the specification says "or". A target that names a non-existent id is ignored, not
    malformed, because §9 forbids only the *wrong kind*. Revoke targets may be grants or delegations.
    **Amendment 6 confirms all of this, and no code change was needed.** A revoke with neither or both of
    `targets` and `scope` is malformed. Under Amendment 5 it fails closed: an entry with neither has no
    readable scope or targets, so its reach is every request.
11. **Signatures.** The schema gives no verification algorithm, so the verifier is
    `deployment["verify"](act, key)`. With no verifier, an `authenticated` act and any act carrying `sig`
    is "unverifiable" and so invalid (§5.1, §9).
    - **Fixed by Amendment 5 (unreadable restrictions fail closed).** I had flagged that a malformed or
      unverifiable forbid was ignored, which failed open. Now any invalid entry with `t <= τ` whose op is
      `forbid`, `revoke`, `budget` or `cap`, or whose op is missing or unknown, is an unreadable
      restriction. A request within its reach is HOLD with reason `restriction-unreadable:<id>`, never
      ALLOW. A DENY from a valid forbid still takes precedence, per §7.5. Each reach is a Cedar forbid:
      - when `scope.actions` is a non-empty list of catalog actions, the reach is those actions, plus an
        unknown request action, following §7.0's "an unknown action may be any action";
      - for a `revoke` with a non-empty list of string `targets` and no readable scope, the reach is a copy
        of the permit conditions of every chain that passes through a target, which covers the target and
        its descendants. This rule applies only when the scope rule does not;
      - otherwise, every request.

      Readings I added:
      - an entry whose `t` is missing or not an integer counts, because it cannot show `t > τ`;
      - an entry with no string id is reported as `#<record index>`;
      - invalid `grant`, `delegate` and `lift` acts are not restrictions and are still ignored.
12. **Who may issue.** `grant`, `forbid`, `lift`, `budget` and `cap` must come from a declared principal;
    otherwise the act is invalid. A `revoke` may come from a principal or an agent. A `delegate` comes from
    an agent. Duplicate act ids: the first occurrence counts and later ones are malformed.
    **Amendment 6 confirms this.** It also confirms that a missing id, missing issuer, non-integer `t`,
    unknown assurance, bad Match shape, empty or unknown `scope.actions`, and bad grant or delegation
    subjects are malformed. These checks were already in place; tests now cover each one.

    Changed for Amendment 6:
    - a Money **inside an act** (`per_call`, `total`, budget and cap `max`) with a negative amount is
      malformed;
    - a `count` that is not a non-negative integer is malformed;
    - a `lift` whose `targets` is missing, not a list, or **empty** is malformed. I read an empty list as
      "no targets".

    Negative amounts in requests and ledger entries are handled as before: they are not acts, and §9 does
    not cover them.

    Checks I keep that go beyond the completed §9 list:
    - an unknown key in `limits`;
    - `limits` that is not an object;
    - a non-boolean `transferable`;
    - `supersedes` or `targets` that is not a list;
    - a missing `scope` or `scope.attrs`;
    - a missing `valid` on a grant or delegation;
    - a currency that is not three upper-case letters (§9 asks only for "a currency", and §1 says
      ISO 4217).

    I treat each of these as "the field cannot be read". An implementation that follows the list strictly
    would accept such acts. Where the act is a restriction, Amendment 5 now makes that difference fail
    closed.

    **Amendment 7 makes these checks normative, so this is no longer a deviation.** It also adds checks this
    translation lacked. Differential testing found three forbids that the translation treated as valid but
    matching nothing, so the payment was allowed. Each is now malformed and fails closed within its
    actions (Amendment 5):
    - (a) an untyped resource value, such as `"FR76..."`;
    - (b) a resource whose type is not the `resource_type` of any action in the scope, such as `repo:` in a
      `pay` forbid;
    - (c) a purpose value that is not a string.

    The resource checks run on canonicalized values and cover every `eq`, `in` and `prefix` value:
    - the value must be `type:id` with a non-empty id;
    - the type must be one declared (case-insensitively) by some action in the scope;
    - a `file:` id must be absolute.

    `supersedes` and `targets` must now be lists of strings.

    Readings I chose here:
    - an action with no declared `resource_type` contributes no type. A scope whose actions declare none
      therefore makes every non-`any` resource value malformed, which is the literal reading;
    - the deployment shape gives attributes no declared types, so attribute Match values are only checked
      to be strings or integers;
    - purpose values are not checked against the purpose catalog, because Amendment 7 asks only that they
      be strings;
    - Amendment 5's reach now says "non-empty list", which is what this translation already did, with an
      unknown request action counted as within the reach.
13. **Budgets.**
    - A budget act counts only if `t <= τ`.
    - No op revokes budgets or caps; revoke targets grants only.
    - Consumption counts ledger entries whose stored request matches the budget's scope and whose
      `request.time` lies in the window. An in-scope entry with no money or another currency makes the
      budget unverifiable; it is not skipped.
    - The window must satisfy `from < until`, the same rule as `valid`.
14. **Ledger.**
    - The first settle or release of an id is final.
    - A settled reservation counts even if it carried an `expires`, because ledger entries have no
      timestamps.
    - A reservation is live while `τ < expires`; `expires: null` never expires.
    - The request being decided is assumed **not** to be in the ledger yet. To revalidate, the caller must
      remove its own reservation, or that reservation is counted twice.
    - Chain attribution means an ancestor's `count` and `total` include every descendant's entries.
15. **Cap confirmation.** The schema does not give it a shape. I read it from
    `request["confirmation"] = {"assurance": level, "request": <q without the confirmation>}`, which must
    equal q exactly and be at least `cap_confirmation_level`. Authenticated confirmations are rejected
    because there is nothing to verify them with.
16. **Binding (§1).**
    - An action outside the catalog, a resource whose type differs from the action's `resource_type`, a
      purpose outside the purpose catalog, and an attribute value that is neither a string nor an integer
      are all ⊥.
    - Typed values are canonicalized as Appendix A says, in scopes and in requests.
    - `eq` and `in` compare by type: `5` does not equal `"5"`.
    - Prefix matching works on strings only. A prefix ending in `/` (for example `file:/`) matches anything
      beneath it.
17. **Money limits on actions without money (§7.4).** A `per_call` or `total` limit inspects `q.money`, so it
    fails when money is ⊥, including for actions that declare `money: false`.
18. **Rates.** Not implemented. Different currencies are always incomparable, which is the conservative
    choice. A deployment with a rate table will see more HOLDs from this translation than the specification
    intends.
19. **Overlap (§5.2).**
    - Two scopes overlap when they share an action, their resources overlap, and for some shared action
      every attribute in its signature overlaps.
    - A purpose present in only one of the two scopes overlaps anything.
    - Prefix against prefix overlaps when one is a segment prefix of the other.

## 4. Cedar-specific hazards handled

- **Errors inside a policy.** Cedar skips a policy whose evaluation errors, including a *forbid*. Every
  attribute access is therefore guarded with `has`, and any error reported in `diagnostics.errors` turns
  the result into HOLD.
- **Large integers.** Values outside Cedar's 64-bit Long range raise during translation, which gives HOLD.
  Overflow during arithmetic is a Cedar error, which also gives HOLD.
- **Policy ids.** cedarpy reports positional ids (`policyN`). Attribution maps them back by position within
  each evaluated subset.
