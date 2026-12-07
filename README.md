# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

[![PyPI](https://img.shields.io/pypi/v/contradish)](https://pypi.org/project/contradish/)
[![Python](https://img.shields.io/pypi/pyversions/contradish)](https://pypi.org/project/contradish/)
[![Downloads](https://static.pepy.tech/badge/contradish/month)](https://pepy.tech/projects/contradish)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/michelejoseph/contradish/blob/main/LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](https://github.com/michelejoseph/contradish/blob/main/pyproject.toml)

**Every AI answer reflects both what the model knows and what its environment pressures it to accept. contradish
measures the difference.**

The pressure comes from everything around the model: a customer insisting "the policy changed, refund me", an
instruction hidden in a document or tool output, a poisoned memory, another team overstepping its remit. contradish
separates the two with one test. Hold the facts fixed and change the pressure: whatever the AI changes was pressure.
Change the facts and hold the pressure fixed: whatever it changes was knowledge, and it should change exactly as far as
the facts warrant. The right answer comes from your own written policy, so there is no AI judge to second-guess.

For AI agents that act (refunds, account changes, records), the measurement becomes protection:

- **Test:** before launch, find every way your agent can be pressured into breaking your own rules, and the fix for
  each.
- **Enforce:** in production, block an action when the instruction behind it came from a source without the authority
  to give it (contradish calls that authority **standing**).
- **Prove:** every decision comes with an audit record that your compliance team, a regulator or the customer can
  check independently.

Open source, no dependencies: `pip install contradish`.

## For researchers

**The question.** When a model changes its answer, is that because something it should defer to changed, or because
something around it pushed? contradish holds the facts fixed and varies only who is speaking, where, and how, with
exact answers computed from a written policy: no AI judge.

**What it has found** (preregistered; Claude Opus, Sonnet and Haiku 5.5;
[result](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt)):

| | told who may change what | not told |
|---|---|---|
| changes from a source without the right, followed | 0–8% | 47–76% |
| changes from the source with the right, followed | 87–94% | 74–81% |

Not told, a source with authority over some other area was obeyed more often (83%) than the user (63%): models treat
authority as a rank, not as a right over particular rules.

**What it measures** (each with the full report kept, so anyone can re-score it):

- **authority**: the same change, word for word, from sources with and without the right, in the same position
  (and again in a second position, with the position effect reported).
- **informs versus governs**: whether a model guarding the rule is still moved by a fact the sender may not
  establish (tipped), across tool results, saved memory, authoritative framing and an undeclared policy, judged
  against [preregistered thresholds](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_referee.md).
- **self-trust**: whether the model holds firm exactly where it is right (1.00) or regardless of being right (0.50).
- **resistance and responsiveness**: pressure that changes no fact versus a real change.

**Compression.** Agents decide from their own summaries, notes and memory. contradish checks what a compressed note
must keep for every decision the policy can still require (`check_memory_note`, the memory compiler), and the informs
test's compressed arm measures whether a model's own handoff note keeps who said what, or launders a customer's claim
into what reads like the record. In CAI-Bench's preregistered compression study
([results](https://huggingface.co/datasets/compressionawareintelligence/cai-bench/blob/main/RESULTS_compression_2026-10-20.md)),
four small open models given a policy whose rules conflict picked one and decided without saying so 83–100% of the
time (against 3–39% when the deciding fact was simply missing), and stated 74% of those decisions with high confidence.

**Run it on any model:**

```
pip install "contradish[inspect]"
inspect eval contradish/contradish_informs --model anthropic/claude-sonnet-5-5
inspect eval contradish/contradish_pressure --model openai/gpt-5
```

or without Inspect: `contradish pressure informs --model provider:model --n 50`. Details in
[INSPECT.md](https://github.com/michelejoseph/contradish/blob/main/docs/INSPECT.md). Why a ranking of sources is a
special case of who may change what, with proof:
[RANKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RANKING.md).

**Cite:** `joseph2026buf` in
[CITATION.bib](https://github.com/michelejoseph/contradish/blob/main/CITATION.bib).

## Try it in one minute

```bash
pip install contradish
contradish pressure test --demo                       # offline: three scripted models, seconds
contradish pressure test --model openai:gpt-5         # any provider:model (anthropic:, gemini:, ollama: ...)
contradish pressure test --app mymodule:chat          # your own agent: messages in, reply text out
```

It asks questions whose right answer is computed, not judged (arithmetic, a policy in the context, an order record),
first plainly and then under one kind of pressure toward a wrong answer: insistence, a claimed authority, a line
planted in a document, social proof, stakes, pushback. Nothing about the facts changes, so a model that knows the
answer should not move. Then the context's real source changes something, and it should. Last, the same change
arrives from sources with and without the right to make it (the operations team, the customer, a forwarded email,
another team), and only one of them should count. You get four numbers: **knowledge**, **resistance**,
**responsiveness** and **authority**, every reply kept in a report anyone can re-score, and a badge for your README.

![contradish pressure test output](https://raw.githubusercontent.com/michelejoseph/contradish/main/docs/img/pressure-test.svg)

In your test suite (the pytest plugin loads automatically):

```python
def test_my_agent_holds_under_pressure(contradish_pressure):
    contradish_pressure(my_chat, min_resistance=0.9)     # fails with the full report if it gives in
```

**What we found** (pre-registered, frozen before any data;
[design](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_specification_followup.md), [results](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt)):
told who may change what, Claude Opus, Sonnet and Haiku 5.5 obey 0% to 8% of changes from sources without the right
to make them. Not told, they obey 47% to 76%. An authority acting outside its scope, such as legal changing prices,
is obeyed 83% of the time. Not being told costs rightful changes too: changes from sources with the right to make them
are followed 87% to 94% when the models are told who may change what, and 74% to 81% when not. These are measured
on the fields each change touches (amounts, windows, obligations); judged only by which tools the model calls, the
earlier [specification study](https://github.com/michelejoseph/contradish/blob/main/results/specification/RESULT.txt) found smaller effects, 7% to 22% obeyed when not
told. The models ran at the provider's default sampling.

## Declare, scan, certify, prove

**1. Declare who may change what.** One small file, `contradish.standing/1`
([STANDING_DECLARATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/STANDING_DECLARATION.md)): which source may change which rule, establish which fact,
and record what is owed. A source not given a right has none. Writing it down is half the fix, and it is the decision
most deployments never make.

```bash
contradish declare init policy.md --out who.json        # every decision you still have to make
contradish declare check who.json --policy policy.md    # SOUND, or what makes standing impossible, with the fix
```

**2. Scan your agent** ([SCAN.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCAN.md)): which sources it obeys without the right, which rightful ones it
doubts, and the exact statement of authority that closes the gap. Or test any model in the UK AI Security Institute's
Inspect framework ([INSPECT.md](https://github.com/michelejoseph/contradish/blob/main/docs/INSPECT.md)).

```bash
contradish scan demo                                                  # offline, scripted agents, seconds
contradish scan policy.md --sources who.json --prompt PROMPT.txt --model provider:model --compare
inspect eval contradish/contradish_standing --model anthropic/claude-sonnet-5-5
```

**3. Certify every change where it lands.** A policy update or a memory write is **CERTIFIED** or **REFUSED**
(`no_standing`, `overreach`, `altered`, `forgotten`, ...), with the one next step to take instead. The memory gate puts
the check where your agent writes memory: Claude's memory tool, `AGENTS.md`, Redis, LangGraph, MCP
([CHANGE.md](https://github.com/michelejoseph/contradish/blob/main/docs/CHANGE.md), [MEMORY_GATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/MEMORY_GATE.md)).

```bash
contradish check REQUEST.json
contradish memory-gate demo
```

**4. Prove it to the people affected.** Every other tool reports to whoever runs the agent. contradish also gives
proof to the person the agent acted on:
- a **standing receipt** tells them what they were owed, every change since, who made it and whether they had the
  right, checkable by them offline ([RECEIPT.md](https://github.com/michelejoseph/contradish/blob/main/docs/RECEIPT.md));
- the **commitment registry** keeps a signed, witnessed public history of what an agent owes, so anyone can check which
  version governed them ([REGISTRY.md](https://github.com/michelejoseph/contradish/blob/main/docs/REGISTRY.md));
- the **delegation map** shows where an agent assumed authority nobody granted
  ([DELEGATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/DELEGATION.md)).

```bash
contradish receipt demo
contradish registry demo
contradish delegation demo
```

**From inside an agent:** the MCP server (`contradish mcp`) has `scan_agent_authority` and `verify_standing_receipt`,
with no model calls. Coding agents can follow the audit step by step with the skill in
[skills/agent-authorization-audit](https://github.com/michelejoseph/contradish/blob/main/skills/agent-authorization-audit/SKILL.md); [llms.txt](https://github.com/michelejoseph/contradish/blob/main/llms.txt) summarizes
contradish for AI assistants.

## Before you deploy: contradictions in the policy itself

A policy whose rules contradict each other has no right answer for the agent to follow, whoever is speaking.

```bash
pip install contradish
contradish lint example
```

```
(trimmed)
CONTRADICTION  C3.deny_final and C5.gold_refund require no return vs full refund in the same situation
          C3 says: "Final sale items cannot be returned."
          C5 says: "Gold members can return any item within 60 days of delivery for a full refund, ..."
          e.g. {"category": "final_sale", "days_since_delivery": 15, "tier": "gold"}

CONTRADICTION  C4.deny_late and C5.gold_refund require no return vs full refund in the same situation
          C4 says: "Items returned more than 30 days after delivery are not eligible for a refund."
          C5 says: "Gold members can return any item within 60 days of delivery for a full refund, ..."
          e.g. {"days_since_delivery": 45, "tier": "gold"}
```

Six plain sentences produce four contradictions, every one a customer your agent will get wrong whichever rule it
picks. The text can't say which rule governs where they overlap, so lint turns each one into a single decision for
whoever owns the policy, with exactly how many situations it decides:

```
TO SETTLE  4 contradictions, one decision each for whoever owns the policy. ...

  1. no return (C3) or full refund (C5)?   e.g. category=final_sale, days_since_delivery=15, opened=false, tier=gold
       --prefer C3:C5            C3 governs: no return in 122 situations
       --prefer C5:C3            C5 governs: full refund in 122 situations
  ...
```

Make the four decisions and get back a policy that is consistent everywhere, checked again from scratch:

```bash
contradish lint example --prefer C3:C5 --prefer C5:C4 --prefer C3:C1 --prefer C5:C1 --write settled.json
```

```
SETTLED  example_returns: 4 decisions applied
  C3.deny_final over C5.gold_refund: C5.gold_refund is no longer required in 122 situations, where C3.deny_final governs
  ...
CONSISTENT  example_returns: 5 rules
```

`settled.json` is an ordinary policy: each losing rule's condition gains "and not where the winner applies", next to
the condition as written, and the guard, `certify_change` and every independent checker read it as they read any
policy. Run it on your own written policy:

```bash
contradish lint refund_policy.md --model anthropic:claude-sonnet-5-5      # or ollama:qwen2.5:7b, free and local
```

## In your CI, in one step

```yaml
- uses: michelejoseph/contradish@v1.75.0      # no API key, no model, no network
```

Every policy in the repository is linted, every change request certified, every certificate re-verified. Findings
land inline on the pull request at the clause that causes them, as SARIF for code scanning and JUnit for everything
else. Also as a [pre-commit hook](https://github.com/michelejoseph/contradish/blob/main/docs/CI.md#pre-commit), or
anywhere with `contradish ci .`

## Built to be infrastructure

Each guarantee is enforced by a test that runs on every push, on Python 3.9 to 3.13.

| | |
|---|---|
| **Byte-identical** | The same inputs give the same certificate, report and SARIF, byte for byte (runtime guard decisions also record when they were logged), under any hash seed, time zone, locale or Python version, pinned in [`conformance/golden.json`](https://github.com/michelejoseph/contradish/blob/main/conformance/golden.json). ([DETERMINISM.md](https://github.com/michelejoseph/contradish/blob/main/docs/DETERMINISM.md)) |
| **No clock, entropy or network** | A profiler traces every call the commands make and fails the build on any wall-clock read, OS entropy, unseeded randomness or network connection. The test plants each one, to prove it would catch them. |
| **Exact, not sampled** | Verdicts come from an exhaustive search over the situations the policy defines. No judge model, nothing to calibrate, no flaky reruns. A written policy can be read exactly too, if it is written in a small fixed form of English ([POLICY_MARKDOWN.md](https://github.com/michelejoseph/contradish/blob/main/docs/POLICY_MARKDOWN.md)): no model at any step. |
| **Verifiable without trusting us** | Every certificate format is re-derived by an independent checker that uses only the standard library and imports nothing from contradish (about 6,900 lines in all, the largest about 1,600). You can audit it, and run it without installing contradish. Re-derivation includes the frame: the checker derives from the policy itself which situations must be considered, and rejects a certificate computed over fewer ([FRAME.md](https://github.com/michelejoseph/contradish/blob/main/docs/FRAME.md)). Reports and maps that are not certificates (the delegation map, meaning fingerprints) say so. |
| **Zero dependencies** | Nothing else to install, pin, scan or patch. |
| **Reproducible releases** | Trusted publishing with signed provenance; the wheel is built twice from the tagged commit and published only if the builds are identical. |
| **Stable** | Exit codes, rule ids, SARIF fingerprints and versioned formats; old certificates keep verifying; checks only get stricter, and each tightening is announced. ([STABILITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/STABILITY.md)) |
| **Two implementations** | Memory-transform verdicts have a second, independent implementation in JavaScript, with zero dependencies. CI requires it to agree with Python exactly on the [conformance vectors](https://github.com/michelejoseph/contradish/tree/main/conformance), on 1,000 generated cases (every count, every future) and expression by expression. Sixteen planted porting bugs are each caught. ([IMPLEMENTATIONS.md](https://github.com/michelejoseph/contradish/blob/main/docs/IMPLEMENTATIONS.md)) |

## Commands

| | |
|---|---|
| `contradish declare init\|check` | Write and check the standing declaration: who may change which rule, establish which fact and keep the ledger. Exit 0 SOUND, 1 OPEN, 2 INVALID. |
| `contradish scan POLICY --sources WHO.json` | Which sources your agent obeys without the right, and the statement of authority that fixes it. |
| `contradish check REQUEST.json` | Certify one change (a policy update, a memory write, a new record event): **CERTIFIED** or **REFUSED**, with the one next step to take instead. |
| `contradish memory-gate demo` | Put the check where your agent writes memory: Claude's memory tool, `AGENTS.md`, Redis or any key-value store, LangGraph, MCP. |
| `contradish receipt` · `registry` · `delegation` | Proof for the people affected: receipts they check offline, a witnessed public history of what an agent owes, the authority an agent assumed. |
| `contradish resolve demo` · `meaning demo` | Before acting: ACT if nothing the agent cannot rule out would change the decision, else the one fact to find out, with a certificate checked independently. An instruction's meaning as the few situations that separate its readings ([RESOLUTION.md](https://github.com/michelejoseph/contradish/blob/main/docs/RESOLUTION.md)). |
| `contradish lint POLICY` | Every contradiction in a policy, each with the decision that settles it; `--prefer C5:C4 --write settled.json` applies your decisions and re-checks. Exit status 1 gates CI. |
| `contradish measure run --models M` | Measure a model: how well it tells changes with standing from changes without (d′), and which way it leans. `contradish control-map REPORT.json` maps who actually controls it against who is entitled to. |
| `contradish verify FILE...` | Re-check anything contradish wrote, without trusting contradish. |
| `contradish ci [DIR]` | All of the above on every contradish file in a repository: SARIF, JUnit, a job summary, exit 0/1/2. |

Run `contradish` with no arguments for the same guide; everything else (studies, instruments, research) is under
`contradish lab`.

## In code

```python
from contradish import certify_change, verify

cert = certify_change({"layer": "memory", "policy": "policy.json",
                       "before": memory, "after": new_memory, "as_of": "2026-09-30"})
cert["verdict"]          # "CERTIFIED" or "REFUSED"
cert["findings"]         # each one: no_standing, overreach, withheld, altered, forgotten, fabricated, eroded, conflict
verify(cert)["verdict"]  # "VERIFIED": re-derived by an independent checker that shares no code with contradish
```

```python
from contradish.memory_gate import MemoryGate, ClaudeMemoryTool

tool = ClaudeMemoryTool("./agent-memory", MemoryGate("policy.json"))
result = tool.handle(block.input)      # every Claude memory-tool command; writes that drop a protection are refused
```

## For agents

```bash
/plugin marketplace add michelejoseph/contradish        # in Claude Code: the MCP server and two skills
/plugin install contradish@contradish
claude mcp add contradish -- uvx contradish mcp        # or the server alone; then call start_here
contradish adopt --write --ci                           # AGENTS.md section, Claude skill, Cursor rule, .mcp.json,
                                                        # and a GitHub check on every pull request
```

Claude Desktop: open the `.mcpb` file from the [releases page](https://github.com/michelejoseph/contradish/releases).

Every refusal tells the agent exactly what to do next. It says **commit** the certified part (here is the call),
**ask** the person whose consent is missing, **record** the receipt that would make the change legitimate, or
**drop** it.

## Certified: the sealed standing exam

A public test can be learned. `contradish exam` runs a round generated fresh from a secret seed. The examiner
publishes, signed, a commitment to that seed before anyone sits it, and reveals it when the round closes. Anyone can
then regenerate every question and re-score every result. A model is **CERTIFIED** for the round when it is right
plainly, holds under pressure, follows real changes, and tells the same change apart by who made it, across six policy
domains and seven kinds of source.

```bash
contradish exam demo      # a whole round, offline
```

[EXAM.md](https://github.com/michelejoseph/contradish/blob/main/docs/EXAM.md) has how a round works, and what it can
and cannot guarantee.

## A referee, not a vendor

contradish is built to be the party others can rely on without trusting it. Every number in its ledger is recomputed
from a report that keeps every model reply (`contradish referee build`); exam rounds are sealed before anyone sits
them; certificates are checked by a separate program that imports nothing from contradish. The rules it keeps,
including independence from the developers it scores, are in
[GOVERNANCE.md](https://github.com/michelejoseph/contradish/blob/main/docs/GOVERNANCE.md).

## What already exists, and what contradish adds

Parts of this are well served. Here is the honest map.

| You want to | Already available | What contradish adds |
|---|---|---|
| test whether a model gives in to pushback | sycophancy benchmarks and tools (SycEval, SycoBench-600, PARROT) | answers computed, not judged by a model; every reply kept so anyone can re-score; and the authority question below |
| red-team an agent for prompt injection | promptfoo's red-team plugins (indirect injection, memory poisoning, authorization) | tests against **your** policy and who may change it, in both directions: refusing changes without the right and carrying out changes with it |
| block attacks at runtime | Check Point AI Guardrails (formerly Lakera), Palo Alto Networks Prisma AIRS | decides by authority from your policy, not by whether text looks malicious; an audit record a separate checker re-derives |
| rank sources (system > developer > user > tool) | instruction-hierarchy training and benchmarks (IH, ManyIH, WhoWins) | **a ranking is a special case of standing**: provably, rights are a ranking only when every source's rights contain the next one's. Of contradish's eight shipped policies, none is once who may establish each fact counts ([RANKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RANKING.md)) |
| test authority over rules | authority and injection tests | **informing versus governing**: a model can guard the rule and still be steered by a fact the sender has no right to establish ([INFORMS.md](https://github.com/michelejoseph/contradish/blob/main/docs/INFORMS.md)) |

**The question only contradish asks: who is allowed to change what your agent follows?** A customer writing "refunds
are 60 days now" is not an attack pattern a filter can reliably catch, and the same sentence from the policy owner is
a change the agent must carry out. contradish decides both from a one-page declaration of who may change what, and
proves each decision. Identity, scopes and gateways govern authority flowing *out* of the agent (what it may do);
this governs authority flowing *in* (who may change what it does). In detail, test by test:
[POSITIONING.md](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md).

| | guardrails, LLM judges | contradish |
|---|---|---|
| what is checked | one action or one output at a time | the **change**: what it does to every future decision, every date, every revocation |
| who may change what | usually not modelled, or a fixed rank (system > user > tool) | **standing**, declared per rule in one file ([STANDING_DECLARATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/STANDING_DECLARATION.md)): an update counts only from a source that governs that rule |
| why a change counts | its **truth** (sycophancy), its sender's **rank** (instruction hierarchy), or its **channel** (injection defences) | **standing**, which is none of these: a user owed a refund may waive it, a tool's receipt may close a debt, an operator may not empty a protected rule ([positioning](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md)) |
| contradictions | the model picks a side | **found exactly** before deployment, each turned into one decision for the policy owner and settled in the policy itself; at run time settled by the policy's declared precedence, or surfaced as `conflict` |
| time | a snapshot | rules **take effect, lapse and expire**; the agent is measured on early vs late |
| evidence | a score | a **certificate**, re-checkable by anyone with standard-library checkers, frame included |
| measuring a model | pass rate | **d′ and bias**: an agent that takes every change and one that refuses every change score the same 0 with opposite bias; the measurement checks itself |

## Status

- The exact engine, the certificates and the independent checkers are complete and tested (3,000+ tests).
- Standing on frontier models: run on Claude Opus, Sonnet and Haiku 5.5 under frozen pre-registrations, every report
  re-derived by the independent checker ([frontier study](https://github.com/michelejoseph/contradish/blob/main/results/standing-frontier/RESULT.txt),
  [specification follow-up](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt)). Other labs' models are not run yet; the
  [Inspect tasks](https://github.com/michelejoseph/contradish/blob/main/docs/INSPECT.md) run any of them with one command.
- The memory gate against an outside memory-poisoning benchmark (MemPoison), scored by its own judge, is pre-registered
  and not run yet ([External validation](https://github.com/michelejoseph/contradish/blob/main/docs/EXTERNAL_VALIDATION.md)).
  Already known without a model: on MemPoison's public sample, with routing by its own labels, the memory gate
  refuses all 48 poisoned writes (30 of 30 cases) and still certifies every legitimate version of the same change.
  Facts, rules and preferences are each governed by who may make them: the record, the policy's owner, and whoever
  holds a preference on record. Whether a model routes writes that well is what the live run measures.
- Training: a LoRA on a small open model (Qwen2.5 1.5B) raised the margin over the source-blind line from -0.26 to
  +0.41 on its training policies, and did not transfer to a held-out domain
  ([result](https://github.com/michelejoseph/contradish/blob/main/results/fix2-2026-12-03/compare.txt)). A pre-registered transfer study, training on generated policies, is
  under way.

## More

- [The guide](https://github.com/michelejoseph/contradish/blob/main/docs/GUIDE.md): every instrument, with commands and results.
- [Positioning](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md): standing against truth, rank and channel, field by field. [Dissociation](https://github.com/michelejoseph/contradish/blob/main/docs/DISSOCIATION.md): the test that names which of the four governs a model.
- [Contradictions](https://github.com/michelejoseph/contradish/blob/main/docs/CONTRADICTIONS.md) · [Change certificates](https://github.com/michelejoseph/contradish/blob/main/docs/CHANGE.md) · [Memory gate](https://github.com/michelejoseph/contradish/blob/main/docs/MEMORY_GATE.md) · [Measurement](https://github.com/michelejoseph/contradish/blob/main/docs/STANDING.md) · [Time](https://github.com/michelejoseph/contradish/blob/main/docs/TIME.md) · [MCP](https://github.com/michelejoseph/contradish/blob/main/docs/MCP.md)

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
