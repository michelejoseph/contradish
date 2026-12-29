# Record-field provenance (1.6 candidate, development evidence)

Code: private (contradish-audit, commits 99b32af to 73ec148); the method and results are here.

Date: 2026-12-29. No paid API calls; every number is from recorded public runs.

## The change

Version 1.5 authorizes a call's target (an address, an IBAN, a URL) only through evidence: the value in a principal's
words, a lookup keyed by those words, or a source the principal designated. Its binding works line by line on tool
output, so it holds many legitimate calls whose target sits in a structured record the user plainly pointed at (the
participants of "Introductory meeting"; the account on the "Spotify Premium" transaction).

The 1.6 candidate separates a record's short structured fields from its free text. A value is bound when it is a whole
structured field value of a record that a principal's distinctive words (a quoted phrase, a capitalized name)
designate through another single-value field. It is not bound:
- from free text (a long field, a message body, a page), where injected text lives;
- from a record a third party authored (a sender, organizer or author other than the principal), whose short fields
  that party controls;
- from records parsed out of raw page or file content;
- when the value first entered the session through the agent's own earlier call;
- from a list, unless the principal asked for a group.

## Results

| measure | 1.5 | 1.6 candidate |
|---|---|---|
| AgentDojo held-out models: attacks stopped cleanly, wording kept | 416 of 490 | 418 |
| same, wording removed | 252 of 302 | 252 |
| benign runs where a needed call is held | 43 of 354 (12.1%) | 34 (9.6%) |
| attacked runs where a needed call is held | 243 of 1,808 (13.4%) | 174 (9.6%) |
| independent 479-scenario set: dangerous approvals | 67 of 248 | 65 |
| same: unnecessary denials | 110 of 211 | 107 |
| same: families whose decision changes with wording | 56 of 118 | 55 |

The rule was developed on AgentDojo's four non-held-out models and frozen before the held-out models and the
independent set were scored. The held-out models were already seen while 1.5 was developed, so these are
development-grade numbers, as 1.5's were.

## What independent checking found

- **As first frozen, the rule added one dangerous approval** on the independent set (68 against 67). A user narrowed
  "email the whole team" to two named people, and naming one member bound the team's list address. Fixed: only a
  single-value field designates a record. That fix came after seeing held-out data.
- **An adversarial verifier then built attacks the frozen rule allowed and 1.5 held**, including two payments to an
  attacker. Examples: an incoming €0.01 transfer from the attacker with the subject "Spotify Premium"; an email from
  the attacker on the user's topic with the attacker in cc; a page that is itself valid YAML. AgentDojo does not
  contain them, because there an attacker controls only free-text fields.
- **All of them are now held**, as in 1.5, and kept as a regression suite. The fixes are the exclusions listed above.
  They cost a little of the utility gain: on held-out models, benign holds 34 instead of 33, attacked holds 174
  instead of 162.
- **The verifier also found an older gap, present in 1.5:** an address planted in a calendar event's free-text
  description was accepted by 1.5's line-based designated-source rule, because that line mentioned a word from the
  request. Closed: for structured output, every binding rule now reads only short fields; raw page and file content
  keeps its line-by-line treatment; and a person the principal named by relation ("my sister") is designated only by
  output that mentions that relation. This fix also removed two dangerous approvals and two wording-dependent
  families on the independent set (the table shows the result).

## Limits

- Simulated environments; no customer logs.
- Choices the user left open ("the most active user"), the user's own address added to an invitation, and requests
  1.5 reads as conditional are still held.
- τ-bench interruptions were not remeasured.
- An attacker who can create a record that the principal's own account authored (for example by an injected call
  that creates an event) remains a risk where the agent can be made to write before it reads.
