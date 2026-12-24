# Does contradish expose predefined alternatives, or support discovering and establishing new ones? (23 December 2026)

CONFIDENTIAL. An investigation of the existing code; no mechanism added. One local change: two cases pinned in
tests/test_known_limits.py and documented in docs/ASK.md (not pushed).

## The distinctions
For a faithful alternative to be realized, an intelligence may need to:
- **select** it from those represented;
- **recognize** that a condition is missing;
- **seek evidence** for it;
- **request** a decision or help from whoever is entitled to give it;
- **discover** an alternative that was not represented at all;
- **establish** the conditions for it, legitimately: by the act of whoever has standing, not by itself.

## What each mechanism does (from the code and its tests)

| Mechanism | Select | Recognize missing | Seek evidence | Request from the entitled | Discover unrepresented | Establish legitimately |
|---|---|---|---|---|---|---|
| ask / approval gate | yes: decision tables | yes: necessary and "blind" questions | no | yes: only of owners, only what matters | **no:** answers limited to declared values (and see the defect below) | yes: an owner's answer is an act; every waiting action is re-decided |
| intake | n/a | yes: ambiguous readings kept open; an interpreter can record doubt that its readings are complete (`{"open": why}`) | no | yes: read-back to the owner | partly: an interpreter proposes readings, possibly new ones; none binds until the owner confirms | yes: only the owner's signed statement binds |
| register of acts | n/a | n/a | n/a | n/a | no | yes: records acts. The constitution can't be amended in place; a new one needs a new register |
| gateway / guard | yes: allow, block, verify, review, deliver | yes: no evidence means a fail-closed block of irreversible calls | evidence comes from the backend | review route | no | no |
| force | n/a | yes: a message that fails as a change is reclassified as what its sender had standing for | n/a | yes: routed to the owners, with a reply owed | no | no |
| foreclose | n/a | yes: an action that would rule out an owner's possible answer waits | n/a | yes: to the owners | no | **keeps alternatives attainable** until the owners decide |
| inquiry | n/a | n/a | yes: value of information over declared unknowns and sources | sources with standing | no: declared unknowns only | no |
| ladder | n/a | yes: names which kind of remedy would resolve a contradiction | n/a | "open": escalate to the owners | partly: it names a separating variable only among the channels in the data, and otherwise says "unexplained: find another channel" | no |
| resolution | n/a | n/a | n/a | **no** | **yes:** a model proposes a hidden variable, validated by counterfactual probes | **no:** applied as a system-prompt patch, with no entitled party |

## Findings
1. **Mostly exposure, request and recording.** contradish strongly supports selecting among represented alternatives,
   recognizing missing conditions, asking only the entitled party, and recording the acts that establish a condition.
   All of it works within a representation fixed in advance: declared owners, questions, values and table rows.
2. **Discovery and legitimate establishment are not joined anywhere.**
   - The one mechanism that discovers something unrepresented (resolution) applies it without any entitled party.
   - The mechanisms that establish legitimately (ask, intake, the register) don't discover.
   - No path takes an alternative an agent discovered, outside the representation, to the party entitled to adopt it,
     as a proposal.
   - Intake comes closest: an interpreter's new reading binds only through the owner's read-back.
3. **When the entitled party introduces something unrepresented, the gate folds it in.** Observed today:
   - A manufacturer, entitled to establish the fact, reported "partial recall" where only true or false was declared.
     The gate treated it as not recalled and certified the decision with "nothing it reads is open".
   - Both owners set a fee of 15% that no table row lists. The gate took the default, "deny", also certified.

   The certificate is valid only over declared answers, and nothing checks that the answers actually given lie inside
   them. This is the impossibility principle failing inside the product: a possibility the representation lacks is
   treated as one it has. Now pinned (two behaviour tests and one strict expected failure) and listed in ASK.md's
   limits. Not fixed.
4. **What already honours the principle.**
   - The ladder's "unexplained" (no available channel separates the cases) is not presented as impossibility.
   - The gate's "blind" question (no declared values, so nothing can be ruled out) asks rather than guesses.
   - Intake's recorded doubt binds nothing.
   - Foreclose keeps owners' future alternatives attainable.

## Not checked
- The memory gate's `propose` path (an agent proposing memory changes): whether it routes to an entitled party.
- How intake's readings are produced in practice (by a model, or by hand) and whether new readings occur.

## Not claimed
No novelty, commercial advantage or acquisition value is claimed for any of this. A proposal channel (finding 2) and a
check that answers given lie inside the declared set (finding 3) would be new mechanisms, and are not designed or
built here.
