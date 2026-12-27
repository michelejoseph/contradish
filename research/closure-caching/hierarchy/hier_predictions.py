"""Nested follow-the-prediction (FTP) for hierarchical closure caching, checked against exact optima.

FTP: compute the nested schedule of the stack rule (stack_greedy.py) on the predicted sequence. At each step move to
the scheduled chain; if the actual request is not in its bottom layer, apply one nested one-dimension repair (one step
of the rule with an arbitrary order). Claim (PREDICTIONS_HIER in GRADED_REDUNDANCY.md / STACK_THEOREM addendum):
layer-i cost of FTP <= OPT_i(actual) + 4 * eta, where eta is the number of mispredicted positions.
"""
import random, sys, csv, os
import stack_greedy as sg


def greedy_states(L, ks, init, seq):
    W = list(init); states = []
    for t, x in enumerate(seq):
        X = L.closure(1 << x); U = [L.join(w, X) for w in W]
        F = [X]
        for y in seq[t + 1:]:
            nxt = L.join(F[-1], L.closure(1 << y))
            if nxt != F[-1]:
                F.append(nxt)
        if F[-1] != L.full:
            F.append(L.full)
        B = sg.adapted_basis(L, U, F, X)
        ent = {e: min(j for j, f in enumerate(F) if (f >> e) & 1) for e in B}
        order = sorted(B, key=lambda e: (ent[e], e))
        W = [L.closure(X | sum(1 << e for e in [e for e in order if (U[i] >> e) & 1][:k - 1])) for i, k in enumerate(ks)]
        states.append(list(W))
    return states


def repair(L, ks, W, x):
    """One nested step of the rule for request x with an arbitrary (index) order: cost a_i <= 1 per layer."""
    X = L.closure(1 << x); U = [L.join(w, X) for w in W]
    F = [X, L.full] if X != L.full else [X]
    B = sg.adapted_basis(L, U, F, X)
    order = sorted(B)
    return [L.closure(X | sum(1 << e for e in [e for e in order if (U[i] >> e) & 1][:k - 1])) for i, k in enumerate(ks)]


def d(L, k, A, B):
    return k - L.rk[A & B]


def ftp(L, ks, init, pred, actual):
    sched = greedy_states(L, ks, init, pred)
    cur = list(init); per = [0] * len(ks)
    for t, x in enumerate(actual):
        tgt = sched[t]
        for i, k in enumerate(ks):
            per[i] += d(L, k, cur[i], tgt[i])
        cur = list(tgt)
        if not (cur[0] >> x) & 1:
            new = repair(L, ks, cur, x)
            for i, k in enumerate(ks):
                per[i] += d(L, k, cur[i], new[i])
            cur = new
        for i in range(len(ks) - 1):
            assert cur[i] & ~cur[i + 1] == 0
        assert (cur[0] >> x) & 1
    return per


def single_opt(L, k, init, seq):
    """exact single-layer optimum at rank k from flat `init` (replacement cost, multi-step moves closed)"""
    import numpy as np
    ids = [i for i, m in enumerate(L.masks) if L.rk[m] == k]
    D = sg.dist_matrix(L, ids, 'meet'); pos = {L.masks[g]: a for a, g in enumerate(ids)}
    V = np.full(len(ids), np.inf); V[pos[init]] = 0
    for x in seq:
        V = (V[:, None] + D).min(0)
        V[~np.array([(L.masks[i] >> x) & 1 for i in ids], bool)] = np.inf
    return V.min()
