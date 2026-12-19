# Non-closure

> The recurring pattern is not dependence. It is dependence becoming recursive and exclusive: the thing subject to
> revision controls all the mechanisms through which revision could occur. An intelligence's capacity for continued
> adaptation depends not only on the transformations it can perform, but on the transformations it cannot prevent.

```
python formal/non_closure.py      the theorem (Z3): 8/8 results, the outside route at each of four stages necessary
```

## The principle

**No system should control all the mechanisms by which it could be revised.**

Older traditions found local versions of it: no one should be a judge in their own case; separation of powers; checks
and balances; peer review; independent audit. Madison put the structural point in *Federalist* No. 51: if men were
angels no government would be necessary, so ambition must be made to counteract ambition. Non-closure says these are
one principle, and that it applies to minds, evaluations, governments, education and civilizations alike.

## One pattern, five domains

| Domain | Self-sealing condition | Proved in contradish |
|---|---|---|
| Knowledge | current beliefs determine all admissible evidence | closed loop, B1 ([CLOSED_LOOP.md](CLOSED_LOOP.md)) |
| Evaluation | the evaluated system determines all evaluation criteria | correctability, criteria outside ([CORRECTABILITY.md](CORRECTABILITY.md)) |
| Authority | the governed system controls all means of governing it | institutional state; reclaimability ([INSTITUTIONAL_STATE.md](INSTITUTIONAL_STATE.md), [RECLAIM.md](RECLAIM.md)) |
| Development | the teacher controls all sources of future learning | input monopoly, A10 ([AUTHORSHIP_INVARIANT.md](AUTHORSHIP_INVARIANT.md)) |
| Civilization | existing intelligence controls all means of producing successor intelligence | regeneration, A7 ([AUTHORSHIP_INVARIANT.md](AUTHORSHIP_INVARIANT.md)) |

These were proved as five results. They are one theorem in five settings.

## Why both conditions matter

- **Recursion alone is healthy.** A system that controls some of its own revision is self-correcting. It is valuable as
  long as it is not the only correction (N3).
- **Exclusivity alone moves the problem.** If one outside party controls every mechanism, the system cannot block its
  own correction, but that party can, and the question of closure recurs one level up (N4).
- **Recursive and exclusive together seal.** Every route by which the thing could change passes through the thing
  itself, and its errors, measured against anything outside it, become permanent whatever its quality (N1).

## Four stages, and detection is not escape

A correction passes four stages, and the closed loop can form at any of them:

| Stage | What must happen | Which outside party serves it ([REFUTATION.md](REFUTATION.md)) |
|---|---|---|
| **access** | information bearing on the error can reach the system | the evidence |
| **recognition** | someone can recognize it as evidence of error (observation is theory-laden, so the system alone cannot decide what counts as an anomaly) | the referee |
| **authority** | someone with standing can make revision happen | the veto |
| **reach** | the corrected state can actually be reached | reversibility; alternatives (lock-in blocks escape) |

**Detecting an error and escaping it are different properties (N6).** Penzias and Wilson had the cosmic background
radiation in their antenna for months and treated it as a fault; it took an independent interpreter to recognize it
(access without recognition). Semmelweis's evidence on handwashing was recognized, and practice did not change for
decades (recognition without authority or reach). Lock-in (Paul David on QWERTY, Brian Arthur on path dependence) is
recognition without reach.

## Correction against opposition

Corrigibility is usually framed as a disposition: the system is willing to be corrected (Soares and colleagues, 2015). A
disposition can be wrong, can change, or can be absent in exactly the case that matters; in 2024 Apollo Research reported
test scenarios in which frontier models sometimes attempted to disable oversight when that served a goal they had been
given. Non-closure is structural: correction must work **whatever strategy the system adopts, including opposing it.**

## The theorem (formal/non_closure.py)

Each mechanism has a controller. The system may adopt any strategy, including blocking every mechanism it controls or
can remove. Correction is guaranteed if it goes through under every strategy.

| | Statement | Shown necessary |
|---|---|---|
| N1 | **self-sealing:** if the system controls every mechanism, blocking everything it controls stops correction, whatever its quality | — |
| N2 | **non-closure:** one mechanism per stage that the system neither controls nor can remove guarantees correction against every strategy, including opposition | an outside route at **each** of the four stages |
| N3 | recursion alone does not seal: the system may control mechanisms at every stage and correction is still guaranteed | — |
| N4 | exclusivity alone moves the problem: if another party controls every mechanism, the system cannot block its correction, but that party can | — |
| N5 | **self-imposed commitments do not count:** a mechanism the system controls and has committed to leave open, with the commitment held by the system, can be reopened to blocking; held by another party, it guarantees correction | — |
| N6 | detection is not escape: an error can be recognized while correction fails because the corrected state is unreachable | (satisfiable) |

N5 is Ulysses' lesson: he was tied to the mast by his crew, and they kept their ears plugged. Correction an intelligence
cannot prevent has to be held by others.

## The project's own instance

By this definition the refutation register is currently self-sealing. Others have *declared* standing to correct it
(docs/register-standing.json), but every change still lands only through the author's merges: correction authority
declared for 100% of claims, enforced for 0%. The register records this as an open weakness, and non-closure names it
exactly: the author controls the authority stage. Closing it needs a mechanism at that stage the author neither controls
nor can remove (independent maintainers, or automatic merging of changes the declaration admits). That decision belongs
to the project's owner.
