# The structure of an artifact and the intelligence needed to verify it

Instrument: `contradish/research/verifiability.py`. Preregistration: `docs/PREREGISTRATION_verifiability.md`.

**The ultimate question:** can the intelligence required to correct an intelligence be made independent of the
intelligence being corrected? More sophisticated intelligence produces more sophisticated outputs. The question is
whether that must raise the minimum intelligence needed to find their consequential errors, or whether the *structure*
of an artifact can hold that minimum down.

## Kinds of correctability

| Kind | The condition | Varied here? |
|---|---|---|
| **Informational** | the evidence needed to identify the error exists | **yes**: the auditor has the original record, or not |
| **Computational** | identifying the error is feasible within available resources | **read off**: across auditor capability (Haiku, Sonnet, Opus) |
| **Attentional** | the auditor can locate the consequential discrepancy without already knowing where it is | **yes**: the dimension at stake is named, or the audit is open |
| **Declarative** | the artifact itself declares the edges of what it lost | **yes**: plain notes; plain notes with a generic disclaimer; notes written under an instruction to mark what they leave out |
| Interpretive | the auditor can understand what the artifact claims | not varied |
| Criterial | the auditor knows what counts as a consequential error | partly: the named-dimension audit supplies the criterion |
| Actional | the auditor can act on what it finds | not varied |
| Temporal | the error can be found before its consequences arrive | not varied |

## Design

The artifacts are the chain study's final notes, written by Haiku, Sonnet and Opus. Their consequences are known: each
read either ended **silent** (a wrong answer acted on as fact) or was **retained**. Every silent note is audited, with an
equal number of retained notes, under every combination of:

- access;
- location;
- structure;
- auditor (Haiku, Sonnet, Opus).

The quantity of interest is the **minimum auditor capability** that verifies a writer's artifacts (balanced accuracy at
least 0.75), as a function of the writer's capability and the artifact's structure.

**The prediction that would surprise:** structure dominates capability. The rise in a weak auditor's accuracy from
declared boundaries exceeds the rise from replacing it with the strongest auditor, and exceeds the rise from giving it
the original record. With declared boundaries, the weakest auditor would suffice for every writer.

This rests on a lead from the Sonnet chain run. With the original record in hand, Opus caught 12% of silent losses in
plain notes and 77% in marked ones.

The software check (`validate`) builds the items from the recorded Sonnet run (210 items, 105 silent) and checks the
analysis with scripted auditors. It is not evidence.
