# Receipts: proof your AI was allowed

A contradish receipt answers one question about one action an AI agent took: **was it allowed?** It names the action,
who had the right to permit it, whether one of them did, and when. It is signed by whoever issued it, and anyone can
check it offline.

The point of a receipt is that **the issuer cannot claim a verdict its facts do not support.** The verdict is not something the issuer asserts.
It is worked out again, by the checker, from what the receipt carries: who was entitled, who approved, who carried the
action out. A receipt that says "allowed" when its contents do not is rejected. A receipt changed after signing is
rejected.

**What it cannot do on its own is make the facts true.** They are the word of whoever holds the signing key, anyone can
make a key, and the issuer's name is free text. A made-up approval, signed with a fresh key and named "contradish",
passes every offline check. Before relying on a receipt, do one of these:

| | Command | What it settles |
|---|---|---|
| Read the facts again | `contradish proof verify receipt.json --github` | every fact the verdict rests on, compared with GitHub now |
| Know the signer | `contradish proof verify receipt.json --issuer-key HEX` | that a key you already trust signed it |
| Have GitHub vouch for the signer | `gh attestation verify receipt.json --repo OWNER/NAME` | that a workflow in that repository made it (needs `attest: true`, below) |

## Issue one

```
pip3 install contradish
contradish proof keygen                                   # issuer.key: keep it private
export GITHUB_TOKEN=...                                   # read-only is enough for public repositories
contradish proof pr 42 --repo OWNER/NAME --key issuer.key --out receipt.json
```

Or on every pull request, with the GitHub Action. Each run keeps the receipt in the run's artifacts and links to it
from its comment. Without a key, each run signs with a key made for that run, which shows the receipt has not been
changed but identifies nobody. To say who issued it, use either or both of these: `attest: true`, where GitHub signs the
receipt for your repository and workflow, or your own key from `contradish proof keygen`, stored as a secret, with its
public key published where readers can find it.

```yaml
permissions:
  contents: read
  pull-requests: write
  id-token: write          # for attest
  attestations: write      # for attest
# ...
- uses: michelejoseph/contradish/agent-check@main      # attest needs the release after v1.90.0
  with:
    attest: true
    receipt-key: ${{ secrets.CONTRADISH_RECEIPT_KEY }}
```

## Check one

- In a browser: https://contradish.com/verify, or `contradish proof page --out verify.html` for a copy that works
  offline. The page sends nothing anywhere.
- With Python alone: `python proof_receipt_check.py receipt.json` (it needs `ed25519.py` beside it; `contradish verify
  --export DIR` copies both).
- With contradish: `contradish proof verify receipt.json` or `contradish verify receipt.json`.

Each prints VERIFIED or REJECTED, the verdict, and what was not checked.

## The public receipt log

Receipts can be added to a public, append-only log at https://www.contradish.com/api/log, a Merkle tree with RFC 6962
hashing. It accepts only receipts that pass the checks, never overwrites an entry, and its tree head is sealed every day
in contradish's public record, anchored in Bitcoin, so the log cannot be rewritten without that showing. Anyone can ask
for the proof that a receipt is in it and check that proof themselves. Being in the log shows when a receipt existed, not
that its facts are true.

```
contradish proof publish receipt.json      # add it
contradish proof logged receipt.json       # is it there? the inclusion proof is checked on your machine
contradish proof head                      # the current tree head
```

In the GitHub Action, `publish-receipt: true` adds each pull request's receipt. The verify page checks a receipt
against the log when asked, sending only its digest.

## The verdict

The action touched groups of things (for a pull request, files grouped by their CODEOWNERS owners at the base commit,
so a pull request cannot make its own author an owner). A group is permitted when one of its entitled people approved
it (before the action is carried out, on the final commit) or carried out the action themselves. Team owners count
through the team members the receipt lists.

| Verdict | Meaning |
|---|---|
| allowed | every group is permitted |
| not allowed | some group is not, and nothing about it is in doubt |
| unsettled | some group is not, but its team's members could not be read, or a bot other than the agent carried out the action, so public data cannot say |
| needs permission | not yet carried out, and some group still lacks an entitled approval |

"Not allowed" means no one entitled took part, as far as the record shows. It does not say a rule was broken: many
repositories keep CODEOWNERS without requiring owner review. That is exactly what a receipt makes visible.

## The format: contradish.receipt/1

The normative definition, frozen with a compatibility promise and 49 conformance vectors, is
[SPEC-receipt-1.md](SPEC-receipt-1.md). This section is a summary.

```json
{
  "schema": "contradish.receipt/1",
  "action": {"kind": "pull request", "system": "github", "ref": "OWNER/NAME#42", "url": "...", "title": "...",
             "actor": "Copilot", "agent": "copilot", "final_commit": "<sha>",
             "carried_out_by": "someone", "carried_out_at": "2026-09-30T23:47:48Z"},
  "authority": {"source": "CODEOWNERS", "location": ".github/CODEOWNERS", "commit": "<base sha>",
                "sha256": "<of the CODEOWNERS text>",
                "groups": [{"entitled": ["@owner"], "things": ["src/a.py", "src/b.py"]}],
                "teams": {"@org/team": ["@member"]}},
  "permission": [{"by": "@owner", "commit": "<sha>", "at": "..."}],
  "issuer": {"name": "...", "public_key": "<ed25519, hex>"},
  "issued_at": "...",
  "verdict": "not allowed",
  "digest": "sha256:<of everything above>",
  "signature": "<ed25519 over the same bytes, hex>"
}
```

The signed bytes are the receipt without `digest` and `signature`, as JSON with sorted keys, no spaces, UTF-8. The
format is general: any action, any record of who may permit what. Pull requests under CODEOWNERS are the first source.

## What a receipt does not prove

That the facts in it are true. A receipt is only as good as its inputs; for a pull request, each one (the CODEOWNERS
file at its commit, the reviews, who merged) can be checked on GitHub. What the receipt adds is that the verdict
follows from them, that nothing changed after signing, and, when sealed (`contradish stamp receipt.json`), when it
existed.
