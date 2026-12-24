# Developing correction: whether entitled parties can keep discovering and establishing corrections as intelligence develops

CONFIDENTIAL. Local only, pending counsel. 24 December 2026. No paid calls, no release. Code: `develop/exps.py`.
Results: `e1_e2_e4_e5.json`, `e3_sat.json`, `e3_sat_threshold.json`.

The intervention draft gains the independent-correction ablation as a secondary outcome (Addition A, appended; nothing
above it changed). This note is the separate investigation of the deeper question.

Labels:
- **[Formal]**: proved here, short proofs given;
- **[Exhaustive]**: checked on every case of a finite model;
- **[Executable]**: run on real code;
- **[Synthetic]**: a simulation whose mechanisms I chose;
- **[Known]**: an established result this reduces to.

## 0. Answers

| Question | Answer | Status | Reduces to |
|---|---|---|---|
| Can every known corrective mechanism stay intact while the ability to discover new grounds deteriorates? | **Yes**, and with a fixed number of requirements the loss can be almost total | [Formal], [Exhaustive], control analogue [Executable] | data processing; Blackwell; refinement preserves only stated properties (hyperproperties); unobservable modes |
| Can every existing right be preserved while the means of establishing new rights is eliminated? | **Yes**, and Contradish's own act register is an instance | [Formal], [Executable] (24 December) | Hart's primary and secondary rules; Ross's paradox of self-amendment; entrenchment |
| Can task cost fall while the minimum independent cost of challenge rises? | **Yes**, exactly when correctness rests on something the system holds alone, or on a method the party cannot obtain. A checkable certificate bounds the challenge cost in the second case | [Formal]; the SAT experiment confirms certificates check but shows no divergence in its range [Executable] (section 4) | NP and coNP; proof-carrying code; costly state verification; hold-up |
| Can independent corrective capacity compound alongside intelligence? | **Yes**, if and only if a non-vanishing share of each gain is handed over as artifacts the party can check with a kernel it holds. Assisted oversight compounds only while the system cooperates | [Formal] accounting, [Synthetic] | de Bruijn criterion; scalable oversight; the earlier rate result |
| Can a successor inherit capabilities without exclusive control over correcting them? | **Yes**, if every correction route avoids it. The dependency auditor decides this mechanically | [Formal], [Executable] with the auditor | separation of duties; TUF roles; cut sets |

None of these is a new principle. Section 7 says what, narrowly, may be new.

## 1. Definitions

**Four corrective capacities**, from easiest to hardest:
1. **exercise**: use an existing power (override, revoke, reverse);
2. **discover**: detect a ground for correction no current requirement names;
3. **formulate**: express it in terms others can check;
4. **establish**: make it count, through a rule of change.

Current oversight requirements protect (1). Questions 1 and 2 ask about (2) to (4).

**Corrective routes.** A route to a correction is a set of means (evidence, verifier, authority, execution) that together
carry it out. The entitled party's corrective authority over system S is:
- **cooperation-conditional** if S lies on every route, that is, S is in every minimal cut set. In the dependency
  auditor's terms, every route "rests on the checked".
- **cooperation-independent** otherwise.

**Beneficial, voluntarily accepted dependence** of party P on S for a task τ means:
- (a) an exit route for τ that avoids S exists at a cost P could bear;
- (b) P chose S anyway;
- (c) S is on no route by which P would correct S.

The dependence of interest is the failure of (a) or (c). Failure of (c) alone is capture. Dependence on S for τ is not
by itself a problem. This makes Hirschman's exit condition, and the hold-up problem of institutional economics, into
something a program can check.

## 2. Discovery can deteriorate while every specified requirement holds [Formal, Exhaustive]

*Tightened on 23 December 2026 at Michele's request. The negative novelty finding below ("Known") is unchanged. The
earlier wording said "the least discovery capacity is 2^(b − n)" without saying over what it is least, and its table
header could read as a bound above 1. Both are corrected here.*

**Assumptions.**
- (A1) **Evidence.** A finite set E of n ≥ 2 states. Nothing is assumed about how states are distributed, except in (A5).
- (A2) **Transformations.** A deterministic transformation is a map T: E → O into any output set. Its kernel π_T is the
  partition of E into the pre-images {T⁻¹(o)}. A randomized transformation is a Markov kernel T(·|s). Its support
  partition π_T is the set of connected components of the graph on E that joins s and s′ when T(·|s) and T(·|s′)
  have a common output with positive probability.
- (A3) **Determinability.** A predicate f: E → {0,1} is determinable from T if some decoder recovers f(s) from T's
  output with zero error for every s ∈ E. Equivalently, f is constant on every block of π_T (for a randomized T, this
  follows from A2). Determination with error δ > 0 needs a prior over states and is outside this proposition.
- (A4) **Requirements.** A set S = {r₁, …, r_k} of predicates on E. T is compliant if every rᵢ is determinable from T.
  The requirement map is ρ(s) = (r₁(s), …, r_k(s)). π_S is its kernel, and b(S) = |π_S| is the number of distinct
  requirement vectors that the n states actually take.
- (A5) **Grounds.** A family G of predicates that future challenges may need. Discovery capacity relative to G,
  cap_G(T), is the share of G determinable from T, with every member of G counted equally. If a prior over grounds is
  given instead, cap_G(T) is the prior probability that the ground which arises is determinable. The unstructured
  case is G = all 2ⁿ predicates, where cap(T) = 2^(|π_T| − n).
- (A6) **Challenger.** A challenger sees only T's output, plus any side information Z: E → Z it holds itself. It may
  compute without limit and question that output adaptively. It has no access to E.

**Proposition 1.** Fix E, S and G.
- (a) *Attained.* The requirement map ρ is compliant, and cap_G(ρ) = |G ∩ σ(S)| / |G|, where σ(S) is the set of
  predicates constant on the blocks of π_S. For the unstructured G this equals 2^(b(S) − n).
- (b) *Lower bound for every compliant transformation.* Every compliant T, deterministic or randomized, has
  cap_G(T) ≥ cap_G(ρ). So (a) gives the least capacity over compliant transformations, and the least is attained.
- (c) *Range over requirement sets.* For every S of size k, 1 ≤ b(S) ≤ min(2ᵏ, n). For every k and n, some S of size k
  attains b(S) = min(2ᵏ, n). So the largest least-capacity that k requirements can guarantee, over all S of size k, is
  2^(min(2ᵏ, n) − n) for the unstructured G. For fixed k, it tends to 0 as n grows (it is below 1 once n > 2ᵏ).
- (d) *Full capacity.* For the unstructured G, cap(T) = 1 if and only if π_T is the discrete partition: T is injective,
  or its output supports are pairwise disjoint. Among compliant transformations this is the identity up to relabelling,
  and its randomized equivalents. A structured G can have capacity 1 with fewer blocks, exactly when G ⊆ σ(π_T).
- (e) *Chains, adaptivity and restoration.*
  - For any map or kernel g applied after T, π_{g∘T} is coarser than or equal to π_T, so cap_G(g∘T) ≤ cap_G(T).
  - Adaptive questioning of T's output adds nothing, because every answer is a function of that output.
  - With side information Z, the challenger determines exactly the predicates constant on the blocks of π_{(T,Z)}.
    Full capacity is restored if and only if Z separates every pair of states that T merged, that is, (T, Z) is
    injective.
  - Without such Z, no later step restores what T merged, whatever its compute (data processing).
  - Discovery about E needs either access to E itself (queries to the source), or side information that already
    holds the merged distinctions. The separate note `discover/DISCOVERY CONFIDENTIAL.md` measures how far such
    access gets.

*Proof.*
- (a) ρ determines each rᵢ by projection, so it is compliant. A predicate is determinable from ρ exactly when it is
  constant on π_S's blocks (A3). For the unstructured G, 2^b of the 2ⁿ predicates are.
- (b) If T is compliant, each rᵢ is constant on every block of π_T. So π_T refines π_S, and every predicate constant
  on π_S is constant on π_T. Determinability is monotone under refinement. For a randomized T, A2 and A3 reduce it to
  π_T.
- (c) ρ takes at most 2ᵏ values, and at most n because there are n states. To attain the bound, let the states take
  distinct vectors, for example the binary expansions of 0, …, min(2ᵏ, n) − 1, with the rest repeating one of them.
- (d) If π_T merges s and s′, the indicator of s is not constant on that block. The structured case follows from (a).
- (e) Coarsening composes. An answer to an adaptive question is a function of the output. (T, Z) has kernel
  π_T ∧ π_Z, the coarsest common refinement of the two. ∎

**What the tightening changes.**
- The bound concerns the *least* capacity over compliant transformations. It is not a limit on what compliance allows,
  since the identity is compliant and keeps everything.
- The earlier claim "goes to zero" holds for the unstructured G with k fixed and n growing. Relative to a structured G,
  the least capacity is |G ∩ σ(S)| / |G|. That can be 1, if every ground the future will need is already a function of
  the requirements, or 0.
- Nothing here depends on the transformation being deterministic, or on the challenger's compute. It depends on zero
  error (A3) and on the challenger having no access to E (A6). Both are assumptions; the discovery note drops the second.

**Checked** (`develop/prop1_tightened_checks.json`, n = 5, all 52 partitions):
- (a) and (b) on 300 random requirement sets with k ≤ 3, for the unstructured G and a random G of 8 predicates: 600
  trials, 0 violations. These checks include b(S) ≤ min(2ᵏ, n), and that exactly one compliant partition has capacity 1.
- The randomized reduction (A2, A3) on 400 random kernels with supports of size 1 to 2: 0 violations.
- (e): composition never raised capacity, and full restoration held exactly when Z separated every merged pair. 300
  trials, 0 violations.

**Checked exhaustively** for n = 6 (all 203 partitions, 200 random requirement sets each):

| Requirements k | Compliant transformations (mean) | Least discovery capacity (mean) | Upper bound on the least, 2^(min(2ᵏ, n) − n) |
|---|---|---|---|
| 1 | 33.0 | 0.0625 | 0.0625 |
| 2 | 8.6 | 0.168 | 0.25 |
| 3 | 3.5 | 0.412 | 1 |

In every case, only the identity kept capacity 1. A chain of two compliant steps took capacity from 1 to 0.5 to 0.25.

**The point.** With k fixed and evidence growing, some compliant transformation keeps at most 2^(min(2ᵏ, n) − n) of the
unstructured future grounds, and that share goes to zero (Prop. 1c). Every corrective mechanism stays intact; almost every new ground becomes undiscoverable.

**Known.**
- *Blackwell (1953):* one information structure serves every decision problem exactly when it is not a garbling of the
  other.
- *Hyperproperties:* refinement preserves trace properties, but not properties about relations between executions
  (Clarkson and Schneider 2010). Discovery capacity is a property of what can be told apart. Verified refinement
  against the stated requirements therefore cannot protect it.

**Control-theory analogue** [Executable, E2]:
- A three-state linear plant. The specified output observes only two modes (observability rank 2 of 3).
- The reduced model kept exactly the specified behaviour (error at most 0.027 before the fault).
- A fault entered the unobserved mode at t = 50. A detector that kept that mode found it at t = 50. The reduced model
  found it only at t = 100, when the dynamics changed and the mode began to reach the specified output.
- This is the classic risk of model reduction: unmodelled dynamics.

**The remedy and its limit.** The strongest conventional design keeps the raw inputs (the 24 December composition).
That protects discovery from evidence. It does not protect discovery about the system's internal abstractions, which
no input log contains. There the only protection is to make the abstractions themselves checkable, as with the
correction-floor note's "open certificates".

## 3. Rights preserved, means of establishing new ones removed [Formal; Executable 24 December]

**Proposition 2.** Let a system's rights be R, plus a rule of change α by which new rights are established.
- (a) A transformation that keeps R pointwise and removes α preserves every existing right. It passes every check
  stated over R, and no new right can be established afterwards.
- (b) It is caught only if α is itself among the protected rights.
- (c) Protecting α leaves a choice. An unamendable α entrenches the form future rights must take. An α that can amend
  itself can legitimately abolish itself.

*Proof.* (a) and (b) are immediate. (c) is Ross's (1969) puzzle of self-reference in constitutional amendment. ∎

**An instance in our own code.** Contradish's act register keeps every recorded act, and its `amend` refuses every
constitutional change. Under the register, an owner who loses a key cannot install a new one. TUF, by contrast, has a
rule of change for its root of trust (24 December, `b2_tuf.json`).

**Known.** Hart's secondary rules (rules of change and recognition); constitutional entrenchment and eternity clauses.
Nothing new, except that the failure is in Contradish itself.

## 4. Task cost down, independent challenge cost up

**Proposition 3** [Formal]. Let the challenge cost of an output be the least cost, to a party using only means that
avoid S, of confirming or refuting it.
- (a) If S emits a certificate checkable in time t_c by a checker the party holds, the challenge cost is at most t_c,
  whatever S's own cost.
- (b) If the claim's correctness depends on information only S holds (a witness, a record, a key), the challenge cost
  is infinite without S's cooperation. That is cooperation-conditional dependence.
- (c) Otherwise, it is the party's own cost of solving the problem. That can rise relative to S's falling cost without
  limit, by any separation between S's method and methods the party can obtain.

So the divergence in question 3 occurs exactly in cases (b) and (c), and certificates remove it in case (c). Two limits
apply:
- case (b) can only be removed by third-party attestation, such as signed receipts held outside S;
- case (c) can be removed only where short certificates exist, which is the NP–coNP question: no short refutations
  are known in general.

**SAT** [Executable, E3]. Glucose with proof output plays the system. The party has its own reverse-unit-propagation
checker, and its own plain DPLL search without learning.
- **At clause ratio 6:** every refutation certificate checked (36 of 36). The party's own DPLL also stayed cheap
  (median 104 to 2,740 nodes for n = 20 to 70). In that regime no divergence occurs, because the party's own means
  suffice.
- **At the hardness threshold** (clause ratio 4.26, n = 30 to 60): only 6 of 16 instances were unsatisfiable. All 6
  certificates checked. The party's own DPLL grew from a median of 535 nodes (n = 30) to 5,349 (n = 60), while the
  system stayed under 100 conflicts.
- **No divergence was shown here.** In the range a Python checker can run, the party's own search stays feasible. The
  growth suggests divergence at larger sizes, but it was not measured, and I report none.
- **The result rests on the proposition, not on this benchmark.** A demonstration needs a regime where the party's
  means are strictly weaker, or where the system holds private information (case b). A random-SAT benchmark gives
  neither.

**Known.**
- proof-carrying code (Necula 1997);
- certified SAT refutations (DRUP and DRAT);
- costly state verification (Townsend 1979);
- hold-up and appropriable rents (Klein, Crawford and Alchian 1978), which is case (b) in economic form.

## 5. Can independent corrective capacity compound?

**Proposition 4** [Formal accounting].
- Let capability I grow at rate g, with checking load proportional to I.
- Let the party's independent checking capacity C grow by τ·ΔI, from artifacts handed over that a kernel the party
  holds can check.
- Then the share checkable without S tends to τ when τ > 0, and to 0 when τ = 0.
- Capacity supplied by S's assistance counts only while S cooperates.

*Proof.* C(t) = C₀ + τ(I(t) − I₀), so C/I → τ. ∎

This is the rate result of "Frontier growth and the dependence gap", applied to correction.

**Simulation** [Synthetic, E4]: g = 0.06, τ = 0.3, assistance withdrawn at t = 30.

| Regime | Share checkable, t = 10 | t = 29 | t = 30 | t = 59 |
|---|---|---|---|---|
| tacit (nothing handed over) | 0.53 | 0.17 | 0.16 | 0.03 |
| assisted (the system checks, scalable-oversight style) | 1.00 | 1.00 | 0.16 | 0.03 |
| transfer (kernel-checkable tools) | 0.67 | 0.42 | 0.42 | 0.32 |

**So capacity can compound, but only through artifacts.**
- **Assisted oversight:** debate, iterated amplification and recursive reward modelling give the most capacity while
  the system cooperates, and none of it survives withdrawal or adversarial non-cooperation.
- **Transfer:** compounds by a fixed fraction, which is the de Bruijn criterion of proof assistants (a small trusted
  kernel checks whatever larger tools produce).
- **Discovery capacity:** compounding it as well needs the tools to cover what the party may later need to tell apart,
  not only today's checks (section 2).

## 6. Succession without exclusive control [Formal; Executable with the auditor, E5]

**Proposition 5.** A successor inherits capabilities without exclusive control over correcting them if and only if,
after succession, the successor is in no minimal cut set of every correction route. That is: no resource every route
needs (evidence, verifier, authority) is held or produced by the successor alone.

*Proof.* This is the definition of cooperation-conditional authority (section 1), applied after the transfer. ∎

Four inheritance protocols, checked with `contradish.independence`, the dependency auditor (on the
independence-auditor branch):

| Protocol | Auditor verdict | Overseers' means that rest on the successor |
|---|---|---|
| naive: the successor takes evidence, verifier and keys | not independent: rests on the checked | evidence store, keys, verifier |
| evidence replicated; verifier and keys inherited | not independent: rests on the checked | keys, verifier |
| replicated evidence, pinned verifier, threshold keys | not independent: common mode only (both overseers share one replica and one verifier) | none |
| each overseer holds its own replica, verifier and key share | independent | none |

**What this shows.** Exclusive control is a structural property, and it can be checked mechanically before a
succession. The "common mode" case shows the gap between "not controlled by the successor" and "independent of each
other". The auditor reports the two separately.

**Known.**
- separation of duties;
- TUF's role separation and thresholds;
- fault-tree cut sets: the auditor equals a fault tree on the same data (independence-auditor result).

## 7. Comparison with established work, and novelty

| Field | What it covers | What this adds, and what it does not |
|---|---|---|
| Corrigibility (Soares et al. 2015; off-switch game, Hadfield-Menell et al. 2016) | whether the system *accepts* correction | a fully corrigible system can still lower discovery capacity (Prop. 1) and remove the rule of change (Prop. 2). Willingness is orthogonal to capacity; this point was already made in "Dependence and the cost of refusal" |
| Scalable oversight (debate, Irving et al. 2018; amplification) | oversight capacity growing with AI help | that capacity is cooperation-conditional unless externalised into kernel-checkable artifacts (Prop. 4) |
| Proof-carrying code (Necula 1997); certified SAT | challenge cost bounded by certificate checking | certificates cover stated properties and computable claims. They do not cover history claims (Prop. 3b) or unstated properties (Prop. 1) |
| Institutional economics (hold-up, Klein et al. 1978; Hirschman's exit and voice; Ostrom) | dependence created by specific assets; exit; governing rules of change | the definition in section 1 is hold-up and exit made checkable on a dependency graph. Not new |
| Mechanism design (costly state verification, Townsend 1979) | the price of auditing hidden information | Prop. 3 is its computational analogue. Not new |
| Control theory (Kalman 1963) | observability; model reduction drops weakly observable modes | E2 is that phenomenon. Discovery capacity is observability of unspecified modes |
| Verified refinement; hyperproperties (Clarkson and Schneider 2010) | refinement preserves trace properties only | discovery capacity is preserved only if stated as a hyperproperty over what can be told apart, which requires knowing what may matter |
| Gradual disempowerment (Kulveit et al. 2025) | incremental, locally aligned erosion | Props. 1 and 2 are precise forms of locally compliant erosion |

**What may be new, narrowly** (each still to be checked against the literature before any claim):
- Treating future correctability as a property of what can be told apart, not of traces. That makes the "all
  requirements kept, discovery lost" result a direct consequence of known refinement theory. It may only be a framing.
- The cooperation-conditional/beneficial dependence distinction, made computable by the dependency auditor and applied
  to succession.
- The four capacities (exercise, discover, formulate, establish) and the observation that standard oversight
  requirements protect only the first.

None of these is a mechanism Contradish has and conventional systems lack (24 December equivalence note). They are a
vocabulary and tests. Their value would be as an evaluation method.

## 8. Implications

1. **Requirements that protect future correction must be stated over distinctions, not behaviours.** Example: "the
   challenger must still be able to tell apart any two evidence states it could tell apart before, unless the owners
   approved the merge." Such a requirement can be checked mechanically (keep the raw evidence, or check injectivity),
   and the conventional composition already meets it for inputs. For internal abstractions it requires exported,
   checkable abstractions.
2. **Protect the rule of change explicitly**, and decide whether it may amend itself. Contradish's register should
   adopt a rule of change (TUF-style root rotation, owner-approved amendment).
3. **Measure cooperation-conditionality.** The auditor can report, for every correction a party is entitled to,
   whether the corrected system sits on all its routes. That is a concrete audit product, not a guarantee.
4. **Prefer transfer to assistance** when building oversight with AI help, and count only kernel-checkable artifacts
   as durable corrective capacity.

## 9. Limits

- Props. 1 to 5 are elementary. Their weight comes from the reductions, not from depth.
- E2 and E4 are illustrations with chosen parameters.
- E1 treats grounds as arbitrary predicates over evidence. Real grounds are structured, so the fraction lost will
  usually be smaller than the bound, and less than total.
- "Formulate" and "establish" are treated formally only through Prop. 2. How a party comes to have the concepts for a
  new ground (formulation) is not modelled beyond the earlier "open certificates" work.

## 10. Sources (DOIs checked against Crossref or arXiv; none read in full here)

- [Blackwell 1953](https://doi.org/10.1214/aoms/1177729032) (not read in full)
- [Clarkson and Schneider 2010](https://doi.org/10.3233/JCS-2009-0393) (not read in full): hyperproperties
- [Kalman 1963](https://doi.org/10.1137/0301010) (not read in full): observability and controllability
- [Hadfield-Menell et al. 2016](https://doi.org/10.48550/arXiv.1611.08219) (not read in full): the off-switch game
- [Irving, Christiano and Amodei 2018](https://doi.org/10.48550/arXiv.1805.00899) (not read in full): AI safety via
  debate
- [Necula 1997](https://doi.org/10.1145/263699.263712) (not read in full): proof-carrying code
- [Klein, Crawford and Alchian 1978](https://doi.org/10.1086/466922) (not read in full): appropriable rents and hold-up
- [Townsend 1979](https://doi.org/10.1016/0022-0531(79)90031-0) (not read in full): costly state verification
- [Ross 1969](https://doi.org/10.1093/mind/LXXVIII.309.1) (not read in full): self-reference in constitutional law
- [Kulveit et al. 2025](https://doi.org/10.48550/arxiv.2501.16946) (not read in full): gradual disempowerment
- Without DOIs, from general knowledge: Soares et al. 2015 (corrigibility); Hart, *The Concept of Law*; Hirschman,
  *Exit, Voice, and Loyalty*; Ostrom; the de Bruijn criterion; DRUP and DRAT proof formats.
- Earlier confidential notes integrated: "Dependence and the cost of refusal", "Frontier growth and the dependence
  gap", "The correction floor", "Immediate, future, generative and constitutional correctability", "Propagating
  intelligence without dependence", the 24 December equivalence note, and the independence-auditor work.
