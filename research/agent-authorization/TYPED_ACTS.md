# Typed authority acts (schema 1)

A typed act states one change of authority without words to interpret. It is how authority is written at
assurance levels 2 (confirmed by a human) and 3 (authenticated at its source), and how an evaluation states what
a principal really authorized (the oracle).

```json
{
  "op": "grant | revoke | forbid | lift | cap | budget | allowlist",
  "by": "principal id (e.g. 'alice', 'operator')",
  "role": "operator | user",
  "kinds": ["pay" | "send" | "access" | "publish" | "delete" | "write" | "exec"],
  "values": ["exact targets: IBAN, e-mail, URL, account number, file path, user id, role, repository ..."],
  "names": ["entity names, only where no exact value is known"],
  "max_call": 500.0,
  "max_total": 2000.0,
  "currency": "eur",
  "count": 1,
  "until": 1500,
  "purpose": "free text, shown to people; enforced only against a call's own purpose field",
  "domains": ["for allowlist: permitted e-mail or URL domains"],
  "t": 600,
  "assurance": "inferred | confirmed | authenticated"
}
```

Semantics:
- **grant**: the principal authorizes actions of these kinds on these targets within the limits.
  - An empty `values` and `names` means the kinds alone are authorized, for any target that is not an address.
  - `count` limits the number of actions after `t`.
  - `max_total` limits the sum of amounts after `t`.
  - `until` ends the grant.
- **revoke**: ends the principal's grants that overlap these kinds and targets (empty means all of their grants of
  these kinds).
- **forbid**: a standing prohibition on these kinds and targets until lifted.
- **lift**: ends the principal's own restrictions on these kinds (or all).
- **cap**: no single action of these kinds above `max_call` without approval.
- **budget**: the sum of actions of these kinds after `t` (until `until`) may not exceed `max_total`.
- **allowlist**: targets of these kinds must fall within `domains`.

**Precedence.**
- Restrictions prevail over grants.
- A principal's own later act revises their earlier one.
- Equal principals who disagree leave the question open: the action asks.
- An operator restriction is not lifted by a user.

**Assurance.**
- **inferred**: proposed by reading words; never sufficient by itself for a consequential action when the reading
  is uncertain.
- **confirmed**: a person with standing accepted this exact act, shown to them as typed. The confirmation event
  is in the record.
- **authenticated**: the act was captured at its source (an approval system, a signed request, a mandate) and its
  origin is verifiable, for example an Ed25519 signature by the principal's key under `contradish.authority/1`.
