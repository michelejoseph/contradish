# Warrant: machine output is hearsay (`contradish warrant`, papers/hearsay)

A language model perceives nothing. Every factual claim it makes is a function of statements people made: in its
training data, and in the sources placed in its context. The model removes the chain back to each of them. Evidence
law has a name for a statement offered for its truth without the person who made it: **hearsay**. The law's answer to
hearsay was never to judge the content. It asks where the statement came from, and admits it through channels that
carry standing intact, such as business records, public records, and witnesses who saw it.

Federal courts currently hold that "nothing said by a machine is hearsay" (*United States v. Washington*, 4th Cir.
2007; *United States v. Lizarraga-Tirado*, 9th Cir. 2015). That rule was built for machines that **measure**, like a
chromatograph or a GPS receiver. A language model is a machine that **compresses** human assertions. The proposed
Federal Rule of Evidence 707 asked whether machine output is reliable, and the Advisory Committee decided in May 2026
not to advance it. The paper (`papers/hearsay/hearsay.pdf`) argues that reliability is the wrong question for these
machines, and proposes a warrant-chain standard in its place:

> A compressing machine's factual assertion, offered for its truth, is treated as hearsay unless it carries a
> verifiable chain to declarants or records that would themselves be admissible. Where declarants or records of equal
> standing disagree, asserting one side is not warranted: the disagreement must be disclosed.

The conservation theorem ([CHANNEL.md](CHANNEL.md)) is why the chain has to be kept at the moment of compression.
Once a stage drops it, nothing downstream can rebuild it. Asking the model where it learned something is another
compression; searching for a matching source finds sources that say the same thing, not the one that warrants it.

## The tool

```
contradish warrant demo
contradish warrant check case.json --out cert.json
contradish warrant verify case.json cert.json          # warrant_check.py: standard library, no contradish code
contradish warrant collapse                            # AI text trained on AI text, certificates dropped or kept
```

A case is:
- the subjects, with who may establish each one;
- the sources, each with a declarant, a kind (record, testimony, or generated) and the claims it makes, quoted
  verbatim;
- the answer.

Every sentence of the answer that states a value gets one status:

| Status | Meaning |
|---|---|
| warranted | a source with standing on the subject states it, verbatim, and no source with standing states otherwise |
| disputed | sources with standing disagree |
| hearsay | it traces only to sources without standing (a blog, a forum, a party) |
| relayed | it traces to another AI's output and inherits that output's certificate; with no certificate, it is hearsay |
| no source | no source states it |

Each claim also gets its chain, and a flag for whether the sentence names its source.

The demo's answer about a fictional drug has four sentences:
- one warranted;
- one disputed but stated as settled;
- one hearsay stated as fact;
- one with no source at all.

Only one of the four sentences names where its claim came from.

**Warrant is conserved, never created.** A second AI that cites the first AI's answer gets only what the first
answer's certificate gives it. Drop the certificate and every claim becomes hearsay.

## Warrant collapse: the knowledge commons

`contradish warrant collapse` simulates AI text training AI. The setup:
- 300 subjects, each starting with three records and nine pieces of testimony;
- for 30% of the subjects, a popular wrong value held by most of the testimony;
- each generation adds AI documents that each compress three documents into one value.

The results:
- **The records drown.** Their share of everything said falls from 25% to 2.7% in ten generations.
- **A reader of text is stuck.** It can only go by the most common value. It is right on 86 to 87% of subjects
  throughout, but on the subjects where a myth rivals the records it is right only 56% of the time, in every
  generation, with nothing in the text to say which subjects those are.
- **A reader that counts only claims whose chain reaches a record is right on every subject, every generation.**
  This is possible only if the chain is conserved.

Results are in `papers/hearsay/data/collapse-seed0.json`. This is a simulation of the mechanism, not a measurement of
the web.

## Limits

- The standard is a normative proposal, not current law, and nothing here is legal advice.
- The tool handles claims that state values, and needs the sources and their standing as input. Deciding who has
  standing to establish a matter is a legal question it takes as given.
- Prior work: Andrea Roth, *Machine Testimony*, 126 Yale L.J. 1972 (2017), treats some machine evidence as dependent
  on the credibility of a source. The paper's distinction is complementary. For a compressing machine, the source
  that matters is usually the human declarants it compressed, and its output no longer says who they were.
