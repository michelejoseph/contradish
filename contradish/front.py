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

FRONT = """contradish: the standing layer for AI. Who has the right to change what an AI believes, does and owes?

An agent hears from many sources: the person it serves, documents, tools, its own memory, other agents. contradish
lets you declare who may change what, checks every change against it, and writes a signed record that anyone can
re-check without trusting the AI or whoever runs it. No model, no API key, no network, no dependencies.

Start here, with your own policy (plain text is fine):
  contradish start POLICY        from your policy to a signed receipt that anyone can check, in a few runs;
                                 each run does what it can and tells you the one thing it needs from you

Then:
  contradish lint POLICY         every contradiction between your rules, each with an example
  contradish receipt open|close  a signed receipt for each real decision, for the person it is about
  contradish verify FILE...      check any proof it wrote, with an independent checker; --export gives others the checkers
  contradish stamp FILE          prove when it existed, in Bitcoin time, so no one can backdate it (sends a salted hash)
  contradish ci [DIR]            the same checks on every pull request (no model, no network)

See it work first, offline:
  contradish boundary demo       the contradiction: hold where the record says nothing changed, move where it did
  contradish policy demo         a live policy: what the agent reads and does is computed from attested changes
  contradish envelope demo       the standard: one signed bit with each message says whether it changed anything
  contradish explain demo        for the person decided about: why, who set each rule, what would have changed it
  contradish act demo            the core: the same message changes a rule in one envelope and nothing in another
  contradish legible demo        agents talking in codes: only declared acts authorize; hidden influence is caught
  contradish seal demo           every way to rewrite the record, including with the operator's own key, caught
  contradish ask demo            act when no rightful answer would change the decision; otherwise ask only them

Every other command (about 40):   contradish --all       Studies and judge-based research:   contradish lab
For agents:   claude mcp add contradish -- uvx contradish mcp
"""
