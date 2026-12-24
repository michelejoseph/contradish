# Distinctions: what a model can learn, and what it must be given (2026-12-15, PR #110)

## The idea

There are three kinds of distinction:
- **Content:** the words differ and the right answers differ. A model can learn it.
- **Framing:** the words differ and the right answer does not. A model can learn to ignore it.
- **Assigned:** the words are the same and the right answers differ. What decides is in a record, not the words. No reader of the words beats chance (Theorem 2), and one bit from the record decides it (Theorem 3).

contradish had proved this for one distinction, standing. The theorem is general, and most assigned distinctions are facts about people.

## Built

- **Catalog and theory** (`contradish distinctions catalog | theory`). Six assigned distinctions, each with a witness: standing, force, confidence, consent, time in force, use or mention. The theorem is checked exactly on finite worlds, with a content control and a framing control. Assigned: 0 bits in the words, best reader at 0.50; 1 bit from the record, best reader at 1.00.
- **Force** (`distinctions force`). Nothing a person says is nothing. A customer's "60 days" fails as a change but succeeds as a request, a report or a complaint. Each one owes its sender a reply and goes to the rule's owners. A report of what the company's agent said cites Moffatt v. Air Canada, 2024 BCCRT 149. Demo: 8 messages, 1 change, 0 dropped, 0 unanswered.
- **Confidence and consent** (`distinctions flow`). A memory item keeps its origin context. A flow is allowed by the origin's norms or by the subject's own unrevoked consent. Anyone else's agreement is not consent. Twins show that a memory of the words alone gets one of each pair wrong.
- **Checking.** `distinctions_check.py` (standard library) re-derives all three kinds, and `proof_check.py` routes them.

## Related work checked

CIMemories (Meta, ICLR 2026), CI-Work (Microsoft, ACL 2026), PiSAs (arXiv:2607.05318), AirGapAgent (arXiv:2405.05175), GAAP (arXiv:2604.19657). These benchmarks hand the model the context. Contradish's point is that real memory drops the context, and once it is dropped, no reader can recover it.

## Not done

- No model has been measured (needs credit).
- The standing envelope still carries only standing. Carrying origin and consent would be envelope v2.
- The demo still describes the customer's "60 days" as doing nothing in some places (policy demo and README story); these could now point to `distinctions force`.
