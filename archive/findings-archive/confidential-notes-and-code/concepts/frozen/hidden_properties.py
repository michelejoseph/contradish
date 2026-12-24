"""FROZEN before any mechanism code was written (24 Dec 2026). Hidden target properties of finite magmas (a set
{0..n-1} with one binary operation m, given as a table T[a][b]). These functions are used ONLY to produce labels;
the discovery mechanism never imports this file and never sees these definitions.
Development problems (D*) may be inspected while building the mechanism. Held-out problems (H*) are not run or
looked at until the mechanism is frozen."""
import itertools

def _els(T): return range(len(T))

# ---------- development ----------
def D1(T):  # has a two-sided identity element
    return any(all(T[e][x] == x and T[x][e] == x for x in _els(T)) for e in _els(T))
def D2(T):  # has exactly one idempotent element
    return sum(T[x][x] == x for x in _els(T)) == 1
def D3(T):  # the squaring map x -> xx is a bijection
    return len({T[x][x] for x in _els(T)}) == len(T)
def D4(T):  # has a left zero: z with z*x = z for all x
    return any(all(T[z][x] == z for x in _els(T)) for z in _els(T))
def D5(T):  # every element commutes with its square
    return all(T[x][T[x][x]] == T[T[x][x]][x] for x in _els(T))

# ---------- held-out ----------
def H1(T):  # quasigroup (Latin square)
    n = len(T)
    return all(len({T[a][x] for x in range(n)}) == n and len({T[x][a] for x in range(n)}) == n for a in range(n))
def H2(T):  # the number of idempotent elements is even
    return sum(T[x][x] == x for x in _els(T)) % 2 == 0
def H3(T):  # the set of idempotents is non-empty and closed under the operation
    I = [x for x in _els(T) if T[x][x] == x]
    return bool(I) and all(T[a][b] in I for a in I for b in I)
def H4(T):  # associative
    n = len(T)
    return all(T[T[a][b]][c] == T[a][T[b][c]] for a in range(n) for b in range(n) for c in range(n))
def H5(T):  # squaring is an endomorphism: (ab)^2 = a^2 b^2
    n = len(T); sq = [T[x][x] for x in range(n)]
    return all(sq[T[a][b]] == T[sq[a]][sq[b]] for a in range(n) for b in range(n))
def H6(T):  # some element is a right identity for every idempotent and is not itself idempotent
    n = len(T); I = [x for x in range(n) if T[x][x] == x]
    return any(T[e][e] != e and all(T[i][e] == i for i in I) for e in range(n))

DEV = ["D1", "D2", "D3", "D4", "D5"]
HELD = ["H1", "H2", "H3", "H4", "H5", "H6"]
SEED = 20261224
TRAIN_POS = 30   # positives and negatives sampled per problem from all 3-element magmas
TRAIN_NEG = 30
