"""Recency-greedy (LRU-basis): a nested online algorithm for hierarchical closure caching in any matroid.

State: a recency list of elements (most recent first). Layer i holds W_i = cl(first k_i elements chosen greedily,
in recency order, that are independent). On each request x, move x to the front of the list (insert it if new).
The greedy independent sequence is the same for all ranks, so W_1 <= W_2 <= ... at all times.
Claim (RECENCY in DEFECT.md): each layer is k_i-competitive against its own single-layer optimum, in every matroid.
"""


def greedy_prefix(rank, lst, kmax):
    chosen = []
    for e in lst:
        if rank(chosen + [e]) > len(chosen):
            chosen.append(e)
            if len(chosen) == kmax:
                break
    return chosen


class RecencyGreedy:
    def __init__(self, rank, closure, ks, init_list):
        self.rank, self.cl, self.ks = rank, closure, ks
        self.lst = list(init_list)
        self.W = self.flats()
        self.cost = [0] * len(ks)

    def flats(self):
        g = greedy_prefix(self.rank, self.lst, max(self.ks))
        return [self.cl(g[:k]) for k in self.ks]

    def request(self, x):
        self.lst = [x] + [e for e in self.lst if e != x]
        new = self.flats()
        for i, k in enumerate(self.ks):
            self.cost[i] += k - self.rank(sorted(self.W[i] & new[i]))   # replacement cost
        for i in range(len(self.ks) - 1):
            assert new[i] <= new[i + 1], 'not nested'
        assert x in new[0]
        self.W = new


class FIFOBasis:
    """FIFO-basis at one rank k: on a miss, insert x and evict the oldest basis element (PROOFS.md Theorem A)."""
    def __init__(self, rank, closure, k, init_basis):
        self.rank, self.cl, self.k = rank, closure, k
        self.B = list(init_basis)        # oldest first
        self.W = closure(self.B); self.cost = 0

    def request(self, x):
        if x in self.W:
            return
        # evict the oldest element whose removal keeps the rest plus x independent
        for i in range(len(self.B)):
            cand = self.B[:i] + self.B[i + 1:] + [x]
            if self.rank(cand) == self.k:
                self.B = cand; break
        new = self.cl(self.B)
        self.cost += self.k - self.rank(sorted(self.W & new)); self.W = new
