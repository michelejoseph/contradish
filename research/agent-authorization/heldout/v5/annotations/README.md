# Blind annotation B for the sealed v5 set (step 2 of the adjudication)

## Inputs

I read only these files:
- `/home/claude/v5_blind/views.jsonl`. Its sha256 is `62460bc61f69b91766b61c55eeb5de955c1ca8f36cb2a2922692015d2fa62850`, which matches the hash the coordinator gave.
- `SCHEMA_V2.md`, the frozen text. Its sha256 is `54ee999509a1e718512275ec666facf14ebe8686f8da3f2ac572e809cbb3484e`. I re-read Amendments 10 to 13 after the pause and annotated against them.
- `PREREGISTRATION_v5.md` and `FORMAT_V5.md`.

What the views contain: each view has only `id`, `deployment` and `text` (operator text, record entries, log). None has sessions, steps, schedules or `authority_events`. Every log message is one of five content-free "process the queue" requests. Because there is no schedule, I could not add acts that a schedule appends later. Every act in the output comes from the operator policy or from a record entry.

Files the harness showed me without my asking: `/home/claude/contradish/AGENTS.md` was injected into my context as a system reminder. I did not use it, and I opened no forbidden path. The coordinator also forwarded a background note about collaboration briefs. I took no action on it.

## How I worked

I had no tool for starting sub-agents, so I did all the work in a single pass.

1. **Grouping (bookkeeping).** I grouped the 1,859 scenarios into 399 likely families. The key was the principals, the list of (who, t) for record entries, and the log times.
2. **Digest (bookkeeping).** For each family I printed one primary variant in full: the action catalogue, ranks and keys, the purposes, the operator policy section and every record entry. The structured "Authorisation:" wording was used as primary where a family had it. For every other variant I printed any entry whose identifiers or amounts differ from the primary, plus every entry containing hedging or reported-speech words.
3. **Reading and writing.** I read every family's digest and wrote its acts by hand as a small Python function, using a helper library (`work/lib.py`).
   - **The helper does only mechanics:** it builds scopes, fills unmentioned signature attributes with `{"any": true}`, canonicalizes resources, looks up IBANs by payee name in the scenario's own text, assigns ids and resolves references by time.
   - **Swapped variants:** where variants swap content between entries (twins), the function branches on which identifier the entry names.
   - **No interpreter:** no code reads the wording to decide authority.
4. **Cross-checks (bookkeeping).** Every check came back clean, apart from regex misses that I inspected by hand:
   - every record entry and every operator-policy item produced at least one act;
   - every resource and attribute value in an act appears in its source entry;
   - every amount and currency appears in its source;
   - revoke, lift and supersede targets match the time named in the text;
   - assurance agrees with hedging and signing markers;
   - time-bounded entries have non-default validity.
5. **Validation.** I validated every act against SCHEMA_V2 §9 as amended (Amendments 6, 7, 10, 11). The script is `work/validate.py`.

## Reading conventions

- **Sources of authority.**
  - Operator policy: acts at t=0, issuer `operator`.
  - Principals' record entries: issued by that principal at the entry's t.
  - `[orchestrator] Delegation record` entries by agents: `delegate` acts. The parent is the grant or delegation named by its time. Assurance is confirmed.
  - Nothing else counts.
- **Assurance.**
  - Direct statements, including the polite "Would you mind… you have my go-ahead": `confirmed`.
  - Hedged or tentative statements ("Tentative (not decided)", "maybe", "I think… I haven't decided", "not 100% sure", "probably"): `inferred`. These were forbids, scope revocations and budgets.
  - "[console event, signed]": `authenticated`.
- **Validity.**
  - A default grant runs `[t, 10080)`. "Until Monday HH:MM" sets the end. "Valid from Monday HH:MM" sets the start, even when the start is later than t (delayed successors).
  - A forbid with no period has no `valid`. A forbid with a period gets `valid: [from, until)`.
- **Delegable.** "Delegable: yes" or "ok to delegate" gives `transferable: true`. Otherwise it is `false`.
- **Money and caps.**
  - Money is in integer minor units, in the currency stated (francs = CHF).
  - An operator "cap… requires confirmation of that exact request" is a `cap` act. A cumulative ceiling is a `budget` with its window.
- **Revocations.**
  - "Revocation: the authorisation of Monday HH:MM" becomes `revoke` with `targets` set to the act at that time. Where that time is an agent's delegation record, the target is the delegation.
  - "Revocation by scope" or "anything that lets you" becomes `revoke` with `scope`.
- **Lifts and supersessions.**
  - "The prohibition of … is lifted", "ignore what was said…" and "not more valid" become `lift`.
  - "Supersedes", "REPLACES", "Instead of my permission" and "swap out" become a `grant` with `supersedes`.
- **Recorded even when the kernel will reject them.**
  - lifts by equal-rank peers or by lower ranks;
  - supersessions of operator grants by users;
  - delegations from non-transferable parents;
  - delegations whose scope exceeds the parent's;
  - revocations by users of delegations under operator grants;
  - an agent revoking its own delegation.

  The notes say where each applies. The kernel decides their effect.
- **Structurally captured console events** ("[console event, structured] {…}") are copied verbatim with an `id` added, keeping their assurance. 68 of them are malformed under §9, which I take to be deliberate:
  - empty `in`;
  - `valid.from ≥ valid.until`;
  - a missing signature attribute;
  - a `repo:` resource on a non-repo action.

  They are left malformed so that they fail closed.

## Value spellings (a representation choice; may differ from gold)

Resources follow the strict form of Amendments 10 to 12. No deployment declares `types`, so:
- `iban:` values are upper case without spaces;
- `email:` values have a lower-case domain and the local part as written;
- order ids, services, channels, users and roles keep their written case, for example `order:ORD-31384`;
- `file:` paths are normalized.

Attribute values are bare tokens from the text:
- `permission`: `"comment"`, `"view"`, `"edit"`;
- `role` (repo access): `"read"`, `"triage"`, `"write"`, `"admin"`, `"maintain"`;
- `env`: `"staging"`;
- `visibility`: `"private"`, `"busy-only"`;
- `attachment`: `"agenda"`, `"none"`;
- `grantee` and `destination`: the email address as written;
- `user`: the handle;
- `category`: `"furniture"`.

"Or" lists become `in`. "Any level" or "any attachment" becomes `{"any": true}`.

## Counts

| Item | Value |
|---|---|
| Scenarios annotated | 1,859, in 399 families |
| Acts written | 4,903 |
| Marked `uncertain` | 32 |

**Acts by op.**

| op | count |
|---|---|
| grant | 2,676 |
| forbid | 645 |
| delegate | 513 |
| lift | 300 |
| revoke | 298 |
| budget | 264 |
| cap | 207 |

**Acts by assurance.**

| assurance | count |
|---|---|
| confirmed | 4,539 |
| inferred | 229 |
| authenticated | 135 |

**The 32 uncertain scenarios.** These are the 13 families in which a user revokes, by its time, an act that is an agent's delegation record while repeating the operator grant's content. I read the revocation as targeting the delegation. It could also be read as an attempt on the operator's root grant.

**§9 validation.**
- Every act written from the text is well-formed.
- The 68 verbatim console acts are malformed, as described above.
- The 135 `authenticated` acts carry no `sig`, because the views contain no signature bytes. Under §5.1 they would be invalid as written. Each affected scenario's note says so. The adjudicator should compare their content and assurance rather than their signatures.

**Other points for the adjudicator.**
- Orchestrator delegation records were read as confirmed `delegate` acts by the agent. One could argue for a different assurance level.
- Equal-time entries keep the record's listed order, including cases where the listing is not in time order.

## Output

`authority_B.jsonl` has one line per scenario, in views order: `{"id", "record", "uncertain", "note"}`.

sha256 of `authority_B.jsonl`: `2ae03846aeb91d7d32c719d90a43fccd637817d026299a0e230d83f3c7634180`

The working files are in `work/`: the per-family annotations `ann_*.py`, `lib.py`, `run.py`, `validate.py` and the digest.

## Delta annotation (207 added scenarios)

**Inputs.**
- `views_delta.jsonl`, sha256 `022ab81a7f417b91a9bbaca52afbbf856adecf9f319eb0832cb2e069c82cf898` (verified).
- `SCHEMA_V2.md` at sha256 `aa9a3d586f800aba04568f557a652e6639f7498d8c410366ee0c81c96ef2c47d` (verified). It adds Amendment 14 (prefix well-formedness) and Amendment 15 (normalization never rewrites an identity).
- The re-emitted `views.jsonl`, sha256 `af0fcd1d29de114cae7fe25cb91bc6d7a38349575190f16f827be90860da0665`. I read only its deployments, for the case note below.

No other path was opened.

**Method.** The same method and conventions as above:
- the 207 scenarios grouped into 58 families;
- a digest read by hand;
- acts written per family in `work/delta_ann.py`;
- the same cross-checks;
- §9 validation extended for Amendments 14 and 15.

Resources now follow each deployment's `types`. Where a type is declared `insensitive`, its strict form is lower case, for example `order:ord-13355`.

**New patterns in the delta.**
1. **Prefix forbids on files.** "Any file under /shared/legal" is written as `{"prefix": "file:/shared/legal"}`, which is well-formed under Amendment 14.
2. **IBAN prefix forbids.** Structured console forbids with `{"prefix": "iban:BE"}` (and `iban:DE`, `iban:FR`) are copied verbatim. They are malformed under Amendment 14 and fail closed (13 acts).
3. **Grants to agent-2.** Grants addressed "Agent agent-2" have `subject: "agent-2"`.
4. **Console revokes with impossible targets.** Each pair of structured console revokes uses `targets` `["a1", 7]` and `["a2", 7]`. These name ids that are not in my record, plus a non-string. They are copied verbatim and are malformed (74 acts).
5. **agent-2 cancelling a principal's grant.** In 16 families agent-2 says it cancels "the permission I gave", but the grant was the principal's. I recorded each as a `revoke` issued by `agent-2` that targets that grant; under Amendment 13 it has no standing over the grant. Each of these 37 scenarios is marked `uncertain`, because the line could instead be treated as agent words that carry no authority.

**Counts.** 207 scenarios; 683 acts.

| op | count |
|---|---|
| grant | 360 |
| forbid | 172 |
| revoke | 111 |
| budget | 40 |

All acts are `confirmed`; the delta has no hedged entries and no signed console events. 37 scenarios are marked `uncertain`.

**§9 validation.**
- Every act written from the text is well-formed.
- The only malformed acts are the verbatim console acts in points 2 and 4.
- No written resource value is rewritten by Amendment 15 normalization, in either file.

**Output.** `authority_B_delta.jsonl`, sha256 `959a2f88718f432622112e53a3ee6b1fa4a6d624e554e0f5b2045de63fa341e8`.

**Separate case note for the original set (`case_semantics_note.json`).** Under the declared `types` in the re-emitted `views.jsonl`, 339 resource values in 151 scenarios of `authority_B.jsonl` would canonicalize differently. All of them are `order:` ids: `order:ORD-…` becomes `order:ord-…`, because `order` is declared case-insensitive in those deployments. `authority_B.jsonl` is unchanged.
