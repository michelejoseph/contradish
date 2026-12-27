"""Independent checks of THEORY.md (does not import theory_checks.py). python3 -I v_theory.py"""
import itertools, math, random
from fractions import Fraction

def H(p): return -sum(x*math.log2(x) for x in p if x > 0)
def EG(p):
    q = sorted((x for x in p if x > 0), reverse=True); s = sum(q)
    return sum((i+1)*x for i, x in enumerate(q))/s

def cond_cost_and_H(joint):
    """joint: dict (r, side) -> prob. returns (E[C] with optimal order per side, H(R|side))."""
    g = {}
    for (r, s), pr in joint.items(): g.setdefault(s, {}).setdefault(r, 0.0); g[s][r] += pr
    ec = sum(sum(d.values())*EG(list(d.values())) for d in g.values())
    hc = sum(sum(d.values())*H([v/sum(d.values()) for v in d.values()]) for d in g.values())
    return ec, hc

out = []
def rep(s): print(s); out.append(s)

# 1. Massey constant: how close does log2 E[G] - H get to -2 ?  (random search + structured family)
rng = random.Random(7)
best = 9
for _ in range(20000):
    n = rng.randint(2, 60)
    w = [rng.random()**rng.choice([1, 2, 5, 12]) for _ in range(n)]; s = sum(w); p = [x/s for x in w]
    h, g = H(p), EG(p)
    assert g >= 2**(h-2) - 1e-12
    if h >= 2: assert g >= 2**(h-2) + 1 - 1e-12
    best = min(best, math.log2(g) - h)
# structured: p = (1-e) on one point, rest uniform over M  -> H large, E[G] relatively small
fam = []
for M in [2**10, 2**20, 2**40]:
    for e in [0.5, 0.2, 0.05]:
        h = -(1-e)*math.log2(1-e) - e*math.log2(e) + e*math.log2(M)
        g = (1-e)*1 + e*(1 + (M+1)/2)
        fam.append((M, e, math.log2(g) - h))
rep(f"[1] Massey E[G]>=2^(H-2)(+1 for H>=2) holds on 20000 random dists; min log2E[G]-H found {best:.3f} (bound -2)")
rep(f"    note: Massey's bound is far from tight for skewed dists; e.g. point-mass+uniform(M=2^40,e=.05): log2E[G]-H = {fam[-1][2]:.2f}")

# 2. T1 exhaustive: state L (binary, correlated with R), advice = deterministic function of (R,L) into a
#    variable-length prefix-free code; check log2 E[C] + E|A| >= H(R|L) - 2. Also randomized advice.
codes = [["0", "1"], ["0", "10", "11"], ["00", "01", "10", "11"], ["0", "10", "110", "111"], [""]]
cnt = 0; worst = 9
for n in range(2, 6):
    for trial in range(6):
        w = {(r, l): rng.random()**rng.choice([1, 3]) for r in range(n) for l in (0, 1)}
        s = sum(w.values()); pj = {k: v/s for k, v in w.items()}
        _, hRL = cond_cost_and_H(pj)
        cells = sorted(pj)
        for code in codes:
            for assign in itertools.product(range(len(code)), repeat=len(cells)):
                if len(code)**len(cells) > 60000: break
                joint = {}; EA = 0.0
                for c, a in zip(cells, assign):
                    joint[(c[0], (c[1], code[a]))] = joint.get((c[0], (c[1], code[a])), 0) + pj[c]
                    EA += pj[c]*len(code[a])
                ec, _ = cond_cost_and_H(joint)
                slack = math.log2(ec) + EA - (hRL - 2)
                assert slack >= -1e-12, (n, code, assign)
                worst = min(worst, slack); cnt += 1
for _ in range(20000):  # randomized advice (depends on R, L and advisor's coin)
    n = rng.randint(2, 12); code = rng.choice(codes[:4])
    pj = {(r, l): rng.random() for r in range(n) for l in (0, 1)}; s = sum(pj.values()); pj = {k: v/s for k, v in pj.items()}
    _, hRL = cond_cost_and_H(pj)
    joint = {}; EA = 0.0
    for c, pr in pj.items():
        q = [rng.random()**3 for _ in code]; t = sum(q)
        for a, qa in zip(code, q):
            joint[(c[0], (c[1], a))] = joint.get((c[0], (c[1], a)), 0) + pr*qa/t; EA += pr*qa/t*len(a)
    ec, _ = cond_cost_and_H(joint)
    assert math.log2(ec) + EA >= hRL - 2 - 1e-12
rep(f"[2] T1 holds on {cnt} exhaustive (R,L)->variable-length prefix-free advice assignments (min slack {worst:.3f}) and 20000 randomized-advice cases")

# 3. T1 statement precision: randomness used by the searcher but not counted in L_k.
for nbits in (3, 6, 10):
    # R_1 uniform n-bit, R_2 = R_1; Z uniform n-bit; system stores L_2 = R_1 xor Z but guesses L_2 xor Z.
    HRL = nbits  # R_2 independent of L_2 = R_1 xor Z
    ec = 1
    rep(f"[3] Z outside L_k, n={nbits}: E[C_2]=1, I=0, H(R_2|L_2)={HRL}: T1 would need 0 >= {HRL-2}: VIOLATED unless Z is part of L_k")

# 4. Timing channel: advice is a fixed 1-bit message whose ARRIVAL TIME encodes R; system waits.
for N in (16, 1024):
    rep(f"[4] timing channel, uniform R over {N}: E[C]=1 with one 1-bit message sent at time R; T1 needs log2 1 + 1 >= {math.log2(N)-2:.0f}: VIOLATED unless timing is part of A_k")

# 5. 'Each bit of advice can at most halve the expected search' (Reading of T1) - operationally false
for M, e in [(2**20, 0.05), (2**40, 0.01)]:
    c0 = (1-e) + e*(1 + (M+1)/2)
    EA = 1 + e*math.log2(M)   # prefix-free {0} U {1w : |w| = log2 M}
    rep(f"[5] point mass (1-e) + uniform tail M=2^{int(math.log2(M))}, e={e}: no advice E[C]={c0:.3g}; with E|A|={EA:.2f} bits E[C]=1; "
        f"reduction factor {c0:.3g} vs 2^E|A| = {2**EA:.3g}")

# 6. T3 with VARIABLE-length state, S_k := E|L_k|. L injective in R, shortest strings to likeliest values.
def oto_len(i):  # length of i-th binary string in order eps,0,1,00,...
    return int(math.floor(math.log2(i+1)))
viol = None
for K in [2**12, 2**16]:
    for alpha in [0.0, 0.5, 1.0, 1.5]:
        p = [1/((i+2)*(math.log2(i+2))**(1+alpha)) for i in range(K)]
        s = sum(p); p = [x/s for x in p]
        h = H(p); el = sum(pi*oto_len(i) for i, pi in enumerate(p))
        if viol is None or (h - 2 - el) > viol[0]: viol = (h - 2 - el, K, alpha, h, el)
rep(f"[6] T3 with S=E|L| (one-to-one, non-prefix state): best H(R)-2-E|L| = {viol[0]:.3f} (K={viol[1]}, alpha={viol[2]}, H={viol[3]:.2f}, E|L|={viol[4]:.2f}); "
    + ("VIOLATION (cost 1, no advice)" if viol[0] > 0 else "no violation found at these sizes"))
# exact Alon-Orlitsky style family: geometric-like over huge support
best6 = None
for m in [20, 40, 80, 160]:
    # distribution uniform over strings of length exactly j with weight ~ 1/j^2 per length class
    w = {j: 1/(j*j) for j in range(1, m+1)}; Z = sum(w.values())
    h = sum((w[j]/Z)*(j - math.log2(w[j]/Z)) for j in w)  # each class: 2^j equiprobable strings
    el = sum((w[j]/Z)*j for j in w)  # assign each length-j value a distinct length-j string
    best6 = (h - 2 - el, m, h, el) if best6 is None or h - 2 - el > best6[0] else best6
rep(f"[6b] length-class family: H-2-E|L| = {best6[0]:.3f} (m={best6[1]}, H={best6[2]:.2f}, E|L|={best6[3]:.2f}) -> "
    + ("T3 VIOLATED if S_k means expected length of a non-prefix-free state" if best6[0] > 0 else "no violation"))

# 7. T2 exact two-round check with adaptive advice depending on R_2 and Z
cnt = 0
for _ in range(3000):
    n1, n2 = rng.randint(2, 4), rng.randint(2, 5)
    pj = {(a, b): rng.random()**2 for a in range(n1) for b in range(n2)}; s = sum(pj.values()); pj = {k: v/s for k, v in pj.items()}
    pr1 = {}
    for (a, b), v in pj.items(): pr1[a] = pr1.get(a, 0) + v
    hR2gR1 = H(list(pj.values())) - H(list(pr1.values()))
    code = rng.choice(codes)
    adv = {(a, b, z): rng.randrange(len(code)) for a in range(n1) for b in range(n2) for z in (0, 1)}   # A_1 = f(R_1,R_2,Z)
    st = {(a, z, x): rng.randrange(3) for a in range(n1) for z in (0, 1) for x in range(len(code))}  # L_2 = g(R_1,Z,A_1) (lossy)
    joint = {}; EA = 0.0
    for (a, b), v in pj.items():
        for z in (0, 1):
            x = adv[(a, b, z)]; l = st[(a, z, x)]
            joint[(b, l)] = joint.get((b, l), 0) + v/2; EA += v/2*len(code[x])
    _, hR2L2 = cond_cost_and_H(joint)
    assert hR2L2 >= hR2gR1 - EA - 1e-12; cnt += 1
rep(f"[7] T2 inequality H(R_2|L_2) >= H(R_2|R_1) - E|A_1| holds on {cnt} random 2-round cases with advice depending on R_2 and Z")

# 8. T4: improvements of h_k sum to h_1 - h (telescoping), not E; parametric mixture with divergent E still diminishing
def block_H_markov2(P, k):
    # binary 2nd-order Markov chain; stationary distribution over pairs by power iteration
    st = {(a, b): 0.25 for a in (0, 1) for b in (0, 1)}
    for _ in range(2000):
        ns = {k2: 0.0 for k2 in st}
        for (a, b), v in st.items():
            for c in (0, 1): ns[(b, c)] += v*(P[(a, b)] if c == 1 else 1-P[(a, b)])
        st = ns
    if k == 1: return H([st[(0, 0)]+st[(1, 0)], st[(0, 1)]+st[(1, 1)]])
    tot = []
    for seq in itertools.product((0, 1), repeat=k):
        pr = st[(seq[0], seq[1])]
        for i in range(2, k): pr *= P[(seq[i-2], seq[i-1])] if seq[i] == 1 else 1-P[(seq[i-2], seq[i-1])]
        tot.append(pr)
    return H(tot)
P = {(0, 0): 0.1, (0, 1): 0.8, (1, 0): 0.3, (1, 1): 0.95}
Hb = [0] + [block_H_markov2(P, k) for k in range(1, 13)]
hk = [Hb[k]-Hb[k-1] for k in range(1, 13)]; h = hk[-1]
E = sum(x - h for x in hk)
rep(f"[8] 2nd-order Markov: h_1-h = {hk[0]-h:.4f}, E = sum(h_k-h) = {E:.4f}: total improvement of the bound is h_1-h, strictly less than E")
# Bernoulli(theta), theta ~ Uniform(0,1) (Laplace): h_k = E over past of H(next|past), h = E[h(theta)] = 1/(2 ln 2)
def hk_laplace(k):
    # past of length k-1 with s ones: P(s) = 1/k (uniform), predictive P(1)=(s+1)/(k+1)
    m = k-1
    return sum((1/(m+1))*H([(s+1)/(m+2), 1-(s+1)/(m+2)]) for s in range(m+1))
hinf = 1/(2*math.log(2))
vals = [(k, hk_laplace(k)) for k in (1, 2, 10, 100, 1000)]
partialE = sum(hk_laplace(k) - hinf for k in range(1, 2001))
rep(f"[8b] Laplace mixture: h_k = {[(k, round(v, 4)) for k, v in vals]}, h = {hinf:.4f}; sum_(k<=2000)(h_k-h) = {partialE:.3f} (grows ~ (1/2)log2 k: divergent E), "
    f"yet total improvement h_1-h = {1-hinf:.3f} bits and increments ~1/k^2: diminishing returns are NOT avoided")

# 9. curriculum: m^2/4 <= (m^2+1)/2
assert all(m*m/4 <= (m*m+1)/2 <= 2*(m*m/4)+1 for m in range(1, 100))
rep("[9] curriculum consistency m^2/4 vs (m^2+1)/2 confirmed")
# 10. tightness slack formula: slack = 1 + log2(1 + 2^-(n-b)) in (1, 2]
for n in range(1, 30):
    for b in range(n+1):
        sl = math.log2((2**(n-b)+1)/2) + b - (n-2)
        assert abs(sl - (1 + math.log2(1 + 2**-(n-b)))) < 1e-9 and 1 < sl <= 2 + 1e-12
rep("[10] block-advice slack = 1 + log2(1+2^-(n-b)) in (1,2]; this is one family, not a general tightness result")
open("/home/claude/verify_theory/v_theory_output.txt", "w").write("\n".join(out) + "\n")
