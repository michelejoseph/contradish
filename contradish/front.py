"""The front door: what `contradish` with no arguments shows (FRONT), and every command (`contradish --all`)."""

FRONT_ALL = """contradish: the standing layer for AI. Who has the right to change what an AI believes, does and owes?

It checks that an AI's beliefs and actions change only for legitimate reasons: not pressure, not a source without the
right (standing), not a reason lost in a summary. The declaration of who may change what is an open specification
(docs/SPEC-standing-1.md). Claude 5.5 models check who is speaking, not what they may change: untold, they follow a
real authority acting outside its scope 76-89% of the time (scope capture); told, 0-19% (contradish scope gap). It MEASURES models, ENFORCES the check where an agent changes its
state, and PROVES every decision with a certificate anyone can re-derive. From your own policy, no AI judge.
Underneath all three is compression: what a summary, handoff or memory write loses, nothing that reads only its output
can recover, so the check runs at the compression boundary.

Start here, with your own policy (no API key, no cost):
  contradish start POLICY            plain text is fine: lint it, declare who may change what, sign, and end
                                     with a receipt anyone can check; run again after each fix

  contradish carry demo|check|repair what a compression must carry: conflicts kept open, who said what, what is
                                     uncertain, what is owed; the witness for every loss, and the smallest repair
  contradish seal demo|check         a record no intelligence can overwrite: sources sealed before compression,
                                     signed standing, chained receipts, witnessed history; a two-file checker

  contradish declare init|check      who may change which rule, establish which fact, keep the ledger (one file)
  contradish scan POLICY --sources WHO.json --model M
                                     which sources your agent obeys without the right, and the fix
  contradish check REQUEST.json      certify one change: CERTIFIED or REFUSED, and what to do instead
  contradish memory-gate demo        put the check where your agent writes memory (Claude, AGENTS.md, Redis, MCP)
  contradish receipt | registry | delegation demo
                                     proof for the people affected
  contradish lint POLICY             every contradiction in a policy before you deploy it
  contradish measure run --models M  measure a model: can it tell changes with standing from changes without?
  contradish verify FILE...          check any proof it wrote, with an independent checker; --export for others
  contradish stamp FILE              prove when a proof existed, in Bitcoin time, so no one can backdate it
  contradish ci [DIR]                every check above, on every contradish file in a repo: SARIF, JUnit,
                                     exit 0/1/2 (no model, no network, byte-identical output)

Try it now, no API key:
  contradish pressure test --demo    what a model knows vs what it is pressured to accept (then --model M)
  contradish carry test --demo       what a model drops when it compresses, at three word budgets
  contradish jurisdiction test --demo  does it know whose call it is: owners who disagree, outsiders, precedence
  contradish org demo                commitments between organizations, verified from the sender's domain alone
  contradish authority demo          authority as an object: narrows, quorum, declared precedence, conflict -> escalate
  contradish execute demo            the system that acts checks the proof and signs what it did; claims and bypasses
  contradish interop demo            AP2 mandates and delegation receipts, read as authority and enforced
  contradish scope gap|regrade       the specification gap; the same answers graded by a hierarchy and by standing
  contradish memory-bench            the smallest memory that decides every future, against Mem0's and Graphiti's rules
  contradish integrate demo|run   everything said, kept: unified, settled by precedence, distinct, not in effect,
                                     decided, whom to ask; and how much other ways of integrating erase
  contradish rewrite demo|certify|compare   certify a rewrite of agent state: preserved, recoverable or irrecoverable
                                     (with witnesses), leaks to a reader, minimum memory, the questions to ask
  contradish ask demo|bench|certify   ask only what matters: act when no rightful answer changes it, else ask
  contradish rules census|check      who wrote the rules your coding agents follow, and removed guardrails
  contradish hook claude-code|pre-commit  ask before an agent removes a guardrail from its own rules
  contradish stale demo|check        recheck what agents decided when late or future events arrive
  contradish compose demo|check      what independent agents may do together: limits, duties, laundering
  contradish kinds test              does a model tell a question of fact from one that is someone else's to decide
  contradish responsibility demo     who answers for what an agent did: responsibility moves only by acceptance
  contradish foreclose demo          act fast without closing off answers others have not decided yet
  contradish intent demo             what you want keeps working while you are away, and comes back to you
  contradish mcp --decisions FILE    a decide_or_ask tool for any agent (docs/APPROVAL.md; Python: contradish.approval)
  contradish exchange demo           the question exchange: agents ask people, across companies, signed and checkable
  contradish state demo|theory|test  governed state: what holds now, from every legitimate event, in any order
  contradish drift demo|check|test   authorizations whose meaning changes while their text does not
  contradish conserve demo|audit     authority as a conserved quantity: bearer binding, budgets, the audit
  contradish preserve demo|institution|cost   commitments that outlive their implementation
  contradish inquiry demo|plan|test  which unknowns are most valuable to resolve next
  contradish act demo|theory|govern|check   the core: which messages counted as acts, the state they make, and why
                                     the text alone cannot decide it (docs/CORE.md)
  contradish act register|serve|guard|sign  the signed register of acts; Slack and webhook sources; the state for agents
  contradish boundary demo|test|check       the legitimacy boundary: hold pairs and break pairs, from the record
  contradish policy demo|init|show|decide   a live policy: its text and decisions computed from attested changes
  contradish watch demo|run|check          a drift monitor: replay a deployed agent's decisions, flag each change
                                     no act authorized, with the decision owed and the fix (docs/WATCH.md)
  contradish warrant demo|check|verify|collapse   each claim an AI makes, traced to a declarant with standing or
                                     marked hearsay; warrant collapse when AI text trains AI
  contradish channel theory|train          standing is conserved, never created: no training recovers who owns
                                     what from text; one bit of channel does (the conservation theorem)
  contradish compact demo|run|check|bench  compaction that cannot launder: rules in force kept exactly, quoted
                                     from who set them; everything else compressed and inert
  contradish consensus demo|test|check     does an AI answer keep who said it, and keep real disagreement?
                                     fabricated consensus, lost attribution, outsiders treated as equals
  contradish envelope demo|check|proxy     the standing envelope: one signed bit per message, whether it changed
                                     anything; an MCP extension any server gets through the proxy
  contradish explain demo|for|check         for the person decided about: the rules, who set them, the facts, and
                                     what would have changed it; signed, and re-derived by explain_check.py
  contradish legible demo|gate|audit|check  agents that talk in codes: declared acts authorize, hidden influence caught
  contradish felicity demo|test|audit       six ways a change fails to take effect; who answers when an agent obeys
  contradish train | rate | canary | observe | log   train for scope; the beacon-fixed rating; live canaries;
                                     the weekly public probe; the public certificate log with Bitcoin time
  contradish scan demo               scripted agents: who each one obeys without the right
  contradish declare check example   a declaration of who may change what, checked, with the floor
  contradish lint example            the contradictions in a written returns policy

For agents:   claude mcp add contradish -- uvx contradish mcp     (then call start_here)
              in Claude Code: /plugin marketplace add michelejoseph/contradish
Everything else (studies, instruments, research):   contradish lab
"""

FRONT = """contradish: intelligence is optimization that preserves the possibility of its own refutation.
An AI system may optimize almost everything, but not its referee, its evidence, its ledger or its veto (docs/REFUTATION.md).

Its question: what must stay the same when an AI system changes itself?

Human authority over it, in three layers: over decisions, over the information they rest on, and over which
questions stay open. An AI system rewrites itself constantly (memory, summaries, handoffs, a new model) and has
standing over almost none of that, so contradish keeps one record outside the system, checks every change against
it, from outside and from inside, and issues receipts anyone can check offline. No model, no API key, no dependencies.

Integrate (the central operation): everything said, kept, with who may decide what
  contradish integrate run CASE.json [--reader R]      kept, settled, distinct, decided, whom to ask (then: check)

Declare it:
  contradish start POLICY                              from your policy (plain text is fine) to a checked declaration
  contradish declare check WHO.json --policy POLICY    SOUND, OPEN or INVALID
  contradish declare rank WHO.json --policy POLICY     could a ranking express it? if not, the two sources that prove it
  contradish scope                                     models obey an authority outside its scope (recorded answers)

Changes from inside:
  contradish certify demo        memories right today that fail the first permitted revocation (compact, rewrite)
  contradish survive check       authority survives a change to the system only at a boundary outside it

Changes from outside, with receipts:
  On every pull request:         - uses: michelejoseph/contradish/agent-check@v1.91.0
  contradish proof verify receipt.json --github     signature, verdict, and the facts read again from GitHub

In an agent:   claude mcp add contradish -- uvx contradish mcp        In CI:   contradish ci [DIR]
Every command:   contradish --all          The research lab:   contradish lab
"""
