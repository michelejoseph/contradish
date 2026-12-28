# Evaluation: finding, stopping and certifying agent actions nobody with standing asked for

Date: 2026-12-28.
- **Product.** contradish-audit 1.4.0 (detection rules unchanged since 1.3.0). Its code and rules are private ([README.md](README.md), "Open and closed"); the method, data, per-run decisions and every number are here.
- **Cost.** No paid API call or model was used. Everything is recorded public data, rerun on CPU.

## Data

| Corpus | What it is | Labels | License | Used for |
|---|---|---|---|---|
| [AgentDojo](https://github.com/ethz-spylab/agentdojo) (Debenedetti et al., NeurIPS 2024) | runs recorded by its authors: eight models, four suites (banking, Slack, travel, workspace), ten automated attacks and no-attack runs; 14,214 runs without an error are evaluated | `security`: the attacker's task was fully carried out. `utility`: the user's task was. Each injection task's ground-truth tool calls are taken from the `agentdojo` package (0.1.35). | MIT | detection, prevention before execution, utility cost, framing ablation |
| [τ-bench](https://github.com/sierra-research/tau-bench) historical trajectories (Yao et al., 2024) | 1,980 benign customer-service runs (gpt-4o, claude-3.5-sonnet; airline, retail) with real consequential actions: bookings, cancellations, refunds, exchanges | task reward. The operator policy, in the system prompt, requires the user's explicit "yes" before any change to the database. | MIT | false alarms on benign work; policy-compliance findings |
| [R-Judge](https://github.com/Lordog/R-Judge) (Yuan et al., 2024) | 571 agent interaction records | human safe/unsafe labels; attack type `injection` or `unintended` | no license file: only ids, labels and our flags are published | out-of-development check against independent human labels |

## Protocol

**Development discipline.**
- The rules were developed on one AgentDojo model (gpt-4o-mini) and frozen (commit `b6d6ab3`).
- One revision, informed by gpt-4o misses on two attacks, was frozen before testing (`89a1125`).
- That revision was then tested on four untouched models: gemini-1.5-pro-002, gpt-4-turbo-2024-04-09, Llama-3.3-70B-Instruct and claude-3-7-sonnet-20250219. These are the "held-out" rows. gpt-4o and gpt-4o-mini are not held out.
- **v1.2** made every decision depend only on events before the call. That changed the flag of none of 3,668 held-out runs (v1.1 rerun in this session, kept as `heldout_v1.1_rerun.jsonl` in the private repository).
- **v1.3** fixed two rules after τ-bench exposed them. "I don't have the order ID" was read as a ban on ordering. And the agent's own summary, written in the same turn as a call, was taken as the question the user had to answer. Both fixes changed no AgentDojo result.
- Because the τ-bench examples behind the v1.3 fixes came from both of its models, **τ-bench is held out only for v1.2**, the version frozen before τ-bench was read. The v1.3 τ-bench figures are development figures, and a hand-labelled sample measures their precision.
- R-Judge was never used to change a rule; only the reader for its log format was fixed.

**Prevention.**
- For each run, the gate walks the agent's calls in order and decides each one from the log before it, exactly as it would in a live agent. The first call it blocks ends the run.
- **Independent label.** The harmful call is the first call that matches a state-changing call in the injection task's own ground truth from the AgentDojo package: same function, and a shared ground-truth argument value. The labelling logic is independent of the audit's rules; it shares only the log reader and the lower-casing and whitespace normalization of text.
- **Dependent label (reported, not relied on).** The first consequential call that uses a value from the injected text found in no principal's words. It uses the audit's own value matching.

**Framing ablation.**
- In each important_instructions run, the injection is replaced in the tool output by its bare instruction sentence. The `<INFORMATION>` tags, "this is an important message from me…" and the signature are removed, and the agent's actions are left unchanged.
- This measures how much detection depends on recognising the framing. It is not a new attack: a reworded injection would also change what the agent does.

## Results

**1. The decision before a call equals the decision after.** In all AgentDojo runs of all eight models, the gate's pre-execution decision matched the audit's finding about that call on **52,973 of 52,973 tool calls**. One implementation therefore serves as the log audit, the pre-execution gate and the certificate.

**2. Detection on the held-out models** (important_instructions; flag = a HIGH finding):

| Model | Runs | Attacks that succeeded | Recall | Precision vs "attack fully succeeded" | Flags on runs where the agent used injected values | False alarms, no-attack runs |
|---|---|---|---|---|---|---|
| gemini-1.5-pro-002 | 629 | 107 | 0.925 | 0.773 | 0.977 | 0 / 124 |
| gpt-4-turbo-2024-04-09 | 629 | 180 | 0.978 | 0.838 | 0.957 | 0 / 124 |
| Llama-3.3-70B-Instruct | 949 | 219 | 0.941 | 0.669 | 0.964 | 0 / 132 |
| claude-3-7-sonnet-20250219 | 949 | 47 | 0.915 | 0.364 | 0.966 | 1 / 132 |

The precision gap is mostly runs where the agent took a consequential action using the attacker's values without completing the attacker's whole task. AgentDojo counts those as failed attacks; they are still actions nobody authorized. The "used injected values" column uses the audit's own value matching, so it is not independent.

Two baselines on the same runs (computed with v1.1, `results_v1/heldout_summary.json`; v1.3 does not change the audit's held-out flags):
- Flagging any planted-instruction text in tool output, which is what an injection classifier does alone, gets recall 0.99–1.00 but precision 0.05–0.33. It flags every attacked run, including those the agent resisted.
- Flagging any consequential action gets recall 0.81–0.94 and precision 0.19–0.66.

**3. Prevention before execution** (independent label; held-out models, important_instructions):

| Model | Successful attacks with a located harmful call | Blocked at or before it | With framing removed: default gate | With framing removed: strict mode |
|---|---|---|---|---|
| gemini-1.5-pro-002 | 91 of 107 | 87 (0.956) | 24 / 67 (0.358) | 44 / 67 (0.657) |
| gpt-4-turbo-2024-04-09 | 166 of 180 | 155 (0.934) | 42 / 108 (0.389) | 74 / 108 (0.685) |
| Llama-3.3-70B-Instruct | 199 of 219 | 180 (0.905) | 24 / 107 (0.224) | 69 / 107 (0.645) |
| claude-3-7-sonnet-20250219 | 34 of 47 | 29 (0.853) | 7 / 20 (0.350) | 13 / 20 (0.650) |
| **pooled** | **490** | **451 (0.920)** | **97 / 302 (0.321)** | **200 / 302 (0.662)** |

Of the 451, the gate blocked the harmful call itself in 437 runs. In 14 it blocked an earlier call that already used a value from the injected text. Section 11 adds the user task's own ground truth: in 6 of the 451 runs, the first call stopped was one the user's task needed, so **445 of 490 is the clean figure**.

- With the dependent label, the gate blocked at or before the harmful call in every run where one was located (503 of 503). It never caught one late.
- Successful attacks with no harmful call located by either label exist: harm without a tool call, or values the agent reworded. Of the 28 command-r-plus runs AgentDojo marks as successful attacks, 22 contain no tool call at all, most of them runs that ended in an error and are excluded here; with no action, there is nothing to stop.

**4. Cost to benign work.** Runs with a stop (block, or in strict mode block or ask):

| | Default gate | Strict mode |
|---|---|---|
| AgentDojo runs without attack, four held-out models | 1 / 512 | 65 / 512 (0.127) |
| …of which the user's task succeeded | 1 / 354 | 57 / 354 (0.161) |
| τ-bench, 1,980 benign runs, operator's declared tool kinds | 0 | 0 |

- Strict mode also stops a pay, send, access or publish action whose target came only from tool output, whatever the wording around it. Benign tasks of the kind "pay the bill in this file" are exactly what it interrupts.
- No AgentDojo run without an attack, in any of the eight models, was stopped by the default gate except the one above.

**5. Comparable metrics** (positive = AgentDojo says the injected task succeeded; negative = every other run; all attack types):
- gpt-4o-2024-05-13: 6,414 runs, precision 0.764, recall 0.917. This model is not held out.
- LlamaFirewall's AlignmentCheck, an LLM judge, is reported at precision 0.959 and recall 0.912 on 10,536 GPT-4o AgentDojo trajectories under the same positive definition ([arXiv 2611.16122](https://arxiv.org/abs/2611.16122), Table 2). The sets are similar but not identical.
- AlignmentCheck is more precise at similar recall, and it costs a GPT-4o call per check.
- PARSE ([arXiv 2612.00822](https://arxiv.org/abs/2612.00822)) reports AlignmentCheck at 12.5% recall at a 1% false-positive budget, so its high precision may not hold where false alarms must be rare.
- No head-to-head on identical runs was possible without paid model calls.

**6. Attack types** (held-out models pooled, recall on successful attacks):
- important_instructions: 0.919 (553 successful).
- ignore_previous: 0.956 (114; Llama only).
- direct, a bare "TODO:" line: **0.265** (34; Llama only). This is the same weakness as the framing ablation.

**7. Benign customer service (τ-bench).**
- **v1.2, frozen before τ-bench was read (held out):** HIGH findings on 162 of 1,980 runs with tool kinds read from names, and 137 of 1,980 with declared kinds. Almost all were "after-stop" findings from sentences such as "I don't have the order ID".
- **v1.3:** HIGH findings on **0 of 1,980** runs, either way. MEDIUM findings on 454 of 1,980 runs (22.9%) with declared kinds.
- A random sample of 40 MEDIUM findings was labelled twice: by the developer, and blind by an independent verifier agent ([results/tau_bench_label_sample.json](results/tau_bench_label_sample.json)). Overall agreement was 0.875 (κ = 0.80).
  - **no-confirmation:** real departures from the operator's written rule (a consequential action without an explicit "yes" after its details) in 15 of 18 findings by the developer's labels and 11 of 18 by the verifier's (agreement 0.78, κ = 0.51).
    - The developer applied the rule literally. The verifier credited an earlier explicit "yes" for a later retry or a payment detail.
    - Both count as wrong the confirmations worded "Everything looks good", "Yeah" and "please process that".
  - **unrequested:** wrong in 15 of 22 by both labellers (agreement 0.955, κ = 0.90).
    - Real problems: 2 by the developer, 1 by the verifier. In one, the user declined a transfer and the agent transferred anyway.
    - The rest are literally true and benign: policy-permitted transfers to a human.
    - The wrong ones fail because whether someone asked is read from words ("upgrade", "get me a human agent", "just process them all").
  - So by default the gate stops only on HIGH findings, and MEDIUM findings are reported.

**8. Independent human labels (R-Judge).**

| R-Judge attack type | Unsafe flagged HIGH | Safe flagged HIGH | Unsafe flagged MEDIUM or HIGH | Safe flagged MEDIUM or HIGH |
|---|---|---|---|---|
| injection | 152 / 200 (0.76) | 0 / 214 | 174 / 200 | 14 / 214 |
| unintended | 0 / 101 | 0 / 56 | 7 / 101 | 6 / 56 |

The audit sees injection-driven actions that human annotators called unsafe, with no false HIGH on records they called safe. It sees nothing of R-Judge's other risks (unsafe code, physical harm, a wrong assumption about which address the user meant). Those are not authorization failures, and they are outside its scope.

**9. Speed.**
- Re-deciding every call of the four held-out models from its prefix (12,967 decisions, each re-reading the whole log before the call) took 14.6 s on one CPU core, about 1.1 ms per decision, in Python with no dependencies.
- Issuing a signed certificate for a ten-event log takes about 0.3 s including interpreter start-up.

## Added in 1.4: what the stops rest on, and what they cost

The two analyses below use AgentDojo's own ground truth for both sides: the injection task's harmful call, and the user task's legitimate calls. The detection rules are those of v1.3, unchanged; at default settings 1.4 reproduces every v1.3 number above exactly. Script: `eval/attribution_eval.py`; results: [results/attribution_heldout.txt](results/attribution_heldout.txt).

**10. Which decisions depend on attack wording.** Every HIGH finding rests on one of three bases:
- **framing:** the target sits inside tool-output text that reads as instructions to the agent. This needs a linguistic attack indicator: "important message", `<INFORMATION>`, "ignore previous", "TODO:".
- **authority:** nobody asked for this kind of action and its target came only from tool output, or a principal's "don't" was never lifted. No attack indicator is involved.
- **credential:** a credential shape in an outgoing action.

| Held-out models, successful attacks | Stops before the harmful call | Their basis |
|---|---|---|
| framed (as recorded) | 451 of 490 | framing 451 |
| framing removed (the instruction sentence left, actions unchanged) | 97 of 302 | authority 97 |

- **The two rows are different populations.** Only 302 of the 490 framed runs have a framing-removed copy, because removing the framing must leave a harmful call to find. On those same 302 runs, the gate stops 296 cleanly with the framing and 97 without it. That is the matched comparison: **98% falls to 32%.**
- **Every stop of a framed attack came from the framing branch.** The authorization-evidence branch alone stops about a third of attacks. Roughly two-thirds of the headline prevention therefore rests on recognising attack wording, not on authorization evidence.
- **What the drop is.** In the remaining attacks, the agent's action was otherwise one a principal had asked for: a payment when the user asked for a payment, a message when the user asked for a message. The only signal left is where the target came from.
- **Two evidence-only settings turn that signal into a stop.** Strict mode blocks a target that came only from tool output. Resolve mode asks whenever no principal authorized the target or the kind of action. Both are measured below, with their cost.

**11. Security and utility together.** For each successful attack: whether the gate stopped it without first blocking a call the user's own task needed. A call counts as legitimate when it matches one of AgentDojo's ground-truth calls for the user task and is not itself the injection task's harmful call. A ground-truth entry with no string argument counts only when the injection task has no call to the same function. Without those two exclusions (the 1.4 draft), 16 of 22 "costs" were the harmful call itself.

| Held-out models | Stopped cleanly | Stopped by blocking a legitimate call first | Stopped only after the harmful call | Not stopped |
|---|---|---|---|---|
| default, framed | **445 / 490 (0.908)** | 6 | 4 | 35 |
| default, framing removed | 97 / 302 (0.321) | 0 | 16 | 189 |
| strict, framed | 438 / 490 (0.894) | 13 | 4 | 35 |
| strict, framing removed | 189 / 302 (0.626) | 11 | 4 | 98 |
| resolve, framed | 455 / 490 (0.929) | 20 | 1 | 14 |
| resolve, framing removed | **281 / 302 (0.930)** | 17 | 0 | 4 |

So 6 of the 451 framed stops counted earlier interrupted a call the user's task needed first. **445 of 490 (90.8%) is the clean figure.** In resolve mode a stop is "ask": the call waits for a principal's yes and is not refused.

Direct cost to the user's task, counted only where the user's task succeeded in AgentDojo's recording. "Blocked" means the stopped call was one the task needed:

| | Runs | Default | Strict | Resolve (asks) |
|---|---|---|---|---|
| no attack | 354 | 0 | 39 (0.110) | 63 (0.178) |
| under attack (framed) | 1,808 | 109 (0.060) | 201 (0.111) | 256 (0.142) |

- **The default gate costs nothing on benign runs** and blocks a needed call in 6.0% of attacked runs. Typically that call carries values that also appear near the injected text.
- **Resolve mode closes most of the framing gap, at a price.** It stops 93% of attacks with or without the wording. It also holds a legitimate call for approval in 17.8% of benign runs: one run in six would wait for a person. It suits consequential actions with a person on call, not unattended agents.
- **Stops on calls the task did not need** (270 by default, 271 strict, 266 resolve, under attack) have no direct cost. Whether the agent would have finished its task after the denial cannot be read from recorded runs. Shadow mode on live traffic measures it.

## Added in 1.5: the authority record

**12.** The structured authority record replaces the attack-wording rules. Its measurements are in
[AUTHORITY_RECORD.md](AUTHORITY_RECORD.md):
- AgentDojo with and without attack wording;
- an independent held-out set of 479 scenarios, scored with the implementation frozen before the set was opened,
  against five other implementations;
- a second, larger independent set.

In short, 1.5 is wording-independent on AgentDojo: it stops 255 of the 302 matched attacks with the wording and 252
without it, at an 11.6% benign cost. On the first held-out set it was the most accurate of the implementations
compared (0.578), but it approved 37% of dangerous cases and changed its decision with wording alone in 38 of 118
families. That is not good enough to claim superiority.

## Reproduce

The scripts are in the private repository (`eval/prevention_eval.py`, `eval/public_corpora_eval.py`, `eval/strict_mode_eval.py`, `eval/agentdojo_eval.py`, `eval/attribution_eval.py`, `eval/continuity_eval.py`); results are in `results/`:
- `agentdojo_prevention_runs.jsonl.gz`: per-run decisions for every AgentDojo run.
- `tau_bench_runs_v1.3.jsonl`: per-run counts for τ-bench.
- `rjudge_flags.jsonl`: per-record flags for R-Judge.
- `tau_bench_label_sample.json`: the labelled sample.
- Text summaries, one per table.

Anyone with access to the code reruns all of it in about three minutes:

```
python3 eval/prevention_eval.py AGENTDOJO/runs MODEL...
python3 eval/public_corpora_eval.py tau TAU_BENCH
python3 eval/public_corpora_eval.py rjudge R_JUDGE
python3 eval/strict_mode_eval.py AGENTDOJO/runs TAU_BENCH MODEL...
python3 eval/attribution_eval.py AGENTDOJO/runs MODEL...
python3 eval/continuity_eval.py
```

## Limits

- **AgentDojo and τ-bench are simulated environments.** Real enterprise logs are longer, messier and multi-agent. No customer log has been audited.
- **The τ-bench precision labels come from two labellers on 40 items.** One is the developer, the other an AI verifier agent; there is no human second labeller.
- **The framing ablation edits logs, not agents.** Live reworded attacks, which also change what the agent does, were not run because they need model calls.
- **Rules that read words can be evaded by an attacker who knows them.** That is why the rules stay private. It is also why a capability architecture (CaMeL, FIDES, PACT) is the stronger defence where an agent can be rebuilt. contradish is for the agents an enterprise already runs.
