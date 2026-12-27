"""Does menu B's advantage survive a different distribution of future targets?

Uses the two block menus of the contributed note's Construction 2 (same definitions as original/blocks.py).
For each s, exact mean minimum query count (syndrome weight) under two target distributions:
  uniform over all nonzero targets (the note's assumption), and
  uniform over the nonzero vectors of menu A's (s+1)-dimensional block W.
Standard library only. Prints a table; exits non-zero if the reversal does not hold for s >= 2.
"""
import sys
from fractions import Fraction


def weights(S, n):
    N = 1 << n
    seen = {0: 0}
    front = {0}
    d = 0
    while len(seen) < N:
        d += 1
        front = {a ^ b for a in front for b in S} - set(seen)
        if not front:
            raise ValueError("menu does not span")
        for f in front:
            seen[f] = d
    return seen


def menus(s):
    q = 1 << s
    w = 2 * q
    W = set(range(1, w))
    removed = set(sorted(x for x in W if x.bit_count() > 1)[:s])
    A = (W - removed) | {w << i for i in range(s - 1)}
    B = set(range(1, q)) | {x * q for x in range(1, q)}
    assert len(A) == len(B) == 2 * (q - 1)
    return A, B, W


def mean(dist, targets):
    return Fraction(sum(dist[g] for g in targets), len(targets))


def main():
    ok = True
    print("s  targets_in_W:mean_A  mean_B   all_nonzero:mean_A  mean_B")
    for s in range(2, 8):
        A, B, W = menus(s)
        n = 2 * s
        dA, dB = weights(A, n), weights(B, n)
        inW = sorted(W)
        allg = range(1, 1 << n)
        mAW, mBW, mAall, mBall = mean(dA, inW), mean(dB, inW), mean(dA, allg), mean(dB, allg)
        ok &= mAW < mBW and mAall > mBall
        print(s, f"{float(mAW):.4f}", f"{float(mBW):.4f}", f"{float(mAall):.4f}", f"{float(mBall):.4f}")
    print("reversal holds for every s:", ok)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
