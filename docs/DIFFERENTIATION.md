# Differentiation, structure and certified integration (audit and extension)

Status: audit of a result derived by ChatGPT, plus extensions, all checked by computation in this chat
(cells recorded in the run log). Synthetic, finite models. Nothing here says anything about consciousness,
consent or love: these are statements about certifying a joint solution to constraints.

## 1. The affine theorem: audited, holds

Model: F(x) = Ax + b over F2, A (r x n) and b uniform; goal: output an x certified to satisfy F(x) = 0.

**Differentiated feedback** (query x, observe the whole vector F(x)), q <= n+1 queries.
- Optimal certified success is exactly E[2^(R-r)], where R is the rank of a uniform r x (q-1) binary matrix.
  - Checked: brute-force enumeration over every (A, b) matched the closed form in 27 of 27 cases, for
    (n, r) in {(2,1), (3,1), (3,2), (4,2), (4,3), (5,2)} and every q.
- Failure < 2^(r-q). Checked in the same 27 of 27 cases.
- q = r+5 queries give success > 31/32, checked for r = 1..12; for example 0.96924 at r = 12.
  - This needs n >= r+4.

**Aggregate pass/fail feedback.** Success is at most q * 2^(-r).
- Checked: the exact optimum over every query set (n=3, r=2) never exceeds this bound.
  - For example, 0.6836 at q = 4, against a bound of 1.

**One strengthening.** The affine family over F2 is 3-wise independent, not only 2-wise.
- Any three distinct points are affinely independent over F2, since a line has only two points.
- The first difference from a random table appears at four points summing to 0.
- Checked: every 3-point set gives uniform values; all 14 dependent quadruples in F2^3 show only 8 of 16
  patterns.
- This is classical: the uniform affine map family over F2 is a standard exercise example of a 3-wise
  independent hash family.
- So the right "structure control" statement is: identical 1-, 2- and 3-point statistics. Only a dependent
  4-point probe x4 = x1+x2+x3 tells the two hypotheses apart. That is the Blum-Luby-Rubinfeld linearity test.

## 2. The general law: closure and transcripts

For a structure class in which each output coordinate is a uniform element of a linear space V of functions
(V = affine functions, degree-d polynomials, or all functions), with p* = 2^(-r):

**Closure bound** (any adaptive algorithm).
- Statement: certified success <= p* * max over |Q| = q of |cl_V(Q)|.
- Here cl_V(Q) is the set of points whose value is determined by the values on Q.
- Proof: when a point first enters the closure, its value is an already-known part plus a fresh uniform part.
  So it is a zero with conditional probability exactly 2^(-r). The expected number of certified zeros is
  therefore E|cl| * 2^(-r), and Markov's inequality gives the bound.

**Transcript bound** (any feedback whatever).
- Statement: certified success <= p* * (number of reachable transcripts).
- Aggregate pass/fail has only q+1 reachable transcripts, so it gives q * 2^(-r) for every structure.
- A disclosure budget of L bits gives success <= 2^(L-r).
  - So at least r - log2(1/s) bits about the constraints must reach whoever certifies.
  - This is the privacy floor.

**Summary.** Success <= 2^(-r) * min(transcripts, closure).
- Differentiation without structure (a random table) has closure = Q, so success is about q * 2^(-r).
- Structure without differentiation (aggregate feedback) has transcripts = q+1, so success is about
  q * 2^(-r).
- Only both together escape. For example, the affine class with full vectors reaches about 1 at q = r + O(1).

**Degree continuum.**
- Closure lemma: any 2^m points support degree-<=d polynomials of dimension >= D(d,m) = sum_{i<=d} C(m,i).
  - This is Lemma 4 of Ben-Eliezer, Hod and Lovett (ECCC TR08-080), which notes an earlier source.
  - Checked: all 196,605 nonempty subsets of F2^4, for d = 1, 2, 3.
- Hence a q-point closure has fewer than 2^(m+1) points, where D(d,m) <= q.
  - Checked: exhaustively in F2^4 for d = 1, 2 and q <= 7.
- Queries needed for success s satisfy q >= D(d, ceil(r - 1 + log2 s)).
- Interpolating an (r+O(1))-dimensional subcube achieves near-certain success.
- So queries needed are about sum_{i<=d} C(r,i), up to a constant shift in the subcube dimension. This is
  polynomial in r for fixed degree, and 2^r for no structure.

Simulated, at r = 8, for 90% certified success:

| Structure | Queries achieving 90% | Lower bound |
|---|---|---|
| degree 1 | 12 | 8 |
| degree 2 | 56 | 29 |
| degree 3 | 176 | 64 |
| no structure | 589 | — |

## 3. Certification is asymmetric

Over F2 the Fredholm alternative holds: exactly one of the following exists.
- A solution x.
- A certificate lambda with lambda^T A = 0 and lambda^T b = 1.

The support of lambda names which constraints are jointly incompatible. That is integration without erasure:
the conflict is located among named constraints, and none is dropped.

However:
- **Feasibility** can be certified with about r+5 queries.
- **Infeasibility** can only be certified after complete identification (q = n+1). Before that, an unseen
  direction can always make the system feasible.
  - Checked, n=3, r=2: of the 45 infeasible environments, 0 are certifiable at q = 1..3, and 45 at q = 4.
- Finding a minimum-support certificate is the minimum-weight codeword problem, which is NP-hard (Vardy 1997).

## 4. Can a representation make incompatible constraints compatible?

No: satisfiability is a property of the constraints, not of their representation. A representation can do three
things:
1. Reveal compatibility that exists. Structure enlarges the closure (section 2).
2. Localize an incompatibility to a minimal named subset (section 3).
3. Change the option space.

Option 3 is the constructive lever. Each genuinely new independent option roughly halves the probability that
no joint solution exists: P(none) < 2^(r-n-1).
- Exact, for r = 8 constraints: 0.779 at n = 6, 0.389 at n = 8, 0.117 at n = 10, 0.031 at n = 12 and
  0.0078 at n = 14 options.

## 5. Noise and change

**Noise.** With full-support noise (every transcript possible under every environment), zero-error certification is
impossible. (Corrected after review: a positive noise rate alone does not suffice if the noise is bounded or
detectable.) Certification becomes probabilistic.
- With chosen queries, majority decoding recovers F (n = 10, r = 8). The exact-recovery rate depends on the
  number of repeats k per coordinate:

| Noise rate | k = 5 | k = 15 | k = 45 |
|---|---|---|---|
| 0.05 | 0.56 | 1.00 | 1.00 |
| 0.1 | 0.01 | 0.84 | 1.00 |
| 0.2 | 0.00 | 0.00 | 0.63 |

- With random rather than chosen queries this is learning parity with noise. LPN is statistically easy and
  believed computationally hard (Blum-Kalai-Wasserman). So structure can be identifiable in principle yet
  infeasible to integrate.

**Change.** Each constraint is redrawn with probability rho per step, unannounced (n = 8, r = 6).
- A model learned over n+1 steps still offers an action about 87-89% of the time.
- But the share of actions that actually satisfy the current constraints falls:

| rho | Actions satisfying current constraints |
|---|---|
| 0 | 0.893 |
| 0.01 | 0.713 |
| 0.05 | 0.336 |
| 0.1 | 0.166 |

- Confidence does not fall with validity, so independent validation of the proposed action is necessary, as
  the original note said.

## 6. Priority

The machinery is classical and none of it is claimed:
- exact learning with membership queries (Angluin);
- k-wise independence of affine maps over F2;
- linearity testing (Blum-Luby-Rubinfeld; property testing);
- needle-in-a-haystack and no-free-lunch arguments (Wolpert-Macready);
- zero-error decoding (Witsenhausen 1976);
- the Hilbert-function/closure lemma (Ben-Eliezer-Hod-Lovett and earlier work);
- the Fredholm alternative;
- LPN.

Possibly new here, and not established:
- the combined bound 2^(-r) * min(transcripts, closure) as a single measure of what differentiated feedback
  and structure buy together;
- the feasibility/infeasibility certification asymmetry, stated for this oracle model;
- the options law, read as constructive integration.

A literature search beyond the two searches made here is needed before any priority claim.


## 7. Private integration: direct feedback versus output disclosure (audited)

This section audits a derivation by ChatGPT (`cai_private_integration`). The setup is the same affine model, with
exact certification and abstention allowed. Disclosure is measured as the mutual information between the unknown map
and what a party receives.

- **Direct feedback.** The transcript reveals exactly r bits per affinely independent query.
  - Lower bound: E[innovations] >= rp - (1/2 - 2^(-r)).
  - So leakage >= r^2 p - r/2 + r*2^(-r).
  - Attempt-until-certified, mixed with abstention, achieves pr^2 + O(r) when n >= r + log2 r + O(1).
  - The leading coefficient p is sharp.
- **Output only.** A trusted mechanism outputs a zero or abstains.
  - Bounds: rp <= I <= rp + 1.
  - Exact frontier: D(p) = h2(p) - E[h2(q(Z)) + q(Z) log2 Z], where q(z) = lambda*z / (1 + lambda*z).
  - This is a hard-distortion rate-distortion problem.
- **The separation.** Direct feedback discloses about p*r^2 bits; output alone about p*r bits. That is a factor of
  about r. For example, at r = 64 and p = 0.95: 60.8 bits of output, against at least 3,859 bits of transcript.
  - Output-only meets the disclosure floor 2^(L-r) of section 2.

**Checks.**
- The attached check.py ran unchanged (exit 0). Its output was identical to the attached results.txt: 18 exact
  enumerations and 2,316 bounds.
- Independently, Blahut-Arimoto over all certified mechanisms (any channel that outputs only true zeros or
  abstains) matched the closed-form D(p). The largest difference was 3e-14, at 22 points, for (n, r) in
  {(1,1), (2,1), (2,2), (3,2), (3,3)}.
- So the claimed exact frontier is the true optimum in these cases, not only the optimum of the symmetrized family.

**Limits** (the note's own).
- These are two interfaces, not a secure protocol.
- Timing, logs, metadata and collusion are outside the model.
- An untrusted receiver cannot infer certification from an asserted answer.
- A mandatory action can itself reveal protected information.

**For contradish.** The gate keeps the record and returns decisions. That is the output-only interface: an agent
handed decisions learns about rp bits per decision, where one handed the record learns all of it. plan() also
returns whom to ask and who could revoke, which discloses more than the action alone. Its leakage has not been
measured.
