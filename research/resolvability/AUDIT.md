# Verification report: research/resolvability (RESOLVABILITY.md, formal/resolvability.py, sim.py)

> Audit of the first draft, kept as written. Every finding was addressed in the published version (see RESOLVABILITY.md). The /tmp paths below were the auditor's scratch folder; its test scripts are not included.

Verifier: independent, skeptical. Originals untouched; all work in /tmp/verify_resolv/ (copies, tests/ holds every
reproducing script). Both scripts reproduce exactly: `resolvability.py` prints 15/15 CHECKED (30 s); `sim.py` output is
byte-identical to sim_results.json (seed 7).

Severity scale: **wrong** / **overstated** / **tautological-but-presented-as-result** / **fine**.

## Summary table

| # | Item | Severity |
|---|---|---|
| S1 | Sim: "peaks only, 104 bytes" agent actually reads ~690 KB of uncounted trusted local state; certificates are never put in custody; the MMR check verifies the agent's own hashes and is disconnected from the certificate actually used | **wrong** |
| S2 | Sim: `pointer` scheme is `summary` by construction (dead branch `... and False`) | **tautological** (presented as a measured result) |
| S3 | Sim: "unforeseen fields" are listed by name in every certificate's `dropped` annotation; the R4c setting is never exercised | **overstated** |
| S4 | Sim: zero silent errors for anchored/peaks, and "failures become detections" hold by construction | **tautological** (fine as a demo, not as evidence) |
| S5 | Sim: `mmr_verify` has no index binding | **wrong** (latent; not exploited in the sim) |
| S6 | Sim: "audited" = an oracle checks every replica each epoch and repairs it from an unverified copy | **overstated** |
| F1 | R2a check is the last step's check repeated; 96,084 cases cannot fail | **tautological** |
| F2 | "Exactly when anchored **and carried**" / "necessary and sufficient": carrying is not necessary | **wrong** |
| F3 | R2d check compares an expression with itself | **tautological** |
| F4 | R3a, R3b, R3c (second half), R4a, R4b, R4c, R5b: the checks are pigeonhole, a definition, or set inclusion | **tautological** (the note mostly calls them elementary; "Checked: 42,560 cases" and the 38.4% figure are presented as results) |
| F5 | R5c "check" compares a hand-written outcome table with itself | **tautological** |
| F6 | R5a: H=2 is enough for the five listed rights (even H=0 is), but the finiteness test is unsound in both directions | table **fine**; check **wrong** method |
| F7 | R1: true in general (random tests with up to 4 routes, n ≤ 6); proof sketch correct | **fine** (standard) |
| F8 | R4a/R4b: once the recognizer knows the compression map, it knows its fibre; R4b applies only when the map is unknown | **overstated** framing |
| F9 | R4c: a challenger who *names* z gives recognition, not resolution | **overstated** |
| W1 | "bounded memory", "constant number of hash values" vs O(λ log n); "indefinitely" | **overstated** |
| W2 | Header: "each hypothesis shown necessary" | **overstated** |
| C1 | All 9 DOIs resolve to the stated works (Crossref) | **fine** |
| C2 | Missing prior art for R1, R4, R5a, and the scheme | **overstated** novelty (minor) |

---

## Simulation (sim.py)

### S1 (wrong). The 104-byte agent is not a 104-byte agent, and its certificate check is decorative
At challenge time the `peaks` agent reads:
- `certs[j // epoch]`, to get the epoch root and the `dropped` list;
- `epoch_leaves[e0]`, to build the event's Merkle proof;
- `cert_leaves[ci]`, to check against the peaks.

All three are Python lists held by the agent process. None goes into custody and none is counted in `mem`. At 20,000
events that is about 43 KB of certificates, 640 KB of epoch leaf hashes and 6.4 KB of certificate leaves. The note's
condition "the full certificates are anchored in custody" is not implemented: `custody` holds events only.

`ok_cert = mmr_verify(mmr.peaks, cert_leaves[ci], ...)` checks the agent's own `cert_leaves` against peaks built from
those same hashes, so it always passes. It never hashes `certs[ci]`, the object actually used.

Mutation (tests/sim_mut.py adds a regime `certswap`): an adversary that can change the certificates (which it could if
they really were in custody) and the custodians' events together. The result is silent wrong answers with no
detection:
```
peaks    certswap {'correct': 3738, 'detected': 0, 'silent': 262}   agent bytes reported 104
anchored certswap {'correct': 3738, 'detected': 0, 'silent': 262}
```
A correct implementation would fetch the certificate and the epoch proof from custody and check `leaf(fetched_cert)`
against the MMR at index ci. The table's 104 / 8,621,384 bytes and "an agent holding about 100 bytes answers every
challenge" are therefore not supported by the code as written. They are plausibly achievable, but nothing here
demonstrates them.

### S2 (tautological). The pointer scheme
```python
elif scheme == "pointer" and (j // epoch) * epoch == prev_summary_ptr and False:
```
The branch never runs, so `pointer` is `summary` plus 8 bytes. "Pointers into the chain add nothing, because they
dangle" is assumed, not measured. Identical rows 2 and 3 of the table are the only possible outcome.

### S3 (overstated). The fields are not unforeseen
`cert["dropped"] = [f for f in FIELDS if f not in kept]` names `channel` and `on_behalf_of` explicitly, and
`assert f in cert["dropped"]` is the whole "recognition". Those fields are foreseen as dropped. They are simply not
summarized. Nothing tests R4c (a variable absent from the record).

### S4 (tautological as evidence)
- Kept fields are exact copies of the truth.
- Every other answer passes a hash check against a root the agent trusts (see S1).
- Failure always yields `detected`.

So silent = 0 for every anchored row, and "failing or captured custody turns errors into detections, never into
silence" holds by construction. Real summarizers also err on the fields they keep. A binding commitment made after a
faulty compaction commits to the error.

### S5 (wrong, latent). `mmr_verify` binds no index
tests/t_mmr.py, n = 1..299 plus 1000, 2047, 2048, 2049 and 3001; 45,850 proofs:
```
honest proofs rejected: 0; tampered leaf accepted: 0;
wrong-index leaf accepted with its own proof: 45552
```
The MMR construction and the proofs are correct, including random indices and mountain boundaries, and tampering is
always caught. But `mmr_verify(peaks, lf, (k, path))` never checks that the path's left/right bits and k encode the
requested position. A custodian asked for certificate i can return any other committed certificate together with its
valid proof. The sim does not hit this only because the verifier builds the proof itself from trusted data (S1).
A minor related issue: `merkle_root` duplicates the last node on odd levels (the CVE-2012-2459 pattern). It is harmless
here because `n` is in the certificate, but `n` is never checked.

### S6 (overstated). Audits
"Spot-checked" in the docstring is in fact a global scan of every event's placement every epoch, by an oracle that
knows `placement`. Repair copies `custody[holders[0]][eid]` without verifying it against the root. Combined with the
adversarial regime, this would spread substituted records.

### Fine
- MMR peak sizes: 32·popcount(#certs)+8 = 72, 104 and 200 bytes at 10, 100 and 1,000 certificates. Correct, and
  O(log n).
- The summary scheme's 25.9% silent rate is correct: the default-reading model of loss works as described.

---

## Formal checks (formal/resolvability.py)

### F1 (tautological). R2a
When `carried[L-1] ⊆ A`, step L's check uses the level list `[L] + [j in carried if j == L-1 or j in A]`, which equals
`[L] + carried`. The `end` check uses the identical list. "full and anchored ⇒ end" therefore reduces to "step L passes
⇒ step L passes". The 96,084 cases cannot contain a failure. Earlier steps play no role, so nothing composes: the chain
is correct iff its last certificate, with anchored cites, checks the full rights. The proof sketch says the same thing
in other words ("contained in the fibre the last step checked").

The rights tested are only the 7 nonempty subsets of {b0, b1, xor} on 4 sources. The note says "every rights set".

### F2 (wrong). Carrying is not necessary
- Mutation M2 (tests/mutate.py) replaces `carried` with each step's own cites. All 15 checks still pass.
- tests/t_r2.py implements the note's own recommended check: each step against its predecessor's content plus live
  routes. It uses anchored cites, **no carrying**, all rights sets of 1 or 2 arbitrary Boolean functions, and chains of
  2 and 3 steps on n = 4. Result: **617,222 certified chains, 0 incorrect at the end.**

So R2c shows only that a check which ignores the predecessor's routes is unsound. Carrying is one fix and the
route-aware check is another. "Exactly when … every step carries the routes it inherits" and "anchoring and carrying
are necessary and sufficient" are false as stated. Anchoring is also unnecessary for steps that rely on no route.

### F3 (tautological). R2d
`relies` requires `not ok_with([1], (P0, P1), Q)`. `survived = ok_with([1], (P0, P1, P1), Q)` evaluates the same level
`chain[1] = P1`, so `d_fail == 0` always. The claim is true but immediate. The check adds nothing.

### F4 (tautological)
Each of these checks is pigeonhole, a definition, or set inclusion:
- **R3a:** pigeonhole.
- **R3b:** `sub == not injective` is a definitional identity.
- **R3c:** the second half rebuilds `recovered` from the same injective dict.
- **R4a:** only the strict-superset direction is checked; the witness is the indicator of F.
- **R4b:** `F ⊆ U` implies "constant on U ⇒ constant on F". Mutation M6 (certify on the oracle F) still passes. The
  38.4% figure is an artifact of uniform enumeration over (F, U, f) and has no operational meaning.
- **R4c:** the constructed world always flips on F ≠ ∅.
- **R5b:** 2² < 8; the enumeration of 65,536 pairs is pointless (`hists` is unused).

Dead code: `cite_opts`, `start_ok` (R2), the `A = set()` and `for c in [{0}]` loop (R2d).

### F5 (tautological). R5c
`outcomes` is a hand-written table and the check tests that the table says what was written. Mutation M5 fails the
check only because the table was edited. It is not a check of anything.

### F6. R5a
For the five listed rights, the empty continuation already separates all classes. With H = 0 the counts are the same
(mutation M8 passes), so the table is correct. The methodology is unsound in both directions, though:
- tests/t_r5a.py: the right "h = 1^k 0^k" has infinite index. Its H = 2 counts oscillate 2, 3, 2, 3, … and stay
  bounded; with H = 8 they grow (… 5, 6).
- "Event 4 steps ago" has 16 classes, but H = 2 reports 8.
- `bounded = max(cs[4:]) == min(cs[4:])` tests constancy, not boundedness. The finite-index right
  `h[-1] if len(h) even else 0` gives [1, 2, 1, 2, …] and is classified unbounded.

The theorem itself is Myhill–Nerode for sequential functions (minimal Mealy/Moore machine): fine and standard. The
check only confirms hand-set labels.

### F7 (fine). R1
tests/t_r1.py: 3,000 random cases with n = 5–6, 1–4 routes and mixed guarantees, 0 mismatches. The proof is correct.
It is near-immediate: the "only guaranteed routes" scenario always exists. It is the zero-error, worst-case-availability
case of side information that "may be absent" (Heegard–Berger 1985; Kaspi 1994; not checked in detail), on top of
Witsenhausen.

### F8 (overstated framing). R4a/R4b with the compression map known
If the recognizer knows the deterministic compression map c and its own output s, its fibre is c⁻¹(s), exactly. So
"self-knowledge" means knowing one's own compression function, and it costs no per-instance memory. R4b's
superset regime arises only for compressors whose map is unknown or not inspectable (for example, model summarizers).
The note should say so. As stated, it implies self-knowledge is a costly resource in general. In the knowledge-logic
sense (an agent knows φ iff φ holds on its indistinguishability class; Fagin, Halpern, Moses and Vardi 1995), R4a is the
definition of knowledge.

### F9 (overstated). R4c
- The check models no challenger, so "soundness needs an outside party who can name the variable" is asserted, not
  checked.
- Naming z yields only recognition of insufficiency. Resolution also needs z's value to be held by someone. If z was
  never recorded anywhere, the challenger converts a silent error into a detection, not into an answer.
- The trivial sound recognizer (never certify) is excluded by wording only.

---

## Wording and overclaims

- **W1. "Bounded memory".** O(λ log n) is not bounded. Section 2 says "a constant number of hash values whatever the
  chain's length" and then "O(log n) hashes" in the same paragraph. The single-root variant also needs an
  O(log n)-bit counter and depends on custody for every append. "Indefinitely" ignores hash-function obsolescence
  (λ must grow, and records must be re-committed) as well as custody that cannot be guaranteed, which the Limits
  section concedes.
- **"Exactly when"** is used for R2 (wrong, F2), R4a (fine but definitional) and R5a (fine: Myhill–Nerode).
- **"Certification is local … and composes for any length":** only the last certificate matters (F1).
- **W2.** "15/15 results CHECKED (exhaustive enumeration), each hypothesis shown necessary": necessity is shown only
  for anchoring (R2b). Several checks cannot fail (F1, F3–F5).
- **Sim prose:**
  - "Anchored routes are never silently wrong: substitution is caught": true in the code only against an untouched
    trusted root (S1).
  - "Pointers … dangle": not modelled (S2).

## Citations and novelty

- **C1.** All nine DOIs resolve via Crossref to the stated works: Witsenhausen 1976, Valiant 2008 (TCC, LNCS), Nerode
  1958, Juels and Kaliski 2007, Ateniese et al. 2007, Merkle 1988, RFC 6962, Al-Bassam et al. 2021, Imieliński and
  Lipski 1984. Fine.
- **C2.** Beyond what the note concedes:
  - R1 is Witsenhausen plus the "side information may be absent" literature.
  - R4a is the possible-worlds definition of knowledge, and R4b is certain answers (cited) / sound under-approximation.
  - R5a is Myhill–Nerode for transducers.
  - R5b is joint injectivity (pigeonhole).
  - R5c is the standard integrity/availability split (conceded).
  - Composing certificates across steps is proof-carrying data (Chiesa and Tromer 2010), not only IVC.
  - The MMR is Peter Todd's construction, used in Grin/MimbleWimble and FlyClient; it is uncited.
  - "Anchoring" is trust anchors / content-addressed external references.

  What remains specific is the framing (the warranted-or-resolvable disjunction, and persistence as part of a route's
  legitimacy) and the R2 observation. The R2 observation should be restated: route-aware checks of the full rights are
  needed; carrying is optional.

## Reproduce
```
cd /tmp/verify_resolv/tests
python3 t_mmr.py      # S5
python3 -c "import sys;sys.path.insert(0,'.');from sim_mut import run;print(run(5000,100,7,'certswap','peaks')[0])"   # S1
python3 mutate.py     # M1-M8 (about 4 min)
python3 t_r2.py       # F2
python3 t_r1.py       # F7
python3 t_r5a.py      # F6
```
