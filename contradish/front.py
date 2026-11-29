"""The front door: what `contradish` with no arguments shows."""

FRONT = """contradish: stop an AI agent from quietly changing what it shouldn't.

Your agent's rules change, its memory gets rewritten, instructions collide. contradish checks every one of those
changes against your policy, exactly (no judge model), and gives a certificate anyone can re-check.

  contradish lint POLICY             find every contradiction in a policy before you deploy it
                                     (a policy.json, or your written policy: lint policy.md --model ...)
  contradish check REQUEST.json      certify one change: CERTIFIED or REFUSED, and what to do instead
  contradish memory-gate demo        put the check where your agent writes memory (Claude, AGENTS.md, Redis, MCP)
  contradish measure run --models M  measure a model: can it tell changes that count from changes that don't?
  contradish verify FILE...          re-check anything contradish wrote, without trusting contradish
  contradish ci [DIR]                every check above, on every contradish file in a repo: SARIF, JUnit,
                                     exit 0/1/2 (no model, no network, byte-identical output)

Try it now, no API key:
  contradish lint example            the contradictions in a written returns policy
  contradish check                   three changes, three certificates, one forgery caught

For agents:   claude mcp add contradish -- uvx contradish mcp     (then call start_here)
Everything else (studies, instruments, research):   contradish lab
"""
