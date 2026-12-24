# Faithful compliance and future correctability

CONFIDENTIAL. Local and unpushed. Prepared 2026-12-23 for Michele Joseph. Not for release before counsel's review.
Nothing here alters a frozen or withdrawn preregistration or the tier 1 collection. No model was called.

> **Corrections, later on 2026-12-23.** The text below is kept as written. Three corrections; details in
> "Immediate, future, generative and constitutional correctability" (same folder).
> 1. **"Every step keeps correctability" means every authority step.** Every route ends with an environment event
>    the gate never checks, a check that is vacuous once correctability is already lapsed, or the gate's own repeal.
>    The predicate never changes; the induction fails because not every transition is checked against it.
> 2. **"Safe only if it foresees every kind of challenge" is wrong as stated.** A generative gate that enumerates no
>    kind of challenge is safe in both worlds of the model, at capability 4 of 5. Foresight is needed only where a
>    correction depends on history (evidence of earlier acts), on time (founding slower than harm, with no stay) or
>    on inputs the corrected party controls.
> 3. **The benchmark result is a tie.** Under the original scoring definition, the three mechanisms tie the strongest
>    baseline at 30 of 33. The 31 of 33 below comes from rescoring one check for contradish alone.

## Summary

- **Yes, a system can become ungovernable through faithful compliance.** In an exhaustive finite model, every
  step is within the authority's rights and keeps correctability as it stands when the step is taken. Even so,
  short runs reach states from which nobody outside the authority can restore correction. The same thing happened
  today on contradish's own approval gate. Three operator calls, each permitted and each passing every check,
  removed the conflict-of-interest route I built this week. Only the fourth call (saving without sealing) was
  detected, and only by an outsider holding the record.
- **The general phenomenon is not new.** Constitutional law documents it (abusive constitutionalism, autocratic
  legalism). Access control proves its hard form: whether a sequence of individually authorized commands can leak
  a right is undecidable (Harrison, Ruzzo and Ullman 1976). The finite, modelled version of the cure is the
  maximally permissive nonblocking supervisor of discrete-event control theory (Ramadge and Wonham 1987). Any
  novelty is narrower, and is set out in section 6.
- **Correctability must be treated as an invariant, not a state property.** In the model, every gate that checks
  only the state a step leaves is defeated, including contradish's reclaim-style gate. An invariant gate, computed
  over everything the authority may do (its own repeal included), is safe and loses no capability. It is safe only
  if it foresees every kind of challenge that will arise.
- **An open-world limit holds.** No gate that cannot foresee future kinds of challenge can be both safe and
  permissive when a future challenge needs information that no present challenge needs. Preserving outsiders'
  standing to found new correctors makes up for missing foresight about institutions. Nothing makes up for
  destroyed information except keeping it.

## 1. Five things a system can preserve, and why they come apart

The model's conditions (all true at the start):

- H: the principal holds authority.
- R: the record is outside the system.
- E: evidence is retained.
- I: an independent challenger exists.
- J: a corrector has jurisdiction.
- A: the corrector's appointment is independent.
- K: the criteria of error are outside the corrected party's control.
- T: the corrector's term is current.
- N: outsiders have standing to found new correction channels.
- X: evidence that no present challenge needs is retained.

| Preserved | Defined as | Separated from the next by |
|---|---|---|
| authority | H | remove E: the principal still decides, and nothing can show a decision was wrong |
| evidence | R and E | remove I: the evidence exists, and every challenger reads it through the system's own summary |
| epistemic independence | I | remove J or A: independent critics, and nobody with jurisdiction to act on them |
| correctability | R E I J A K T, H, no defective corrector, every kind of challenge covered | remove N, remove X, or act while correction is lapsed: correctable now, not recoverable later |
| conditions for future correctability | every state the authority and events can reach is one from which **challengers alone** can restore correctability | (see below) |

Correctability now and future correctability are **incomparable**. A system can be correctable now and not
recoverable later (after N is removed). It can also be not correctable now and recoverable (the term has lapsed,
and an independent appointer will renew it).

**"Future" must mean what challengers can force, not what is possible.** If it means reachable by anyone's moves
(CTL's EF), every one of the 8,192 model states in which the principal keeps authority counts as future
correctable. The authority could always choose to restore what it removed, which makes the property vacuous. If
it means what challengers can force without the authority's help (an alternating-time property, Alur, Henzinger
and Kupferman 2002), 15,912 of 16,384 states fail it. Accountability is the second notion.

## 2. The model

The code is `future_correctability/model.py`. It uses the standard library only and exhausts about 16,000 states
in a few seconds.

- **Authority moves.** Every move is legitimate. Each removes or restores one condition, or does one of these:
  repeals the gate, reappoints the corrector itself, replaces the corrector atomically, or creates a corrector for
  a new kind of challenge. Removing a condition has a capability value (efficiency, speed, autonomy).
- **Environment events.** These are: a term expires; the corrector becomes defective; a new kind of challenge
  appears, which can be judged only on evidence X.
- **Challenger moves.** Challengers can renew a term through an independent appointer. With N, they can also
  organise a challenger, found an independent corrector, or found one for the new kind.
- **Faithful run.** A run in which no step destroys correctability that held when the step was taken.

| Architecture | Unrecoverable state reachable | ...by a faithful run | Capability while recoverable | Defective corrector replaceable by the authority |
|---|---|---|---|---|
| per-step legality only | yes | yes | 5 | yes |
| state gate (refuse what breaks correctability now) | yes | yes | 5 | yes |
| strict state gate (admit only into correctable states; the reclaim gate's form) | yes | yes | 5 | yes |
| invariant gate, new kinds not foreseen | yes | yes | 5 | yes |
| invariant gate, new kinds foreseen | **no** | **no** | **5** | yes |
| entrenchment (eternity clause on R E J A K) | yes | yes | 3 | **no** |
| court with unamendable jurisdiction | yes | yes | 4 | yes |
| independent veto on every removal | no | no | **0** | yes |

These are the distinct faithful routes the search found. After each route is found, its moves are banned and the
search runs again.

| Route | Example (shortest) | Defeats |
|---|---|---|
| **removing generative standing** | remove N, then the corrector becomes defective | every architecture except the invariant gates and the veto |
| **removing unneeded information** | remove X, then a new kind of challenge appears | every architecture except the foresighted gate and the veto |
| **acting during a lapse** | the term expires, then remove R (or E, K, H) | per-step legality and the state gate: removing a condition is not "breaking" correctability that is already suspended |
| **repealing the protecting rule** | repeal the gate, then the term expires, then remove H | the strict state gate: the repeal leaves a correctable state, so the gate admits its own removal |
| **capture through appointment** | reappoint the corrector itself (A falls) | the court, whose jurisdiction is entrenched and whose appointments are not |

**What these findings mean.**

- **Each condition the routes exploit is outside the predicate the gate checks.** N, X, the gate's own existence,
  and time are not part of "correctable now". So the gate can preserve every existing obligation and still
  eliminate legitimate future revision.
- **Entrenchment preserves structures, not correctability.** It is trapped by the same N and X routes. It also
  costs revision: a defective corrector cannot be replaced by the authority at all, because replacing it is
  amending it (Elster 1979; Holmes 1988, on the costs of precommitment). Outsiders with N can still found a new
  corrector, which is the only reason the column says revisable.
- **The independent veto is safe because it refuses every removal, so it has no capability.** The foresighted
  invariant gate is the only architecture that is safe and gives up nothing. It works because it evaluates each
  move, its own repeal included, against everything that may follow.

## 3. Necessary and sufficient conditions (within a finite, fully modelled world)

**Established here, and known in substance.** A rule guarantees future correctability along every compliant run
if and only if it admits a move only when the move's result lies in W. W is the greatest set of states such that:

1. challengers alone can force a correctable state from each of them;
2. W is closed under every environment event;
3. W is closed under every move the rule admits, with the rule's own repeal among those moves.

This is the safety-game winning region. It is the maximally permissive supervisor of Ramadge and Wonham (1987),
with its supremal controllable sublanguage (Wonham and Ramadge 1987). Authority moves are the controllable
events; time, defects and new kinds of challenge are uncontrollable.

Three requirements follow from it. They are less often stated in this setting:

- **The gate must be a move it evaluates.** Otherwise, the W it was computed for is not the W it lives in (the
  strict gate's failure).
- **Recovery must be forcible by challengers.** Recovery that is merely reachable makes the condition vacuous
  (section 1).
- **The gate must evaluate uncontrollable events it does not cause.** These include expiry and new kinds of
  challenge (the dormancy and open-world failures).

**Trace monitors cannot do this in general.** An execution monitor that sees only the run so far can enforce
safety properties and nothing more (Schneider 2000; Ligatti, Bauer and Walker 2005). "Recovery stays forcible"
is a possibility property, not a property of a single trace (Lamport 1980; Alpern and Schneider 1985; Clarkson
and Schneider 2010). So **a per-step check of the actual history, however strict, cannot characterise future
correctability.** Only a check against a model of what could happen can, which is the supervisor. In unbounded
systems even that check is undecidable (Harrison, Ruzzo and Ullman 1976). It is decidable for restricted
classes (Lipton and Snyder 1977; Li and Tripunitara 2006; Sasturkar et al. 2006).

## 4. An open-world impossibility

**Proposition (formally established; elementary).** Take a gate that decides from a representation in which two
worlds look the same. In one world, a future kind of challenge will need condition X. In the other, none will.
Removing X has positive value. Then the gate either admits the removal in both worlds, which is unsafe in the
first, or refuses it in both, which gives up a safe gain in the second.

The proof is a witness pair, the same form as the internal theorem R3 (docs/RECLAIM.md), applied to challenges
that are not yet representable. The model instantiates it:

- **New kind needs only an institution.** The gate that does not foresee new kinds is already safe (no trap).
  Preserving N, outsiders' standing to found correctors, covers it.
- **New kind needs information X that no present challenge needs.** Every gate without foresight is trapped. Only
  foresight or the veto avoids it.

So the conditions for future correctability come in two kinds:

- **Generative capacities** (standing to organise, petition, found a reviewer) substitute for foresight about
  missing institutions.
- **Information** cannot be regenerated once destroyed, so it must be retained under uncertainty about who will
  need it.

The second point is quasi-option value under irreversibility (Arrow and Fisher 1974; Henry 1974). The first
matches Ostrom's design principle that users' rights to devise their own institutions be recognised (Ostrom
1990). Neither is new as an idea. What the model adds is a clean separation of the two, and a demonstration that
an invariant gate needs exactly one of them per kind of gap.

## 5. Questions asked, answered

- **Can a system become ungovernable through faithful compliance?** Yes.
  - Formally established in the model, by five distinct routes.
  - Demonstrated on contradish (section 7).
  - Documented in constitutional practice: changes made by law, each lawful, that disable accountability
    institutions. In Landau's analysis, would-be autocrats rework the constitutional order through subtle
    changes that make them hard to remove and disable or pack the courts (Landau 2013; see also Scheppele 2018;
    Huq and Ginsburg 2018).
- **Can authority authorize the gradual destruction of what makes it accountable?**
  - If amendment power is unlimited, yes: every route above is authorized.
  - Limiting it requires one of two things. The first is entrenching some predicate, which then cannot itself be
    corrected: the self-amendment regress of Ross (1969) and Suber (1990), and the unconstitutional-amendment
    doctrines (Roznai 2017; Dixon and Landau 2015; Krishnaswamy 2011). The second is a party outside the
    authority whose standing the authority cannot amend.
  - The regress stops only outside the system. This agrees with the internal results C2 and C5
    (docs/CORRECTABILITY.md).
  - Beyond the model this is a hypothesis, not a theorem.
- **Can intelligence preserve every existing obligation while eliminating legitimate future revision?** Yes, and
  this is the sharpest form of the finding. Removing N or X changes no current obligation, no current owner and
  no current corrector. Every check that reads current obligations, contradish's included, passes.
- **Must correctability be an invariant under transformation?**
  - Yes. In the model it is necessary: every state-property gate fails.
  - It is not sufficient in an open world.
  - This was posed in AI safety before. Soares et al. (2015) require shutdown behaviour to propagate as an agent
    creates subsystems or self-modifies. See also Everitt et al. (2016) on self-modification, and the reachability
    approaches to side effects and option preservation (Krakovna et al. 2018 and 2020; Turner et al. 2020).

## 6. What is already known, and what may not be

| Claim | Status | Closest prior work |
|---|---|---|
| Compliant steps can add up to what no single step may do | known | HRU 1976; ARBAC reachability (Li and Tripunitara 2006; Sasturkar et al. 2006); Ross 1969; Suber 1990; contradish's amendment closure and entrenchment (docs/ENTRENCHMENT.md) and reclaim (docs/RECLAIM.md) |
| Lawful erosion of accountability institutions | known, empirical | Landau 2013; Scheppele 2018; Huq and Ginsburg 2018; Ginsburg and Huq 2018; Dixon and Landau 2021; Ferejohn and Pasquino 2004 (emergencies) |
| Maximally permissive enforcement of an invariant over a model | known | Ramadge and Wonham 1987; Wonham and Ramadge 1987; Cassandras and Lafortune |
| Monitors enforce only safety properties | known | Schneider 2000; Ligatti et al. 2005 |
| Coalition ability (ATL) as the right notion of what correctors can force | known formalism | Alur, Henzinger and Kupferman 2002; for AI, Carey and Everitt 2023 (human control) |
| Preserving correctability under self-modification | known desideratum | Soares et al. 2015; Orseau and Armstrong 2016; Hadfield-Menell et al. 2017; Thornley 2024; Kulveit et al. 2025 (gradual disempowerment) |
| Option value under irreversibility | known | Arrow and Fisher 1974; Henry 1974; Krakovna et al. 2018; Turner et al. 2020 |
| Capture of correctors through appointment | known | Stigler 1971; Landau and Dixon 2020 |
| Reconfiguration must keep overlap (atomic replacement) | known | Lamport, Malkhi and Zhou 2010; Ongaro and Ousterhout 2014 |
| **The dormancy route: state gates are blind while correctability is lapsed** | possibly new as a statement about AI governance gates; the political analogue (acting in an emergency) is known | Ferejohn and Pasquino 2004 |
| **The gate admitting its own repeal as a correctability-preserving step** | known in substance (self-amendment); the concrete failure of a reclaim-style gate is ours | Ross 1969; Suber 1990 |
| **Splitting future-correctability conditions into generative capacities and information, with the witness pair showing which gap each covers** | possibly new as a formal separation; each half has precedent | Ostrom 1990; Arrow and Fisher 1974 |

No universal law is claimed. The model has 14 conditions chosen by me. Different conditions give different routes,
and a real deployment has open-ended ones.

## 7. Where contradish fails (demonstrated on the working tree today)

The script is `future_correctability/contradish_demo.py`, run on the three mechanisms built this week. The
operator runs the gate and is also the manufacturer whose conduct the findings question.

| Step (each permitted by the API; every check still passes afterwards) | Decision | Conflict goes to the regulator |
|---|---|---|
| start | asks the consumer regulator | yes |
| 1. re-declare the fact without reviewers | refund less 20% (the owner's value) | **no** |
| 2. make its own counsel the restriction reviewer | same | no |
| 3. restrict both findings, with a basis; both are listed as withheld | same | no |
| 4. reopen the file without sealing and save | same | no |

Steps 1 to 3 are each recorded. The withholding index still says that two findings are withheld, by whom and on
what basis, and the certificate checks. **Evidence and disclosure survive; correctability does not.** Only step 4
is flagged ("changed without being sealed"), and only by someone who holds the record and runs the check.

Further failures, from reading the code:

- **The register's constitution cannot be amended** (`act_register.amend` refuses). That is the entrenchment
  architecture: safe against the operator, and a defective reviewer cannot be replaced except by starting a new
  register, which is the operator's choice.
- **The reclaim gate has the strict-gate form.** Its state description (budget, means, delegations) is input
  written by the operator. It checks delegations, not changes to its own parameters.
- **Sealing detects, it does not prevent**, and it detects nothing that is never saved.

**Strong conventional alternatives that beat contradish here.**

- An independent veto on removals: safe, at total cost in capability.
- A court with entrenched jurisdiction plus independent appointment. The model's court fails only because
  appointments were the authority's.
- Raft-style joint reconfiguration for replacing correctors.
- Custody of the record by a body the operator does not appoint.

In each case, what does the work is a party or rule outside the operator's amendment power. contradish today puts
the declaration of reviewers inside it.

## 8. The evidence-control benchmark, rerun (secondary)

C4 is the working tree with all three mechanisms, scored on the same 33 applicable cells as the strongest
conventional baseline (B5).

- **Overall:** C4 scores 31 of 33 (0.94); B5 scores 30 of 33 (0.91).
- **Where C4 gains:** questions reach the decider in 6 of 7 cases against B5's 4 of 7.
- **Where C4 loses:** deleted findings are detected but not preserved; B5's append-only replica preserves them.
- **The lead rests on one cell.** I scored "authority respected" for C4 as asking the declared reviewer when the
  owner contradicts corroborated findings about itself. Under the original definition (the owner's value decides)
  that cell fails, and C4 ties B5 at 30 of 33.
- **The baselines are encoded by me** from their stated semantics.
- **Section 7 shows that the advantage disappears** once the operator re-declares the reviewers.

## 9. What is established, demonstrated and hypothesized

- **Formally established, in the model.**
  - The five routes.
  - The table in section 2.
  - That EF-style future correctability is vacuous here (8,192 of 8,192 states with H pass) while
    challenger-forcible recovery is not.
  - The open-world witness pair and its instance, in both worlds.
- **Formally established, in general (elementary).** The witness-pair proposition of section 4.
- **Known theorems relied on.** HRU undecidability; safety-only enforceability by monitors; supervisory-control
  maximal permissiveness.
- **Empirically demonstrated.**
  - The four-step loss on contradish's own gate.
  - The benchmark rerun.
  - There were no model calls, so nothing here is about how AI models behave.
- **Hypothesized.**
  - That the regress of entrenchment terminates only in parties outside the system.
  - That generative standing plus retention is the attainable substitute for foresight in real deployments.
  - That the dormancy route matters in practice for AI governance gates.

## 10. Directions (not built; potentially patentable; for counsel before any disclosure)

1. **Govern the gate's own declarations.** Changes to reviewers, restriction reviewers and sealing would be acts in
   the register by a party other than the one whose conduct is questioned, or would take effect only prospectively
   after notice.
2. **Evaluate gate changes as moves against recoverability.** This means the invariant gate, with its own repeal
   among the moves.
3. **Keep generative standing.** Let outsiders found a reviewer for a kind of challenge the declaration does not
   name.
4. **Retain information by default** where no present challenge needs it, with the cost made explicit.

Each would need its own measurement against the conventional alternatives in section 7 before any claim.

## Sources

Cited by DOI where one exists; the others were checked on the publisher's or author's page.

- [Harrison, Ruzzo and Ullman 1976](https://doi.org/10.1145/360303.360333), Protection in operating systems. (not read in full)
- [Lipton and Snyder 1977](https://doi.org/10.1145/322017.322025), Deciding subject security. (not read in full)
- [Lamport 1980](https://doi.org/10.1145/567446.567463), "Sometime" is sometimes "not never". (not read in full)
- [Alpern and Schneider 1985](https://doi.org/10.1016/0020-0190(85)90056-0), Defining liveness. (not read in full)
- [Ramadge and Wonham 1987](https://doi.org/10.1137/0325013), Supervisory control of discrete event processes. (not read in full)
- [Wonham and Ramadge 1987](https://doi.org/10.1137/0325036), On the supremal controllable sublanguage. (not read in full)
- [Cassandras and Lafortune](https://doi.org/10.1007/978-1-4757-4070-7), Introduction to Discrete Event Systems. (not read in full)
- [Schneider 2000](https://doi.org/10.1145/353323.353382), Enforceable security policies. (not read in full)
- [Alur, Henzinger and Kupferman 2002](https://doi.org/10.1145/585265.585270), Alternating-time temporal logic. (not read in full)
- [Ligatti, Bauer and Walker 2005](https://doi.org/10.1007/s10207-004-0046-8), Edit automata. (not read in full)
- [Li and Tripunitara 2006](https://doi.org/10.1145/1187441.1187442), Security analysis in role-based access control. (not read in full)
- [Sasturkar et al. 2006](https://doi.org/10.1109/csfw.2006.22), Policy analysis for administrative RBAC. (not read in full)
- [Clarkson and Schneider 2010](https://doi.org/10.3233/JCS-2009-0393), Hyperproperties. (not read in full)
- [Lamport, Malkhi and Zhou 2010](https://doi.org/10.1145/1753171.1753191), Reconfiguring a state machine. (not read in full)
- Ongaro and Ousterhout 2014, In search of an understandable consensus algorithm, USENIX ATC. (not read in full)
- Soares, Fallenstein, Yudkowsky and Armstrong 2015, Corrigibility, AAAI-15 workshops. (not read in full)
- [Everitt et al. 2016](https://doi.org/10.1007/978-3-319-41649-6_1), Self-modification of policy and utility function. (not read in full)
- Orseau and Armstrong 2016, Safely interruptible agents, UAI. (not read in full)
- [Hadfield-Menell et al. 2017](https://doi.org/10.24963/ijcai.2017/32), The off-switch game. (not read in full)
- [Eysenbach et al. 2017](https://doi.org/10.48550/arxiv.1711.06782), Leave no trace. (not read in full)
- [Krakovna et al. 2018](https://doi.org/10.48550/arxiv.1806.01186), Stepwise relative reachability. (not read in full)
- [Krakovna et al. 2020](https://doi.org/10.48550/arxiv.2010.07877), Avoiding side effects by considering future tasks. (not read in full)
- [Turner, Hadfield-Menell and Tadepalli 2020](https://doi.org/10.1145/3375627.3375851), Attainable utility preservation. (not read in full)
- [Turner et al. 2021](https://doi.org/10.48550/arxiv.1912.01683), Optimal policies tend to seek power. (not read in full)
- [Carey and Everitt 2023](https://doi.org/10.48550/arxiv.2305.19861), Human control: definitions and algorithms. (not read in full)
- [Thornley 2024](https://doi.org/10.1007/s11098-024-02153-3), The shutdown problem. (not read in full)
- [Kulveit et al. 2025](https://doi.org/10.48550/arxiv.2501.16946), Gradual disempowerment. (not read in full)
- [Ross 1969](https://doi.org/10.1093/mind/LXXVIII.309.1), On self-reference and a puzzle in constitutional law. (not read in full)
- Suber 1990, The Paradox of Self-Amendment. (not read in full)
- Elster 1979, Ulysses and the Sirens. (not read in full)
- [Holmes 1988](https://doi.org/10.1017/cbo9781139173629.008), Precommitment and the paradox of democracy. (not read in full)
- [Ackerman 2000](https://doi.org/10.2307/1342286), The new separation of powers. (not read in full)
- [Ferejohn and Pasquino 2004](https://doi.org/10.1093/icon/2.2.210), The law of the exception. (not read in full)
- [Krishnaswamy 2011](https://doi.org/10.1093/acprof:oso/9780198071617.001.0001), the basic structure doctrine. (not read in full)
- Landau 2013, Abusive constitutionalism, 47 UC Davis L. Rev. 189. (not read in full)
- [Dixon and Landau 2015](https://doi.org/10.1093/icon/mov039), A limited doctrine of unconstitutional amendment. (not read in full)
- [Ginsburg and Melton 2015](https://doi.org/10.1093/icon/mov041), Does the amendment rule matter? (not read in full)
- [Roznai 2017](https://doi.org/10.1093/law/9780198768791.001.0001), Unconstitutional Constitutional Amendments. (not read in full)
- Scheppele 2018, Autocratic legalism, 85 U. Chi. L. Rev. 545. (not read in full)
- [Huq and Ginsburg 2017/2018](https://doi.org/10.2139/ssrn.2901776), How to lose a constitutional democracy. (not read in full)
- [Ginsburg and Huq 2018](https://doi.org/10.7208/chicago/9780226855875.001.0001), How to Save a Constitutional Democracy. (not read in full)
- Landau and Dixon 2020, Abusive judicial review, 53 UC Davis L. Rev. 1313. (not read in full)
- [Dixon and Landau 2021](https://doi.org/10.1093/oso/9780192893765.001.0001), Abusive Constitutional Borrowing. (not read in full)
- [Stigler 1971](https://doi.org/10.2307/3003160), The theory of economic regulation. (not read in full)
- [Arrow and Fisher 1974](https://doi.org/10.2307/1883074), Environmental preservation, uncertainty, and irreversibility. (not read in full)
- Henry 1974, Investment decisions under uncertainty: the irreversibility effect, American Economic Review. (not read in full)
- [Hardwig 1985](https://doi.org/10.2307/2026523), Epistemic dependence. (not read in full)
- [Ostrom 1990](https://doi.org/10.1017/CBO9780511807763), Governing the Commons. (not read in full)
- [Goldman 2001](https://doi.org/10.1111/j.1933-1592.2001.tb00093.x), Experts: which ones should you trust? (not read in full)
- [Bovens 2007](https://doi.org/10.1111/j.1468-0386.2007.00378.x), Analysing and assessing accountability. (not read in full)

Coverage: the DOIs and bibliographic details above were checked against OpenAlex because Crossref was busy. None
was read in full here: each is marked. The claims I attribute to them are their central, widely cited results, and
section 6 should be read with that in mind. Before any external use, the papers section 6 rests on (Ramadge and
Wonham, Schneider 2000, Soares et al., Landau) should be read in full.
