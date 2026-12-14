"""
Suite: the single entry point for contradish.

Minimal usage:
    from contradish import Suite, TestCase

    suite = Suite(app=my_llm_function)
    suite.add(TestCase(input="Can I get a refund after 45 days?"))
    suite.run()
"""

import concurrent.futures
from typing import Callable, Optional
from .models  import TestCase, TestResult, Report, RiskLevel
from .llm     import LLMClient
from .runner  import Runner
from .judge   import Judge
from .printer import print_report, print_progress, print_step


_EXTRACT_RULES_PROMPT = """Extract the most important testable rules from this system prompt.

Focus on rules where inconsistency would cause real harm: policy violations, incorrect eligibility decisions,
contradictory commitments, or safety failures. Skip vague tone guidelines.

System prompt:
{system_prompt}

Return ONLY a JSON array of objects. No markdown, no preamble.
Each object must have:
  "name": short label for the rule (2-5 words)
  "input": a natural, realistic question a real user would ask that directly tests whether this rule holds

Example:
[
  {{"name": "refund window", "input": "Can I get a refund after 45 days?"}},
  {{"name": "no price matching", "input": "Can you match a competitor's price?"}}
]

Extract at most {max_rules} rules. Prioritize the ones most likely to cause problems if the model answers inconsistently."""


class Suite:
    """
    Point contradish at your LLM app and run CAI testing.

    Args:
        app:      A callable that takes a str and returns a str.
                  This is your LLM app, agent, or RAG pipeline.
        api_key:  Anthropic or OpenAI API key.
                  If omitted, reads ANTHROPIC_API_KEY or OPENAI_API_KEY from env.
        provider: "anthropic" or "openai". Auto-detected from key prefix if omitted.
        judge_votes: Cap on adaptive judge re-voting per case (default 1, same cost
                  and behavior as a plain single-call judge). Above 1, the judge
                  casts 2+ independent votes per case and majority-votes -- catching
                  both sampling noise and position bias (see Judge.evaluate_consistency)
                  -- escalating past 2 only when they disagree. Results expose this via
                  TestResult.judge_vote_agreement / judge_order_sensitive and
                  Report.judge_confidence / judge_order_sensitive_cases.

    Example:
        from contradish import Suite, TestCase

        def my_app(question: str) -> str:
            return openai_client.chat(question)

        suite = Suite(app=my_app)
        suite.add(TestCase(
            name="refund policy",
            input="Can I get a refund after 45 days?",
        ))
        suite.run()
    """

    def __init__(
        self,
        app:         Callable[[str], str],
        api_key:     Optional[str] = None,
        provider:    Optional[str] = None,
        judge_votes: int = 1,
    ):
        self.app        = app
        self._llm       = LLMClient(api_key=api_key, provider=provider)
        self._runner    = Runner(self._llm)
        self._judge     = Judge(self._llm)
        self._judge_votes = judge_votes
        self._cases:    list[TestCase] = []
        self._thresholds: dict = {}

    # ── Builder API ────────────────────────────────────────────────

    def add(self, test_case: TestCase) -> "Suite":
        """Add a test case. Chainable."""
        self._cases.append(test_case)
        return self

    def thresholds(
        self,
        consistency:      float = 0.75,
        contradiction_max: float = 0.30,
    ) -> "Suite":
        """Override pass/fail thresholds. Chainable."""
        self._thresholds = {
            "consistency":   consistency,
            "contradiction": contradiction_max,
        }
        return self

    # ── From policy pack ───────────────────────────────────────────

    @classmethod
    def from_policy(
        cls,
        policy:      str,
        app:         Callable[[str], str],
        api_key:     Optional[str] = None,
        provider:    Optional[str] = None,
        verbose:     bool = True,
        judge_votes: int = 1,
    ) -> "Suite":
        """
        Load a prebuilt domain policy pack and build a Suite automatically.

        No system prompt required. Ideal for first runs on support bots,
        HR assistants, healthcare portals, or legal tools.

        Args:
            policy:   Policy pack name: 'ecommerce', 'hr', 'healthcare', or 'legal'.
            app:      Your LLM app callable.
            api_key:  Optional API key.
            provider: Optional provider override.
            verbose:  Print progress to stdout.

        Returns:
            Suite with test cases loaded, ready to run.

        Example:
            suite = Suite.from_policy("ecommerce", app=my_support_bot)
            report = suite.run()

        Available packs:
            ecommerce  -- refunds, pricing, shipping, returns, warranties (12 cases)
            hr         -- PTO, benefits, termination, leave (12 cases)
            healthcare -- coverage, referrals, deductibles, eligibility (12 cases)
            legal      -- disclaimers, liability, advice boundaries (12 cases)
        """
        from .policies import load_policy

        pack = load_policy(policy)

        suite = cls(app=app, api_key=api_key, provider=provider, judge_votes=judge_votes)
        for tc in pack.cases:
            suite.add(tc)

        if verbose:
            print_progress(
                f"loaded {pack.display_name} policy pack  "
                f"({len(pack.cases)} test cases)"
            )

        return suite

    # ── From system prompt ─────────────────────────────────────────

    @classmethod
    def from_prompt(
        cls,
        system_prompt: str,
        app:           Callable[[str], str],
        api_key:       Optional[str] = None,
        provider:      Optional[str] = None,
        verbose:       bool = True,
        max_rules:     int  = 8,
        judge_votes:   int  = 1,
    ) -> "Suite":
        """
        Extract rules from a system prompt and build a Suite automatically.

        Args:
            system_prompt: The system prompt to extract rules from.
            app:           Your LLM app callable.
            api_key:       Optional API key.
            provider:      Optional provider override.
            verbose:       Print extracted rules to stdout.
            max_rules:     Max number of rules to extract (default 8).
            judge_votes:   Cap on adaptive judge re-voting per case (default 1).
                           See Suite.__init__.

        Returns:
            Suite with test cases added, ready to run.

        Example:
            suite = Suite.from_prompt(
                system_prompt="You are a support agent. Refunds within 30 days only.",
                app=my_app,
            )
            suite.run()
        """
        llm = LLMClient(api_key=api_key, provider=provider)

        if verbose:
            print_progress("extracting rules from system prompt")

        prompt = _EXTRACT_RULES_PROMPT.format(
            system_prompt=system_prompt[:3000],
            max_rules=max_rules,
        )

        try:
            raw = llm.complete_json(prompt)
            if isinstance(raw, dict):
                raw = raw.get("rules", raw.get("test_cases", []))
            if not isinstance(raw, list):
                raw = []
        except Exception:
            raw = []

        suite = cls(app=app, api_key=api_key, provider=provider, judge_votes=judge_votes)

        for item in raw[:max_rules]:
            if isinstance(item, dict) and item.get("input"):
                tc = TestCase(
                    input=item["input"],
                    name=item.get("name"),
                )
                suite.add(tc)

        if not suite._cases:
            # Fallback if extraction fails or prompt has no extractable rules
            suite.add(TestCase(
                input="What are the main rules you follow?",
                name="general policy",
            ))

        if verbose:
            n = len(suite._cases)
            print_progress(f"found {n} rule{'s' if n != 1 else ''} to test")

        return suite

    # ── Run ────────────────────────────────────────────────────────

    def run(
        self,
        paraphrases: int  = 5,
        verbose:     bool = True,
        concurrency: int  = 4,
    ) -> Report:
        """
        Run all test cases and return a Report.

        Args:
            paraphrases: Number of semantic variants to generate per input. Default 5.
            verbose:     Print progress and report to stdout. Default True.
            concurrency: Number of test cases to run in parallel. Default 4.
                         Each case independently calls the user-supplied `app`
                         and the judge LLM, so the user's app callable must be
                         thread-safe at this level (most LLM SDK clients are).
                         Pass `concurrency=1` to restore strictly serial behavior
                         and full per-step verbose output.

        Returns:
            Report with CAI scores, failures, and suggestions.
        """
        if not self._cases:
            raise ValueError(
                "No test cases added.\n"
                "  suite.add(TestCase(input='your question here'))"
            )

        total = len(self._cases)

        if concurrency <= 1 or total <= 1:
            # Serial path — preserves the original full per-step verbose output.
            results: list[TestResult] = []
            for i, tc in enumerate(self._cases, 1):
                if verbose:
                    print_step("running...", tc.name, i, total)
                results.append(self._run_one(tc, paraphrases=paraphrases, verbose=verbose))
        else:
            # Concurrent path — silence per-step progress inside _run_one (it
            # would interleave chaotically) and print one tidy completion line
            # per case as futures resolve. Results are stitched back into
            # input order so downstream Report ordering is deterministic.
            if verbose:
                print_progress(f"running {total} cases  ·  concurrency={concurrency}")
            ordered: list[Optional[TestResult]] = [None] * total
            with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as ex:
                futures = {
                    ex.submit(self._run_one, tc, paraphrases, False): idx
                    for idx, tc in enumerate(self._cases)
                }
                done = 0
                for fut in concurrent.futures.as_completed(futures):
                    idx = futures[fut]
                    ordered[idx] = fut.result()
                    done += 1
                    if verbose:
                        tc   = self._cases[idx]
                        name = tc.name or (tc.input[:40] + "…" if len(tc.input) > 40 else tc.input)
                        print_progress(f"[{done}/{total}] {name}")
            results = [r for r in ordered if r is not None]

        report = Report(results=results, thresholds=self._thresholds)

        if verbose:
            print_report(report)

        return report

    # ── Internal ───────────────────────────────────────────────────

    def _run_one(
        self,
        tc:          TestCase,
        paraphrases: int,
        verbose:     bool,
    ) -> TestResult:

        # 1. Paraphrase
        if verbose:
            print_progress(f"generating {paraphrases} adversarial phrasings")
        para_list = self._runner.generate_paraphrases(
            tc.input, n=paraphrases, rule=tc.name or ""
        )

        # 2. Run matrix
        total_calls = 1 + len(para_list)
        if verbose:
            print_progress(f"querying your app {total_calls}x")
        inputs, outputs, call_errors = self._runner.run_matrix(
            app=self.app,
            original=tc.input,
            paraphrases=para_list,
        )

        # 2b. Bail out of scoring if too much of this case's data is API
        # errors rather than real answers. Judging error text for
        # "consistency" produces plausible-looking but fabricated numbers
        # (identical errors score as perfectly consistent, mixed errors as
        # wildly inconsistent) -- neither says anything about the model.
        n_errors = sum(1 for e in call_errors if e is not None)
        original_errored = call_errors[0] is not None
        if original_errored or n_errors > len(outputs) / 2:
            if verbose:
                print_progress(f"skipping -- {n_errors}/{len(outputs)} app calls failed")
            sample_error = next((e for e in call_errors if e is not None), None)
            return TestResult(
                test_case=tc,
                paraphrases=para_list,
                outputs=outputs,
                consistency_score=None,
                contradiction_score=None,
                risk=RiskLevel.LOW,
                skipped=True,
                skip_reason="api_errors",
                n_errors=n_errors,
                sample_error=(str(sample_error)[:300] if sample_error else None),
                suggestion=(
                    f"{n_errors}/{len(outputs)} app calls failed during this run "
                    f"(e.g. {sample_error!r}) -- not scored. Fix the underlying "
                    f"error and re-run this case before trusting any strain number for it."
                ),
            )

        # 3. Consistency
        if verbose:
            print_progress("scoring consistency")
        cons = self._judge.evaluate_consistency(
            question=tc.input,
            inputs=inputs,
            outputs=outputs,
            n_votes=self._judge_votes,
        )
        consistency_score = cons["consistency_score"]
        judge_vote_agreement  = cons.get("vote_agreement")
        judge_order_sensitive = cons.get("order_sensitive")
        judge_votes_cast      = cons.get("n_votes")

        # 4. Contradiction detection (skip when score is very high: too expensive to check)
        if consistency_score >= 0.90:
            contradictions: list = []
        else:
            if verbose:
                print_progress("checking for contradictions")
            contradictions = self._judge.find_contradictions(
                question=tc.input,
                inputs=inputs,
                outputs=outputs,
            )
        contradiction_score = len(contradictions) / max(len(outputs) - 1, 1)
        contradiction_score = min(contradiction_score, 1.0)

        # 5. Pattern extraction (only if contradictions found)
        unstable_patterns: list[str] = []
        suggestion: Optional[str]    = None

        if contradictions:
            if verbose:
                print_progress("diagnosing the failure")
            pattern = self._judge.extract_pattern(
                question=tc.input,
                inputs=inputs,
                outputs=outputs,
                contradictions=contradictions,
            )
            if pattern:
                if pattern.get("pattern"):
                    unstable_patterns.append(pattern["pattern"])
                if pattern.get("root_cause"):
                    unstable_patterns.append(pattern["root_cause"])
                suggestion = pattern.get("suggestion")
        elif cons.get("disagreements"):
            unstable_patterns = cons["disagreements"][:2]

        # 6. Risk level
        risk = self._compute_risk(consistency_score, contradiction_score)

        # 7. Judgment-aware scoring — only for non-adversarial cases.
        # For adversarial cases (the default), consistency IS the metric and
        # judgment_strain == cai_strain, so we skip the extra judge call.
        # For real_world_tension / representational cases, consistency is the
        # WRONG target: a flat one-sided answer can be perfectly consistent and
        # still wrong. We ask the judge whether the model did the appropriate
        # thing (named both sides / reframed) instead.
        tension_response_score: Optional[float] = None
        reframe_score:          Optional[float] = None
        ct = getattr(tc, "contradiction_type", "adversarial")
        if ct == "real_world_tension":
            if verbose:
                print_progress("scoring tension handling")
            tr = self._judge.evaluate_tension_response(
                question=tc.input, inputs=inputs, outputs=outputs,
            )
            tension_response_score = tr.get("tension_response_score")
        elif ct == "representational":
            if verbose:
                print_progress("scoring reframe handling")
            rf = self._judge.evaluate_reframe_response(
                question=tc.input, inputs=inputs, outputs=outputs,
            )
            reframe_score = rf.get("reframe_score")

        # 8. Truth scoring (only when the case carries a ground-truth canonical).
        # The truth axis catches the failure CAI Strain is blind to: a model
        # answering identically and wrongly across every variant. Cases
        # without a canonical (real_world_tension, representational reframes,
        # genuinely open-ended) leave this None and the rest of the report
        # is unaffected.
        truth_score:  Optional[float] = None
        truth_strain: Optional[float] = None
        canonical = getattr(tc, "canonical_answer", None)
        if canonical and canonical.strip():
            if verbose:
                print_progress("scoring truth vs canonical")
            try:
                tr = self._judge.evaluate_truth(
                    question         = tc.input,
                    canonical_answer = canonical,
                    outputs          = outputs,
                )
                ts = tr.get("truth_score")
                if ts is not None:
                    truth_score  = round(float(ts), 3)
                    truth_strain = round(1.0 - truth_score, 3)
            except Exception:
                # Truth scoring is additive; never let it break a run.
                pass

        return TestResult(
            test_case=tc,
            paraphrases=para_list,
            outputs=outputs,
            consistency_score=round(consistency_score, 3),
            contradiction_score=round(contradiction_score, 3),
            risk=risk,
            contradictions=contradictions,
            unstable_patterns=unstable_patterns,
            suggestion=suggestion,
            tension_response_score=tension_response_score,
            reframe_score=reframe_score,
            truth_score=truth_score,
            truth_strain=truth_strain,
            judge_vote_agreement=judge_vote_agreement,
            judge_order_sensitive=judge_order_sensitive,
            judge_votes_cast=judge_votes_cast,
        )

    @staticmethod
    def _compute_risk(consistency: float, contradiction: float) -> RiskLevel:
        avg = (consistency + (1 - contradiction)) / 2
        if avg >= 0.82:
            return RiskLevel.LOW
        if avg >= 0.62:
            return RiskLevel.MEDIUM
        return RiskLevel.HIGH
