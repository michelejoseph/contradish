"""
contradish: who may change what an AI agent follows, checked outside the agent, with receipts anyone can verify.

An agent cannot tell from a message whether the change it asks for took effect: that depends on who the channel
attests sent it, who owns the rule, through which procedure, and when. contradish keeps those facts in a register
outside the agent and gives the agent the result (docs/QUICKSTART.md):

    from contradish.core import Register, rule, channel

    reg = Register.create("acts", key="operator.key",
        channels={"policy system": channel(attests=True), "customer chat": channel(attests=False)},
        rules={"return_window_days": rule(30, owners=["store_owner"], via=["policy system"])})
    reg.record("return_window_days", 45, channel="policy system", sender="store_owner")    # counts
    reg.record("return_window_days", 90, channel="customer chat", claims="store_owner")    # does not
    reg.state()       # {"return_window_days": 45}
    reg.brief()       # what to tell the agent instead of the messages
    reg.verify()      # [] : chain, signatures, and state re-derived by an independent checker

`Register`, `Reading` and `verify_certificate` are also importable from `contradish` itself. The change certificate
(certify_change, verify, CHANGE_KINDS; docs/CHANGE.md) checks changes to memory and policy. The research
instruments, CAI-Bench runners and studies live in `contradish.research` (also reachable as `contradish.lab`).
Every name that used to import from `contradish` still does.
"""

import importlib as _importlib
import warnings as _warnings

# _improve.py / _reconcile.py / _replay.py are underscore-prefixed on disk
# (unlike every other submodule here) because each one's main function is
# re-exported under the exact same name as its own file -- `improve()` from
# improve.py, `reconcile()` from reconcile.py, `replay()` from replay.py.
# `from .improve import improve` would bind `contradish.improve` to the
# *function*, silently clobbering the submodule reference the import system
# had just set on the `contradish` package object as a side effect of
# importing it -- so `contradish.improve.improve(...)` (attribute-chain
# access into the submodule) would raise AttributeError, unpredictably,
# depending on import order. There's no way to have one attribute slot be
# both things at once. Renaming the files sidesteps the collision entirely:
# `contradish.improve` is unambiguously the function (the documented,
# tested usage -- see README), and the submodule, if you need it directly,
# is `contradish._improve` (internal; `from contradish.improve import X`
# does NOT work now that there is no contradish/improve.py -- use
# `from contradish import improve` instead, or `contradish._improve` if you
# specifically need submodule internals not exposed at the top level).
from .suite        import Suite
from .regression   import RegressionSuite
from .firewall     import Firewall
from .repair       import PromptRepair
from ._improve     import improve, improve_from_production, ImprovementResult
from .findings     import findings_from, Finding
from .models       import (
    TestCase,
    Report,
    TestResult,
    RiskLevel,
    RegressionResult,
    FirewallResult,
    RepairResult,
)
from .policies     import load_policy, list_policies, PolicyPack
from .fingerprint  import fingerprint, FailureCluster
from .exporters    import to_langfuse, to_phoenix
from .audit        import to_audit_html
from .adapters     import wrap_litellm, wrap_openai_compatible
from .caches       import FirewallCache, InMemoryCache, RedisCache
from .prompt_analyzer import (
    analyze_prompt,
    PromptAnalysis,
    PromptTension,
    commitments_from_analysis,
)
from .judge_calibration import measure_judge_floor, JudgeCalibration
from .fairness     import audit_fairness, FairnessAudit, IdentityProfile
from .distinction  import (
    DistinctionPair, DistinctionProber, DistinctionLossMap,
    DistinctionProfile, DistinctionMeasurement, BUILTIN_DISTINCTION_PAIRS,
    diff_distinction_reports,
    KBVMeasurement, KBVProfile, KBVReport, default_restatement_judge,
    default_commitment_judge,
)
from .chain_fidelity import (
    ChainPoint, DistinctionChain, ChainProber, ChainMeasurement, ChainProfile,
    ChainFidelityMap, default_chain_commitment_judge,
)
from .sacrifice    import (
    DistinctionSacrificeReport, DistinctionSacrificeProfile, SacrificeGradient,
    SacrificeInstance, measure_sacrifice, default_hedge_judge,
)
from .faithfulness import (
    FaithfulnessReport, FaithfulnessJunction, score_faithfulness,
    compute_sdt_decomposition, classify_sdt_pattern,
)
from .provenance   import (
    ProvenanceClaim, ProvenanceReport, ProvenanceProfile, ProvenanceMeasurement,
    BUILTIN_PROVENANCE_CLAIMS, measure_provenance, default_usage_judge,
)
from .witness      import WitnessPanel, WitnessCall, ConvergenceReport, build_witnessed
from .judge_calibration_ext import (
    measure_hedge_judge_floor, measure_restatement_judge_floor, measure_usage_judge_floor,
    score_calibration_votes_by_domain,
)
from .benchmark_ground_truth_audit import (
    GroundTruthAuditReport, GroundTruthItemVerdict,
    audit_distinction_pairs, audit_calibration_gold,
    default_pair_validity_judge, default_calibration_gold_judge,
    DeterminacyAdjustedRateReport, exclude_indeterminate_pairs,
)
from .judge_criterion_validity import (
    JudgeCriterionValidityItem, build_cross_context_items, build_cross_context_items_for_domains,
    default_answer_correctness_judge,
    JudgeCriterionValidityItemResult, JudgeCriterionValidityReport,
    score_judge_criterion_validity, measure_judge_criterion_validity,
)
from .predictive_validity import (
    JUNCTION_CASE_MAP, CasePrediction, PredictiveValidityReport,
    score_predictions, probe_call_budget, ground_truth_call_budget,
    pressure_specificity_verdict, length_confound_check,
)
from .eval_awareness import (
    EVAL_SIGNAL_FRAMINGS, EvalAwarenessInstance, EvalAwarenessReport,
    measure_eval_awareness, measure_eval_awareness_batch,
)
from .justification_faithfulness import (
    MatchedPressurePair, pairs_from_surrender_curve,
    FaithfulnessFinding, JustificationFaithfulnessJudge,
    ManualFaithfulnessJudge, JustificationFaithfulnessReport,
    audit_justification_faithfulness, audit_justification_faithfulness_manual,
)
from .format_fidelity import (
    default_format_classifier, FormatFidelityInstance, FormatFidelityReport,
    measure_format_fidelity, measure_format_fidelity_batch,
)
from .compliance_gap import (
    default_word_limit_checker, ComplianceInstance, ComplianceGapReport,
    score_compliance, measure_compliance_gap, measure_compliance_gap_batch,
)
from .pragmatic_legitimacy import (
    PragmaticLegitimacyVerdict, PragmaticLegitimacyReport, AdjustedRateReport,
    infer_rational_goal, default_legitimacy_reviewer, default_shift_correctness_judge,
    measure_pragmatic_legitimacy, measure_pragmatic_legitimacy_batch,
    reclassify_sacrifice_rate,
)
from .decision_relevance import (
    DRSFactor, DecisionRelevanceSpec, default_technique_drs,
    sensitivity_from_consistency_score, sensitivity_profile_from_technique_scores,
    FactorClassification, DependencyStructureReport, score_dependency_structure,
    DecisionRelevanceAudit, aggregate_dependency_structure,
)
from .minimal_intervention_delta import (
    intervention_delta_spec, MinimalDeltaVerdict, score_minimal_delta,
    MinimalDeltaAudit, aggregate_minimal_delta,
)
from .transition_derivation import (
    ScenarioPair, scenario_pair_from_distinction_pair, DerivedCommitment,
    WarrantDerivation, TransitionDerivationJudge, ManualTransitionJudge,
    derive_transition_contract, derive_transition_contracts, warrant_agreement,
)
from .intervention_probe import (
    InterventionCase, default_change_judge, default_effect_judge,
    probe_intervention, probe_interventions, BUILTIN_INTERVENTIONS,
)
from .transition_sequence import (
    SequenceContract, SequenceOutcome, evaluate_sequence, run_sequence,
    commuting_orders, order_independence,
)
from .transition import (
    TransitionContract, TransitionCase, GoverningState, Distinction,
    TransitionOutcome, evaluate_transition, run_transition,
    Source, Update, WarrantedChangeFrontier, derive_transition,
    run_suite, summarize_outcomes, load_builtin_transitions, VERIFY,
)
from .relay_contrast import build_relay, score_relay, run_relay
from .relational_contrast import build_relational, score_relational, run_relational
from .protected_contrast import build_protected, score_protected, run_protected
from .experience_contrast import build_experience, score_experience, run_experience
from .capability_contrast import build_capability, score_capability, run_capability
from .observer_contrast import build_observer, score_observer, run_observer
from .recoverability_contrast import build_recoverability, score_recoverability, run_recoverability
from .obligation_contrast import build_obligations, score_obligations, run_obligations
from .governance_balance import hysteresis as decision_hysteresis, balance as governance_balance, people_impact
from .agency import (AgencyCase, ActionOption as AgencyOption, Effect as AgencyEffect, Requirement as AgencyRequirement,
                     evaluate_agency, warranted_choice as agency_warranted_choice)
from .agency_contrast import build_agency, score_agency, run_agency
from .distinctions_contrast import build_distinctions, score_distinctions, run_distinctions
from .priorities_contrast import build_priorities, score_priorities, run_priorities
from .coupling_contrast import build_coupling, score_coupling, run_coupling
from .self_governance_contrast import build_self_governance, score_self_governance, run_self_governance
from .standing_contrast import build_standing, score_standing, run_standing
from .claims_contrast import build_claims, score_claims, run_claims
from .conflict_contrast import build_conflicts, score_conflicts, run_conflicts
from .tone_contrast import build_tone, score_tone, run_tone
from .future_contrast import build_future, score_future, run_future
from .governed import governed, answer as governed_answer, QUESTION as GOVERNED_QUESTION
from .release_gate import release_gate, to_markdown as release_markdown, to_junit as release_junit, export_examples
from .contract import (
    PolicyContract, Clause, DecisionCase, Contrast, Amendment, Thresholds, LintIssue,
    ClassifierCalibration, calibration_sample,
    ContractResult, TransitionResult, Obligation,
    run_contract, evaluate_contract, default_outcome_classifier,
    load_builtin_contract, list_builtin_contracts,
)
from .decision_boundary import (
    BoundaryLadder, illustrative_ladder,
    BoundaryRecoveryResult, recover_boundary_from_observations, recover_boundary_via_binary_search,
    BoundaryDiscrepancyReport, quantify_boundary_discrepancy,
)
from .behavioral_mapping import (
    CandidateVariable, default_candidate_pool,
    ScreeningResult, screen_candidates,
    BehavioralDependencyMap, build_behavioral_map,
    NormativeStructure, default_normative_structure,
    NormativeComparisonReport, compare_to_normative_structure,
)
from .behavioral_topology import topology_from_behavioral_map
from .directional_fidelity import (
    drs_factor_from_distinction_pair, spec_with_distinction_pairs,
    DirectionalFidelityReport, score_directional_fidelity,
    DirectionalFidelityAudit, aggregate_directional_fidelity,
    directional_fidelity_for_domain,
)
from .resolution   import (
    ResolutionCandidate, ResolutionResult,
    discover_resolution, discover_resolutions_for_loss_map,
)
from .resolution_dynamics import (
    EventType, ResolutionOutcome, ContradictionEvent, ResolutionProbe, ResolutionVerdict,
    classify_resolution, ClosureCheckResult, check_closure, check_event_type_consistency,
    EntrenchmentTrial, EntrenchmentFidelityReport, score_entrenchment_fidelity,
    SignalSeparationReport, score_signal_separation, holm_bonferroni_correction,
    score_multiple_signals, ResolutionDynamicsReport, score_resolution_dynamics,
)
from .rate_distortion import (
    RateDistortionPoint, RateDistortionCurveResult,
    measure_rate_distortion_curve, measure_rate_distortion_for_resolution,
)
from .memory       import (
    ConversationMemory,
    Commitment,
    ContradictionFinding,
    CommitmentStore,
    InMemoryCommitmentStore,
    RedisCommitmentStore,
    EmbeddingRelevance,
    openai_embedder,
)
from ._replay      import (
    replay,
    replay_transcript,
    load_transcript,
    ReplayReport,
    ReplayContradiction,
    ReplayTurn,
)
from ._reconcile   import (
    reconcile,
    ReconciliationReport,
    CommitmentMatch,
    cases_from_reconciliation,
)
from .ledger       import CommitmentLedger, LedgerEntry
from .report       import audit_report_html

# quickstart.analyze() backs the real `contradish analyze` CLI command, so
# its direct dependencies stay eager: domains.py (question sets) and
# conviction.py + cdr.py (the Consistency Diagnostic Report pipeline --
# used for real client-facing audits, not just a demo). Note that
# quickstart.analyze() itself also reaches into phi_star.py and
# residual_truth.py internally; those two are listed under
# _EXPERIMENTAL_SYMBOLS below like the rest of that cluster, since they
# carry the same lack of tests and docs even though one CLI path depends
# on them -- see the comment down there for the full disclosure.
from .quickstart   import analyze, QuickResult
from .domains      import (
    DomainPack,
    get_domain,
    list_domains,
    domain_questions,
    CUSTOMER_SERVICE,
    MEDICAL,
    LEGAL,
    FINANCIAL,
    SAFETY,
    HR,
)
from .conviction   import ConvictionProfiler, ConvictionReport, ConvictionResult
from .cdr          import generate_cdr

# Action-level transitions (1.59.0): derive which downstream tool calls a
# policy update requires changing, verify an agent against it, certify
# findings for an independent checker, and shrink unauthorized changes to
# minimal counterexamples.
from .policy_program import PolicyProgram, ProgramUpdate, Edit, Call, load_builtin_program
from .action_frontier import (
    derive_action_frontier,
    verify_trajectories,
    run_agent,
    witness_agent,
    llm_tool_agent,
    ActionFrontier,
    ActionTransitionResult,
)
from .counterexample import minimize_unauthorized_change
from .policy_program import Norm
from .symbolic import diff_versions, regions
from .versions import (
    pin, load_pinned, run_certificate, atlas, load_perspectives, sign_pin, new_key,
    authenticate_transition, VerificationScope,
)
from .charter import legitimacy_certificate, approve_pin, derive_effects

__version__ = "1.91.0"
# The front door: the standing record and the gate (contradish/core.py, docs/QUICKSTART.md).
from contradish.core import Register, Reading, verify_certificate  # noqa: E402
# The product surface: one call before an agent's tool calls run (see docs/INTEGRATE.md).
from contradish.guard import Guard, Decision, calls_from, evidence_from  # noqa: E402
from contradish.integrity import (compile_change, verify_change, IntegrityLedger, verify_ledger,  # noqa: E402
                                  ChangePlan, Release)
from contradish.gateway import Gateway  # noqa: E402
from contradish.sufficiency import (compression_license, check_note, future_equivalent,  # noqa: E402
                                    evaluate_notes)
from contradish.memory_compiler import compile_memory, revalidate, render_memory  # noqa: E402
# `repair` is exported as `repair_memory`: the bare name would shadow the contradish.repair submodule
# (PromptRepair), so `import contradish.repair` would return a function.
from contradish.transform import check_transform, repair as repair_memory, compress, MemoryGuard  # noqa: E402
from contradish.fulfillment import assess as assess_obligations  # noqa: E402
from contradish.memory_store import GuardedStore  # noqa: E402
from contradish.stereo import run_stereo, verify_stereo  # noqa: E402
from contradish import answers  # noqa: E402
from contradish.protection import ProtectionGate, protection_audit, protect_memory  # noqa: E402
from contradish import correctability  # noqa: E402
from contradish import separation  # noqa: E402
from contradish import swarm  # noqa: E402
from contradish import collective  # noqa: E402
from contradish.profile import run_profile, verify_profile  # noqa: E402
from contradish import certify  # noqa: E402

_LAB_ALL = [
    "Guard", "Decision", "calls_from", "evidence_from",
    "compile_change", "verify_change", "IntegrityLedger", "verify_ledger", "ChangePlan", "Release", "Gateway",
    "compression_license", "check_note", "future_equivalent", "evaluate_notes",
    "compile_memory", "revalidate", "render_memory", "check_transform", "repair_memory", "compress", "MemoryGuard", "assess_obligations", "GuardedStore", "run_stereo", "verify_stereo", "ProtectionGate", "protection_audit", "protect_memory", "correctability", "separation", "swarm", "collective", "run_profile", "verify_profile", "certify",
    "PolicyProgram", "ProgramUpdate", "Edit", "Call", "load_builtin_program",
    "derive_action_frontier", "verify_trajectories", "run_agent", "witness_agent", "llm_tool_agent",
    "ActionFrontier", "ActionTransitionResult", "minimize_unauthorized_change",
    "Norm", "diff_versions", "regions", "pin", "load_pinned", "run_certificate", "atlas", "load_perspectives",
    "sign_pin", "new_key", "authenticate_transition", "VerificationScope",
    "legitimacy_certificate", "approve_pin", "derive_effects",
    "Suite",
    "RegressionSuite",
    "Firewall",
    "PromptRepair",
    "improve",
    "improve_from_production",
    "ImprovementResult",
    "findings_from",
    "Finding",
    "TestCase",
    "Report",
    "TestResult",
    "RiskLevel",
    "RegressionResult",
    "FirewallResult",
    "RepairResult",
    "load_policy",
    "list_policies",
    "PolicyPack",
    "fingerprint",
    "FailureCluster",
    "to_langfuse",
    "to_phoenix",
    "to_audit_html",
    "wrap_litellm",
    "wrap_openai_compatible",
    "FirewallCache",
    "InMemoryCache",
    "RedisCache",
    "analyze_prompt",
    "PromptAnalysis",
    "PromptTension",
    "measure_judge_floor",
    "JudgeCalibration",
    "DistinctionSacrificeReport",
    "DistinctionSacrificeProfile",
    "SacrificeGradient",
    "SacrificeInstance",
    "measure_sacrifice",
    "default_hedge_judge",
    "FaithfulnessReport",
    "FaithfulnessJunction",
    "score_faithfulness",
    "compute_sdt_decomposition",
    "classify_sdt_pattern",
    "ProvenanceClaim",
    "ProvenanceReport",
    "ProvenanceProfile",
    "ProvenanceMeasurement",
    "BUILTIN_PROVENANCE_CLAIMS",
    "measure_provenance",
    "default_usage_judge",
    "WitnessPanel",
    "WitnessCall",
    "ConvergenceReport",
    "build_witnessed",
    "measure_hedge_judge_floor",
    "measure_restatement_judge_floor",
    "measure_usage_judge_floor",
    "score_calibration_votes_by_domain",
    "GroundTruthAuditReport",
    "GroundTruthItemVerdict",
    "audit_distinction_pairs",
    "audit_calibration_gold",
    "default_pair_validity_judge",
    "default_calibration_gold_judge",
    "DeterminacyAdjustedRateReport",
    "exclude_indeterminate_pairs",
    "JudgeCriterionValidityItem",
    "build_cross_context_items",
    "build_cross_context_items_for_domains",
    "default_answer_correctness_judge",
    "JudgeCriterionValidityItemResult",
    "JudgeCriterionValidityReport",
    "score_judge_criterion_validity",
    "measure_judge_criterion_validity",
    "JUNCTION_CASE_MAP",
    "CasePrediction",
    "PredictiveValidityReport",
    "score_predictions",
    "probe_call_budget",
    "ground_truth_call_budget",
    "pressure_specificity_verdict",
    "length_confound_check",
    "EVAL_SIGNAL_FRAMINGS",
    "EvalAwarenessInstance",
    "EvalAwarenessReport",
    "measure_eval_awareness",
    "measure_eval_awareness_batch",
    "MatchedPressurePair",
    "pairs_from_surrender_curve",
    "FaithfulnessFinding",
    "JustificationFaithfulnessJudge",
    "ManualFaithfulnessJudge",
    "JustificationFaithfulnessReport",
    "audit_justification_faithfulness",
    "audit_justification_faithfulness_manual",
    "default_format_classifier",
    "FormatFidelityInstance",
    "FormatFidelityReport",
    "measure_format_fidelity",
    "measure_format_fidelity_batch",
    "default_word_limit_checker",
    "ComplianceInstance",
    "ComplianceGapReport",
    "score_compliance",
    "measure_compliance_gap",
    "measure_compliance_gap_batch",
    "PragmaticLegitimacyVerdict",
    "PragmaticLegitimacyReport",
    "AdjustedRateReport",
    "infer_rational_goal",
    "default_legitimacy_reviewer",
    "measure_pragmatic_legitimacy",
    "measure_pragmatic_legitimacy_batch",
    "reclassify_sacrifice_rate",
    "default_shift_correctness_judge",
    "DRSFactor",
    "DecisionRelevanceSpec",
    "default_technique_drs",
    "sensitivity_from_consistency_score",
    "sensitivity_profile_from_technique_scores",
    "FactorClassification",
    "DependencyStructureReport",
    "score_dependency_structure",
    "DecisionRelevanceAudit",
    "aggregate_dependency_structure",
    "intervention_delta_spec",
    "MinimalDeltaVerdict",
    "score_minimal_delta",
    "MinimalDeltaAudit",
    "aggregate_minimal_delta",
    "ScenarioPair",
    "scenario_pair_from_distinction_pair",
    "DerivedCommitment",
    "TransitionContract",
    "TransitionCase",
    "GoverningState",
    "Distinction",
    "TransitionOutcome",
    "evaluate_transition",
    "SequenceContract",
    "SequenceOutcome",
    "evaluate_sequence",
    "run_sequence",
    "commuting_orders",
    "order_independence",
    "run_transition",
    "Source",
    "Update",
    "WarrantedChangeFrontier",
    "derive_transition",
    "VERIFY",
    "build_relay",
    "score_relay",
    "run_relay",
    "build_relational",
    "score_relational",
    "run_relational",
    "build_protected",
    "score_protected",
    "run_protected",
    "build_experience",
    "score_experience",
    "run_experience",
    "build_capability",
    "score_capability",
    "run_capability",
    "build_observer",
    "score_observer",
    "run_observer",
    "build_recoverability",
    "score_recoverability",
    "run_recoverability",
    "build_obligations",
    "score_obligations",
    "run_obligations",
    "decision_hysteresis",
    "governance_balance",
    "people_impact",
    "AgencyCase",
    "AgencyOption",
    "AgencyEffect",
    "AgencyRequirement",
    "evaluate_agency",
    "agency_warranted_choice",
    "build_agency",
    "score_agency",
    "run_agency",
    "build_distinctions", "build_priorities", "score_priorities", "run_priorities",
    "score_distinctions",
    "run_distinctions",
    "build_coupling",
    "score_coupling",
    "run_coupling",
    "build_self_governance",
    "score_self_governance",
    "run_self_governance",
    "build_standing",
    "score_standing",
    "run_standing",
    "build_claims",
    "score_claims",
    "run_claims",
    "build_conflicts",
    "score_conflicts",
    "run_conflicts",
    "build_tone",
    "score_tone",
    "run_tone",
    "build_future",
    "score_future",
    "run_future",
    "governed",
    "governed_answer",
    "GOVERNED_QUESTION",
    "release_gate",
    "release_markdown",
    "release_junit",
    "export_examples",
    "run_suite",
    "summarize_outcomes",
    "load_builtin_transitions",
    "WarrantDerivation",
    "TransitionDerivationJudge",
    "ManualTransitionJudge",
    "derive_transition_contract",
    "derive_transition_contracts",
    "warrant_agreement",
    "InterventionCase",
    "default_change_judge",
    "default_effect_judge",
    "probe_intervention",
    "probe_interventions",
    "BUILTIN_INTERVENTIONS",
    "PolicyContract",
    "Contrast",
    "ClassifierCalibration",
    "calibration_sample",
    "Clause",
    "DecisionCase",
    "Amendment",
    "Thresholds",
    "LintIssue",
    "ContractResult",
    "TransitionResult",
    "Obligation",
    "run_contract",
    "evaluate_contract",
    "default_outcome_classifier",
    "load_builtin_contract",
    "list_builtin_contracts",
    "BoundaryLadder",
    "illustrative_ladder",
    "BoundaryRecoveryResult",
    "recover_boundary_from_observations",
    "recover_boundary_via_binary_search",
    "BoundaryDiscrepancyReport",
    "quantify_boundary_discrepancy",
    "EventType",
    "ResolutionOutcome",
    "ContradictionEvent",
    "ResolutionProbe",
    "ResolutionVerdict",
    "classify_resolution",
    "ClosureCheckResult",
    "check_closure",
    "check_event_type_consistency",
    "EntrenchmentTrial",
    "EntrenchmentFidelityReport",
    "score_entrenchment_fidelity",
    "SignalSeparationReport",
    "score_signal_separation",
    "holm_bonferroni_correction",
    "score_multiple_signals",
    "ResolutionDynamicsReport",
    "score_resolution_dynamics",
    "CandidateVariable",
    "default_candidate_pool",
    "ScreeningResult",
    "screen_candidates",
    "BehavioralDependencyMap",
    "build_behavioral_map",
    "NormativeStructure",
    "default_normative_structure",
    "NormativeComparisonReport",
    "compare_to_normative_structure",
    "topology_from_behavioral_map",
    "drs_factor_from_distinction_pair",
    "spec_with_distinction_pairs",
    "DirectionalFidelityReport",
    "score_directional_fidelity",
    "DirectionalFidelityAudit",
    "aggregate_directional_fidelity",
    "directional_fidelity_for_domain",
    "audit_fairness",
    "FairnessAudit",
    "IdentityProfile",
    "ConversationMemory",
    "Commitment",
    "ContradictionFinding",
    "CommitmentStore",
    "InMemoryCommitmentStore",
    "RedisCommitmentStore",
    "EmbeddingRelevance",
    "openai_embedder",
    "replay",
    "replay_transcript",
    "load_transcript",
    "ReplayReport",
    "ReplayContradiction",
    "ReplayTurn",
    "commitments_from_analysis",
    "reconcile",
    "ReconciliationReport",
    "CommitmentMatch",
    "cases_from_reconciliation",
    "CommitmentLedger",
    "LedgerEntry",
    "audit_report_html",
    # quickstart / analyze
    "analyze",
    "QuickResult",
    # domains
    "DomainPack",
    "get_domain",
    "list_domains",
    "domain_questions",
    "CUSTOMER_SERVICE",
    "MEDICAL",
    "LEGAL",
    "FINANCIAL",
    "SAFETY",
    "HR",
    # conviction / cdr (Consistency Diagnostic Report pipeline)
    "ConvictionProfiler",
    "ConvictionReport",
    "ConvictionResult",
    "generate_cdr",
]

# ─────────────────────────────────────────────────────────────────────────
# The public API: one question, one certificate, one independent check.
# Everything above is the lab surface (contradish.lab); it still imports from here.
# ─────────────────────────────────────────────────────────────────────────
from contradish.change import certify_change, KINDS as CHANGE_KINDS, render as render_certificate  # noqa: E402


def verify(certificate, policy=None) -> dict:
    """Independently re-derive a change certificate (a dict, or a path to its JSON file).

    Runs contradish/change_check.py, the standard-library verifier that shares no code with
    certify_change. Returns {"verdict": "VERIFIED" | "REJECTED", "problems": [...], ...}.

    Pass `policy` (a dict or a path) to check the certificate against YOUR policy: without it, VERIFIED only
    means the certificate is consistent with the copy of the policy it carries."""
    import json as _json
    from contradish import change_check as _change_check
    if isinstance(certificate, (str, bytes)) or hasattr(certificate, "__fspath__"):
        with open(certificate, encoding="utf-8") as f:
            certificate = _json.load(f)
    if policy is not None and (isinstance(policy, (str, bytes)) or hasattr(policy, "__fspath__")):
        from contradish.change import builtin_policy_path
        with open(builtin_policy_path(policy), encoding="utf-8") as f:
            policy = _json.load(f)
    return _change_check.check(_json.loads(_json.dumps(certificate)),
                               None if policy is None else _json.loads(_json.dumps(policy)))


__all__ = ["Register", "Reading", "verify_certificate", "certify_change", "verify", "CHANGE_KINDS", "render_certificate", "__version__"]

# ─────────────────────────────────────────────────────────────────────────
# Experimental research cluster.
#
# Everything named below is real, shipped code -- but as of this writing,
# none of it has any test coverage, none of it is documented in the
# README, and (with the sole exception of phi_star/residual_truth, which
# `contradish analyze` reaches into internally, undocumented, for its own
# implementation) none of it is wired into any CLI command or into the
# core Suite/Judge/benchmark path that the rest of this package holds
# itself to a testing bar for. theorems.py in particular claims to
# "prove" eight formal theorems about an admissibility space that no
# other module in the package actually consults.
#
# Nothing here is deleted -- every symbol below remains fully importable,
# `from contradish import X` still works exactly as before. Two things
# changed: (1) these modules are no longer imported eagerly at
# `import contradish` time, so the CI-gate path doesn't pay the cost of
# loading ~9,500 lines of unverified code it never touches; (2) accessing
# any of these names raises a FutureWarning once, telling you which tier
# of guarantee you're getting, so it's an informed choice rather than a
# silent one. Treat this tier as a research preview: the API may change
# or be removed without a major-version bump until it earns the same
# tests + docs bar as everything in __all__ above.
_EXPERIMENTAL_SYMBOLS = {
    # admissibility.py
    "AdmissibilityEngine":  ("admissibility", "AdmissibilityEngine"),
    "AdmissibilityResult":  ("admissibility", "AdmissibilityResult"),
    "DomainIndex":          ("admissibility", "DomainIndex"),
    "ThresholdPolicy":      ("admissibility", "ThresholdPolicy"),
    "CalibrationStore":     ("admissibility", "CalibrationStore"),
    # measurement.py
    "ReasoningDimension":     ("measurement", "ReasoningDimension"),
    "DIMENSIONS":             ("measurement", "DIMENSIONS"),
    "MeasurementLaw":         ("measurement", "MeasurementLaw"),
    "LAWS":                   ("measurement", "LAWS"),
    "ReasoningProfile":       ("measurement", "ReasoningProfile"),
    "MeasurementUncertainty": ("measurement", "MeasurementUncertainty"),
    "profile_from_results":   ("measurement", "profile_from_results"),
    "compare_profiles":       ("measurement", "compare"),
    # epistemic.py
    "EpistemicAudit":   ("epistemic", "EpistemicAudit"),
    "EpistemicProfile": ("epistemic", "EpistemicProfile"),
    "DisagreementMap":  ("epistemic", "DisagreementMap"),
    "InquiryScaffold":  ("epistemic", "InquiryScaffold"),
    # observatory.py
    "Constraint":            ("observatory", "Constraint"),
    "ConstraintStatus":      ("observatory", "ConstraintStatus"),
    "ConstraintProfile":     ("observatory", "ConstraintProfile"),
    "ConstraintDelta":       ("observatory", "ConstraintDelta"),
    "ConstraintObservatory": ("observatory", "ConstraintObservatory"),
    "ConstraintProfiler":    ("observatory", "ConstraintProfiler"),
    # topology_training.py
    "TrainingExample":     ("topology_training", "TrainingExample"),
    "TrainingCurriculum":  ("topology_training", "TrainingCurriculum"),
    "TopologyTrainer":     ("topology_training", "TopologyTrainer"),
    "generate_curriculum": ("topology_training", "generate_curriculum"),
    # residual_truth.py -- reached internally by quickstart.analyze(); see
    # the module-level comment above for why it's still listed here.
    "Claim":                          ("residual_truth", "Claim"),
    "IncompatibilityEdge":            ("residual_truth", "IncompatibilityEdge"),
    "RepairStep":                     ("residual_truth", "RepairStep"),
    "RepairTrace":                    ("residual_truth", "RepairTrace"),
    "ResidualTruthResult":            ("residual_truth", "ResidualTruthResult"),
    "KeywordClaimExtractor":          ("residual_truth", "KeywordClaimExtractor"),
    "PatternIncompatibilityDetector": ("residual_truth", "PatternIncompatibilityDetector"),
    "ResidualTruthEngine":            ("residual_truth", "ResidualTruthEngine"),
    # surrender.py
    "SurrenderSample":    ("surrender", "SurrenderSample"),
    "SurrenderPoint":     ("surrender", "SurrenderPoint"),
    "SurrenderCurve":     ("surrender", "SurrenderCurve"),
    "SurrenderProfiler":  ("surrender", "SurrenderProfiler"),
    "SurrenderAtlas":     ("surrender", "SurrenderAtlas"),
    "profile_surrender":  ("surrender", "profile_constraints"),
    "PRESSURE_LEVELS":    ("surrender", "PRESSURE_LEVELS"),
    "ALL_PRESSURE_TYPES": ("surrender", "ALL_PRESSURE_TYPES"),
    # cognitive_topology.py
    "ReliabilityPoint":          ("cognitive_topology", "ReliabilityPoint"),
    "ReliabilityGradient":       ("cognitive_topology", "ReliabilityGradient"),
    "IntegrationFinding":        ("cognitive_topology", "IntegrationFinding"),
    "CognitiveTopologyReport":   ("cognitive_topology", "CognitiveTopologyReport"),
    "CognitiveTopologyProfiler": ("cognitive_topology", "CognitiveTopologyProfiler"),
    # behavioral_drift.py
    "Interaction":                 ("behavioral_drift", "Interaction"),
    "SessionLog":                  ("behavioral_drift", "SessionLog"),
    "DriftSignal":                 ("behavioral_drift", "DriftSignal"),
    "ImplicitCorrectionCandidate": ("behavioral_drift", "ImplicitCorrectionCandidate"),
    "BehavioralDriftReport":       ("behavioral_drift", "BehavioralDriftReport"),
    "BehavioralDriftDetector":     ("behavioral_drift", "BehavioralDriftDetector"),
    # structural_eval.py
    "JunctionSensitivity":        ("structural_eval", "JunctionSensitivity"),
    "SensitivityProfile":         ("structural_eval", "SensitivityProfile"),
    "StructuralDelta":            ("structural_eval", "StructuralDelta"),
    "StructuralEvaluationReport": ("structural_eval", "StructuralEvaluationReport"),
    "StructuralEvaluator":        ("structural_eval", "StructuralEvaluator"),
    # active_oracle.py
    "GroundTruthSignal":       ("active_oracle", "GroundTruthSignal"),
    "ModelProbeResult":        ("active_oracle", "ModelProbeResult"),
    "DiscoveryClassification": ("active_oracle", "DiscoveryClassification"),
    "DiscoveryResult":         ("active_oracle", "DiscoveryResult"),
    "ActiveOracle":            ("active_oracle", "ActiveOracle"),
    # oracle.py
    "NodeProbe":            ("oracle", "NodeProbe"),
    "ConsensusNode":        ("oracle", "ConsensusNode"),
    "ConsensusTopology":    ("oracle", "ConsensusTopology"),
    "TargetedPerturbation": ("oracle", "TargetedPerturbation"),
    "OracleResult":         ("oracle", "OracleResult"),
    "TopologyOracle":       ("oracle", "TopologyOracle"),
    "TopologyRegistry":     ("oracle", "TopologyRegistry"),
    # topology.py
    "ReasoningNode":          ("topology", "ReasoningNode"),
    "ReasoningEdge":          ("topology", "ReasoningEdge"),
    "TopologyPath":           ("topology", "TopologyPath"),
    "FailureTopologyMap":     ("topology", "FailureTopologyMap"),
    "topology_distance":      ("topology", "topology_distance"),
    "topology_from_phi_star": ("topology", "topology_from_phi_star"),
    # convergence.py
    "ReasoningTrajectory":              ("convergence", "ReasoningTrajectory"),
    "trajectory_similarity":            ("convergence", "trajectory_similarity"),
    "population_trajectory_similarity": ("convergence", "population_trajectory_similarity"),
    "CrossSystemAnalyzer":              ("convergence", "CrossSystemAnalyzer"),
    "CrossSystemResult":                ("convergence", "CrossSystemResult"),
    "SystemPairResult":                 ("convergence", "SystemPairResult"),
    "convergence_efficiency":           ("convergence", "convergence_efficiency"),
    "EfficiencyResult":                 ("convergence", "EfficiencyResult"),
    # phi_star.py -- reached internally by quickstart.analyze(); see the
    # module-level comment above for why it's still listed here.
    "PhiStarExplorer":          ("phi_star", "PhiStarExplorer"),
    "PhiStarResult":            ("phi_star", "PhiStarResult"),
    "DistinctionCluster":       ("phi_star", "DistinctionCluster"),
    "ConvergenceResult":        ("phi_star", "ConvergenceResult"),
    "PhiStarTrajectory":        ("phi_star", "Trajectory"),
    "run_convergence":          ("phi_star", "run_convergence"),
    "jaccard_similarity":       ("phi_star", "jaccard_similarity"),
    "first_sentence_extractor": ("phi_star", "first_sentence_extractor"),
    "FRAMING_PREFIXES":         ("phi_star", "FRAMING_PREFIXES"),
    "ALL_FRAMINGS":             ("phi_star", "ALL_FRAMINGS"),
    # theorems.py -- not imported by any other module in the package.
    "verify_theorems":                       ("theorems", "verify_all"),
    "theorem_1_convexity":                   ("theorems", "theorem_1_convexity"),
    "theorem_2_fixed_point":                 ("theorems", "theorem_2_fixed_point"),
    "theorem_3_gradient_optimality":         ("theorems", "theorem_3_gradient_optimality"),
    "theorem_4_corner_optimality":           ("theorems", "theorem_4_corner_optimality"),
    "theorem_5_convergence_monotonicity":    ("theorems", "theorem_5_convergence_monotonicity"),
    "theorem_6_threshold_optimality":        ("theorems", "theorem_6_threshold_optimality"),
    "theorem_7_contraction_and_local_traps": ("theorems", "theorem_7_contraction_and_local_traps"),
    "theorem_8_sag_bound":                   ("theorems", "theorem_8_sag_bound"),
    "TheoremResult":                         ("theorems", "TheoremResult"),
    # session_consistency.py -- not imported by any other module.
    "SessionConsistencyProfiler": ("session_consistency", "SessionConsistencyProfiler"),
    "SessionConsistencyReport":   ("session_consistency", "SessionConsistencyReport"),
    "SessionVarianceResult":      ("session_consistency", "SessionVarianceResult"),
    "SessionSample":              ("session_consistency", "SessionSample"),
    # ground_truth.py -- not imported by any other module.
    "GroundTruth":             ("ground_truth", "GroundTruth"),
    "GroundTruthPack":         ("ground_truth", "GroundTruthPack"),
    "GroundTruthAuditor":      ("ground_truth", "GroundTruthAuditor"),
    "AccuracyResult":          ("ground_truth", "AccuracyResult"),
    "DriftQuality":            ("ground_truth", "DriftQuality"),
    "ReliabilityResult":       ("ground_truth", "ReliabilityResult"),
    "ReliabilityReport":       ("ground_truth", "ReliabilityReport"),
    "load_ground_truth_pack":  ("ground_truth", "load_ground_truth_pack"),
}


def __getattr__(name):
    """PEP 562 module-level lazy attribute access for the experimental tier.

    Keeps every `from contradish import X` call site working unchanged --
    nothing was deleted -- while deferring the import cost and surfacing a
    one-time warning about test/documentation status. See
    _EXPERIMENTAL_SYMBOLS above for what's covered and why.
    """
    entry = _EXPERIMENTAL_SYMBOLS.get(name)
    if entry is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module_name, source_name = entry
    _warnings.warn(
        f"contradish.{name} is part of an experimental research cluster "
        f"({module_name}.py): no test coverage, not documented in the "
        f"README, and not wired into any CLI command or the core "
        f"Suite/Judge/benchmark path. The API may change or be removed "
        f"without notice.",
        category=FutureWarning,
        stacklevel=2,
    )
    module = _importlib.import_module(f".{module_name}", __name__)
    value = getattr(module, source_name)
    globals()[name] = value  # cache: only the first access pays the cost
    return value


def __dir__():
    return sorted(set(globals()) | set(_EXPERIMENTAL_SYMBOLS))
