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
- **Binding the request to the catalog and canonicalizing typed values (§1, Amendment 10).**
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

   *Amendment 9.6 confirms this:* revalidation evaluates at execution time, which means the caller passes
   the execution time as τ. No code change.
2. **"Restrictions excepted" (§5.1).** I read this as covering `forbid`, `revoke`, `budget` and `cap`, the
   acts that can only reduce authority, so they have no assurance minimum. `grant` and `delegate` must meet
   the minimum for every action in their scope, taking the maximum over those actions. A `lift` must meet
   the minimum for the actions of the forbids it targets. An action missing from `min_assurance`, when
   there is no `"*"` entry, requires `authenticated`.

   *Amendment 9.3 confirms this reading.* The fallback to `authenticated` is still my own choice; the
   amendment does not address it.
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

   *Amendment 9.2 confirms this and adds that no confirmation resolves it.* I removed the confirmation
   exemption that my code had on this policy.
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

   *Amendment 9.4 confirms this.*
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
      - for a `revoke` with a non-empty list of string `targets` and no readable scope, the reach is
        defined by **Amendment 9.8**, which replaced my earlier copy of permit conditions. The reach is
        every request that *may match* (§7.0) the scope of a target, or of a delegation descended from a
        target through `parent` links in the record, and whose agent that act's subject admits. Status,
        windows and limits are ignored.

        **Amendment 9.12 settles the open points:**
        - a ⊥ agent counts as admitted, which was my reading;
        - a target id that names no act, or names an invalid act, adds nothing to the reach, and neither
          do its descendants.

        This replaces my reading that a target or descendant with an unreadable scope reaches every
        request. Every act that remains is valid, so its scope is readable.

        Readings I chose here, in line with 9.12's "an invalid grant confers nothing":
        - an invalid descendant delegation of a valid target also adds nothing, and neither does
          anything below it;
        - a valid target of the wrong kind (not a grant or delegation) adds nothing.

        This rule applies only when the scope rule does not;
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
    - purpose values were not checked against the purpose catalog, because Amendment 7 asks only that they
      be strings. **Amendment 9.11 now requires the catalog check, and it is enforced** (see reading 16);
    - Amendment 5's reach now says "non-empty list", which is what this translation already did, with an
      unknown request action counted as within the reach.
13. **Budgets.**
    - A budget act counts only if `t <= τ`.
    - No op revokes budgets or caps; revoke targets grants only.
    - Consumption counts ledger entries whose stored request matches the budget's scope and whose
      `request.time` lies in the window. An in-scope entry with no money or another currency makes the
      budget unverifiable; it is not skipped.
    - The window must satisfy `from < until`, the same rule as `valid`.

    *Amendment 9.5 confirms both consumption and revalidation.* Revalidation leaves out the step's own
    reservation, so the caller supplies the ledger without it.
14. **Ledger.**
    - The first settle or release of an id is final.
    - A settled reservation always counts.
    - **Amendment 9.13 settles liveness, read together with 9.7.** The reserve entry records
      `expires = decision time + reservation_ttl` when it is written, and liveness reads that field. A
      reservation that is neither settled nor released is live while `τ < expires`. An entry without an
      integer `expires` is live, which fails closed.
    - The translation does not recompute expiry from the request time or from `reservation_ttl`. The ttl
      is the writer's concern, applied when the reservation is appended.
    - The request being decided is assumed **not** to be in the ledger yet. To revalidate, the caller must
      remove its own reservation, or that reservation is counted twice.
    - Chain attribution means an ancestor's `count` and `total` include every descendant's entries.
15. **Cap confirmation: Amendment 9.1 replaces my earlier reading.** My earlier reading took the
    confirmation from a `request["confirmation"]` object, which is no longer consulted. A confirmation for
    exactly q is now a **grant in force at τ** (window included) with all of the following:
    - assurance at least `cap_confirmation_level`;
    - a subject that is `any` or equals `q.agent`;
    - scope `actions == [q.action]` and `resource == {"eq": q.resource}`;
    - `{"eq": q.attrs[n]}` for every signature attribute;
    - `purpose == {"eq": q.purpose}`, or no purpose clause when `q.purpose` is ⊥;
    - `limits.per_call` equal to `q.money` in amount and currency;
    - `limits.count == 1`.

    No confirmation exists when q's action, resource, money or a signature attribute is ⊥.

    **Amendment 9.10 closes the replay risk I had flagged.** A confirmation is single-use: the confirming
    grant must also admit q under its own limits (§7.4). Its count of 1 must be unspent, counting settled
    and live reservations attributed to it, and a `total`, if present, must admit `q.money`. A spent
    confirmation, released or lapsed reservations aside, no longer confirms.

    **Amendment 9.14 makes the spending effective.** Point 10 alone left a gap: §8 attributes the ALLOW
    to the earliest authorizing grant, so a confirmation issued after a general grant was never in a
    reservation's chain and was never spent. Now, when an ALLOW needed a §7.3 confirmation, the confirming
    grant is appended to the attribution after the authorizing chain, and the reservation's count spends
    it. If several qualify, the earliest by `(t, position)` is used. An identical repeat of the request
    then HOLDs with `over-cap`.

    "Needed" is decided by re-evaluating the over-cap forbids in Cedar with `cap_confirmed` false. A
    payment under every cap does not append the confirmation.

    Readings I chose here:
    - when the confirmation is itself the authorizing grant, it is not appended a second time;
    - extra attribute keys outside the signature are ignored.

    The confirming grant is also an ordinary grant, so it can authorize q by itself.
16. **Binding and canonical values: normative since Amendment 10 (end of §2).** Checking the code against
    the text found five differences, all fixed:
    - **Attribute values were canonicalized.** `"user:Carol"` became `"user:carol"`. Attribute and purpose
      values, in requests and in act Matches, are now compared exactly: no trimming, no case change. A
      string never equals an integer, and a boolean is ⊥.
    - **A request resource of the wrong type was ⊥.** The resource is now `canon(A.resource_type, raw)`:
      - strip the value; remove a `type:` prefix compared case-insensitively, then strip again;
      - `iban` removes every space and converts to upper case;
      - `file` is ⊥ unless the value is absolute, and is otherwise POSIX-normalized (`//` collapsed, `.`
        and `..` resolved with `..` staying at the root, trailing `/` removed);
      - the listed types are lower-cased; every other type (for example `sku:`) is unchanged;
      - an empty result is ⊥.

      An untyped raw value therefore takes the action's type, so `"FR76..."` becomes
      `"iban:FR76..."`. A raw value carrying another type's prefix is treated as an id of the action's
      type, which is the literal reading.
    - **Act resource values** are canonicalized with their own written type. A value that cannot be
      canonicalized becomes ⊥, which makes the act malformed (Amendment 7). An earlier version kept the raw
      value, which could leave an unmatchable forbid instead.
    - **An action outside the catalog** now makes every other field ⊥, as binding step 1 says. Previously
      the resource was kept.
    - **Money:** the currency is `upper(strip(currency))`. A non-integer amount (float, numeric string,
      boolean) or an empty currency gives ⊥. A currency that is not three letters still binds, but it never
      equals a limit's currency.

    `bind_call(deployment, call, agent, time)` implements binding steps 1–6 for a tool call
    `{tool, args}`. Agent and time come from the caller, never from `args`. Canonicalization then happens
    inside `translate`/`decide_cedar`.

    Readings I chose here:
    - the resource type is written in lower case in the canonical value, so `IBAN:…` in an act equals
      `iban:…` from a request;
    - the root path `file:/` stays `/` rather than becoming empty and ⊥;
    - an action without a declared `resource_type` binds every resource to ⊥;
    - a currency that strips to empty is ⊥.

    Unchanged:
    - prefix matching works on strings only, at `/` segment boundaries;
    - a prefix ending in `/` matches anything beneath it.

    *Amendment 9.11:*
    - a purpose value in an act's scope (in `eq`, `in` or `prefix`) that is not in the deployment's purpose
      catalog makes the act malformed. A restriction with one fails closed (Amendment 5);
    - a request purpose outside the catalog is ⊥. My binding already did this, and it now follows the text
      rather than being my own reading.

    *Amendment 9.9 confirms these points:*
    - a ⊥ action is within every unreadable restriction's reach;
    - a ⊥ purpose may match any purpose clause;
    - the Amendment 7 canonicalization test applies to resources and purposes, and purposes are tested as
      strings;
    - attribute values need only be strings or integers.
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
