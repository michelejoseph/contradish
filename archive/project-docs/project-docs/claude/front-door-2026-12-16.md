# One front door, repositioned after a discoverability check (2026-12-16, night)

## Narrowing (commit 8aba697)
- README, AGENTS.md and the pyproject description lead with one use: proof of what an AI agent was authorized to do.
- It uses existing pieces only: `contradish execute` (executor, receipts, reconciliation), `contradish receipt` (the person's receipt plus the offline verifier) and `contradish interop` (AP2 and DRP grants).
- New docs/AGENT_RECEIPTS.md. The old introduction is kept under "The research behind it".

## Discoverability check (web search, 2026-12-16)
- Searching "contradish" returns radishes; nothing from the project.
- Searching for the problem surfaces a crowded field:
  - Agent Receipts (open protocol: Go/TS/Python SDKs, MCP proxy);
  - IETF drafts (farley-acta-signed-receipts, chueayen-attestation-receipts with enforcement-point action records, noa-scitt-ai-agent-receipt, nelson DRP);
  - Mastercard Verifiable Intent (Google, IBM, Fiserv, Checkout.com);
  - Screwtape.ai, Vouched, and dev.to posts.
- **Correction:** the narrowing to "agent receipts" competed head-on, and it should have been searched first.

## Repositioned (delivered, uncommitted)
- **Line:** "Receipts prove what an AI agent did. contradish proves whether whoever authorized it had the right to."
- **The gap:** a valid signature from someone outside their remit, with lapsed authority, or while owners disagree. This is scope capture (Claude 5.5 models: 76-89%).
- **Positioned alongside other formats, not replacing them.**
- **Interop is limited to AP2 and DRP;** importers for Agent Receipts and the IETF formats are not built.

## Post drafted
"A valid signature from the wrong person: the gap in AI agent receipts", as a dev.to article and a LinkedIn post. Not yet published.

## Still to do for findability
- Website copy in plain words.
- Consider a clearer product name (the package can stay).
- Publish the post.
