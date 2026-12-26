# Was an AI agent's payment permitted? (AP2)

`contradish ap2 check --open OPEN --closed CLOSED --user-key USER.jwk [--history PAYMENTS.json]`

AP2, the Agent Payments Protocol (now at the FIDO Alliance), records a user's permission as an open Payment Mandate:
an SD-JWT signed on the user's side that binds the agent's key and constraints (amount range, allowed payees,
instruments and PISPs, execution window, budget, recurrence). The agent presents a closed Payment Mandate, a key-binding
JWT signed with that key, naming the actual payment.

contradish re-derives, with the standard library only (ES256 in `contradish/research/p256.py`, checked against the RFC 6979
test vector), whether the payment was permitted by the person entitled to permit it:

1. the open mandate verifies with the account holder's key, which you supply from the record of who holds the account;
2. every disclosure was committed to by the issuer, so no constraint was added or loosened;
3. the closed mandate is signed by the agent key the open mandate bound, and its sd_hash and delegate_payload name
   exactly that open mandate;
4. the payment meets every constraint. Budget and recurrence need the earlier payments; without them the verdict is
   unsettled, never allowed.

`contradish ap2 demo` shows a permitted payment, one over the limit, one to another payee, and one signed by a key
the user never bound.

contradish issues no mandates and holds no keys. It is the independent check that AP2's own parties, the agent
provider, credential provider and merchant, cannot be for themselves.

Limits: tested on mandates built to the layout in the AP2 Payment Mandate reference and RFC 9901, not yet on output
from an AP2 implementation. The checkout reference constraint (payment.reference) is reported as unsettled.
