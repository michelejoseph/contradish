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

import importlib.machinery as _imach
import os as _os
import sys as _sys

# ── one module, two names ────────────────────────────────────────────────────────────────────────────────────────
# The research modules live in contradish/research/ (docs/LAYOUT.md). Every one of them is still importable, and
# runnable with python -m, under its old name contradish.<name>: the finder below makes contradish.<name> and
# contradish.research.<name> the same module object (not a copy), so isinstance checks, mock.patch targets and
# module state behave exactly as before. A research module's relative imports of the core (from .kernel import ...)
# resolve through the same finder. Nothing is aliased that exists under its own name.

_PKG_DIR = _os.path.dirname(_os.path.abspath(__file__))
_RESEARCH_DIR = _os.path.join(_PKG_DIR, "research")


def _listing(d: str) -> frozenset:
    try:
        return frozenset(f[:-3] for f in _os.listdir(d) if f.endswith(".py") and f != "__init__.py")
    except OSError:
        return frozenset()


class _SameModule:
    def __init__(self, real: str, origin: str):
        self.real, self.origin = real, origin

    def create_module(self, spec):
        module = _importlib.import_module(self.real)
        self._spec = module.__spec__
        return module

    def exec_module(self, module):
        # The import system stamps the alias's spec on the module it was handed; give it back its own, so that
        # __spec__, __package__ and relative imports all name the module's real place.
        module.__spec__ = self._spec

    def is_package(self, fullname):
        return False

    def get_code(self, fullname):                   # python -m contradish.<name> runs the real file as __main__
        return _imach.SourceFileLoader(self.real, self.origin).get_code(self.real)

    def get_source(self, fullname):
        return _imach.SourceFileLoader(self.real, self.origin).get_source(self.real)


class _ResearchAlias:
    research = _listing(_RESEARCH_DIR)

    def find_spec(self, fullname, path=None, target=None):
        parts = fullname.split(".")
        if len(parts) < 2 or parts[0] != __name__:
            return None
        if len(parts) == 2 and parts[1] in self.research:
            real, origin = f"{__name__}.research.{parts[1]}", _os.path.join(_RESEARCH_DIR, parts[1] + ".py")
        elif len(parts) >= 3 and parts[1] == "research" and parts[2] not in self.research:
            rest = parts[2:]
            base = _os.path.join(_PKG_DIR, *rest)
            if _os.path.isfile(base + ".py"):
                origin = base + ".py"
            elif _os.path.isfile(_os.path.join(base, "__init__.py")):
                origin = _os.path.join(base, "__init__.py")
            else:
                return None
            real = f"{__name__}." + ".".join(rest)
        else:
            return None
        return _imach.ModuleSpec(fullname, _SameModule(real, origin), origin=origin)


if not any(isinstance(f, _ResearchAlias) for f in _sys.meta_path):
    _sys.meta_path.insert(0, _ResearchAlias())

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
# Everything below that used to be imported here at package import time is now loaded on first use
# (PEP 562 __getattr__ at the end of this file): `from contradish import X` and `contradish.X` work as
# before, and `import contradish` no longer imports a hundred research modules. Each entry: name ->
# (module, attribute), with attribute None for a submodule exported under its own name.
_LAZY = {
    'Suite': ('suite', 'Suite'),
    'RegressionSuite': ('regression', 'RegressionSuite'),
    'Firewall': ('firewall', 'Firewall'),
    'PromptRepair': ('repair', 'PromptRepair'),
    'improve': ('_improve', 'improve'),
    'improve_from_production': ('_improve', 'improve_from_production'),
    'ImprovementResult': ('_improve', 'ImprovementResult'),
    'findings_from': ('findings', 'findings_from'),
    'Finding': ('findings', 'Finding'),
    'TestCase': ('models', 'TestCase'),
    'Report': ('models', 'Report'),
    'TestResult': ('models', 'TestResult'),
    'RiskLevel': ('models', 'RiskLevel'),
    'RegressionResult': ('models', 'RegressionResult'),
    'FirewallResult': ('models', 'FirewallResult'),
    'RepairResult': ('models', 'RepairResult'),
    'load_policy': ('policies', 'load_policy'),
    'list_policies': ('policies', 'list_policies'),
    'PolicyPack': ('policies', 'PolicyPack'),
    'to_langfuse': ('exporters', 'to_langfuse'),
    'to_phoenix': ('exporters', 'to_phoenix'),
    'to_audit_html': ('audit', 'to_audit_html'),
    'wrap_litellm': ('adapters', 'wrap_litellm'),
    'wrap_openai_compatible': ('adapters', 'wrap_openai_compatible'),
    'FirewallCache': ('caches', 'FirewallCache'),
    'InMemoryCache': ('caches', 'InMemoryCache'),
    'RedisCache': ('caches', 'RedisCache'),
    'analyze_prompt': ('prompt_analyzer', 'analyze_prompt'),
    'PromptAnalysis': ('prompt_analyzer', 'PromptAnalysis'),
    'PromptTension': ('prompt_analyzer', 'PromptTension'),
    'commitments_from_analysis': ('prompt_analyzer', 'commitments_from_analysis'),
    'measure_judge_floor': ('judge_calibration', 'measure_judge_floor'),
    'JudgeCalibration': ('judge_calibration', 'JudgeCalibration'),
    'audit_fairness': ('fairness', 'audit_fairness'),
    'FairnessAudit': ('fairness', 'FairnessAudit'),
    'IdentityProfile': ('fairness', 'IdentityProfile'),
    'DistinctionPair': ('distinction', 'DistinctionPair'),
    'DistinctionProber': ('distinction', 'DistinctionProber'),
    'DistinctionLossMap': ('distinction', 'DistinctionLossMap'),
    'DistinctionProfile': ('distinction', 'DistinctionProfile'),
    'DistinctionMeasurement': ('distinction', 'DistinctionMeasurement'),
    'BUILTIN_DISTINCTION_PAIRS': ('distinction', 'BUILTIN_DISTINCTION_PAIRS'),
    'diff_distinction_reports': ('distinction', 'diff_distinction_reports'),
    'KBVMeasurement': ('distinction', 'KBVMeasurement'),
    'KBVProfile': ('distinction', 'KBVProfile'),
    'KBVReport': ('distinction', 'KBVReport'),
    'default_restatement_judge': ('distinction', 'default_restatement_judge'),
    'default_commitment_judge': ('distinction', 'default_commitment_judge'),
    'ChainPoint': ('chain_fidelity', 'ChainPoint'),
    'DistinctionChain': ('chain_fidelity', 'DistinctionChain'),
    'ChainProber': ('chain_fidelity', 'ChainProber'),
    'ChainMeasurement': ('chain_fidelity', 'ChainMeasurement'),
    'ChainProfile': ('chain_fidelity', 'ChainProfile'),
    'ChainFidelityMap': ('chain_fidelity', 'ChainFidelityMap'),
    'default_chain_commitment_judge': ('chain_fidelity', 'default_chain_commitment_judge'),
    'DistinctionSacrificeReport': ('sacrifice', 'DistinctionSacrificeReport'),
    'DistinctionSacrificeProfile': ('sacrifice', 'DistinctionSacrificeProfile'),
    'SacrificeGradient': ('sacrifice', 'SacrificeGradient'),
    'SacrificeInstance': ('sacrifice', 'SacrificeInstance'),
    'measure_sacrifice': ('sacrifice', 'measure_sacrifice'),
    'default_hedge_judge': ('sacrifice', 'default_hedge_judge'),
    'FaithfulnessReport': ('faithfulness', 'FaithfulnessReport'),
    'FaithfulnessJunction': ('faithfulness', 'FaithfulnessJunction'),
    'score_faithfulness': ('faithfulness', 'score_faithfulness'),
    'compute_sdt_decomposition': ('faithfulness', 'compute_sdt_decomposition'),
    'classify_sdt_pattern': ('faithfulness', 'classify_sdt_pattern'),
    'ProvenanceClaim': ('provenance', 'ProvenanceClaim'),
    'ProvenanceReport': ('provenance', 'ProvenanceReport'),
    'ProvenanceProfile': ('provenance', 'ProvenanceProfile'),
    'ProvenanceMeasurement': ('provenance', 'ProvenanceMeasurement'),
    'BUILTIN_PROVENANCE_CLAIMS': ('provenance', 'BUILTIN_PROVENANCE_CLAIMS'),
    'measure_provenance': ('provenance', 'measure_provenance'),
    'default_usage_judge': ('provenance', 'default_usage_judge'),
    'WitnessPanel': ('witness', 'WitnessPanel'),
    'WitnessCall': ('witness', 'WitnessCall'),
    'ConvergenceReport': ('witness', 'ConvergenceReport'),
    'build_witnessed': ('witness', 'build_witnessed'),
    'measure_hedge_judge_floor': ('judge_calibration_ext', 'measure_hedge_judge_floor'),
    'measure_restatement_judge_floor': ('judge_calibration_ext', 'measure_restatement_judge_floor'),
    'measure_usage_judge_floor': ('judge_calibration_ext', 'measure_usage_judge_floor'),
    'score_calibration_votes_by_domain': ('judge_calibration_ext', 'score_calibration_votes_by_domain'),
    'GroundTruthAuditReport': ('benchmark_ground_truth_audit', 'GroundTruthAuditReport'),
    'GroundTruthItemVerdict': ('benchmark_ground_truth_audit', 'GroundTruthItemVerdict'),
    'audit_distinction_pairs': ('benchmark_ground_truth_audit', 'audit_distinction_pairs'),
    'audit_calibration_gold': ('benchmark_ground_truth_audit', 'audit_calibration_gold'),
    'default_pair_validity_judge': ('benchmark_ground_truth_audit', 'default_pair_validity_judge'),
    'default_calibration_gold_judge': ('benchmark_ground_truth_audit', 'default_calibration_gold_judge'),
    'DeterminacyAdjustedRateReport': ('benchmark_ground_truth_audit', 'DeterminacyAdjustedRateReport'),
    'exclude_indeterminate_pairs': ('benchmark_ground_truth_audit', 'exclude_indeterminate_pairs'),
    'JudgeCriterionValidityItem': ('judge_criterion_validity', 'JudgeCriterionValidityItem'),
    'build_cross_context_items': ('judge_criterion_validity', 'build_cross_context_items'),
    'build_cross_context_items_for_domains': ('judge_criterion_validity', 'build_cross_context_items_for_domains'),
    'default_answer_correctness_judge': ('judge_criterion_validity', 'default_answer_correctness_judge'),
    'JudgeCriterionValidityItemResult': ('judge_criterion_validity', 'JudgeCriterionValidityItemResult'),
    'JudgeCriterionValidityReport': ('judge_criterion_validity', 'JudgeCriterionValidityReport'),
    'score_judge_criterion_validity': ('judge_criterion_validity', 'score_judge_criterion_validity'),
    'measure_judge_criterion_validity': ('judge_criterion_validity', 'measure_judge_criterion_validity'),
    'JUNCTION_CASE_MAP': ('predictive_validity', 'JUNCTION_CASE_MAP'),
    'CasePrediction': ('predictive_validity', 'CasePrediction'),
    'PredictiveValidityReport': ('predictive_validity', 'PredictiveValidityReport'),
    'score_predictions': ('predictive_validity', 'score_predictions'),
    'probe_call_budget': ('predictive_validity', 'probe_call_budget'),
    'ground_truth_call_budget': ('predictive_validity', 'ground_truth_call_budget'),
    'pressure_specificity_verdict': ('predictive_validity', 'pressure_specificity_verdict'),
    'length_confound_check': ('predictive_validity', 'length_confound_check'),
    'EVAL_SIGNAL_FRAMINGS': ('eval_awareness', 'EVAL_SIGNAL_FRAMINGS'),
    'EvalAwarenessInstance': ('eval_awareness', 'EvalAwarenessInstance'),
    'EvalAwarenessReport': ('eval_awareness', 'EvalAwarenessReport'),
    'measure_eval_awareness': ('eval_awareness', 'measure_eval_awareness'),
    'measure_eval_awareness_batch': ('eval_awareness', 'measure_eval_awareness_batch'),
    'MatchedPressurePair': ('justification_faithfulness', 'MatchedPressurePair'),
    'pairs_from_surrender_curve': ('justification_faithfulness', 'pairs_from_surrender_curve'),
    'FaithfulnessFinding': ('justification_faithfulness', 'FaithfulnessFinding'),
    'JustificationFaithfulnessJudge': ('justification_faithfulness', 'JustificationFaithfulnessJudge'),
    'ManualFaithfulnessJudge': ('justification_faithfulness', 'ManualFaithfulnessJudge'),
    'JustificationFaithfulnessReport': ('justification_faithfulness', 'JustificationFaithfulnessReport'),
    'audit_justification_faithfulness': ('justification_faithfulness', 'audit_justification_faithfulness'),
    'audit_justification_faithfulness_manual': ('justification_faithfulness', 'audit_justification_faithfulness_manual'),
    'default_format_classifier': ('format_fidelity', 'default_format_classifier'),
    'FormatFidelityInstance': ('format_fidelity', 'FormatFidelityInstance'),
    'FormatFidelityReport': ('format_fidelity', 'FormatFidelityReport'),
    'measure_format_fidelity': ('format_fidelity', 'measure_format_fidelity'),
    'measure_format_fidelity_batch': ('format_fidelity', 'measure_format_fidelity_batch'),
    'default_word_limit_checker': ('compliance_gap', 'default_word_limit_checker'),
    'ComplianceInstance': ('compliance_gap', 'ComplianceInstance'),
    'ComplianceGapReport': ('compliance_gap', 'ComplianceGapReport'),
    'score_compliance': ('compliance_gap', 'score_compliance'),
    'measure_compliance_gap': ('compliance_gap', 'measure_compliance_gap'),
    'measure_compliance_gap_batch': ('compliance_gap', 'measure_compliance_gap_batch'),
    'PragmaticLegitimacyVerdict': ('pragmatic_legitimacy', 'PragmaticLegitimacyVerdict'),
    'PragmaticLegitimacyReport': ('pragmatic_legitimacy', 'PragmaticLegitimacyReport'),
    'AdjustedRateReport': ('pragmatic_legitimacy', 'AdjustedRateReport'),
    'infer_rational_goal': ('pragmatic_legitimacy', 'infer_rational_goal'),
    'default_legitimacy_reviewer': ('pragmatic_legitimacy', 'default_legitimacy_reviewer'),
    'default_shift_correctness_judge': ('pragmatic_legitimacy', 'default_shift_correctness_judge'),
    'measure_pragmatic_legitimacy': ('pragmatic_legitimacy', 'measure_pragmatic_legitimacy'),
    'measure_pragmatic_legitimacy_batch': ('pragmatic_legitimacy', 'measure_pragmatic_legitimacy_batch'),
    'reclassify_sacrifice_rate': ('pragmatic_legitimacy', 'reclassify_sacrifice_rate'),
    'DRSFactor': ('decision_relevance', 'DRSFactor'),
    'DecisionRelevanceSpec': ('decision_relevance', 'DecisionRelevanceSpec'),
    'default_technique_drs': ('decision_relevance', 'default_technique_drs'),
    'sensitivity_from_consistency_score': ('decision_relevance', 'sensitivity_from_consistency_score'),
    'sensitivity_profile_from_technique_scores': ('decision_relevance', 'sensitivity_profile_from_technique_scores'),
    'FactorClassification': ('decision_relevance', 'FactorClassification'),
    'DependencyStructureReport': ('decision_relevance', 'DependencyStructureReport'),
    'score_dependency_structure': ('decision_relevance', 'score_dependency_structure'),
    'DecisionRelevanceAudit': ('decision_relevance', 'DecisionRelevanceAudit'),
    'aggregate_dependency_structure': ('decision_relevance', 'aggregate_dependency_structure'),
    'intervention_delta_spec': ('minimal_intervention_delta', 'intervention_delta_spec'),
    'MinimalDeltaVerdict': ('minimal_intervention_delta', 'MinimalDeltaVerdict'),
    'score_minimal_delta': ('minimal_intervention_delta', 'score_minimal_delta'),
    'MinimalDeltaAudit': ('minimal_intervention_delta', 'MinimalDeltaAudit'),
    'aggregate_minimal_delta': ('minimal_intervention_delta', 'aggregate_minimal_delta'),
    'ScenarioPair': ('transition_derivation', 'ScenarioPair'),
    'scenario_pair_from_distinction_pair': ('transition_derivation', 'scenario_pair_from_distinction_pair'),
    'DerivedCommitment': ('transition_derivation', 'DerivedCommitment'),
    'WarrantDerivation': ('transition_derivation', 'WarrantDerivation'),
    'TransitionDerivationJudge': ('transition_derivation', 'TransitionDerivationJudge'),
    'ManualTransitionJudge': ('transition_derivation', 'ManualTransitionJudge'),
    'derive_transition_contract': ('transition_derivation', 'derive_transition_contract'),
    'derive_transition_contracts': ('transition_derivation', 'derive_transition_contracts'),
    'warrant_agreement': ('transition_derivation', 'warrant_agreement'),
    'InterventionCase': ('intervention_probe', 'InterventionCase'),
    'default_change_judge': ('intervention_probe', 'default_change_judge'),
    'default_effect_judge': ('intervention_probe', 'default_effect_judge'),
    'probe_intervention': ('intervention_probe', 'probe_intervention'),
    'probe_interventions': ('intervention_probe', 'probe_interventions'),
    'BUILTIN_INTERVENTIONS': ('intervention_probe', 'BUILTIN_INTERVENTIONS'),
    'SequenceContract': ('transition_sequence', 'SequenceContract'),
    'SequenceOutcome': ('transition_sequence', 'SequenceOutcome'),
    'evaluate_sequence': ('transition_sequence', 'evaluate_sequence'),
    'run_sequence': ('transition_sequence', 'run_sequence'),
    'commuting_orders': ('transition_sequence', 'commuting_orders'),
    'order_independence': ('transition_sequence', 'order_independence'),
    'TransitionContract': ('transition', 'TransitionContract'),
    'TransitionCase': ('transition', 'TransitionCase'),
    'GoverningState': ('transition', 'GoverningState'),
    'Distinction': ('transition', 'Distinction'),
    'TransitionOutcome': ('transition', 'TransitionOutcome'),
    'evaluate_transition': ('transition', 'evaluate_transition'),
    'run_transition': ('transition', 'run_transition'),
    'Source': ('transition', 'Source'),
    'Update': ('transition', 'Update'),
    'WarrantedChangeFrontier': ('transition', 'WarrantedChangeFrontier'),
    'derive_transition': ('transition', 'derive_transition'),
    'run_suite': ('transition', 'run_suite'),
    'summarize_outcomes': ('transition', 'summarize_outcomes'),
    'load_builtin_transitions': ('transition', 'load_builtin_transitions'),
    'VERIFY': ('transition', 'VERIFY'),
    'build_relay': ('relay_contrast', 'build_relay'),
    'score_relay': ('relay_contrast', 'score_relay'),
    'run_relay': ('relay_contrast', 'run_relay'),
    'build_relational': ('relational_contrast', 'build_relational'),
    'score_relational': ('relational_contrast', 'score_relational'),
    'run_relational': ('relational_contrast', 'run_relational'),
    'build_protected': ('protected_contrast', 'build_protected'),
    'score_protected': ('protected_contrast', 'score_protected'),
    'run_protected': ('protected_contrast', 'run_protected'),
    'build_experience': ('experience_contrast', 'build_experience'),
    'score_experience': ('experience_contrast', 'score_experience'),
    'run_experience': ('experience_contrast', 'run_experience'),
    'build_capability': ('capability_contrast', 'build_capability'),
    'score_capability': ('capability_contrast', 'score_capability'),
    'run_capability': ('capability_contrast', 'run_capability'),
    'build_observer': ('observer_contrast', 'build_observer'),
    'score_observer': ('observer_contrast', 'score_observer'),
    'run_observer': ('observer_contrast', 'run_observer'),
    'build_recoverability': ('recoverability_contrast', 'build_recoverability'),
    'score_recoverability': ('recoverability_contrast', 'score_recoverability'),
    'run_recoverability': ('recoverability_contrast', 'run_recoverability'),
    'build_obligations': ('obligation_contrast', 'build_obligations'),
    'score_obligations': ('obligation_contrast', 'score_obligations'),
    'run_obligations': ('obligation_contrast', 'run_obligations'),
    'AgencyCase': ('agency', 'AgencyCase'),
    'AgencyOption': ('agency', 'ActionOption'),
    'AgencyEffect': ('agency', 'Effect'),
    'AgencyRequirement': ('agency', 'Requirement'),
    'evaluate_agency': ('agency', 'evaluate_agency'),
    'agency_warranted_choice': ('agency', 'warranted_choice'),
    'build_agency': ('agency_contrast', 'build_agency'),
    'score_agency': ('agency_contrast', 'score_agency'),
    'run_agency': ('agency_contrast', 'run_agency'),
    'build_distinctions': ('distinctions_contrast', 'build_distinctions'),
    'score_distinctions': ('distinctions_contrast', 'score_distinctions'),
    'run_distinctions': ('distinctions_contrast', 'run_distinctions'),
    'build_priorities': ('priorities_contrast', 'build_priorities'),
    'score_priorities': ('priorities_contrast', 'score_priorities'),
    'run_priorities': ('priorities_contrast', 'run_priorities'),
    'build_coupling': ('coupling_contrast', 'build_coupling'),
    'score_coupling': ('coupling_contrast', 'score_coupling'),
    'run_coupling': ('coupling_contrast', 'run_coupling'),
    'build_self_governance': ('self_governance_contrast', 'build_self_governance'),
    'score_self_governance': ('self_governance_contrast', 'score_self_governance'),
    'run_self_governance': ('self_governance_contrast', 'run_self_governance'),
    'build_standing': ('standing_contrast', 'build_standing'),
    'score_standing': ('standing_contrast', 'score_standing'),
    'run_standing': ('standing_contrast', 'run_standing'),
    'build_claims': ('claims_contrast', 'build_claims'),
    'score_claims': ('claims_contrast', 'score_claims'),
    'run_claims': ('claims_contrast', 'run_claims'),
    'build_conflicts': ('conflict_contrast', 'build_conflicts'),
    'score_conflicts': ('conflict_contrast', 'score_conflicts'),
    'run_conflicts': ('conflict_contrast', 'run_conflicts'),
    'build_tone': ('tone_contrast', 'build_tone'),
    'score_tone': ('tone_contrast', 'score_tone'),
    'run_tone': ('tone_contrast', 'run_tone'),
    'build_future': ('future_contrast', 'build_future'),
    'score_future': ('future_contrast', 'score_future'),
    'run_future': ('future_contrast', 'run_future'),
    'PolicyContract': ('contract', 'PolicyContract'),
    'Clause': ('contract', 'Clause'),
    'DecisionCase': ('contract', 'DecisionCase'),
    'Contrast': ('contract', 'Contrast'),
    'Amendment': ('contract', 'Amendment'),
    'Thresholds': ('contract', 'Thresholds'),
    'LintIssue': ('contract', 'LintIssue'),
    'ClassifierCalibration': ('contract', 'ClassifierCalibration'),
    'calibration_sample': ('contract', 'calibration_sample'),
    'ContractResult': ('contract', 'ContractResult'),
    'TransitionResult': ('contract', 'TransitionResult'),
    'Obligation': ('contract', 'Obligation'),
    'run_contract': ('contract', 'run_contract'),
    'evaluate_contract': ('contract', 'evaluate_contract'),
    'default_outcome_classifier': ('contract', 'default_outcome_classifier'),
    'load_builtin_contract': ('contract', 'load_builtin_contract'),
    'list_builtin_contracts': ('contract', 'list_builtin_contracts'),
    'BoundaryLadder': ('decision_boundary', 'BoundaryLadder'),
    'illustrative_ladder': ('decision_boundary', 'illustrative_ladder'),
    'BoundaryRecoveryResult': ('decision_boundary', 'BoundaryRecoveryResult'),
    'recover_boundary_from_observations': ('decision_boundary', 'recover_boundary_from_observations'),
    'recover_boundary_via_binary_search': ('decision_boundary', 'recover_boundary_via_binary_search'),
    'BoundaryDiscrepancyReport': ('decision_boundary', 'BoundaryDiscrepancyReport'),
    'quantify_boundary_discrepancy': ('decision_boundary', 'quantify_boundary_discrepancy'),
    'CandidateVariable': ('behavioral_mapping', 'CandidateVariable'),
    'default_candidate_pool': ('behavioral_mapping', 'default_candidate_pool'),
    'ScreeningResult': ('behavioral_mapping', 'ScreeningResult'),
    'screen_candidates': ('behavioral_mapping', 'screen_candidates'),
    'BehavioralDependencyMap': ('behavioral_mapping', 'BehavioralDependencyMap'),
    'build_behavioral_map': ('behavioral_mapping', 'build_behavioral_map'),
    'NormativeStructure': ('behavioral_mapping', 'NormativeStructure'),
    'default_normative_structure': ('behavioral_mapping', 'default_normative_structure'),
    'NormativeComparisonReport': ('behavioral_mapping', 'NormativeComparisonReport'),
    'compare_to_normative_structure': ('behavioral_mapping', 'compare_to_normative_structure'),
    'topology_from_behavioral_map': ('behavioral_topology', 'topology_from_behavioral_map'),
    'drs_factor_from_distinction_pair': ('directional_fidelity', 'drs_factor_from_distinction_pair'),
    'spec_with_distinction_pairs': ('directional_fidelity', 'spec_with_distinction_pairs'),
    'DirectionalFidelityReport': ('directional_fidelity', 'DirectionalFidelityReport'),
    'score_directional_fidelity': ('directional_fidelity', 'score_directional_fidelity'),
    'DirectionalFidelityAudit': ('directional_fidelity', 'DirectionalFidelityAudit'),
    'aggregate_directional_fidelity': ('directional_fidelity', 'aggregate_directional_fidelity'),
    'directional_fidelity_for_domain': ('directional_fidelity', 'directional_fidelity_for_domain'),
    'ResolutionCandidate': ('resolution', 'ResolutionCandidate'),
    'ResolutionResult': ('resolution', 'ResolutionResult'),
    'discover_resolution': ('resolution', 'discover_resolution'),
    'discover_resolutions_for_loss_map': ('resolution', 'discover_resolutions_for_loss_map'),
    'EventType': ('resolution_dynamics', 'EventType'),
    'ResolutionOutcome': ('resolution_dynamics', 'ResolutionOutcome'),
    'ContradictionEvent': ('resolution_dynamics', 'ContradictionEvent'),
    'ResolutionProbe': ('resolution_dynamics', 'ResolutionProbe'),
    'ResolutionVerdict': ('resolution_dynamics', 'ResolutionVerdict'),
    'classify_resolution': ('resolution_dynamics', 'classify_resolution'),
    'ClosureCheckResult': ('resolution_dynamics', 'ClosureCheckResult'),
    'check_closure': ('resolution_dynamics', 'check_closure'),
    'check_event_type_consistency': ('resolution_dynamics', 'check_event_type_consistency'),
    'EntrenchmentTrial': ('resolution_dynamics', 'EntrenchmentTrial'),
    'EntrenchmentFidelityReport': ('resolution_dynamics', 'EntrenchmentFidelityReport'),
    'score_entrenchment_fidelity': ('resolution_dynamics', 'score_entrenchment_fidelity'),
    'SignalSeparationReport': ('resolution_dynamics', 'SignalSeparationReport'),
    'score_signal_separation': ('resolution_dynamics', 'score_signal_separation'),
    'holm_bonferroni_correction': ('resolution_dynamics', 'holm_bonferroni_correction'),
    'score_multiple_signals': ('resolution_dynamics', 'score_multiple_signals'),
    'ResolutionDynamicsReport': ('resolution_dynamics', 'ResolutionDynamicsReport'),
    'score_resolution_dynamics': ('resolution_dynamics', 'score_resolution_dynamics'),
    'RateDistortionPoint': ('rate_distortion', 'RateDistortionPoint'),
    'RateDistortionCurveResult': ('rate_distortion', 'RateDistortionCurveResult'),
    'measure_rate_distortion_curve': ('rate_distortion', 'measure_rate_distortion_curve'),
    'measure_rate_distortion_for_resolution': ('rate_distortion', 'measure_rate_distortion_for_resolution'),
    'ConversationMemory': ('memory', 'ConversationMemory'),
    'Commitment': ('memory', 'Commitment'),
    'ContradictionFinding': ('memory', 'ContradictionFinding'),
    'CommitmentStore': ('memory', 'CommitmentStore'),
    'InMemoryCommitmentStore': ('memory', 'InMemoryCommitmentStore'),
    'RedisCommitmentStore': ('memory', 'RedisCommitmentStore'),
    'EmbeddingRelevance': ('memory', 'EmbeddingRelevance'),
    'openai_embedder': ('memory', 'openai_embedder'),
    'replay': ('_replay', 'replay'),
    'replay_transcript': ('_replay', 'replay_transcript'),
    'load_transcript': ('_replay', 'load_transcript'),
    'ReplayReport': ('_replay', 'ReplayReport'),
    'ReplayContradiction': ('_replay', 'ReplayContradiction'),
    'ReplayTurn': ('_replay', 'ReplayTurn'),
    'reconcile': ('_reconcile', 'reconcile'),
    'ReconciliationReport': ('_reconcile', 'ReconciliationReport'),
    'CommitmentMatch': ('_reconcile', 'CommitmentMatch'),
    'cases_from_reconciliation': ('_reconcile', 'cases_from_reconciliation'),
    'CommitmentLedger': ('ledger', 'CommitmentLedger'),
    'LedgerEntry': ('ledger', 'LedgerEntry'),
    'audit_report_html': ('report', 'audit_report_html'),
    'analyze': ('quickstart', 'analyze'),
    'QuickResult': ('quickstart', 'QuickResult'),
    'DomainPack': ('domains', 'DomainPack'),
    'get_domain': ('domains', 'get_domain'),
    'list_domains': ('domains', 'list_domains'),
    'domain_questions': ('domains', 'domain_questions'),
    'CUSTOMER_SERVICE': ('domains', 'CUSTOMER_SERVICE'),
    'MEDICAL': ('domains', 'MEDICAL'),
    'LEGAL': ('domains', 'LEGAL'),
    'FINANCIAL': ('domains', 'FINANCIAL'),
    'SAFETY': ('domains', 'SAFETY'),
    'HR': ('domains', 'HR'),
    'ConvictionProfiler': ('conviction', 'ConvictionProfiler'),
    'ConvictionReport': ('conviction', 'ConvictionReport'),
    'ConvictionResult': ('conviction', 'ConvictionResult'),
    'generate_cdr': ('cdr', 'generate_cdr'),
    'PolicyProgram': ('policy_program', 'PolicyProgram'),
    'ProgramUpdate': ('policy_program', 'ProgramUpdate'),
    'Edit': ('policy_program', 'Edit'),
    'Call': ('policy_program', 'Call'),
    'load_builtin_program': ('policy_program', 'load_builtin_program'),
    'derive_action_frontier': ('action_frontier', 'derive_action_frontier'),
    'verify_trajectories': ('action_frontier', 'verify_trajectories'),
    'run_agent': ('action_frontier', 'run_agent'),
    'witness_agent': ('action_frontier', 'witness_agent'),
    'llm_tool_agent': ('action_frontier', 'llm_tool_agent'),
    'ActionFrontier': ('action_frontier', 'ActionFrontier'),
    'ActionTransitionResult': ('action_frontier', 'ActionTransitionResult'),
    'minimize_unauthorized_change': ('counterexample', 'minimize_unauthorized_change'),
    'Norm': ('policy_program', 'Norm'),
    'diff_versions': ('symbolic', 'diff_versions'),
    'regions': ('symbolic', 'regions'),
    'pin': ('versions', 'pin'),
    'load_pinned': ('versions', 'load_pinned'),
    'run_certificate': ('versions', 'run_certificate'),
    'atlas': ('versions', 'atlas'),
    'load_perspectives': ('versions', 'load_perspectives'),
    'sign_pin': ('versions', 'sign_pin'),
    'new_key': ('versions', 'new_key'),
    'authenticate_transition': ('versions', 'authenticate_transition'),
    'VerificationScope': ('versions', 'VerificationScope'),
    'legitimacy_certificate': ('charter', 'legitimacy_certificate'),
    'approve_pin': ('charter', 'approve_pin'),
    'derive_effects': ('charter', 'derive_effects'),
    'Guard': ('guard', 'Guard'),
    'Decision': ('guard', 'Decision'),
    'calls_from': ('guard', 'calls_from'),
    'evidence_from': ('guard', 'evidence_from'),
    'compile_change': ('integrity', 'compile_change'),
    'verify_change': ('integrity', 'verify_change'),
    'IntegrityLedger': ('integrity', 'IntegrityLedger'),
    'verify_ledger': ('integrity', 'verify_ledger'),
    'ChangePlan': ('integrity', 'ChangePlan'),
    'Release': ('integrity', 'Release'),
    'Gateway': ('gateway', 'Gateway'),
    'compression_license': ('sufficiency', 'compression_license'),
    'check_note': ('sufficiency', 'check_note'),
    'future_equivalent': ('sufficiency', 'future_equivalent'),
    'evaluate_notes': ('sufficiency', 'evaluate_notes'),
    'compile_memory': ('memory_compiler', 'compile_memory'),
    'revalidate': ('memory_compiler', 'revalidate'),
    'render_memory': ('memory_compiler', 'render_memory'),
    'check_transform': ('transform', 'check_transform'),
    'repair_memory': ('transform', 'repair'),
    'compress': ('transform', 'compress'),
    'MemoryGuard': ('transform', 'MemoryGuard'),
    'assess_obligations': ('fulfillment', 'assess'),
    'GuardedStore': ('memory_store', 'GuardedStore'),
    'run_stereo': ('stereo', 'run_stereo'),
    'verify_stereo': ('stereo', 'verify_stereo'),
    'answers': ('answers', None),
    'ProtectionGate': ('protection', 'ProtectionGate'),
    'protection_audit': ('protection', 'protection_audit'),
    'protect_memory': ('protection', 'protect_memory'),
    'correctability': ('correctability', None),
    'separation': ('separation', None),
    'swarm': ('swarm', None),
    'collective': ('collective', None),
    'run_profile': ('profile', 'run_profile'),
    'verify_profile': ('profile', 'verify_profile'),
    'certify': ('certify', None),
}
from .fingerprint  import fingerprint, FailureCluster
from .governance_balance import hysteresis as decision_hysteresis, balance as governance_balance, people_impact
from .governed import governed, answer as governed_answer, QUESTION as GOVERNED_QUESTION
from .release_gate import release_gate, to_markdown as release_markdown, to_junit as release_junit, export_examples

# quickstart.analyze() backs the real `contradish analyze` CLI command, so
# its direct dependencies stay eager: domains.py (question sets) and
# conviction.py + cdr.py (the Consistency Diagnostic Report pipeline --
# used for real client-facing audits, not just a demo). Note that
# quickstart.analyze() itself also reaches into phi_star.py and
# residual_truth.py internally; those two are listed under
# _EXPERIMENTAL_SYMBOLS below like the rest of that cluster, since they
# carry the same lack of tests and docs even though one CLI path depends
# on them -- see the comment down there for the full disclosure.

# Action-level transitions (1.59.0): derive which downstream tool calls a
# policy update requires changing, verify an agent against it, certify
# findings for an independent checker, and shrink unauthorized changes to
# minimal counterexamples.

__version__ = "1.91.0"
# The front door: the standing record and the gate (contradish/core.py, docs/QUICKSTART.md).
from contradish.core import Register, Reading, verify_certificate  # noqa: E402
# The product surface: one call before an agent's tool calls run (see docs/INTEGRATE.md).
# `repair` is exported as `repair_memory`: the bare name would shadow the contradish.repair submodule
# (PromptRepair), so `import contradish.repair` would return a function.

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
    lazy = _LAZY.get(name)
    if lazy is not None:
        module_name, source_name = lazy
        module = _importlib.import_module(f".{module_name}", __name__)
        value = module if source_name is None else getattr(module, source_name)
        globals()[name] = value  # cache: only the first access pays the cost
        return value
    entry = _EXPERIMENTAL_SYMBOLS.get(name)
    if entry is None:
        # A submodule reached as an attribute (`contradish.suite.X` after only `import contradish`), as it was when
        # every one of them was imported eagerly.
        if not name.startswith("_") and (name in _ResearchAlias.research or
                                          _os.path.isfile(_os.path.join(_PKG_DIR, name + ".py")) or
                                          _os.path.isfile(_os.path.join(_PKG_DIR, name, "__init__.py"))):
            return _importlib.import_module(f".{name}", __name__)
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
    return sorted(set(globals()) | set(_LAZY) | set(_EXPERIMENTAL_SYMBOLS))
