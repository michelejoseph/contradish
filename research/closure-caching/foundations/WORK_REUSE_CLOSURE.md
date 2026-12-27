# Reusing computational work after its assumptions are rejected: gap check and closure (working note, 2026-12-24; published openly 2026-12-26)

**The question.** Can an intelligence reuse the computational work it performed under an assumption after rejecting that assumption, not merely retain the observations and recompute their meaning? Before any further investigation, is there a precise unresolved mathematical problem that separates this from proof reuse, incremental computation, truth maintenance and knowledge compilation?

**Verdict: closed.** I could not state a precise unresolved problem that is not already one of the formalisms below, or a known open problem inside one of them. No experiment was run. This is a judgment from known formalisms and abstracts, not from a systematic search: none of the works below was read in full.

## 1. What "work done under a rejected assumption" can be, and where each case is already treated

Let a derivation d of a conclusion φ be carried out in a framework T ∪ {A}, and let A be rejected in favour of a framework T'.

| Case | What survives | Existing treatment |
|---|---|---|
| d never used A | d itself, unchanged | Dependency labels. In an assumption-based truth maintenance system every derived node carries the minimal assumption sets under which it holds, and rejecting A invalidates exactly the environments that contain A ([de Kleer 1986](https://doi.org/10.1016/0004-3702(86)90080-9); [Doyle 1979](https://doi.org/10.1016/0004-3702(79)90008-0)) (neither read in full). |
| d used A, and T' proves the part of A that d actually needed | d, read as the conditional A → φ, discharged by that weaker premise | Weakest sufficient premises: explanation-based generalization ([Mitchell, Keller and Kedar-Cabelli 1986](https://doi.org/10.1023/a:1022691120807)) and interpolation ([Craig 1957](https://doi.org/10.2307/2963594); [McMillan 2003](https://doi.org/10.1007/978-3-540-45069-6_1)) (none read in full). |
| T' is a different theory into which the old one maps | Whole bodies of theorems, transported along a theory morphism | Interpretations and institutions ([Farmer, Guttman and Thayer 1992](https://doi.org/10.1007/3-540-55602-8_192); [Goguen and Burstall 1992](https://doi.org/10.1145/147508.147524)); proof repair across changed definitions ([Ringer et al. 2021](https://doi.org/10.1145/3453483.3454033)) (none read in full). |
| The work is a computation, not a proof, and the assumption is one of its inputs | The parts of its execution trace that the change does not touch | Self-adjusting computation and its trace-stability bounds ([Acar, Blelloch and Harper 2006](https://doi.org/10.1145/1186632.1186634)) (not read in full). |
| The work is done before any assumption is chosen | All of it: later conditioning on any assumption set is cheap | Knowledge compilation ([Darwiche and Marquis 2002](https://doi.org/10.1613/jair.989)) (not read in full). |

**The quantitative versions are within these fields as well:**
- how much recomputation can be saved after a change, which is the trace-stability analysis of incremental computation and the update-time lower bounds of dynamic algorithms;
- how large the reusable part of a refutation must be, which is interpolation in proof complexity.

The open problems there are those fields' own, with nothing in them specific to a reasoner revising its framework.

## 2. Observations whose meaning is stable, and observations whose measurement framework fails

In institution terms, an observation is a sentence that some model satisfies. Its meaning survives a change of framework exactly when it lies in the vocabulary that the old and new frameworks share, that is, in the image of the signature morphism. The satisfaction condition then transports its truth unchanged.

| Kind | Example in closure caching | Survives? |
|---|---|---|
| **Stable meaning:** the truth condition uses only shared vocabulary | "r(X) = k", returned by the rank oracle | Yes, under any matroid framework |
| **Framework-laden:** the measurement presupposes vocabulary the new framework lacks | "z is the GF(2) relation vector of X", or any reading produced by an instrument calibrated by the rejected theory | No. What remains is its image under a forgetful map, if one exists, and otherwise nothing. |
| **Derived:** inferred, not measured | "X is dependent" obtained by span composition | Only under the assumption that licensed the inference: it carries that assumption in its label |

**The closure-caching example.** L7 of `LEARNING_GEOMETRY.md` is an instance of the last two rows:
- **Framework-laden facts failed:** under a ternary truth, the GF(2) span compositions produced false dependencies.
- **Measured facts survived:** the rank answers stayed true.

The ATMS label of a derived dependency is exactly the information needed to tell these apart without recomputation.

## 3. Candidates considered and why each is not a gap

1. **"Which derived facts survive rejection of A?"** Solved by assumption labels: a fact survives if and only if it has a label that avoids A.
2. **"Can work that used A be reused?"** Yes, through the weakest premise it needed. Computing that premise is explanation-based generalization and interpolation, which are well studied, with known complexity.
3. **"How much computation is saved?"** This is trace stability and dynamic lower bounds. It is not open in any sense specific to this question.
4. **"In closure caching, does the GF(2) elimination work survive a change to general matroids?"** Only through its observed inputs. Every derived relation carries the label "binary", which is case 1.

## 4. Conclusion

The distinction between preserving observations and preserving work is real, but it has been formalized: work is preserved exactly to the extent that its dependency on the rejected assumption is recorded and avoidable, or replaceable by a weaker premise that the new framework proves. I found no precise unresolved mathematical problem that separates the question from these formalisms, so the direction is closed.
