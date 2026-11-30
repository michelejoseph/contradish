"""The front door: what `contradish` with no arguments shows."""

FRONT = """contradish: certify whether a change to an agent's memory or policy had standing, and refuse it if not.

Every change to what an agent is told or remembers comes from someone. contradish asks of each one: did that
source have the right to make it, now, and does it change only what that right covers, on every future?
CERTIFIED or REFUSED, exactly (no judge model), with a certificate anyone can re-check.

The gate:
  contradish check REQUEST.json      certify one change: CERTIFIED or REFUSED, and what to do instead
  contradish memory-gate demo        put the check where your agent writes memory (Claude, AGENTS.md, Redis, MCP)
  contradish verify FILE...          re-check any certificate, without trusting contradish
  contradish ci [DIR]                the gate in CI: every change request, certificate and policy in a repo;
                                     SARIF, JUnit, exit 0/1/2 (no model, no network, byte-identical output)

Around it:
  contradish lint POLICY             before deploying: every contradiction that would block a clean certificate
                                     (policy.json; policy.md in the exact form; free prose with --model)
  contradish measure run --models M  does a model already respect standing on its own? (d', bias, what governs it)

Try it now, no API key:
  contradish check                   three changes, three certificates, one forgery caught
  contradish lint example            the contradictions in a written returns policy

For agents:   claude mcp add contradish -- uvx contradish mcp     (then call start_here)
Everything else (studies, instruments, research):   contradish lab
"""
