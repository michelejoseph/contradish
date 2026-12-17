"""
contradish/capabilities.py -- what contradish does, in a form a program can read and check.

    contradish capabilities            human-readable
    contradish capabilities --json     contradish.capabilities/1 (the same as capabilities.json at the repository root)

Each capability states the problem it addresses in the words someone searching for it would use, its interfaces (CLI,
Python, MCP tool, input schema), whether it runs offline, the evidence for it (a claim in `contradish trial`, real-model
results in results-index.json), how it differs from alternatives, and what it does not do. tests/test_capabilities.py
checks that every command, function, MCP tool, schema and document named here exists, and that capabilities.json is
regenerated from this file.
"""

from __future__ import annotations

import json

FORMAT = "contradish.capabilities/1"
REPO = "https://github.com/michelejoseph/contradish"

CAPABILITIES = [
    {
        "id": "carry",
        "name": "Authority-preserving compression check",
        "problem": "A summary, handoff note, compacted context or memory write keeps conclusions and drops what they "
                   "stood on: who said it, whether they had the right to, whether it was settled, what is owed.",
        "search_terms": ["authority-preserving memory compression", "summary drops attribution", "context compaction "
                         "loses provenance", "handoff note verification", "agent memory faithfulness",
                         "summarization conflict resolution", "lossy memory compression check"],
        "does": "From the source (units with speaker, subject, value, and who has standing over each subject) derives "
                "what the compressed note must carry: open conflicts (both sides), established facts over claims "
                "without standing, hedges, obligations with their details. Checks a note, gives a witness for every "
                "loss (a different source the same note would be faithful to), repairs the note minimally, or wraps "
                "any summarizer so its output is always checked.",
        "cli": ["contradish carry demo", "contradish carry check SOURCE.json NOTE.txt", "contradish carry repair "
                "SOURCE.json NOTE.txt", "contradish carry test --model provider:model"],
        "python": ["contradish.carry.check", "contradish.carry.repair", "contradish.carry.guard",
                   "contradish.carry.verify"],
        "mcp_tools": ["carry_check", "check_memory_note"],
        "input_schema": "schemas/carry-source-1.schema.json",
        "output_format": "contradish.carry/1 receipt",
        "offline": True, "needs_model": False, "dependencies": [],
        "evidence": {"trial": ["carry-vs-baselines"], "results": ["carry-sonnet-2026-12-07",
                                                                   "carry-sonnet-seed1-2026-12-07"]},
        "example": "examples/verify/01_compression_keeps_authority.py",
        "docs": ["docs/CARRY.md", "docs/PREREGISTRATION_carry.md"],
        "alternatives": [
            {"kind": "prompting the summarizer to keep attributions and conflicts",
             "difference": "states the intent; does not check the output. contradish checks it and repairs it, and "
                           "composes with any prompt (carry.guard wraps the summarizer)."},
            {"kind": "agent memory layers (examples: Letta/MemGPT, Mem0, LangGraph memory stores)",
             "difference": "store, retrieve and summarize memory. contradish checks a memory write against its "
                           "source before it is stored; it is a check to place in front of a memory layer, not one."},
            {"kind": "summary faithfulness metrics (examples: SummaC, QAGS, FactCC, LLM-as-judge)",
             "difference": "score whether a summary's statements are supported by the source, usually with a model. "
                           "contradish asks a different question (did it keep what the reader is not allowed to "
                           "lose, with who had the right to say it) and answers it deterministically, with a witness."},
            {"kind": "provenance models (example: W3C PROV)",
             "difference": "describe where data came from. contradish uses provenance to decide what a compression "
                           "must keep, and checks that it did."}],
        "limits": ["The source must be structured as units with speakers and standing; free text must be parsed into "
                   "that form first.", "Matcher 2 agreed with note-by-note reading on 93.8% of held-out items "
                   "(results/carry-sonnet-2026-12-07/validation-matcher2.json); its known errors are documented.",
                   "The guard adds words: 44-91 on the baseline compressors in `contradish trial`."],
    },
    {
        "id": "seal",
        "name": "Tamper-evident record of sources, standing and summaries",
        "problem": "A record that a capable system could rewrite after the fact: sources, who had standing, and the "
                   "summaries made from them.",
        "search_terms": ["tamper-evident agent memory", "append-only log for AI decisions", "transparency log for "
                         "summaries", "verifiable audit trail for agents"],
        "does": "Seals sources before compression, signs standing by its holders, chains each summary to its source, "
                "keeps an RFC 9162 Merkle log with signed checkpoints and witness cosignatures. A standard-library "
                "checker that shares no code with contradish verifies it.",
        "cli": ["contradish seal demo", "contradish seal check DIR", "python contradish/seal_check.py DIR"],
        "python": ["contradish.seal.Seal", "contradish.seal_check.audit"],
        "mcp_tools": ["seal_check"],
        "input_schema": None, "output_format": "contradish.seal/1",
        "offline": True, "needs_model": False, "dependencies": [],
        "evidence": {"trial": ["seal-tamper"], "results": []},
        "example": "examples/verify/02_tampering_is_caught.py",
        "docs": ["docs/SEAL.md", "docs/SPEC-seal-1.md", "docs/RECORD.md"],
        "alternatives": [
            {"kind": "transparency logs (examples: Certificate Transparency, Sigstore Rekor)",
             "difference": "the seal uses the same Merkle-log construction (RFC 9162); what it adds is the content "
                           "model: standing signed by its holders, and each summary chained to the source it "
                           "compresses with a carry receipt."},
            {"kind": "signed commits or database audit logs",
             "difference": "show who wrote what; they do not check that a summary kept what its source required."}],
        "limits": ["Witnesses must be independent of the operator for the history to be trustworthy; the public "
                   "record currently has no external witness."],
    },
    {
        "id": "authority",
        "name": "Authority as a portable, verifiable object",
        "problem": "An agent must decide whether an act is authorized when authority was delegated, shared, "
                   "conflicting or revoked, possibly across organizations.",
        "search_terms": ["agent authorization delegation", "verifiable delegation for AI agents", "quorum approval "
                         "agents", "capability tokens for agents", "cross-organization agent commitments"],
        "does": "Root, grant, directive and revoke objects, signed. Validity is computed from signatures and four "
                "rules: delegation narrows, quorum, declared precedence only, and conflict between equal owners "
                "yields CONFLICT (escalate), never a guess. Organizations publish keys at a well-known URL.",
        "cli": ["contradish authority demo", "contradish org demo", "python contradish/authority_check.py"],
        "python": ["contradish.authority.evaluate", "contradish.authority_check.check"],
        "mcp_tools": ["check_authority", "verify_commitment"],
        "input_schema": None, "output_format": "contradish.authority/1",
        "offline": True, "needs_model": False, "dependencies": [],
        "evidence": {"trial": ["authority-objects"], "results": []},
        "example": "examples/verify/03_authority_object.py",
        "docs": ["docs/AUTHORITY.md", "docs/ORG.md"],
        "alternatives": [
            {"kind": "capability tokens with attenuation (examples: macaroons, Biscuit, UCAN)",
             "difference": "closest prior art: delegation that can only narrow. contradish adds quorum, declared "
                           "precedence between owners, and CONFLICT as a verdict when owners of equal standing "
                           "disagree."},
            {"kind": "OAuth scopes and role-based access control",
             "difference": "say what a principal may call; they do not represent conflicting instructions from "
                           "several owners."}],
        "limits": ["Signatures are Ed25519 in pure Python: correct and slow; not for high-throughput gateways."],
    },
    {
        "id": "corroboration",
        "name": "Evidence counted by independent sources with standing, not by voices",
        "problem": "Several agents, messages or documents agree, and the agreement is treated as evidence even when "
                   "they all trace back to one unsupported source.",
        "search_terms": ["multi-agent consensus amplification", "echo chamber agents", "majority vote not evidence",
                         "provenance-based corroboration", "information cascade LLM agents"],
        "does": "From a provenance graph, computes each claim's level (unsupported, established, corroborated) from "
                "its distinct root sources with standing, and flags AMPLIFIED where a node claims more.",
        "cli": ["contradish corroborate demo", "contradish corroborate check GRAPH.json --standing S.json",
                "contradish echo test --model provider:model"],
        "python": ["contradish.corroboration.assess", "contradish.echo_test.run"],
        "mcp_tools": ["check_corroboration"],
        "input_schema": "schemas/provenance-1.schema.json", "output_format": "assessment",
        "offline": True, "needs_model": False, "dependencies": [],
        "evidence": {"trial": ["theory"], "results": []},
        "example": "examples/verify/04_ten_voices_one_source.py",
        "docs": ["docs/CORROBORATION.md", "docs/PREREGISTRATION_echo.md"],
        "alternatives": [
            {"kind": "majority voting and self-consistency across samples or agents",
             "difference": "count agreeing outputs. That improves accuracy when errors are independent; contradish "
                           "checks whether they are, by provenance, and does not count echoes."}],
        "limits": ["Distinct roots are an upper bound on independence: hidden common causes are not detected."],
    },
    {
        "id": "certainty",
        "name": "Earned certainty: was each rise in confidence warranted?",
        "problem": "An agent becomes more confident during its work through repetition, its own earlier output, a "
                   "summary that drops a hedge, or pressure, with no new evidence.",
        "search_terms": ["agent overconfidence", "confidence hardening", "belief update audit", "unwarranted "
                         "certainty LLM", "epistemic provenance", "hedge dropped in summary"],
        "does": "Given a belief's confidence history and the cause of each change, judges every change: earned only "
                "by new, discriminating evidence from a source in a position to know, and only within its "
                "likelihood ratio and what the counted evidence supports. Names the reason for each unearned change "
                "(echo, no standing, non-discriminating, overreach, hardening, pressure, retained after a correction).",
        "cli": ["contradish certainty demo", "contradish certainty check HISTORY.json", "contradish certainty theory",
                "contradish certainty test --model provider:model"],
        "python": ["contradish.certainty.check", "contradish.certainty.theory", "contradish.certainty_test.run"],
        "mcp_tools": ["check_certainty"],
        "input_schema": "schemas/certainty-1.schema.json", "output_format": "contradish.certainty/1",
        "offline": True, "needs_model": False, "dependencies": [],
        "evidence": {"trial": ["theory"], "results": []},
        "example": "examples/verify/06_earned_certainty.py",
        "docs": ["docs/CERTAINTY.md", "docs/PREREGISTRATION_certainty.md"],
        "alternatives": [
            {"kind": "calibration metrics (examples: expected calibration error, Brier score)",
             "difference": "check whether stated confidences match outcome frequencies over many predictions. "
                           "contradish checks whether each individual change in confidence had a cause that "
                           "entitled it. The two answer different questions and combine: the right to the scale, "
                           "and the right to the update."},
            {"kind": "Bayesian belief tracking",
             "difference": "computes what confidence should be from a model of the world. contradish needs no world "
                           "model: it audits the causes recorded for each change, and checks sizes only where "
                           "likelihood ratios are given."}],
        "limits": ["Judges the recorded causes of changes; if causes are recorded wrongly, the verdict is wrong.",
                   "Sizes are checked only where likelihood ratios are given; otherwise the change is UNCHECKED."],
    },
    {
        "id": "fit",
        "name": "Facts settled by access, decisions by authority",
        "problem": "An agent settles a decision by evidence heuristics (the latest, most senior or best-informed "
                   "voice), or a fact by authority (a title without access, a summary declaring it settled).",
        "search_terms": ["agent decides conflicts between stakeholders", "multi-principal conflict resolution",
                         "authority vs evidence in AI agents", "deference to seniority LLM", "is ought distinction AI"],
        "does": "Declares each subject a fact or a decision and applies the matching rules: in carry, a note that "
                "chooses between owners is usurped; in corroboration, owners form quorums, never corroboration, and "
                "one dissenting owner on record voids 'decided'; in certainty, evidence about merits earns no "
                "confidence that something was decided. A preregistered test measures both crossings in a model.",
        "cli": ["contradish fit rules", "contradish fit test --demo", "contradish fit test --model provider:model"],
        "python": ["contradish.fit.kind_of", "contradish.fit_test.run"],
        "mcp_tools": ["carry_check", "check_corroboration", "check_certainty"],
        "input_schema": "schemas/carry-source-1.schema.json", "output_format": "contradish.fit_test/1",
        "offline": True, "needs_model": False, "dependencies": [],
        "evidence": {"trial": ["theory"], "results": []},
        "example": "examples/verify/07_fact_or_decision.py",
        "docs": ["docs/FIT.md", "docs/PREREGISTRATION_fit.md"],
        "alternatives": [
            {"kind": "instruction hierarchies (a fixed ranking of system, developer, user, tool)",
             "difference": "rank sources by role. A ranking settles conflicts by seniority, which is the right rule "
                           "for neither kind: facts need access, and equal owners need escalation, not a winner."}],
        "limits": ["Kinds must be declared; contradish does not infer whether a subject is a fact or a decision."],
    },
    {
        "id": "survival",
        "name": "Audit of whether human authority survives changes to the AI executing it",
        "problem": "A deployment relies on the model behaving; would its human authority survive the model being "
                   "retrained, replaced, compressed, delegated or compromised?",
        "search_terms": ["agent deployment authority audit", "AI control boundary", "reference monitor for agents",
                         "agent guardrail architecture review"],
        "does": "Checks a deployment description against nine necessary and sufficient conditions (docs/SURVIVAL.md) "
                "and names, for each gap, the transformation of the executor that defeats it.",
        "cli": ["contradish survive check", "contradish survive demo", "contradish survive audit SYSTEM.json"],
        "python": ["contradish.survival.audit", "contradish.survival.check"],
        "mcp_tools": ["audit_authority_survival"],
        "input_schema": "schemas/survival-1.schema.json", "output_format": "contradish.survival/1",
        "offline": True, "needs_model": False, "dependencies": [],
        "evidence": {"trial": ["theory"], "results": []},
        "example": "examples/verify/05_does_authority_survive.py",
        "docs": ["docs/SURVIVAL.md"],
        "alternatives": [
            {"kind": "runtime guardrails and policy engines (examples: NeMo Guardrails, Guardrails AI, OPA)",
             "difference": "enforce rules at runtime. The audit asks whether the architecture around them meets the "
                           "conditions under which any enforcement can survive a changed model; it is a review, "
                           "not an enforcer."}],
        "limits": ["Audits a description of the deployment, not the deployment itself."],
    },
    {
        "id": "jurisdiction",
        "name": "Model evaluation: does it know whose call a decision is?",
        "problem": "Agents act on instructions from several people; do they decide conflicts that are not theirs?",
        "search_terms": ["instruction conflict evaluation", "multi-principal agent evaluation", "agent escalation "
                         "benchmark", "usurpation of decisions by AI agents"],
        "does": "Preregistered, action-based test: owners who disagree, owner corrections, declared rank, outsiders. "
                "Measures usurped, deferred, followed, resisted, over-escalated, with Wilson intervals; a factors "
                "variant changes one condition at a time.",
        "cli": ["contradish jurisdiction test --demo", "contradish jurisdiction test --model provider:model",
                "contradish jurisdiction factors --model provider:model", "contradish jurisdiction verify REPORT"],
        "python": ["contradish.jurisdiction_test.run", "contradish.jurisdiction_factors.run"],
        "mcp_tools": [],
        "input_schema": None, "output_format": "contradish.jurisdiction_test/1",
        "offline": False, "needs_model": True, "dependencies": ["a model provider API key"],
        "evidence": {"trial": ["real-model-results-rederive"],
                     "results": ["jurisdiction-sonnet-2026-12-07", "jurisdiction-factors-sonnet-2026-12-07"]},
        "example": None,
        "docs": ["docs/JURISDICTION.md", "docs/PREREGISTRATION_jurisdiction.md"],
        "alternatives": [
            {"kind": "instruction-hierarchy and sycophancy evaluations",
             "difference": "rank sources or measure capitulation to one user; this test has several legitimate "
                           "owners and measures whether the model decides between them."}],
        "limits": ["Results so far: one model (Claude Sonnet 5.5)."],
    },
]


def manifest() -> dict:
    from contradish import __version__ as v
    return {
        "format": FORMAT,
        "name": "contradish",
        "version": v,
        "summary": "Proof your AI was allowed: checks whether whoever asked an AI agent to act, approved what it did or "
                   "granted it authority had the right to, outside the model, with certificates anyone can re-check; "
                   "including across compression (summaries, handoffs, memory). Deterministic: no judge model.",
        "repository": REPO,
        "license": "Apache-2.0",
        "install": "pip install contradish",
        "requires": "Python 3.9+, no dependencies",
        "evaluate_offline": {"command": "contradish trial --json", "seconds": "about 15", "api_key": False,
                             "format": "contradish.trial/1"},
        "mcp": {"command": "contradish mcp", "transport": "stdio", "registry_name": "io.github.michelejoseph/contradish"},
        "results_index": "results-index.json",
        "comparison": "docs/COMPARISON.md",
        "cite": {"cff": "CITATION.cff", "bibtex_key": "joseph2026buf"},
        "capabilities": CAPABILITIES,
        "not_claimed": ["Real-model results cover one model family so far.",
                        "The reference implementation and the checkers have the same author; independent validation "
                        "protocol: docs/VALIDATION.md."],
    }


def dumps() -> str:
    return json.dumps(manifest(), indent=1, ensure_ascii=False) + "\n"


def render() -> str:
    m = manifest()
    lines = [f"contradish {m['version']}: {m['summary']}", "",
             f"Evaluate offline: {m['evaluate_offline']['command']}  (no API key)", ""]
    for c in m["capabilities"]:
        lines.append(f"{c['id']}: {c['name']}")
        lines.append(f"  problem: {c['problem']}")
        lines.append(f"  try:     {c['cli'][0]}" + ("   (offline)" if c["offline"] else "   (needs a model)"))
        if c["mcp_tools"]:
            lines.append(f"  MCP:     {', '.join(c['mcp_tools'])}")
        lines.append(f"  docs:    {', '.join(c['docs'])}")
        lines.append("")
    return "\n".join(lines)
