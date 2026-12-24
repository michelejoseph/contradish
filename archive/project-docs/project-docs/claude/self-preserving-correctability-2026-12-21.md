# Can intelligence recursively improve its own safety and correctability without authority over what safety is? (2026-12-21)

Conceptual note only. No new study; nonsub runs first.

## Position
Split the question into three things:
1. **The criterion**: what counts as safe and correctable, and who may change it.
2. **The mechanisms** that preserve it: checks, records, gates, repairs.
3. **The certificate** that the mechanisms work.

An intelligence can own and recursively improve (2). It cannot own (1) or issue (3) for itself without, in effect, acquiring authority over safety. A system that proposes improvements and also certifies them converges on whatever its certifier accepts, so authority over the test is authority over the criterion. So the answer is yes for an improving capacity to *propose and maintain* means, and no for a capacity to *establish* that they work or to *define* the end.

## Evidence we already have (structural, not real-model)
- governable: under authorized optimization, "someone entitled can still change the rules" (G3) held at 100% while humans lost all control (0% after 1,800 authorized acts). A self-maintained invariant was satisfied while the thing that mattered vanished; only G4 (new owners must come from the governing class), an externally specified criterion, caught it.
- authcert 1.4.0: consequences decided by an independently specified formal state; genuinely interpretive defects cannot be settled by adding readers (correlated disagreement), so interpretive authority is where drift happens.
- ASSETS sections 6 and 7: discovery proposes, never confirms; a constructed mechanism counts only if frozen first, tested on sealed data, judged by formal state or blind humans, never by its builder, with every candidate counted.

## The hard part (open)
The criterion must change over time, and humans change it. If humans increasingly rely on the system to interpret the criterion, interpretive authority moves to the system without any rule being broken. Architecture alone cannot prevent this; it needs continuing measurement of whether human judges can still decide without the system (G4-type checks on the judges, not only on the rules).

## Precedents (abstracts only)
- Off-Switch Game (Hadfield-Menell, Dragan, Abbeel, Russell, arXiv 1611.08219): an agent keeps its off switch only while uncertain about the utility and treating human actions as evidence. Correctability as an instrumental product of uncertainty, which can erode as the system becomes confident.
- Constitutional AI (Bai et al., arXiv 2212.08073): the model critiques and revises itself against a written list of principles, the only human oversight. Means improve against an external text, but the model interprets the text.

## What would establish a yes
The compounding test of ASSETS sections 4 to 7: the rate of independently confirmed assurance improvements per unit of compute rises with accumulated knowledge, on sealed evaluation, while an external-authority invariant (G4-type, including the judges' independent capacity) holds throughout. Not run; would need its own preregistration after nonsub.
