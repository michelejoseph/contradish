# The accountability floor, and the premium that grows with intelligence (corrected; see docs/FORGET.md)

> **Correction, 2026-12-16.** This page's central claims are wrong, and docs/FORGET.md replaces them.
>
> - The floor is not H(A | K_V) over the whole act history. It is zero-error functional compression: ⌈log₂ χ⌉ of the union of the characteristic graphs of everyone with a right to establish something, each with what they retain.
> - Prediction is not side information. Probabilities do not enter the floor.
> - The premium does not necessarily grow with intelligence. The system's knowledge does not enter the floor at all.
> - A commitment helps only a party that can open it.
>
> What follows is kept as written, as a record. Its numbers are correct average-case code lengths for its mixture model, and the predictive-summary figures stand as an illustration. Its interpretation does not stand.

An intelligent system compresses its experience: it summarizes, writes memory, hands off its work and compacts its context. It can compress away almost everything. What it cannot compress below a fixed size is the record of the acts its decisions relied on, if those decisions are to stay accountable. That size does not fall as the system becomes more capable, and the distance between what the system could compress and what it may compress grows.

```
contradish premium demo                 # the sweep over capability, and the exact checks
contradish premium theory               # exact, over every act history of a small world
contradish premium run --out r.json     # [--cases N] [--seed S] [--tau T]
contradish premium check r.json         # independent re-derivation, standard library only
```

## The property

**Accountable.** A note is accountable when a verifier who does not trust the system can tell, from the note and the verifier's own knowledge K_V, which acts A the system's decisions relied on. Accountability rules out the system checking itself.

**The floor.** Any accountable note satisfies |N| ≥ H(A | K_V). The system's own knowledge K_S does not appear.

*Proof.* Suppose a note is shorter than that. Then, by counting (the source-coding argument; in the worst case, by pigeonhole), two act histories that agree on everything the verifier has map to the same note. If they authorize different decisions, they are a witness pair with the verifier as the reader. The verifier must get one of them wrong, so that decision cannot be checked.

**The premium.** The premium is H(A | K_V) − H(A | K_S): the compression the system has available and may not use. Whenever the system knows at least what the verifier knows, conditioning on more cannot increase entropy, so the premium is never negative. It cannot fall as the system's knowledge grows, and it is zero when the system knows exactly what the verifier knows. In the demo, a more capable system is one whose model of the acts uses more private information. Its premium rises from 0 to about 96 bits over 400 decisions, while the floor stays at about 330 bits.

**The trap.** A system can spend the premium anyway in two ways, and both look harmless on accuracy metrics.

1. **Compress the acts with its own model.** The note is lossless, but only to someone who holds the system's private knowledge. `premium theory` exhibits a note that the system's optimal code writes for one act history under one private state, and for a different history under another. The verifier cannot see the private state, so it cannot tell which acts happened.
2. **Record the predicted act where the system is confident.** An example is a summary that writes "consented" because consent was likely. Every such entry is unverifiable, and some are false.

   In the demo, a summary that does this at 90% confidence:
   - at middling capability, replaces 50 acts, half an act of them expected false;
   - at full capability, replaces 154 acts, 4.6 of them expected false.

   The more capable the system, the more acts it is confident enough to replace. Each false entry is a decision taken on consent nobody gave, and nothing in the note marks which ones they are.

## What is classical and what is not

**Classical.** The math is classical: Slepian and Wolf (1973) showed that the rate a code needs depends on the side information available at the decoder.

**What this adds is the identification.**
- **Accountability fixes the decoder.** The decoder must be the verifier, not the system. That makes the floor a property of who is entitled to check, not of how intelligent the compressor is.
- **The premium therefore has a direction.** It grows with capability. More capable systems face more pressure to spend it, and the most natural way to spend it, recording what was probably decided, is the silent loss that docs/PREREGISTRATION_retention.md measures in real models.
- **It fits the ladder.** In docs/LADDER.md, constituted facts are exactly the part whose floor the verifier sets. Discovered facts can, in principle, be re-derived from the world by anyone with access.

## Limits

- **What the floor constrains.** The floor is on what must be carried or committed to. A short commitment pointing to an external record (docs/SEAL.md) satisfies the verifier, but the system must then consult the record to decide. The floor sits in what must be available, not necessarily in what is in context.
- **Who counts as a verifier.** K_V depends on who is entitled to check. That is a choice of governance, and the floor moves with it: a verifier entitled to more knowledge permits more compression.
- **The demo world is small and stylized:** one binary act per case, independent acts, and capability modelled as a mixture toward the true rate. The general statements (the floor, and the premium never falling as the system's knowledge grows) hold beyond it. The specific numbers do not.
