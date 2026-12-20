# Purpose, not substrate: does what a transformation is for decide what it destroys?

Instrument: `contradish/purpose.py`. Preregistration: `docs/PREREGISTRATION_purpose.md`. Builds on
`docs/FRAGILITY.md` (where the transformation explained 47-57% of which distinctions were lost, the system 13-19%).

**The hypothesis.** The purpose of a transformation produces a predictable pattern of information loss, whatever
performs it, model or person. An intelligence discards information according to its present objective (to hand off,
to remember, to summarize, to continue), even when that information is indispensable to a future one.

**Two tests in one design:**

1. **Substrate independence.** People write the same summaries, memory notes, handoffs and compactions from the same
   work-session logs as models do. If purpose decides, the frozen fragility profile learned from Claude models
   predicts which distinctions *people* lose.
2. **Targeted protection.** If the profile is right about which distinctions a purpose destroys, requiring fields for
   exactly those should protect them better than requiring the same number of fields chosen without the profile.

## Conditions

| Condition | Instruction |
|---|---|
| Free | the purpose's instruction alone (200 words) |
| Targeted | plus two required fields for the two distinctions the frozen profile predicts this purpose destroys most: summary → disagreement, order; memory → consent, timing; handoff → consent, timing; compaction → timing, disagreement |
| Control | plus two required fields drawn at random from the same pool of nine (the five distinction fields and four generic ones: goal, open tasks, files, decisions), without the profile |

## Design

144 fresh matched pairs (24 of each kind: standing, order, disagreement, consent, timing, and content as a control),
each assigned to one of the 12 purpose × condition cells (two pairs of each kind per cell). A pair's two twins are
written by different writers, and a fixed reader (claude-sonnet-5-5) answers each twin's question from its note; a pair
is retained only if both are answered correctly. **Humans:** 24 participants, each writing 12 notes, one per cell
(about an hour). **Models:** the same 288 notes, written by each model.

`python3 -m contradish.purpose packets` writes one self-contained HTML form per participant: the instructions, a short
consent paragraph, the twelve logs with a word counter, and a button that saves the notes as a CSV file. Nothing
identifying is collected. No AI tools are to be used.

## What the stand-ins show

`python3 -m contradish.purpose validate`: a writer whose losses follow the purpose profile gives a positive rank
correlation with the profile (0.50); a writer whose losses follow its own idiosyncrasies gives a negative one (−0.48).
Targeted fields beat free writing on the predicted-fragile kinds for the purpose-driven writer (+0.44). **Power is
limited:** 16 pairs per condition on the protected kinds per substrate, so the targeted-versus-control contrast needs
pooling across substrates or a larger human sample to be decisive.

## Practical stakes

If purpose decides what is destroyed, protection belongs in the transformation, not the system: a handoff template with
consent and timing fields protects those distinctions whoever writes it, and replacing a model with a more capable one
will leave most of the loss pattern in place.
