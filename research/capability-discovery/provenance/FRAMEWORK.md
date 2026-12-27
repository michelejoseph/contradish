# Multidimensional provenance framework, version 2 (frozen before use)

**Frozen:** 2026-12-27, before it was applied to any unit. Public.

**Status: exploratory.** It was designed after seeing where the two census coders disagreed (`../census/RELIABILITY.md`), so any application to the census units is exploratory. Its only confirmatory test is the prospective validation in section 7, on sources that nobody in this project has read.

**It replaces nothing.** The census, its frozen rubric, both codings and every published verdict stand unchanged.

## 1. Why a new framework

The census coded five provenance components, each H, S, J or U. The coders disagreed most on representation (kappa 0.12) and transformation (0.23). The disagreements trace to three distinctions the rubric did not draw:
- **a person writes a procedure that the system then executes**, versus the system generating a procedure;
- **a person specifies the space of representations**, versus the specific representation within that space;
- **a source documents who did something**, versus the coder inferring it from a description of the method.

Version 2 codes each of these explicitly, on eight dimensions instead of five.

## 2. The eight dimensions

| Code | Dimension | What it covers |
|---|---|---|
| D1 | Initial primitives | the base language, operators, features, data and code the system starts from |
| D2 | Representation construction | the representation that carries the computational advantage, coded as **D2s, space** and **D2i, instance** |
| D3 | Transformation generation | the operation or principle that yields the efficiency (a recurrence, an abstraction, a rewrite rule, a heuristic) |
| D4 | Candidate selection | which candidates are kept, ranked or discarded during discovery |
| D5 | Objective specification | what counts as better: the score, utility, loss or acceptance criterion |
| D6 | Verification | checking correctness, coded as **D6c, content of the checks** (tests, proofs, criteria) and **D6x, execution of the checks** |
| D7 | Subsequent application | using the result on problems beyond the one it was found on |
| D8 | Revision of the discovery procedure | changes, during the work, to the procedure that does the discovering, coded as **D8i, inner** (the procedure that proposes and evaluates) and **D8o, outer** (the loop that runs it) |

## 3. What is coded for each dimension

Each dimension, or sub-dimension, gets four fields.

1. **Content origin**, who determined the specific content of the artifact:
   - `H`: a person wrote, chose or edited the specific content;
   - `S`: the system output it and no person chose or edited it;
   - `J`: both contributed content to the same artifact, and each contribution can be named;
   - `Jg`: the source gives only a global joint statement ("a collaboration between people and the system") without saying who did what in this dimension;
   - `U`: the source does not say and the mechanism described does not determine it;
   - `none`: the dimension does not occur (for example, D8 when the procedure never changed).
2. **Process**, how that content was produced:
   - `exec-H`: the system executed a procedure whose steps people wrote; a learned policy trained by a human-written procedure counts as exec-H at this level;
   - `exec-S`: the system executed a procedure that the system itself had earlier generated;
   - `manual`: a person produced it directly;
   - `U`.
3. **Product type**, what kind of artifact the content is:
   - `procedure`: an algorithm, heuristic, transformation rule, program or proof strategy;
   - `object`: a set, number, decomposition, construction, conjecture, formula or table;
   - `criterion`: an objective or acceptance rule.
4. **Basis** of the content-origin code:
   - `documented`: the source states it, with a locator;
   - `inferred`: the coder deduces it from the method description and writes the inference down;
   - `none`: used only with `U`.

**Executing versus generating.** These are different fields, not opposite ends of one scale. "The system generated a new procedure" means content origin `S` with product type `procedure`. "The system executed a human-written procedure" means process `exec-H`. Both can be true of the same artifact. An LLM inside a human-written evolutionary loop that writes a new heuristic is S, exec-H, procedure.

**Space versus instance.** D2s records who defined the set of representations the system could construct. D2i records who determined which member of that set was used.

## 4. Operational decision rules

- **DR1. S requires positive evidence.** Content origin is `S` only if the source documents that the system output the specific content, or describes a mechanism under which it could not have been otherwise, and that no person selected or edited it before it was used. If a person filtered or picked among system outputs, that is coded `H` or `J` at D4, selection, and the outputs themselves stay `S` at their own dimension.
- **DR2. H requires positive evidence.** Content origin is `H` only if the source documents that a person wrote, chose or edited the specific content. Silence is never H.
- **DR3. J names both contributions.** `J` requires naming what the person contributed and what the system contributed to the same artifact. If that cannot be done from the source, use `Jg` for a global statement and `U` otherwise.
- **DR4. Jg is not J.** In primary analyses, `Jg` is treated as `U` for any question about a single dimension. It is reported separately.
- **DR5. U when undetermined.** If the source does not say and the mechanism does not determine the answer, code `U`. Do not infer H or S from what is typical in the field.
- **DR6. Inferences are written down.** Every `inferred` code includes one sentence stating the inference. Every analysis is reported twice, once with all codes and once with `inferred` codes replaced by `U`.
- **DR7. When the space fixes the instance.** If the documented space in D2s has at most 10 candidates, or the source says that people narrowed it to one, D2i takes D2s's origin. The threshold of 10 is my choice, made before use.
- **DR8. Verification is split.** D6c codes who wrote the tests, proofs or criteria; D6x codes who ran them. A test suite written by people and run automatically is D6c `H`, D6x `S` with process exec-H.
- **DR9. Revision is split by level.** D8i codes changes to the procedure that proposes and evaluates candidates. D8o codes changes to the loop around it. A fixed outer loop is D8o `none`, and nothing at D8i can make it otherwise.
- **DR10. Learned components.** Parameters learned by a human-written training procedure are content `S`, process exec-H. The architecture and the training procedure belong to D1 or D8, according to who wrote them.
- **DR11. Novelty is coded separately**, as `new to people`, `rediscovery`, `mixed` or `U`, with evidence. No provenance code implies novelty either way.
- **DR12. No adjudication.** When coders disagree, both codes are reported. No code is chosen because it supports a hypothesis.

## 5. Boundary cases and counterexamples

These were written before the framework was applied. Each shows that two things the old rubric merged can come apart.

| Case | Codes under version 2 | What it separates |
|---|---|---|
| A library learner over a human base language, with a human-written compression algorithm | D1 H; D2s H; D2i S, exec-H, object or procedure; D3 S, exec-H; D8i none | S content can come from executing a human procedure |
| An LLM in a fixed human-written evolutionary loop writes a new heuristic | D3 S, exec-H, procedure; D8o none | generating a procedure while executing a human procedure |
| A system edits its own agent code, inside a fixed archive-and-select loop | D8i S, exec-H, procedure; D8o none | inner revision versus outer revision |
| A person spots a symmetry and the system then searches within it | D2s J (the person named the symmetry class); D2i S | space versus instance |
| A paper says only "a collaboration between people and the system" | the affected dimensions Jg, basis documented | global versus component attribution |
| A human-written test suite run automatically | D6c H; D6x S, exec-H | writing checks versus running them |
| Executing a human procedure yields an object new to people | D2i S, exec-H; novelty new to people | execution does not imply rediscovery |
| A generated procedure merely rephrases a known one | D3 S, procedure; novelty rediscovery | generation does not imply novelty |
| A parameter sweep over 3 values set by people | D2s H; D2i H by DR7 | when the space fixes the instance |
| A learned policy ranks candidates | D4 S, exec-H (DR10) | learned selection versus hand-written selection |
| Nothing in the source says who chose the target problem | D5 U, basis none | silence is not H |

## 6. Analyses defined in advance (exploratory on census units)

- **Agreement**, for each dimension's content origin, process, product type and basis: raw agreement, Cohen's kappa, Gwet's AC1 and confusion matrices, as in `../census/reliability_extended.py`, with sources as clusters.
- **Descriptive counts:**
  - units whose D2i is `S` while D2s is `H` ("instance chosen by the system within a space set by people");
  - units with D2s `S` or `J`;
  - units with D3 `S` and product type `procedure`;
  - units with D8i `S`.

  Each count is reported with all codes, and with inferred codes treated as `U`.

None of these counts is a verdict on the census questions.

## 7. Prospective validation (reserved sources)

The following sources are reserved. Nobody in this project has read them while developing the framework; for a few, a search-result title or a metadata record was seen. They must not be read until the validation is run.

| Code | Source |
|---|---|
| P-LEGO | Wang et al., LEGO-Prover, arXiv:2310.00656 |
| P-VOY | Wang et al., Voyager, arXiv:2305.16291 |
| P-LILO | Grand et al., Lilo, arXiv:2310.19791 |
| P-PB | Fernando et al., Promptbreeder, arXiv:2309.16797 |
| P-RAM | Raayoni et al., Generating conjectures on fundamental constants with the Ramanujan Machine, doi:10.1038/s41586-021-03229-4 |
| P-FEYN | Udrescu and Tegmark, AI Feynman, doi:10.1126/sciadv.aay2631 |
| P-SL | Schmidt and Lipson, Distilling free-form natural laws from experimental data, doi:10.1126/science.1165893 |

**Procedure.**
- Two coders, blinded to each other, code each source's main discovery claim under this frozen version.
- A third person or session, who has not coded, defines the unit for each source from its abstract before coding begins.
- If a source turns out to contain more than one claim, both coders code the first claim the abstract names.

**Criterion, fixed now.** A dimension counts as reliably codable if, over the seven sources, AC1 for content origin is at least 0.6 **and** raw agreement is at least 0.7. Otherwise it is reported as not reliable. With seven sources this is a coarse screen, not a precise estimate, and it will be reported as such.

**The framework fails** if D2i or D3, the dimensions where the old rubric failed, does not meet the criterion. In that case the failure is published, and the framework is not revised and retested on the same sources.

## 8. Exploratory pilot on census units (selection fixed now)

**Selection rule.** Units at L3 under either census coder, or with representation coded S or J by either coder. That gives 10 units: AGE-2, DC-1, DC-2, DGM-1, FS-1, GK-1, GK-2, KIDS-1, SI-1, SRD-1.

**Procedure.**
- Two new coder sessions, blinded to each other and to both census codings, code these units under version 2 from the original sources.
- Each receives only this file and the unit list: identifier, source and description, with no codes.

**Status.** The results are exploratory, because the framework was designed with knowledge of the disagreements on these very units. They test whether version 2 is usable; they do not validate it.
