"""Exact checks for FRONTIER.md (items 1 and 2). numpy and scipy only; offline.

Part 1: speedup versus Shannon and Renyi-1/2 information, for the two families proposed by Michele (A, B)
        and two new families (F1: Renyi information diverges, speedup bounded; F2: Renyi information bounded,
        speedup diverges). Closed forms are used for large sizes and validated by brute force at small sizes.
Part 2: the interlaced-guessing bound E[G*(S|Z)] >= E[ceil(G*(S)/|Z|)] (Bracher, Hof and Lapidoth, Lemma 5)
        on random distributions, and the tightness family.
"""
import math, csv, sys
import numpy as np
from scipy.special import digamma, polygamma

rng = np.random.default_rng(20261226)
L2 = math.log(2)

def opt_g(p):                      # exact optimal expected guesses for a pmf p (1-D)
    q = np.sort(p)[::-1]; return float((q * np.arange(1, len(q) + 1)).sum())

def cond_g(P):                     # P[s, y] joint; exact optimal guesses with y known
    return sum(opt_g(P[:, y]) for y in range(P.shape[1]))

def renyi(P):                      # Arikan/Arimoto H_1/2(S|Y) in bits; P[s, y] (1 column = unconditional)
    return math.log2(((np.sqrt(P).sum(0)) ** 2).sum())

def shannon_mi(P):
    ps = P.sum(1, keepdims=True); py = P.sum(0, keepdims=True); m = P > 0
    return float((P[m] * np.log2(P[m] / (ps @ py)[m])).sum())

rows = []
# ---- A: P(0)=1-eps, else uniform over N other values; past reveals S. eps = 1/(log2 N)^2
for k in [8, 12, 16, 20, 30, 40, 60, 100]:
    N = 2.0 ** k; eps = 1 / k ** 2
    g0 = (1 - eps) * 1 + eps * ((N + 1) / 2 + 1); g = 1.0
    shannon = -(1 - eps) * math.log2(1 - eps) - eps * math.log2(eps / N)      # = H(S), since H(S|Y)=0
    renyi_I = 2 * math.log2(math.sqrt(1 - eps) + math.sqrt(eps * N))
    rows.append(dict(family='A', size_log2=k, speedup=g0 / g, shannon_I=shannon, renyi_I=renyi_I))
# ---- B: S uniform on N; Y = S with prob 1/2, else uninformative
for k in [8, 12, 16, 20, 30, 40, 60, 100]:
    N = 2.0 ** k
    g0 = (N + 1) / 2; g = 0.5 * 1 + 0.5 * (N + 1) / 2
    shannon = 0.5 * k
    renyi_I = k - math.log2((N + 1) / 2)          # H(S) = log N, H(S|Y) = log((N+1)/2)
    rows.append(dict(family='B', size_log2=k, speedup=g0 / g, shannon_I=shannon, renyi_I=renyi_I))

def H(a, b):  return digamma(b + 1) - digamma(a)          # sum_{i=a}^{b} 1/i
def Z2(a, b): return polygamma(1, a) - polygamma(1, b + 1)  # sum_{i=a}^{b} 1/i^2

# ---- F1: S Zipf-squared on {1..K}, K = 2^m; Y = dyadic block index j (items 2^j .. 2^{j+1}-1)
def F1(m):
    K = 2.0 ** m - 1; Z = Z2(1, K)
    g0 = H(1, K) / Z
    g = sum(H(2.0 ** j, 2.0 ** (j + 1) - 1) - (2.0 ** j - 1) * Z2(2.0 ** j, 2.0 ** (j + 1) - 1) for j in range(m)) / Z
    HS = math.log2(H(1, K) ** 2 / Z)
    HSY = math.log2(sum(H(2.0 ** j, 2.0 ** (j + 1) - 1) ** 2 for j in range(m)) / Z)
    return g0, g, HS - HSY
# ---- F2: K items; Y uniform over L cyclic shifts of the ranks of the first L items; given Y, Zipf-squared by rank
def F2(m):
    K = 2.0 ** m; L = float(math.ceil(math.log(K) ** 2)); Z = Z2(1, K); ZL = Z2(1, L)
    g = H(1, K) / Z
    g0 = ((L + 1) / 2 * ZL + H(L + 1, K)) / Z
    HS = math.log2((math.sqrt(L * ZL) + H(L + 1, K)) ** 2 / Z)
    HSY = math.log2(H(1, K) ** 2 / Z)
    return g0, g, HS - HSY

# brute-force validation at small sizes, including Shannon information
def F1_brute(m):
    K = 2 ** m - 1; i = np.arange(1, K + 1); p = 1 / i ** 2; p /= p.sum()
    blk = np.floor(np.log2(i)).astype(int); P = np.zeros((K, m)); P[np.arange(K), blk] = p
    return opt_g(p), cond_g(P), renyi(p[:, None]) - renyi(P), shannon_mi(P)
def F2_brute(m):
    K = 2 ** m; L = int(math.ceil(math.log(K) ** 2)); Z = (1 / np.arange(1, K + 1) ** 2).sum()
    P = np.zeros((K, L))
    for y in range(L):
        ranks = np.arange(1, K + 1).astype(float)
        ranks[:L] = (np.arange(L) + y) % L + 1
        P[:, y] = 1 / (ranks ** 2 * Z) / L
    return opt_g(P.sum(1)), cond_g(P) * 1.0, renyi(P.sum(1)[:, None]) - renyi(P), shannon_mi(P)
val = []
for m in [6, 8, 10, 12]:
    a, b = F1(m), F1_brute(m); val.append(max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2])))
    rows.append(dict(family='F1', size_log2=m, speedup=b[0] / b[1], shannon_I=b[3], renyi_I=b[2]))
for m in [6, 8, 10, 12]:
    a, b = F2(m), F2_brute(m); val.append(max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2])))
    rows.append(dict(family='F2', size_log2=m, speedup=b[0] / b[1], shannon_I=b[3], renyi_I=b[2]))
print('closed forms vs brute force, max abs error:', max(val))
for m in [20, 50, 100, 300, 1000]:
    g0, g, I = F1(m); rows.append(dict(family='F1', size_log2=m, speedup=g0 / g, shannon_I=float('nan'), renyi_I=I))
for m in [20, 50, 100, 300, 1000]:
    g0, g, I = F2(m); rows.append(dict(family='F2', size_log2=m, speedup=g0 / g, shannon_I=float('nan'), renyi_I=I))
for r in rows:
    print(f"{r['family']:3s} log2size={r['size_log2']:5d} speedup={r['speedup']:.4g} shannonI={r['shannon_I']:.4g} renyiI={r['renyi_I']:.4g}")

# ---- Part 2: interlaced guessing
worst = -1e9; worst_ratio = 0
for t in range(3000):
    M, Zn = rng.integers(2, 12), rng.integers(1, 6)
    P = rng.dirichlet(np.full(M * Zn, rng.choice([0.2, 1.0, 5.0]))).reshape(M, Zn)
    p = P.sum(1); order = np.argsort(-p); G0 = np.empty(M); G0[order] = np.arange(1, M + 1)
    lhs = cond_g(P); rhs = float((p * np.ceil(G0 / Zn)).sum())
    worst = max(worst, rhs - lhs); worst_ratio = max(worst_ratio, opt_g(p) / lhs / Zn)
print('Part 2: max of E[ceil(G0/|Z|)] - E[G*(S|Z)] (must be <= 0):', worst, '; max speedup/|Z| (must be <= 1):', worst_ratio)
for b in [1, 2, 4]:
    for mblk in [1, 10, 1000]:
        Zn = 2 ** b; print(f'tightness b={b} block={mblk}: speedup {(mblk * Zn + 1) / (mblk + 1):.4f} of ceiling {Zn}')
if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
