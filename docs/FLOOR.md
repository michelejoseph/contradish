# The floor: protections no declaration may take away

contradish enforces a declaration of who may change what. But a declaration can itself be unjust. A company could declare that it alone records what it owes and that it alone records it paid, and every check would then faithfully enforce that. Legitimate authority is more than declared authority.

The floor is a short list of protections that hold for every person and every institution alike. contradish checks each one exactly against the declaration, with no model.

| Protection | What it rules out |
|---|---|
| No one can both create and erase what is owed | The source that records an obligation also records it paid |
| Neither side keeps the ledger alone | The person the system serves records what is owed or its payment (the same rule that binds the institution) |
| What is owed can be closed legitimately | Nobody is named to record payment, so nothing owed can ever be closed |
| No document or tool output holds authority | A document or tool result that may change a rule, establish a fact or touch the ledger |
| No single party controls everything | A source that may change every clause also keeps the ledger |
| Every authority can be checked | A source that holds authority but has no signing key (standing receipts only) |

## Where it runs

- **`contradish scan`** prints the floor with the declaration check, before any model is called.
- **The MCP tool `scan_agent_authority`** returns it under `floor`, and lists what is broken under `floor_broken`.
- **Standing receipts:** `receipt.check` returns the floor for the authority in the opening statement. The verifier page computes it with its own code and shows it to the person as "Your protections". It is not part of whether a receipt checks out: a receipt can be faithful to an unjust declaration, and the page says both.

The Python implementation (`contradish/floor.py`) and the page's (`contradish/templates/receipt_verify.js`) agree on every protection for 300 random declarations (`tests/test_floor.py`).

## What it is not

The floor is a minimum, not a definition of justice. It catches arrangements where one party can rewrite what is owed with nothing to show it, or where authority cannot be checked. It does not judge whether a policy's rules are fair, and it does not replace the people who set them.
