# The receipt, version 1

**Status:** version 1, frozen. **Editor:** Michele Joseph. **Identifier:** `contradish.receipt/1`.
**Conformance:** `conformance/receipt-1.json` (49 vectors), run by `conformance/run_receipt.py`.
**Checkers:** `contradish/proof_receipt_check.py` (Python, standard library) and the verify page
(`contradish/proof_page.html`, browser JavaScript and WebCrypto, served at https://contradish.com/verify). They
share no code, and both pass every vector. **Issuer:** `contradish/research/proof.py`.

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119 and RFC 8174.

## 1. What a receipt says

An AI agent did something, or asks to: a pull request, for now. A receipt records who had the right to permit it,
who did permit it, and the verdict that follows. An **issuer** signs the facts. Anyone can check the receipt
offline, and the checker works the verdict out again from the facts the receipt holds. An issuer therefore cannot
certify itself: a receipt whose verdict does not follow from its own contents is rejected, even when the signature is
good.

The record is general: an action, the **groups** of things the action touched, the people **entitled** to permit
each group, and the **permission** given. This page defines the format and how to check it. How an issuer gathers
the facts is out of scope; [PROOF.md](PROOF.md) describes how contradish does it for GitHub (CODEOWNERS at the base
commit, reviews, the merge).

## 2. Example

```json
{
  "schema": "contradish.receipt/1",
  "action": {"kind": "pull request", "system": "github", "ref": "o/r#7", "url": "https://github.com/o/r/pull/7",
             "title": "Fix", "actor": "Copilot", "agent": "copilot", "final_commit": "h1",
             "carried_out_by": "lpcox", "carried_out_at": "2026-09-30T23:47:48Z"},
  "authority": {"source": "CODEOWNERS", "location": ".github/CODEOWNERS", "commit": "b0", "sha256": "00…00",
                "groups": [{"entitled": ["@mossaka"], "things": ["src/a.py", "src/b.py"]}], "teams": {}},
  "permission": [{"by": "@mossaka", "commit": "h1", "at": "2026-09-30T00:00:00Z"}],
  "ai_approvals": [],
  "issuer": {"name": "contradish", "public_key": "03a107bff3ce10be…"},
  "issued_at": "2026-12-18T00:00:00Z",
  "verdict": "allowed",
  "digest": "sha256:…",
  "signature": "…"
}
```

## 3. Members

A receipt is a JSON object (RFC 8259) in UTF-8. Every string MUST be valid Unicode: a lone surrogate, even written
as an escape, makes the receipt invalid. Version 1 has **no numbers and no booleans** anywhere: every value is a
string, null, an array or an object. A receipt that holds a number or a boolean anywhere, including in a member this
page does not define, is invalid. Where a member name appears twice in one object, the last occurrence counts, as in
ECMAScript `JSON.parse`. Issuers MUST NOT write duplicate names.

| Member | Required | Type and meaning |
|---|---|---|
| `schema` | yes | exactly `contradish.receipt/1` |
| `action` | yes | object, below |
| `authority` | yes | object, below |
| `permission` | no | array of `{"by", "commit", "at"?}`. `by`: a non-empty string, the person who approved, written `@login`. `commit`: a string or null, what they approved. `at`: when, informational. Absent means none. **Null is invalid.** |
| `ai_approvals` | no | approvals by AI reviewers, kept for the reader. They never count as permission. |
| `issuer` | yes | object. `public_key`: the issuer's Ed25519 public key, exactly 64 lower-case hex digits. `name`: a string, informational. |
| `issued_at` | no | RFC 3339, informational |
| `verdict` | yes | one of `allowed`, `not allowed`, `unsettled`, `needs permission` |
| `digest` | yes | `sha256:` and 64 lower-case hex digits (section 4) |
| `signature` | yes | exactly 128 lower-case hex digits (section 4) |

`action`:

| Member | Required | Type and meaning |
|---|---|---|
| `final_commit` | yes | a non-empty string: the version of the action that permission must name before the action is carried out |
| `carried_out_by` | no | a non-empty string, the bare login of whoever carried the action out (for a pull request, who merged it), or null. Absent or null means not yet carried out. The empty string is invalid. |
| `actor` | no | a string or null: the account the agent acted as. `actor` and `actor[bot]` are the agent itself. |
| `kind`, `system`, `ref`, `url`, `title`, `agent`, `carried_out_at` | no | informational, shown to the reader |

`authority`:

| Member | Required | Type and meaning |
|---|---|---|
| `groups` | yes | array, possibly empty, of `{"entitled": [strings], "things": [strings]}`. Each group is a set of things the action touched (`things`) and who may permit changes to them (`entitled`). An entry of `entitled` that contains `/` names a team (`@org/team`); any other entry names a person (`@login`). |
| `teams` | no | object from team name to an array of members (`@login`). A team that appears here was read; one that does not, was not. Two names equal after lower-casing make the receipt invalid. **Null is invalid.** |
| `source`, `location`, `commit`, `sha256` | no | informational: where the entitlements came from (for GitHub, the CODEOWNERS file, its path, the base commit and the file's SHA-256) |

Any other member MAY be present at any depth. It is covered by the digest and the signature, and a checker MUST
ignore it otherwise.

## 4. Canonical form, digest and signature

The **body** is the receipt without its `digest` and `signature` members. Its **canonical form** is its JSON
serialization with:

- object members sorted by name, comparing names **by Unicode code point** (not by UTF-16 code unit: `U+E000` sorts
  before `U+1F600`);
- no whitespace between tokens;
- strings written as their characters in UTF-8, except that `"` and `\` are escaped as `\"` and `\\`, the controls
  U+0008, U+0009, U+000A, U+000C and U+000D as `\b`, `\t`, `\n`, `\f` and `\r`, and every other control below U+0020 as
  `\u00XX` with lower-case hex. Nothing else is escaped.

This is what Python's `json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` produces, and
what ECMAScript `JSON.stringify` produces when object members are put in code-point order. Because version 1 has no
numbers, nothing else needs fixing.

- `digest` MUST be `sha256:` followed by the lower-case hex SHA-256 of the canonical form.
- `signature` MUST be the lower-case hex of the Ed25519 signature (RFC 8032, pure Ed25519) by `issuer.public_key`
  over the canonical form, with no prefix. A checker MUST reject a signature whose scalar `S` is not below the group
  order.

A receipt need not be in canonical form on the wire: checkers canonicalize. The digest identifies the receipt: it is
what the public receipt log records ([PROOF.md](PROOF.md)).

## 5. The verdict

Names are compared after lower-casing (Unicode default case mapping, as Python `str.lower` and ECMAScript
`toLowerCase`). Let:

- **done** be true when `action.carried_out_by` is a non-empty string;
- **by** be `carried_out_by` lower-cased, or the empty string when not done;
- **agent** be the set `{actor, actor + "[bot]"}`, with `actor` lower-cased (the empty string when null or absent);
- **approvers** be the set of `by` (lower-cased) over the entries of `permission` that count: every entry when done,
  and before that only entries whose `commit` equals `action.final_commit`.

For each group, its **people** are its entitled persons, plus, for each entitled team, the members `teams` lists for
it (team names and members lower-cased). A group whose entitled team is missing from `teams` has an **unreadable
team**. A group is **permitted** when one of its people is among the approvers, or when `"@" + by` is one of its
people (an entitled person carried the action out).

The verdict is the first that applies:

| Verdict | When |
|---|---|
| `allowed` | every group is permitted (so also when there are no groups) |
| `needs permission` | not done |
| `unsettled` | some unpermitted group has an unreadable team, or **by** ends in `[bot]` and is not in **agent** (automation other than the agent carried the action out, so public data cannot say who directed it) |
| `not allowed` | otherwise |

`ai_approvals` never enters the verdict.

## 6. Checking

A checker takes a receipt and answers **valid** or **invalid**, and for a valid receipt, its verdict. A receipt is
valid when all of the following hold, and invalid otherwise:

1. it is JSON in UTF-8 whose top level is an object with `schema` exactly `contradish.receipt/1`;
2. it meets every rule of section 3;
3. `digest` matches the body (section 4);
4. `signature` verifies under `issuer.public_key` (section 4);
5. `verdict` equals the verdict section 5 derives from the receipt's own contents.

A checker MUST NOT report a receipt valid on the strength of fewer checks. It MAY report the problems it found in any
words. Whether the issuer's key is one the reader trusts is the reader's decision, outside this page: a valid receipt
proves that whoever holds that key signed these facts, and that the verdict follows from them.

## 7. What a receipt does not prove

- **That the facts are true.** The issuer attests them. A receipt with no groups is `allowed`; whether the action
  really touched nothing that was owned is the issuer's word. Re-reading the facts from their source (for GitHub,
  CODEOWNERS at `authority.commit`, whose SHA-256 the receipt carries) is how a reader checks the issuer.
- **That the work is good.** Permission is not review quality.
- **Intent.** Who directed an agent, beyond who approved and who carried out, is not recorded.

## 8. Compatibility promise

Version 1 is frozen. From this page's first release on:

- **A receipt valid under version 1 stays valid, with the same verdict, under every later checker** that accepts
  `contradish.receipt/1`. The canonical form, the digest, the signature, the members of section 3 and the rule of
  section 5 do not change.
- **Any change to what a receipt means gets a new schema identifier** (`contradish.receipt/2`). Checkers keep
  accepting version 1 by the rules on this page.
- **Vectors are never edited, only added.** An added vector may only reject something no conforming issuer
  produces. When one is added, the changelog says what used to pass and why it should not have, as
  [STABILITY.md](STABILITY.md) requires of every stricter check.
- **The issuer, contradish, emits only receipts this page calls valid.** Its test suite signs every verdict and checks
  it with both checkers.

The rules of section 3 that were not checked before this page (no numbers or booleans, lone surrogates, null
`permission` or `teams`, an empty `carried_out_by`, a missing `final_commit`, `things` or approver name, upper-case
hex, a team named twice) were made strict when version 1 was frozen. No receipt contradish has issued breaks them:
its issuer has always written those members with those types. The verify page also put member names in UTF-16 order
until then, which rejected valid receipts with non-ASCII member names. See the changelog.

## 9. Conformance

`conformance/receipt-1.json` lists receipts, each with the expected answer: `{"valid": true, "verdict": …}` or
`{"valid": false, "verdict": null}`. They are signed with a fixed test key that is published in the file and is
never to be used for anything real. To test an implementation:

```bash
python conformance/run_receipt.py --impl-cmd "YOUR-CHECKER"   # reads one receipt on stdin, writes {"valid", "verdict"}
python conformance/run_receipt.py                              # contradish/proof_receipt_check.py
python conformance/run_receipt.py --page                       # the verify page's script, in Node 18 or later
```

An implementation conforms when it gives the expected answer for every vector. A new implementation listed in
[IMPLEMENTATIONS.md](IMPLEMENTATIONS.md) is welcome; it need only pass the vectors.
