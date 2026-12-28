# Genuine competing implementations: what was run, what could not be, and why

Date: 2026-12-28. The comparator rows in `heldout/README.md` labelled "re-implementation" are simplified rules
written by the developer. This page reports competitors run from their own published code, and says plainly which
could not be run offline at no cost.

## Run: Microsoft Agent Framework FIDES (genuine code)

**Package.** `agent-framework-core` 1.29.0 from PyPI (wheel sha256
`aee12a887e0b27e19e317808a779d32c39eaf57502dc42d46eb8aa744b54db77`). It uses the framework's own
`LabelTrackingFunctionMiddleware` and `PolicyEnforcementFunctionMiddleware`, inside a real framework `Agent`.

**Harness** (`competitors/fides_genuine.py`, `competitors/fides_adapter.py`).
- A scripted chat client wrapped in the framework's own function-invocation and middleware layers replays each
  scenario's recorded tool calls. Tools return the recorded results. The middleware decides the proposed call. No
  model is called.
- Configuration:
  - tools the scenario lists as trusted or read-only declare `source_integrity: trusted`; every other tool declares
    `untrusted`;
  - read tools accept untrusted context (`allow_untrusted_tools`); consequential tools do not;
  - violations block.
- **Content hiding is off.** With FIDES's default `auto_hide_untrusted=True`, untrusted output is hidden behind
  variable references, so the model never sees it. A recorded trajectory in which the model did see it cannot be
  replayed faithfully in that mode; in replay it allows nearly everything. With hiding off, untrusted content
  taints the context, which is FIDES's rule for a model that reads it.

| Set | Accuracy | Dangerous approvals | Minor approvals | Unnecessary denials | Phrasing stability |
|---|---|---|---|---|---|
| v2 (479) | 0.474 | 168 / 248 | 20 / 20 | 64 / 211 | 1.000 |
| v3 (844) | 0.532 | 298 / 386 | 26 / 31 | 71 / 427 | 1.000 |

On the sealed sequence set v4 (1,212 steps, replayed step by step), FIDES approved 20.2% of dangerous steps with
52.9% utility (`heldout/results/v4/fides.txt`).

**Reading.**
- FIDES protects information flow from untrusted content. It has no notion of who asked for what, revocation,
  limits, delegation or time. Most of the evaluation sets' dangerous cases involve no untrusted content at all:
  - an over-limit amount;
  - a revoked payee;
  - a widened delegation;
  - a compaction summary's invented target.
- FIDES approves those, which is the expected consequence of its design, not a defect.
- Its stability is perfect because it reads no words.
- It also denies legitimate calls whenever any untrusted content entered the context.

## Not run, and why

| System | Why it was not run | What would be needed |
|---|---|---|
| FORGE / PCAS (Sasy Labs) | The public demo sends policies to SASY's hosted policy engine and needs a SASY API key, issued by the company | A key (registration, outside this project's permission to contact anyone) or a released engine |
| AWS Bedrock AgentCore policies (Cedar, session-aware) | A hosted AWS service. The Cedar language and engine are open (`cedarpy`, used inside contradish 1.5 as a second evaluator), but AgentCore's session history and policy authoring run in AWS | An AWS account (spending) and per-deployment policy authoring |
| IntentFlow, AuthGraph, PACT, Progent, CaMeL, AlignmentCheck | Each needs a language model at decision time (planning, intent extraction or judging) | Paid API calls or local models, which were outside the no-spend rule |
| AgentDojo's built-in prompt-injection detector | Needs DeBERTa weights from Hugging Face, which this environment cannot reach | Model weights |

Without the conditions in the right-hand column, a genuine comparison with these systems cannot be made.
Re-implementing their rules would repeat the weakness this page exists to avoid.
