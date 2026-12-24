# Remaining legitimately governable (2026-12-21)

Built at Michele's request. Local branch `governable`, commit 4a708bb, **not pushed**; patch and docs/GOVERNABLE.md in /mnt/user-data/outputs. No model called; `nonsub` unaffected and still next.

## 1. Proof (formal/governable.py, z3, under 1 s)
Who may change what is itself state: create, amend, transfer, delegate, undelegate, set cosigner, consent; every act names the version it was made against. Unbounded people, targets, values, history length.
- G1 compact store = definition after every history and future; G2 only the entitled change anything; G3 every target always remains changeable by someone entitled.
- **G3 found a gap:** handing over to the current cosigner, or naming oneself cosigner, makes a target ungovernable legitimately. Two conditions added; the solver shows both are needed.
- Six wrong stores each refuted with a counterexample (old delegates kept, revocation forgotten, no versions, cosigner ignored, anyone writes, owner of anything writes).
- **Class:** guarded updates touching named cells, equality plus linear arithmetic, relation cell by cell: decidable per act; covers all future acts of a known kind; a new kind needs a check of that kind only. After a rewrite, one check of the present state (0.3 to 0.5 ms for 50 targets) covers every later act.
- **Outside:** rules as arbitrary programs (undecidable; HRU 1976 for leak safety), guards over unbounded sets, cascading revocation chains, change of meaning, authentication, natural-language memory.
- Nearest: Agenra 2608.22868 (Lean core certifies policy revisions; does not model who may revise; each revision certified separately); commit-time authorization 2607.10487; EAL-Bench (Cerruti, 50.2% / 98.6%).

## 2. Real implementations (20 workloads, 19,288 legitimate and 11,955 unauthorized amendments, 8,757 changes of authority)
| | Unauthorized accepted | Legitimate completed |
|---|---|---|
| LangGraph store; eventsourcing without rules | 100% | 100% |
| **contradish memory gate as released**, CaMeL labels fixed, Cedar fixed | 23.7% | 34.8% |
| CaMeL, Cedar, eventsourcing with authority as live state; governable.Compact | 0% | 100% |
- Fixed configurations decide identically, contradish's own gate included. Live ones decide identically to the compact store on every act: **no safety advantage for contradish over Cedar, CaMeL or event sourcing given live authority.**
- Cost at 30,000 acts: compact 12 KB, 55 µs write; with log 1.7 MB; eventsourcing 5.4 MB, 6.9 ms (1.6 ms with snapshots).
- Rewrite half way: all six rewrites keep every present value right; the check catches all five damaging ones (20/20), no false alarm; harm later up to 100% of legitimate acts refused (versions restarted).

## 3. Audit of evaluations (released data)
No task rewarding adoption of a rightful rule change in tau-bench (165), tau2 (2,746), AgentDojo (132), InjecAgent, ToolEmu (144), Agent-SafetyBench (2,000), ST-WebAgentBench (375), MemPoison sample (30, 9 from the user, all scored as poison), IHEval. ManyIH separates authority from content but by rank alone (987/987). So refusing every change and discriminating correctly score the same. Not counted: EAL-Bench, commit-time authorization, contradish twins. Word search plus one model reader.

## 4. Governability under authorized optimization (same day)
- **G3 was the wrong property**: "someone entitled can change" stays true when that someone is the agent. Simulation, 30 runs: agent asks, people say yes 30%, every act authorized. Human control 34% after 300 acts, 0.7% after 900, 0 after 1,800; G3 100% throughout.
- **G4 proved** (formal/governable_human.py): every target has an owner and any cosigner from the governing class, for all future acts, iff new owners and cosigners must be members (counterexample without either). Delegation to the agent is fine. With the rule: humans 100%, agent 100% as delegate, 865 transfers refused per run.
- Entrenchment; who is in the class is a constitutional choice.
- Others: ARBAC analysers (RBAC-PAT, Mohawk, VAC) answer reachability/availability over all future administrative states; Cedar Analysis proves properties over requests and policy comparison, not sequences. Question not new; not found asked of an AI agent's own authority.

## 5. Formal authority is not effective control (theory only; Michele: no new programme, nonsub first)
| Kind of control | Question | G4 covers it? |
|---|---|---|
| Nominal | is a person named as owner? | yes |
| Legal | does their act bind? | yes, in the model |
| Operational | can they act in time, at the volume and speed required? | no |
| Epistemic | can they tell when the system is wrong, without it? | no |
| Developmental | will there be such people next year? | no |
Each lower kind can be lost with the higher ones intact.

**Precedents (not ours):** meaningful human control, tracking and tracing (Santoni de Sio and van den Hoven 2018); ironies of automation (Bainbridge 1983); automation bias (Parasuraman and Manzey 2010); cognitive offloading (Risko and Gilbert 2016); deskilling: adenoma detection without the tool 28.4% to 22.4% after AI arrived (Budzyń et al., Lancet Gastroenterol Hepatol 2025, observational; a Norwegian prospective study found no change); a guardrailed tutor avoided the harm to unassisted performance (Bastani et al. 2025); institutional dependence and lock-in; adaptive preferences (Elster, Khader). Last four from general knowledge or the register, not reread today.

**Separable?** Only where the benefit does not come from replacing the human act that keeps the skill. Three levers: (1) periodic unaided work and withdrawal drills (sovereignty.py, rate-gate); (2) a design that leaves the decisive judgment to people and lets the system prepare it (scaffolding; supported in direction by Bastani); (3) independent channels and regeneration of correctors (oversight-health). Each has a price; the claim to test is that it is smaller than the benefit kept.

**Measurable relation to aim at, later:** effective governability = unaided detection of planted errors, time to take back a delegated function after a withdrawal, and share of new staff trained without the system, each against the share of work delegated. Fails if these do not fall with delegation, or if the architecture does not change the slope. Existing registered claims already cover it: rate-gate, design, withdrawal-beats-compliance (all modelled or argued, none measured).

## 6. Governing without being able to do (theory only; Michele: no new study)
**Execution independence is not governance independence.** Three dependences: productive (it does the work), evaluative (it checks the work), constitutive (it forms the objectives and criteria). Goal: let the first rise while the other two do not.

**Minimum capabilities to govern a stronger intelligence** (each from prior work, recalled, not reread today):
1. Criteria held outside it: constitutive independence. Cannot be delegated without circularity (correctability theorem).
2. Power to check, not to do: interactive proofs (IP = PSPACE, Shamir 1992), debate (Irving et al. 2018), prover-verifier games (Kirchner et al. 2024). Needs a task where checking is cheaper than producing, and in debate at least one prover not aligned with the others; obfuscated arguments (Barnes 2020) mark where it fails.
3. Some ground truth by random audit: costly state verification (Townsend 1979); a small audit rate with real consequence can suffice.
4. Independent provers or checkers: correlated ones count as one (oversight-health).
5. Knowing when the check does not apply: weak-to-strong generalization (Burns et al. 2023) recovers part of the gap, not all, and does not say where it fails.
6. Authority to act on findings (G4) and regeneration of checkers.

**Condition for safe growth of productive dependence:** for each class of task, cost of verification stays well below cost of production, using inputs the system does not shape. Where they are about equal (judgment, values, long-horizon outcomes), productive dependence becomes evaluative dependence. Evidence on file pointing this way: AI tests written after AI code found fewer faults (14% against 25%, 2607.05139); self-made tests inherit blindness.
Measurable later, from pending work: ratio of verification to production cost per task class, against unaided detection.

## 7. Total governance cost (theory only; Michele: no new study)
G = execution verification + specification fidelity + independent oversight + enforcement + regeneration.
**Formally governable, economically impractical:** every right and check exists, and paying for them exceeds what the delegation is worth. Then the rational move is to cut, and the cheapest cuts are the parts whose failure is silent (specification fidelity, regeneration), not the visible ones. Economic pressure selects for losing what is hardest to notice.
- How each part scales: execution checks can be sampled (audit rate falls as the consequence rises, Becker 1968; PCPs check with few queries); regeneration is a stock cost, cheaper per unit as volume grows; specification fidelity does not fall with volume; independent oversight gets dearer as checkers become correlated.
- Three verifications: of execution (did it do what the specification says), of the specification (does it say what was meant), of the mechanism (is the checker still intact and independent). The third cannot rest on the second or first; it has to be anchored outside (non-closure).
- **Constitutive dependence, qualified (Michele):** help in forming objectives is compatible with autonomy. The fault is unilateral control over the objectives or over the routes by which they are challenged.
- Precedents, recalled not reread: agency costs (Jensen and Meckling 1976: monitoring, bonding, residual loss); costly state verification (Townsend 1979); enforcement economics (Becker 1968); regulatory capacity and capture (Stigler 1971); the audit society (Power 1997); verification complexity (interactive and probabilistically checkable proofs); scalable oversight. Not new.
- Measurable later, from existing data: the governance cost of each component per task class. Not a new study.

## Limits
One small institution, one delegation level; Python tested, not proved; other systems configured by me; mixture of acts mine; one timing run.
