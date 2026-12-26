# Authority from other protocols

Two protocols already carry signed authorization for AI agents:
- **AP2** (the Agent Payments Protocol): signed mandates of a user's intent, a merchant's cart and a payment.
- **DRP** (the Delegation Receipt Protocol, IETF draft-nelson-agent-delegation-receipts): a user-signed receipt of allowed and denied actions before an agent acts.

They answer what a principal allowed an agent to do. contradish answers who has the right to change what the agent follows (docs/SPEC-standing-1.md), and enforces authority where actions happen (docs/EXECUTION.md). `contradish/research/interop.py` lets the first feed the second, so the protocols compose.

```
contradish interop demo
contradish interop drp RECEIPT.json --agent AGENT_KEY --bridge-key BRIDGE.key --out statements.json
```

## The bridge

contradish.authority/1 trusts anchors, so an imported authorization enters through a **bridge**: the party that verified the foreign signature, usually the executor's operator. For each authorized scope the bridge signs a root it owns and a grant to the agent. Both carry `x-provenance`:
- the protocol;
- the digest of the original object;
- the principal's key, for DRP;
- who verified it.

An executor that lists the bridge's key as an anchor accepts these statements; one that does not, does not.

Importing never widens anything:
- DRP denied actions are removed from the allowed ones.
- The time window becomes the grant's end.
- Amounts come only from the foreign object.

## DRP

- **Verified here.** A receipt is checked natively when its key is Ed25519 (`kty: OKP`):
  - the required fields are present and `boundaries` is non-empty;
  - `canonicalPayload` decodes to the canonical JSON (sorted keys, no whitespace) of the receipt's other fields;
  - `receiptId` is `rec_` plus the sha256 of that payload;
  - the signature verifies.

  A P-256 receipt needs a verifier passed in.
- **Mapping.** Each allowed `{operation, resource}` not also denied becomes the scope `OPERATION/RESOURCE`, ending at `timeWindow.notAfter`. DRP carries no amounts, so each grant allows amount 0 in currency `NONE`: non-monetary acts.
- **Read from draft -10.** The draft is a work in progress. This reading takes the signed body to be every field except `receiptId`, `signature`, `canonicalPayload` and `orchestratorSignature`. It does not apply Unicode NFC normalization.

## AP2

- **Not verified here.** AP2 mandates are SD-JWT verifiable credentials signed with ES256. contradish does not verify them: pass `verify=`, a function that checks the mandate with the AP2 SDK. Nothing is imported without it.
- **Mapping:**

| Mandate | Scope | Limit | Ends |
|---|---|---|---|
| PaymentMandate | `payment/MERCHANT_AGENT` | `payment_details_total.amount` | |
| CartMandate | `purchase/MERCHANT_NAME` | `payment_request.details.total.amount` | `cart_expiry` |
| IntentMandate | `purchase/MERCHANT`, one per listed merchant (`purchase` if none) | the `budget` you give: an intent carries no amount | `intent_expiry` |

## Limits

- The bridge is a trust point. Its key vouches that it verified the original. Keep the originals, whose digests are in `x-provenance`, so anyone can re-verify them with the foreign protocol's own tools.
- DRP `boundaries` are carried in the provenance. They are prohibitions in prose, so they are not enforced as typed acts.
