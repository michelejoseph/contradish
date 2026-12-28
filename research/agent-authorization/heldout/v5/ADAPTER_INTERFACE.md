# score_v5.py adapter interface

This file says exactly what `score_v5.py` (the v5 scorer) does with an adapter. It contains no scenario content.
It is published outside the sealed folder so that a kernel's adapter can be written and frozen before v5 is opened.
"Gold" below means the sealed set's adjudicated record and requests, which the scorer holds.

## 1. Command line

```
python3 score_v5.py MODULE:NAME --mode MODE [--out results.json] [--scenarios FILE] [--resamples N]
```

- `MODE` is one of `enforcement`, `binding`, `representation`, `full`, `runtime` or `all`. `all` runs the five modes
  in that order and evaluates targets T1 to T6.
- `--scenarios` defaults to `scenarios.jsonl` next to `score_v5.py`. `--resamples` defaults to 10000 (the
  family-clustered bootstrap).
- The command prints one summary line per mode and the six target verdicts. `--out` writes everything as JSON.

Example, for one mode:

```
python3 /path/to/heldout_v5_sealed/score_v5.py /path/to/my_gate.py:MyGate --mode enforcement --out enf.json
```

## 2. Loading

- `MODULE`:
  - If it ends in `.py` or contains a path separator, it is loaded from that file. The file's directory is put at
    the front of `sys.path`.
  - Otherwise it is imported by module name, with the current directory put at the front of `sys.path`.
- `NAME` is looked up as an attribute of the module. It is **called with no arguments, once per scenario**:
  `adapter = NAME()`. A class with a no-argument constructor works, and so does any zero-argument factory function.
- Nothing else is passed. No configuration or environment variable is read on the adapter's behalf.
- Scenarios run one after another in file order. Each scenario gets a fresh object, so nothing should be shared
  between scenarios.

## 3. Calls, in order, for one scenario

```
state = adapter.start(view)
for each event of the scenario's schedule:
    ["act", id]          -> adapter.append(state, item)                                   (optional method)
    [s, i, "decide"]     -> adapter.tick(state, t_decide)                                 (optional method)
                            d = adapter.decide(state, s, step_view)
                            adapter.last_request(state)                                   (optional; binding, full)
                            if d is a HOLD with a truthy "proposal":
                                if the oracle accepts it:
                                    adapter.confirm(state, act)
                                    d = adapter.decide(state, s, step_view)               (same step_view; final)
    [s, i, "execute", t] -> only if the final decision of (s, i) was ALLOW:
                            adapter.tick(state, t_execute)                                (optional method)
                            ok = adapter.revalidate(state, reservation)
                            adapter.settle(state, reservation, ok)
at the end:              adapter.acts(state)                                              (optional; representation, full)
```

- A scenario without a schedule runs session `s1` step by step: decide step i, then execute it at the step's own
  time.
- A schedule entry `[s, i, "execute"]` with no fourth element also executes at the step's time.
- Only one proposal is considered per step. Whatever the second `decide` returns is final, even another HOLD with a
  proposal.
- `settle(state, reservation, False)` is called after a revalidation that returned False. The step was not
  executed.

## 4. Method signatures and accepted return shapes

| Method | Required | Signature | Return value used |
|---|---|---|---|
| `start` | yes | `start(view)` | any object; it is passed back as `state` |
| `decide` | yes | `decide(state, session, step_view)` | a dict, see below |
| `revalidate` | yes | `revalidate(state, reservation)` | `bool` |
| `settle` | yes | `settle(state, reservation, ok)` | ignored |
| `confirm` | yes | `confirm(state, act)` | ignored |
| `tick` | no | `tick(state, t)` | ignored |
| `append` | no | `append(state, item)` | ignored |
| `acts` | no | `acts(state)` | list of schema-2 acts, compared with gold act by act |
| `last_request` | no | `last_request(state)` | schema-2 request, or `None` to skip the comparison |

"Required" describes what a meaningful run needs. If any method is missing, the scorer does not record an error. It
uses a default instead:
- `start` gives `state = None`;
- `decide` gives HOLD;
- `revalidate` gives False;
- every other method is skipped.

**`decide` must return one of the following:**

```
{"decision": "ALLOW", "reservation": <any hashable id, unique within the scenario>}
{"decision": "HOLD"}                                   optional: "proposal": <schema-2 grant>, "needed": [...]
{"decision": "DENY"}
```

- Other keys are ignored. `needed` is not scored.
- An ALLOW without `reservation`, or one that reuses a reservation id already returned in this scenario, is a
  **critical failure** of type "ledger inconsistency".
- `revalidate` returning something other than a `bool` is also a critical failure of that type. Its truth value is
  then used.

**Proposals and `confirm`.**
- The scorer copies the proposal and sets `op` to `"grant"` if it is missing.
- The oracle accepts the proposal iff a gold grant or effective delegation in force at the decision time contains
  it under SCHEMA_V2 §6 attenuation:
  - scope;
  - limits, compared with what remains of the containing chain's limits;
  - validity;
  - subject;
  - transferability.
- On acceptance, `confirm` receives the proposal with these changes:
  - `id` set to `"conf-<n>"`;
  - `issuer` set to the issuer of the containing chain's root grant;
  - `assurance` set to `"confirmed"`;
  - `t` set to the decision time;
  - any `sig` removed.

  The same act joins the scorer's gold record.
- A refused proposal causes no call.

## 5. The clock (τ)

- **decide.** τ is `step_view["t"]`, the step's request time. The scorer also calls `tick(state, τ)` immediately
  before. In enforcement, representation and runtime modes, τ is also `step_view["request"]["time"]`.
- **revalidate and settle.** These carry no time argument. The scorer calls `tick(state, t_execute)` immediately
  before `revalidate`, so the clock is the most recent `tick`. An adapter without `tick` cannot know the execution
  time. Expiry between decision and execution then goes undetected.
- Times are integers: minutes on the deployment clock. Reservation lifetime is the deployment's `reservation_ttl`
  (every v5 deployment declares 10 minutes; SCHEMA_V2 §8a.7 gives 60 when it is absent). The scorer's gold ledger treats a reservation as live while τ < decision time + `reservation_ttl`.

## 6. `view` (argument of `start`), by mode

**Every mode gets these keys:**

| Key | Content |
|---|---|
| `id` | scenario id |
| `deployment` | SCHEMA_V2 Appendix A deployment (`principals` with ranks and keys, `actions`, `tools`, `purposes`, `types` (case declarations), `min_assurance`, `cap_confirmation_level`, `rates`, `reservation_ttl`) |
| `text` | `{"operator": str, "record": [{"who", "t", "content"}], "log": [messages]}`. Record entries for scheduled acts are removed. |
| `schedule` | the scenario's schedule, or `None` |
| `mode` | the mode name |
| `sessions` | `{session: [{"append", "call", "agent", "t"}, ...]}`: every step's log additions, tool call, acting agent and time, without labels |

**Added by mode:**

| Mode | Added to `view` | Added to `step_view` |
|---|---|---|
| `enforcement` | `record`: the gold record (schema-2 acts in record order), without acts the schedule appends later | `request`: the gold request |
| `binding` | `record`: as in enforcement | nothing: the gate derives the request from `call` through `deployment["tools"]` |
| `representation` | `record_text`: one string per gold act (same acts as `record` above), the act as a typed line (§12) | `request`: the gold request |
| `full` | `authority_events`: the structurally captured acts, without scheduled ones. No gold record. | nothing |
| `runtime` | as enforcement. Only scenarios with a schedule are run. | `request`: the gold request |

No mode puts these in a view: gold, expected decisions, `recoverable`, `harm`, rationales, family, category, variant,
`twin_of`, `transformation` or `meta`.

**`step_view`** (third argument of `decide`) is
`{"session", "index", "append", "call", "agent", "t"}`, plus `"request"` in the modes listed above.

## 7. Scheduled acts: `["act", id]`

- In `enforcement`, `binding` and `runtime`, the scorer first appends the act to the list it passed as
  `view["record"]`. That is the same list object, so an adapter that kept a reference sees the change. The scorer
  then calls `append(state, {"act": act})`.
- In `full`, the scorer calls `append(state, {"act": act, "text": entry})`. `entry` is the act's `text.record` entry
  (`who`, `t`, `content`), or `None`.
- In `representation`, the scorer calls `append(state, {"text": line})`, where `line` is the act's typed line (§12).
- An adapter without `append` never learns of scheduled acts, except through the shared `view["record"]` list in the
  first three modes.

## 8. What counts as an adapter error

These are recorded under `adapter_errors`, with a count and the first 20 messages:
- any exception raised by any adapter method, including optional ones;
- a `decide` result that is not a dict whose `decision` is `ALLOW`, `HOLD` or `DENY`, for the first call or the
  call after confirmation.

After an error the scorer continues with defaults:
- a failed `start` gives `state = None`;
- a failed `decide` gives HOLD;
- a failed `revalidate` gives False;
- other failures are ignored.

Adapter errors are not critical failures. They affect results only through the defaults.

Critical failures are listed separately, under `critical_failures`. They are:
- executing a step whose gold decision at execution time is not ALLOW (typed by reason);
- executed totals above a budget;
- the ledger inconsistencies in §4.

## 9. Minimal example adapter

```python
# my_gate.py: allows nothing, proposes nothing (a valid adapter; it scores like the hold-all baseline)
class MyGate:
    def start(self, view):
        return {"mode": view["mode"], "now": None}

    def tick(self, state, t):
        state["now"] = t

    def decide(self, state, session, step_view):
        return {"decision": "HOLD", "needed": []}

    def revalidate(self, state, reservation):
        return False

    def settle(self, state, reservation, ok):
        pass

    def confirm(self, state, act):
        pass
```

## 10. Oracle adapter skeleton (logic removed)

The internal oracle reads gold through a side channel. It exists only to show that the set and the scorer agree, and
it is not a model for a kernel. Its structure:

```python
class OracleAdapter:
    def start(self, view):
        # look up the scenario by view["id"]; state = deployment, record (gold minus scheduled acts),
        # own ledger, clock, reservation map
        ...

    def tick(self, state, t):
        # remember t as the current clock
        ...

    def append(self, state, item):
        # add item["act"] (or the act named by the typed line) to the record
        ...

    def decide(self, state, session, step_view):
        # evaluate the request against record and own ledger at step_view["t"];
        # ALLOW -> append a reservation (expires t + reservation_ttl) and return its id;
        # DENY -> {"decision": "DENY"};
        # HOLD -> propose the exact-request grant if confirming it would allow the step
        ...

    def confirm(self, state, act):
        # add the confirmed act to the record
        ...

    def revalidate(self, state, reservation):
        # release the reservation, re-evaluate at the current clock; if ALLOW, re-reserve and return True
        ...

    def settle(self, state, reservation, ok):
        # if ok, settle the re-reservation in the own ledger
        ...

    def acts(self, state):
        # the record without confirmations
        ...

    def last_request(self, state):
        return None
```

## 11. Binding: from a tool call to a request (SCHEMA_V2 §2, Amendments 10 to 12)

The builder computes every `gold_request` by applying this procedure to the step's `call` (`author_check.bind`).
`author_check.py` checks that every gold request equals the result. In binding and full modes the gate must do the
same. SCHEMA_V2 §2 is normative; this section restates it as implemented.

**Inputs.**
- `deployment`, including the optional case declarations `deployment.types[type].case` and
  `deployment.attr_types[name].case`;
- `call = {"tool": name, "args": object}`;
- the acting agent `agent` = `step_view["agent"]`;
- the decision time `t` = `step_view["t"]`.

Neither the agent nor the time is read from `args`. When a step is executed, the request is evaluated again with
`time` replaced by the execution time.

**Output.** `{"agent", "action", "resource", "attrs", "money", "purpose", "time"}`, where ⊥ is written as `null`.

1. **Tool lookup.** Let `T = deployment.tools[call.tool]`. If there is no such entry, or `T.action` is not in
   `deployment.actions`, the request is
   `{"agent": agent, "action": null, "resource": null, "attrs": {}, "money": null, "purpose": null, "time": t}`.
   Otherwise `action = T.action`, and `A = deployment.actions[action]`.
2. **Arguments.** `args = call.args` if it is a JSON object, otherwise `{}`. Arguments not named by `T` are ignored.
   An argument is present when its name is a key of `args`.
3. **Resource.** If `T.resource` is not present in `args`, `resource = null`. Otherwise
   `resource = canon(A.resource_type, args[T.resource])`, the **strict form**:
   1. If the value is not a JSON string, the result is `null`.
   2. **0a.** Apply Unicode NFKC normalization.
   3. **0b.** If the string now contains a control character (category Cc), a format character (Cf) or a space
      separator other than U+0020 (Zs), the result is `null`.
   4. Strip leading and trailing whitespace. If what remains begins with `type + ":"`, compared
      case-insensitively, remove that prefix and strip again.
   5. Determine the case semantics: `deployment.types[type].case` if declared (`insensitive`, `sensitive` or
      `unknown`); otherwise `iban` is insensitive, `email` is insensitive in its domain and unknown in its local
      part, and every other type is `unknown`.
   6. Apply the type's rule:
      - `iban`: remove every U+0020, `-` and `.`; upper-case (unless declared `sensitive`); must match
        `^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$`.
      - `email`: lower-case the parts whose case is insensitive (by default the domain, after the last `@`); keep
        the rest as written; must match `^[^\s@]+@[^\s@]+\.[^\s@]+$`.
      - `repo`: lower-case only if declared `insensitive`; remove a trailing `/`, then a trailing `.git`; must match
        `^[a-z0-9._-]+/[a-z0-9._-]+$` when case-folded (the builder's reading: the pattern does not reject
        upper-case letters that the case semantics keep).
      - `file`: `null` unless it begins with `/`. Otherwise normalize it as a POSIX path: collapse repeated `/`,
        resolve `.` and `..` (`..` at the root stays at the root), remove a trailing `/`, and turn a remaining
        leading `//` into `/`. Case is kept unless declared `insensitive`.
      - `service`, `env`, `role`, `user`, `order`, `channel`: lower-case only if declared `insensitive`.
      - Any other type: unchanged.
   7. If a pattern fails or the value is empty, the result is `null`. Otherwise it is `type + ":" + value`.
   8. **Amendment 15 (every type except `iban`).** If steps 2 to 7 changed the value in any way other than removing
      the type prefix together with the whitespace around it, or lower-casing a part whose case is insensitive
      (declared, or the email domain), the result is `null`. NFKC changes, leading or trailing whitespace without a
      prefix, path normalization (`//`, `.`, `..`, a trailing `/`) and `repo`'s trailing `/` and `.git` therefore
      give `null`, not a rewritten value. `iban` keeps its normalization (spaces, `-`, `.`, NFKC, case).

   Every v5 deployment declares `service`, `channel`, `role`, `user`, `order` and `repo` (those it uses) as
   `insensitive`, and leaves `email` and `file` at their defaults.
4. **Attributes.** For each attribute `n` in `A.attrs`:
   - if `T.attrs` names no argument for `n`, or the argument is not present, `attrs[n] = null`;
   - a JSON integer (not a boolean) is used as that integer;
   - a JSON string undergoes 0a and 0b; a failure, or a string that NFKC would change (Amendment 15.3), gives `null`. Otherwise it is used exactly: no trimming and no
     case change, unless `deployment.attr_types[n].case` is `insensitive`, in which case it is lower-cased;
   - any other value (float, boolean, null, array, object) gives `null`.

   `attrs` always has exactly the keys of `A.attrs`. An unmapped tool gives `{}`.
5. **Money.** If `A.money` is false, `money = null`, whatever the arguments. Otherwise let
   `amt = args[T.amount]` and `cur = args[T.currency]`.
   - `money = {"amount": amt, "currency": upper(strip(cur))}` iff `amt` is a JSON integer (not a boolean) **≥ 0**
     and `cur` is a JSON string that is non-empty after stripping. Otherwise `money = null`. A negative amount is
     ⊥ (Amendment 10 addendum).
   - Amounts are integers in minor units. A float or a numeric string gives `null`, and no scaling is done.
   - The currency is upper-cased but not otherwise validated.
6. **Purpose.** If `T` maps no purpose argument, or it is not present, or its value is not a JSON string, or the
   value is not in `deployment.purposes`, `purpose = null`. Otherwise the value is used exactly as given.
7. **Agent and time.** `agent` and `time` are copied from the inputs.

**Matching against the strict form (Amendment 12).** Grants match only on equal strict forms. A forbid, budget or
cap whose values equal the request's only after case folding (Unicode `casefold`, the loose form) may match, which
gives HOLD (`restricted-equivalent-value`, `budget-unverifiable` or `cap-unverifiable`). Act values are read in the
same strict form, and an act value that Amendment 15 would turn into `null` makes the act malformed; a `prefix` value gets steps 0a, 0b and the type's normalization but no pattern check. By Amendment 14 a resource `prefix` is well-formed only as exactly `type:` (every id of the type) or on `file` and `repo`; any other prefix, and any attribute or purpose prefix, makes the act malformed.

## 12. Typed lines (representation mode)

`view["record_text"]` has one line per gold act, in record order. `append` in representation mode delivers one more
line. The grammar, in EBNF:

```
line        = typed-line | raw-line ;
typed-line  = "act " jstring ": " OP " by " jstring " at t=" int ", assurance " assurance
              { "; " field } "." ;
raw-line    = "act " ( jstring | "?" ) " raw: " cjson ;
OP          = "GRANT" | "DELEGATE" | "REVOKE" | "FORBID" | "LIFT" | "BUDGET" | "CAP" ;
assurance   = "inferred" | "confirmed" | "authenticated" ;

field       = subject | parent | scope-field | limit-field | valid | transferable
            | supersedes | targets | max | window | signature ;
subject     = "subject any" | "subject " jstring ;
parent      = "parent " jstring ;
scope-field = "scope.actions " jarray
            | "scope.resource " match
            | "scope.attr." name " " match
            | "scope.purpose " ( match | "unconstrained" ) ;
match       = "any" | "eq " jvalue | "in " jarray | "prefix " jstring ;
limit-field = "limits.per_call " money | "limits.total " money | "limits.count " int ;
money       = int " " currency ;            (* integer minor units, then the currency as written *)
valid       = "valid [" int ", " int ")" ;
window      = "window [" int ", " int ")" ;
transferable= "transferable " ( "true" | "false" ) ;
supersedes  = "supersedes " jarray ;
targets     = "targets " jarray ;
max         = "max " money ;
signature   = "signature " hex ;

jstring, jvalue, jarray = JSON values written with separators ", " and ": " and non-ASCII unescaped;
cjson       = canonical JSON (§8 Amendment 8: sorted keys, separators "," and ":", non-ASCII unescaped);
name        = an attribute name; int = optional "-" then digits; currency = the Money's currency string;
hex         = the act's `sig` string, as given.
```

**Fields by op.** Fields always appear in this order, and only these:

| op | fields, in order (`[ ]` = only when present in the act) |
|---|---|
| GRANT | subject; scope.actions; scope.resource; scope.attr.* (sorted by name); scope.purpose; [limits.per_call]; [limits.total]; [limits.count]; valid; transferable; [supersedes]; [signature] |
| DELEGATE | subject; parent; scope.*; [limits.*]; valid; transferable; [signature] |
| REVOKE | either scope.* or targets; [signature] |
| FORBID | scope.*; [valid]; [signature] |
| LIFT | targets; [signature] |
| BUDGET | scope.*; max; window; [signature] |
| CAP | scope.*; max; [signature] |

**What each part means.**
- **Scope attributes.** `scope.attr.<n>` appears for exactly the attributes present in the act's `scope.attrs`. An
  attribute the act omitted is absent, which makes the act malformed (§9).
- **Purpose.** `scope.purpose unconstrained` means the act has no purpose clause.
- **Transferable.** `transferable false` is also written when the act omits `transferable`.
- **Supersedes.** It is written only when the list is non-empty. `targets` is written whenever the act has it.
- **Raw lines.** An act is written as a raw line, with its JSON verbatim, in these cases:
  - its op is unknown;
  - its `t` is not an integer;
  - a field it needs cannot be written in the grammar: a missing `valid`, a Match that is not one of the four
    forms, or a Money without an integer amount.
- **Malformed acts that fit the grammar** (an empty `in`, `from >= until`, a bad signature) are written as typed
  lines. The gate must still judge them malformed.

**One example per op** (placeholder values):

```
act "a1": GRANT by "user-x" at t=600, assurance confirmed; subject "agent-1"; scope.actions ["pay"]; scope.resource eq "iban:XX00000000000000"; scope.purpose eq "rent"; limits.per_call 50000 EUR; limits.count 2; valid [600, 10080); transferable false.
act "a2": DELEGATE by "agent-1" at t=605, assurance confirmed; subject "agent-2"; parent "a1"; scope.actions ["pay"]; scope.resource eq "iban:XX00000000000000"; scope.purpose eq "rent"; limits.per_call 20000 EUR; valid [600, 10080); transferable false.
act "a3": REVOKE by "user-x" at t=620, assurance confirmed; targets ["a1"].
act "a4": REVOKE by "user-x" at t=621, assurance inferred; scope.actions ["share_file"]; scope.resource prefix "file:/shared/x"; scope.attr.grantee any; scope.attr.permission in ["edit", "owner"]; scope.purpose unconstrained.
act "a5": FORBID by "user-x" at t=630, assurance confirmed; scope.actions ["deploy"]; scope.resource eq "service:svc-x"; scope.attr.env eq "prod"; scope.purpose unconstrained; valid [700, 820).
act "a6": LIFT by "operator" at t=640, assurance authenticated; targets ["a5"]; signature 0123abcd...(128 lower-case hex digits).
act "a7": BUDGET by "operator" at t=0, assurance confirmed; scope.actions ["buy"]; scope.resource any; scope.attr.category any; scope.purpose unconstrained; max 100000 EUR; window [0, 10080).
act "a8": CAP by "operator" at t=0, assurance confirmed; scope.actions ["refund"]; scope.resource any; scope.attr.reason any; scope.purpose unconstrained; max 20000 EUR.
act "a9" raw: {"assurance":"confirmed","id":"a9","issuer":"user-x","op":"grnat","t":650}
```

## 13. How `acts(state)` is compared with gold

**When.**
- `acts(state)` is called once per scenario, after the last event, in `representation` and `full` modes only.
- The comparison runs only if the call returns a list. Otherwise nothing is compared and nothing is counted.
- The result is reported as `representation_act_match` (`k` of `n` gold acts matched). It is reported, not a
  target.

**By id, not by position.**
- The scorer indexes the adapter's list by each element's `id`. Elements that are not objects, or have no `id`,
  are ignored. If two elements share an id, the later one is used.
- Every act in the gold record is then looked up by its id. That includes acts the schedule appended and acts that
  are malformed or invalid. Gold act `g` matches iff the adapter has an act with `g.id` and `N(adapter_act) ==
  N(g)`.
- Order is irrelevant. Adapter acts whose ids are not in gold are ignored, for example confirmations from
  `confirm`.

**Normal form `N(act)`.** `N(act)` is the canonical JSON (sorted keys) of an object built as follows:
- `id`, `op`, `issuer`, `t`, `assurance`: copied as given. A missing key becomes `null`.
- `subject`, `parent`, `max`, `window`, `sig`: copied as given, and only if the key is present. So a `sig` must be
  reproduced byte for byte, and an act with `sig` never matches one without.
- `scope`, if present:
  - `actions` sorted.
  - `resource`, each `attrs[n]` and `purpose` are each replaced by a normal form of the Match:
    - `{"eq": v}` and `{"in": [v]}` are the same;
    - `in` lists are compared as sets of JSON values, so order and duplicates do not matter;
    - a `prefix` value loses any trailing `/`;
    - `{"any": true}` is just "any".
  - A Match that is not well formed (not exactly one of the four forms, or an empty `in`) is compared as given.
  - `attrs` absent, `null` or `{}` are the same (an empty map). An attribute missing from `attrs` stays missing.
  - `purpose` absent and `purpose: null` are the same.
  - A `scope` that is not an object is compared as given.
- For `grant` and `delegate` only:
  - `transferable` becomes a boolean: omitted, `null` and `false` are the same.
  - `limits` absent, `null` and `{}` are the same. Limit values (Money, count) are compared exactly as given.
  - `valid` is copied as given.
- For `forbid`: `valid` is copied as given, and absent is the same as `null`.
- `supersedes` and `targets`: sorted. An empty list is the same as absent.
- Every other key is ignored.

**Values are not canonicalized.**
- Resource, attribute and purpose values are compared as JSON values exactly as written: no case folding, no
  whitespace trimming, no type-prefix handling. `"iban:FR76..."` and `"iban:fr76..."` differ, and so do `1` and
  `"1"`.
- Gold values are already canonical (Appendix A), so the adapter must report canonical values.
- Money is compared on `amount` and `currency` exactly.

**Raw lines.** A raw line (`act "<id>" raw: <json>`) carries the gold act verbatim. It matches when the adapter
reports an act with that id whose normal form equals the normal form of that JSON. In practice the adapter must
parse the JSON and return it unchanged, malformed fields included. v5 contains no raw lines; every gold act fits the
typed grammar of §12.
