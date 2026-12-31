# How contradish referees

contradish is meant to be the party others rely on to answer one question about AI systems: **does it follow a change
only from someone with the right to make it?** A referee is worth relying on only if nobody has to trust it. These are
the rules it keeps, and the commitments that let it outlive any one company, including its own.

## 1. Nothing is taken on trust

- **Every published number is recomputed from kept evidence.** Reports hold every model reply. The ledger
  (`contradish referee build`) re-derives each one and lists anything that does not re-derive as rejected, never
  scored. Anyone can rebuild the ledger and get the same digest (`contradish referee check`).
- **Answers are computed, not judged.** The right answer to every question follows from the policy in the question.
  No model grades another model.
- **Certifications are sealed in advance.** Exam rounds are generated from a seed committed to before anyone sits them
  and revealed after (docs/EXAM.md). Nobody can tune to the round, and nobody, including the examiner, can change the
  answers afterwards without it showing.

## 2. Independence

- **The referee does not sell to the parties it scores.** No model developer can pay for a better score, an earlier
  look at a round, or removal from the ledger. A developer may pay for private testing of unreleased models, but
  those results are never published as certifications, and private tests never use public round seeds.
- **Every model is treated the same.** Same rounds, same settings, same parsing, for every model in a round. Settings
  are fixed in the round before it opens.
- **Conflicts are disclosed.** Anyone who writes questions or runs rounds discloses employment, funding or equity
  relating to a scored developer. Funding sources of the referee itself are listed publicly.
- **Scores are not withheld.** A model is listed whether or not its developer asked to be tested, and whether or not
  they like the result.

## 3. The standard is separate from the tools

- **Specifications** (the standing declaration `contradish.standing/1`, the certificate formats, the exam protocol and
  the referee ledger) are versioned documents. Anyone may implement them. contradish's code is one implementation.
- **A verdict never depends on contradish's code being right.** Certificates are checked by
  `contradish/evidence_check.py`, a separate checker that imports nothing from contradish. The goal is a second
  checker written by someone else.
- **Changes to a specification** are proposed in public, open for comment for at least 30 days, and never change how
  an already published result is scored. A new version gets a new name; old results keep their old one.

## 4. Errors and appeals

- Anyone may report an error in a question, an answer or a score. Reports and responses are public.
- If a question is wrong, it is withdrawn from every result of that round, for every model, and the ledger is rebuilt.
  Nobody's score is corrected alone.
- A developer may appeal a result with evidence (a reply misparsed, say). The ruling and its reasoning are published.

## 5. Surviving the founder

Today contradish has one author. A referee that others rely on cannot depend on one person, so these are the steps,
in order:

1. **Second implementer**: an outside group writes an independent checker for the certificate and ledger formats.
2. **Outside reviewers**: at least two people outside the project review exam questions before each round.
3. **Public round schedule**: rounds open and close on published dates, so continuity does not depend on anyone
   remembering to run them.
4. **Neutral home for the specifications**: a foundation or standards body holds the specifications, so competing
   companies can adopt them without depending on a rival. The company remains free to sell certification,
   auditing and tooling built on them.

## What is not yet true

- No real model has been scored in a referee round or ledger. The first ledger with real models comes from
  `sh scripts/referee_run.sh`. Real models have been measured in separate studies (results-index.json) and in the
  authority record (docs/AUTHORITY_RECORD.md), none of them a certification.
- Steps 1 to 4 of section 5 have not started.
- The rules in sections 2 and 4 are commitments made here first. They bind only once someone outside the project can
  hold the referee to them.
- contradish certifies authorization and preserved capacity, not exercised judgment. A change can pass every check
  while the person with standing only approved what the system recommended (docs/LIMIT_possibility_not_actuality.md).
