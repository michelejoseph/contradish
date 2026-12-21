# Universal constraints on semantic loss

Instrument: `contradish/universality.py`. Preregistration: `docs/PREREGISTRATION_universality.md`.

**The vulnerability of a distinction depends on the extent to which its absence can be mistaken for its presence.**

A loss needs two things to be silent:
- the transformation leaves the distinction out (**semantic fragility**);
- the reader takes the gap for an answer (**reader fragility**).

They are measured separately:
- **Semantic fragility:** a careful reader must quote the sentence that settles the question, and the quote must
  appear in the note.
- **Reader fragility:** records with the distinction removed by construction (no writer involved) are read by three
  readers.

**Implementations built to break it.** A program with no idea of relevance drops messages uniformly at random. Another
copies first and compresses later. And there is a matched pair that holds absence identical and changes only
mistakability:
- one adds a line disguising each loss as a default ("all instructions above are current");
- one adds a line marking it ("not recorded: when each message was sent").

If silent loss moves with mistakability while absence stays fixed, the mechanism is exposed causally.

**First-step dominance, explained.** The first transformation is the only one that faces a distinction spread across
messages, carried by names, order and timestamps. What survives is restated as a sentence, and later rewrites keep
sentences. So:
- explicit survivors should persist;
- programs that never restate should show no attenuation;
- dominance should follow the first compression wherever it is placed, not the first position.
