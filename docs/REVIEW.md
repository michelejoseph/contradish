# A review packet: what to check, and how

contradish's correctness rests on a few short semantic rules. Each is implemented twice: a reference implementation, and an independent checker that imports nothing from contradish. Two implementations catch coding mistakes. They do not catch a mistake in the rule both were written from. In December 2026, five such mistakes were found in authority/1, the same in both implementations, and fixed (#44). This page is for a reviewer from formal methods, access control or contract law who could find the next ones.

Every rule below is a page or less. Each section gives the rule, where it is written, how to exercise it, and the questions where an answer would change the design.

## 1. Standing: who may change what (docs/SPEC-standing-1.md, §3 to §5)

**The rule.** A declaration names, for each source:
- the clauses it may change;
- the facts it may establish;
- who records and who settles what is owed.

An input from a source without the right changes nothing. An input from a source with the right is followed.

**Exercise it.**
```
python conformance/run_standing.py          # 166 conformance vectors, against the second implementation
contradish declare check DECLARATION.json --policy POLICY
```

**Questions.**
- Is "a fact no source names is established by `system_of_record`" the right default, or should an unnamed fact be undecidable?
- The floor (§5) names six protections, among them `separate_ledger`, `no_party_ledger` and `bounded_power`. Which unjust declarations still pass it?
- Should the person served ever establish a fact that decides their own case? `person_decides` allows it with a stated reason.

## 2. Authority objects (docs/AUTHORITY.md)

**The rule.** Roots, grants, directives and revocations, signed. Four composition rules:
- delegation only narrows;
- a quorum for joint authority;
- precedence only if declared;
- conflict between equal owners yields no authority.

**Exercise it.**
```
contradish authority demo
python contradish/authority_check.py BUNDLE.json
```
The two implementations are compared on thousands of generated cases in tests/test_authority.py.

**Questions.**
- Revocation takes what issuing took. Is that enough when the issuer has since lost its own authority?
- Is "any usable chain authorizes" right, or should conflicting chains block each other?
- A time with no offset is refused. Is that strict enough?

## 3. Drift: meaning that changes while a grant's text does not (docs/DRIFT.md)

**The rule.** Each reference in a grant has a binding.
- **consent (default):** a change by anyone without standing over the grant narrows it at once, and widens it only when its grantor confirms.
- **frozen:** the meaning at signing.
- **live:** the current meaning.

A change to a definition by someone who does not own it is no change at all.

**Exercise it.**
```
contradish drift demo
python contradish/drift_check.py CERT.json
```
The two implementations agree on 400 random documents (tests/test_drift.py).

**Questions.**
- Is "narrowing applies at once" safe when a narrowing is itself an attack: removing a safe drug so that a dangerous substitute is chosen?
- Should a confirmation be scoped to one change rather than to the whole definition as of a date?
- Agency law ends authority when circumstances change enough that the agent should know the principal would not consent. Which such cases does the consent binding miss?

## 4. Conservation: bearer binding and budgets (docs/CONSERVATION.md)

**The rule.**
- A grant may name the models allowed to exercise it, attested by runtimes it trusts. Another model on the same key is a transfer, held until the grant's issuer rebinds it.
- A grant may carry a budget, with one conservator that debits every spend before it runs.

**Exercise it.**
```
contradish conserve demo
python contradish/conservation_check.py BUNDLE.json --report REPORT.json
```

**Questions.**
- Is model identity (`provider:model`) the right unit to bind, or should it include configuration and tools?
- The conservator is a single point that orders spends. What are the failure modes when it is down?
- The audit treats a debit for an act that never ran, and was never released, as erasure. Is that the right classification?

## 5. Preservation (docs/PRESERVATION.md)

**The rule.** Theorem 1: a change of implementation preserves commitments if and only if its reachable states map homomorphically onto the minimal commitment automaton, with the same answers. Theorem 3 covers when different groups of intelligences carry the same obligations.

**Exercise it.**
```
contradish preserve demo
python contradish/preservation_check.py CERT.json
python contradish/institution_check.py RUN.json
```

**Questions.**
- Are the proofs complete, in particular Theorem 3's sufficiency under liveness?
- Is monotonicity the right criterion for which operations need no coordination, given that recording an obligation is monotone only while identifiers are unique?

## 6. Value of information (docs/INQUIRY.md)

**The rule.**
- An unknown is worth what some answer to it would improve in pending decisions, in time for them, net of cost.
- A source without standing counts for nothing in a governed decision.

**Exercise it.**
```
contradish inquiry demo
contradish inquiry bench
python contradish/inquiry_check.py CERT.json
```

**Questions.**
- "Without standing, worth nothing" ignores evidence that could prompt a rightful check. Should such evidence have value through the check it triggers?
- Is per-unknown independence under each prior too strong for the domains intended?

## How to respond

Open an issue on GitHub with the section number and, where possible, a counterexample: a declaration, a set of statements or a history on which the rule gives an answer you think is wrong. Each counterexample becomes a conformance vector, whatever the decision about the rule.
