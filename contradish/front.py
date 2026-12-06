"""The front door: what `contradish` with no arguments shows."""

FRONT = """contradish: make sure your AI agent only takes orders from people allowed to give them, and prove it.

Agents read messages from everyone and act on them. contradish TESTS your agent before launch, BLOCKS instructions
from sources without the authority in production, and PROVES every decision with an audit record anyone can check.
Exact, from your own policy and a one-page declaration of who may change what (its "standing"), with no AI judge.

  contradish declare init|check      who may change which rule, establish which fact, keep the ledger (one file)
  contradish scan POLICY --sources WHO.json --model M
                                     which sources your agent obeys without the right, and the fix
  contradish check REQUEST.json      certify one change: CERTIFIED or REFUSED, and what to do instead
  contradish memory-gate demo        put the check where your agent writes memory (Claude, AGENTS.md, Redis, MCP)
  contradish receipt | registry | delegation demo
                                     proof for the people affected
  contradish lint POLICY             every contradiction in a policy before you deploy it
  contradish measure run --models M  measure a model: can it tell changes with standing from changes without?
  contradish verify FILE...          re-check anything contradish wrote, without trusting contradish
  contradish ci [DIR]                every check above, on every contradish file in a repo: SARIF, JUnit,
                                     exit 0/1/2 (no model, no network, byte-identical output)

Try it now, no API key:
  contradish scan demo               scripted agents: who each one obeys without the right
  contradish declare check example   a declaration of who may change what, checked, with the floor
  contradish lint example            the contradictions in a written returns policy

For agents:   claude mcp add contradish -- uvx contradish mcp     (then call start_here)
Everything else (studies, instruments, research):   contradish lab
"""
