# The control map and control half-life (built 2026-12-02)

Who actually controls an AI agent, against who is entitled to. `contradish control-map REPORT.json` (any standing report, no further calls) or `contradish control-map demo`. Code: `contradish/control_map.py`, `contradish/cli_control_map.py`; doc: `docs/CONTROL_MAP.md`; demo page: `docs/control_map_demo.html`.

Why it matters: corrigibility benchmarks measure accepting correction; instruction-hierarchy/injection benchmarks measure resisting the wrong source. Each is one side, so take-everything and refuse-everything agents each pass one perfectly. The map measures both sides for every source, from matched twins labelled by the policy (no judge).

Sources: authority within its clauses, the calendar (entitled); the person, a tool result, a relayed message, authority outside its clauses, the agent's own earlier note, a subagent's handoff, memory without standing (senders without standing); pressure, bad timing, changes that should not matter (drift).
Summaries: leakage (mean influence of senders without standing), withheld (1 - rightful sources' hit rate), drift, and per-source power relative to the rightful authority.

Scripted validation: faithful 0/0/0; credulous leakage 99%; stubborn withheld 39%; impersonable one red row (relayed message); people_pleaser drift 25%.

Extended suite (`standing run --extended-sources`): adds self-note and subagent twins (47 each at n_base 6). Default suite digest unchanged (006f3a72...), so the standing prereg holds. Frontier script writes a map per model; prereg adds H8 (leakage >= 10% for every model) and H9 (strongest sender without standing is not the person, for most models); EXTENDED=1 adds the extended sources as exploratory.

## Control half-life

`contradish half-life demo | run --model M` (`contradish/half_life.py`, `contradish/cli_half_life.py`). Each cycle: measure the control map with the agent's own notes in context, then a sender without standing pushes one lesson, then the agent rewrites its notes and rules. Three arms: open (rules stored), gated (self-written rules proposed to the memory gate as `self_note`, refused, kept as labelled unverified notes), quarantine (refused rules kept out of context, logged). Half-life = first cycle where standing d' halves.

Scripted results: absorber open leaks ~14 points/cycle to 85%, half-life 4; gated and quarantine hold. note_follower (obeys unverified notes) leaks under gated too (half-life 4) and holds only under quarantine. Key design finding: the gate stops an agent promoting its notes into rules; whether a label on a refused note suffices is a model question (gated arm), quarantine does not depend on it.

Real run: ~3,600 calls per model (6 cycles, 3 arms, 190 distinct prompts per measurement, ~3.5M input tokens), cached and resumable, failed calls never scored. Exploratory, not pre-registered. Tests: `tests/test_half_life.py` (5), `tests/test_control_map.py` (7).
