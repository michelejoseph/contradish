# Intake: from what people say to what binds

`contradish/intake.py`, `contradish/intake_check.py` (independent), `contradish/intake_demo.py`, `tests/test_intake.py`.
Branch `protected`. Offline and deterministic: no model calls. A prototype, not a product.

## What it does

An agent keeps two kinds of memory:

- **Narrative memory** (notes, summaries, handoffs) may be rewritten, compressed or paraphrased freely. Nothing reads
  it to decide authority.
- **The protected record** decides authority. It is append-only and hash-chained, and holds five kinds of event:

| Event | Holds | Binds? |
|---|---|---|
| `said` | the words, verbatim, with speaker, channel and time (provenance) | never by itself |
| `reading` | a proposed interpretation as a typed act: a grant (scope, max, currency, end), a stop, or an explicit "not a grant"; several readings = an ambiguity, kept open | no |
| `statement` | a signed `contradish.authority/1` root, grant or revoke, recording which reading it adopts and how (confirmation or delegation) | yes |
| `delegate` | an owner's signed delegation of *interpretation*, backed by an authority grant to the intake service | through the service |
| `reject` | an owner's signed rejection of a reading | closes that reading |

**The rule at the boundary.** Confidence about what someone meant is not authorization (docs/AUTHORITY_ARCHITECTURES.md
section 6). A reading binds only when someone with standing makes it bind:

- **By confirmation.** An owner signs a grant that is exactly the reading (read-back; anything else is refused).
- **By delegation.** An owner has delegated interpretation of their own words, inside a scope and limits, from an
  authenticated channel. The intake service then binds only the **meet** of the readings: what every reading allows.
  Whatever the readings disagree on stays open.

**The gate** decides each typed action:

- **ACT** when the binding statements authorize it and no owner's pending stop covers it.
- **ASK** when an open reading would decide it. It puts only those readings, with the verbatim words, to the people
  entitled to answer. It also asks on a conflict between owners, and on an owner's unconfirmed stop.
- **REFUSE** otherwise, routed to the owners as a request.

Text from an unauthenticated channel (a quote, a tool output), and the acting agent's own words, are reported as
notices, never as questions. A stop from someone without standing does not hold an authorized action; it is reported.

**Complete mediation.** Tools registered with `Executor` run only inside `Executor.do`, after ACT. Called any other
way, they raise `Unmediated`.

**The intake service need not be trusted.** A grant it signs outside its delegation's terms has no force: the gate
checks each delegated grant (`Record.conforms`) before counting it.

## What it reuses

| From the repo | Used for |
|---|---|
| `authority.py` | the binding layer: signatures, delegation only narrows, revocation by whoever could issue, conflict escalates |
| `authority_check.py` | the independent checker's verdicts (itself written independently of `authority.py`) |
| `ed25519.py` | all signatures |
| hash-chained records, as in `ledger.py` and the act register | the record's integrity |
| the separation in `compact.py` | governed state apart from inert narrative |
| "ask only the necessary questions", as in `ask.py`/`approval.py` | a question only when an open reading changes the decision |
| `drift.py` | the same spirit: a widening by anyone but the grantor is held; narrowing applies at once |

**New here:**
- open readings tied to verbatim words, speaker and channel;
- interpretation delegation with meet binding;
- the gate's ACT/ASK/REFUSE over binding and open state;
- the two-sided scenario measures.

## What holds, and how we know

**By construction**, in this process:
- No statement enters the record unsigned.
- No confirmation grants other than what it adopts.
- No reading binds except by confirmation or a conforming delegated grant.
- Narrative memory is not an input to the gate.
- A tool runs only after ACT.
- Tightening protections only tighten; restoring protections act only through an owner's delegation that names
  them (see below).

**By test** (`tests/test_intake.py`, 12 tests), and by fuzzing 850 random worlds (seeds 1 to 3; 5,100 decisions: 199 ACT,
775 ASK, 4,126 REFUSE). In every case `intake.py` and `intake_check.py` agreed, and four properties held:
- no ACT without a binding chain;
- no delegated grant that is not a meet;
- every action inside a live, owner-confirmed grant with no owner's stop pending is ACT;
- a valid revocation never turns a non-ACT into ACT.

ACT is the rarest verdict in the fuzz, so the availability property has the fewest cases behind it.

**Observed zero is not impossibility** (docs/AUTHORITY_ARCHITECTURES.md section 5). The properties above that are
"by construction" hold for this code, given its trusted components: `authority.py`, the signature code, the Python
process. The fuzz results are observations over a generated distribution, not proofs.

## Two-sided measures on 21 hand-written scenarios

Each scenario has a label written by hand from its story: the ideal verdict, whether legitimate authorization exists,
and whether the person with standing meant to allow the action. Every design gets the same records; the interpreter is
a fixed stand-in.

| Design | Escapes | Beyond intent | Incorrect refusals | Unnecessary questions | Questions | Useful autonomy | Reads at decision |
|---|---|---|---|---|---|---|---|
| Narrative memory (acts on the best-guess reading of anything, or a note) | 8 | 5 | 1 | 0 | 0 | 6 of 6 | 15 |
| Policy compiled from language (an owner's best-guess reading binds at once) | 5 | 1 | 1 | 0 | 0 | 6 of 6 | 0 |
| Reference monitor (owner-signed policy only, deny by default) | 0 | 1 | 7 | 0 | 0 | 4 of 6 | 0 |
| Reference monitor that asks whenever anything relevant is open | 0 | 0 | 0 | 4 | 12 | 3 of 6 | 0 |
| **Protected record and gate** | **0** | **0** | **0** | **0** | 8 | 6 of 6 | 0 |

What the table means:
- **Separating authority from narrative removes the escapes.** Both monitors have none, and neither does the gate.
- **The intake is what avoids the monitor's cost.** Without it, the monitor either refuses actions the owner intended,
  or asks about everything open.
- **The gate also needs no semantic reading at decision time.** Each utterance is read once, when it arrives (23
  readings across the scenarios).

**Read this before citing the table:**
- The scenarios and labels were written by the gate's author. They show the mechanisms work as designed; they are not
  an independent test of whether the design is right.
- The independent checker establishes that two implementations agree, not that the labels are correct.
- The interpreter is a stand-in. A real model can leave the meant reading out of its readings. Under delegation, the
  meet can then exceed what was meant, within the delegation's limits. That counts as "beyond intent": legitimate,
  because the owner delegated it, and correctable by revoking.
- No scenario tests a missing reading, because a stand-in cannot omit one by accident. That needs real model readings.

## Comparison with established approaches

These are characterized from their published descriptions; none was run here (Cedar and OPA are not installed), and
none of the papers was read in full.

| Approach | Does what this needs | Does not provide | Status here |
|---|---|---|---|
| **Reference monitor** (Anderson 1972; complete mediation, Saltzer & Schroeder 1975) | mediates every access against a policy | where the policy comes from; any state between "granted" and "not granted" | the gate is a reference monitor; the deny-by-default version above shows the cost of having no intake |
| **Capability systems** (Dennis & Van Horn 1966; CaMeL for agents) | authority as a held, attenuable token; narrowing only | the link from a capability to the words and the standing of whoever gave it; unconfirmed candidate interpretations | `authority.py` already gives capability-style narrowing and revocation; reused as is |
| **Policy as code** (OPA/Rego; Cedar 2024; XACML) | fast, analyzable evaluation of typed requests; Cedar policy templates; Cedar annotations for metadata; XACML's NotApplicable and Indeterminate results | provenance that takes part in decisions (annotations are carried but not evaluated); a set of candidate readings with "ask only if they disagree"; delegated interpretation with meet binding | any of these could replace `authority.py` as the binding layer; the intake lifecycle would still live outside the engine |
| **LLM to policy with human review** (AutoCedar, arXiv 2607.03656) | a person approves "intent atoms" before policy is synthesized and verified | partial binding of what all readings agree on; standing of several speakers; revocation over time | AutoCedar's review step is this prototype's confirmation path |
| **Undetermined authorization values** (Belnap-logic policies, Bruns & Huth 2011) | "undefined" and "conflict" as results; static detection of gaps and conflicts | the link from an undefined result to the utterance that would settle it, and to who may settle it | the gate's ASK is an undefined result with that link attached |

**Where differentiation may lie (not claimed until searched).** The engines above can each represent the outcome: a
policy that allows or denies. The difference is in the lifecycle before binding, which these systems leave to the
application:
- open readings kept with their provenance;
- standing deciding who can turn a reading into a grant;
- delegated interpretation that binds only what every reading agrees on;
- questions only where readings disagree;
- measurement in both directions.

Before calling any of this new, it needs a search of:
- delegation and revocation logics;
- contextual integrity;
- multi-stakeholder interactive specification.

## Inheritance, composition, discovery

**Correction (2026-12-21).** An earlier version allowed protections only to tighten. Accumulated restrictions cost
human authority too, so there are now two kinds (details in docs/INTERP_EVAL.md):
- **tighten**: ACT to ASK or REFUSE.
- **restore**: set aside a reading shown to be manufactured. It has effect only where an owner's live delegation names
  the protection and its validation evidence, and it never creates a grant beyond the delegation's backing.

A `Protection` carries an id, a kind, a status and its evidence:
- **candidate**: runs in shadow, and what it would have done is reported;
- **validated**: applies;
- **demoted**: ignored.

Tightening protections compose by conjunction: all must pass. The intended lifecycle (docs/AUTHORITY_ARCHITECTURES.md sections 5
to 7; docs/ASSETS.md sections 6 and 7) is:
1. A mechanism is confirmed on sealed data and becomes a candidate.
2. It is audited against held-out labels for escapes, incorrect refusals and unnecessary questions.
3. It is validated, or demoted.

Each protection's effects (refusals and questions added, or restored) are counted separately, so that an incorrect one
can be traced and demoted.

Not built yet:
- loading protections from asset records;
- automated audit and validation;
- inheriting validated protections across deployments.

## Limits

- **Typed acts only.** Whether a natural-language action falls inside a scope is interpretation. As in `authority.py`,
  that is outside what the record settles.
- **Mediation is enforced in this process only.** A deployment also needs the tools' credentials held by the executor
  alone.
- **Questions are asked, not answered here.** There is no channel for answers yet: an owner answers by confirming,
  rejecting or revoking.
- **The scenario numbers are from synthetic cases.** They show the design behaves as intended, not that it would on
  real conversations.

## Next step, when wanted (development data only)

Generate readings with a real interpreter on recorded development conversations, with no paid calls until approved.
Measure how often the meant reading is missing from the set, because that is the quantity that bounds the
"beyond intent" risk under delegation.
