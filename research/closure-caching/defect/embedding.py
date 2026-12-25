"""U(3,5) + coloop embedded in the modular matroid PG(2,4) + coloop (the five points of a conic).

Requests come from the six elements of M = U(3,5) + p. In the modular extension N the caches may hold any subspace,
including ones spanned partly by vectors that are not elements of M ("derived" vectors).
Costs kept separate: acquisition (replacement = acquisition in N), derivation (number of basis vectors of a new
flat that must be derived, given what the move keeps).
"""
import itertools

EXP = [1, 2, 3]; LOG = {1: 0, 2: 1, 3: 2}


def mul(a, b):
    return 0 if a == 0 or b == 0 else EXP[(LOG[a] + LOG[b]) % 3]


INV = {1: 1, 2: 3, 3: 2}


def gf4rank(vs):
    rows = [list(v) for v in vs]; r = 0; n = 3
    for c in range(n):
        piv = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        inv = INV[rows[r][c]]; rows[r] = [mul(x, inv) for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                f = rows[i][c]; rows[i] = [a ^ mul(f, b) for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


PTS = [v for v in itertools.product(range(4), repeat=3) if any(v) and next(x for x in v if x) == 1]   # 21 points
SQ = {0: 0, 1: 1, 2: 3, 3: 2}
CONIC = [(1, t, SQ[t]) for t in range(4)] + [(0, 0, 1)]
CONIC_IDX = [PTS.index(v) for v in CONIC]
COLOOP = 21                     # element id of the coloop in N
N_ELEMS = 22


def rank_N(S):
    return gf4rank([PTS[e] for e in S if e < 21]) + (COLOOP in S)


def to_N(m_elem):
    """M element ids: 0..4 conic points, 5 the coloop"""
    return COLOOP if m_elem == 5 else CONIC_IDX[m_elem]


M_IN_N = frozenset(to_N(e) for e in range(6))


def rank_M(S):
    return min(3, len([e for e in S if e < 5])) + (5 in S)


def derivations(LN, clN, A, B):
    """Derived (non-M) basis vectors a move A -> B needs in N:
    the kept part A ^ B must be represented (its basis vectors not carried by elements of M are derived), and so must
    the new part of B beyond A ^ B and the elements of M inside B."""
    keep = A & B
    kept_derived = LN.rk[keep] - LN.rk[clN(keep & M_IN_N)]
    new_derived = LN.rk[B] - LN.rk[clN(keep | (B & M_IN_N))]
    return kept_derived + new_derived
