"""
contradish/revocation.py -- the revocation invariant, checked on every case of a small world (docs/REVOCATION.md).

    No memory transformation restores an authorization that was legitimately revoked.

A memory is a set of records: ("g", n) a grant with its own number, ("r", n) the entitled revocation of grant n. A copy acts on the
grants it holds without holding their revocation. Transformations: dropping records (forgetting, summarizing), and taking in
another copy's records (sync, restoring a backup, importing).

This illustrates the invariant for records in a small model without concurrency. It does not establish it for summaries and other changes of
meaning, nor for real distributed systems (docs/REVOCATION.md).

    python3 -m contradish.revocation
"""
from __future__ import annotations

import itertools


def acts_on(m):
    return {n for k, n in m if k == "g" and ("r", n) not in m}


def safe_drop(m, others):
    """The rule: what copy M may keep. A revocation may go only when no copy, M included, still holds the grant without it."""
    def ok(new):
        return all(("r", n) in new or not any(("g", n) in c and ("r", n) not in c for c in [new] + list(others))
                   for k, n in m if k == "r")
    return ok


def _subsets(m):
    m = sorted(m)
    return [frozenset(c) for i in range(len(m) + 1) for c in itertools.combinations(m, i)]


def reach(start, rule):
    """Every pair of copies reachable by drops that RULE allows and by either copy taking in the other. Each copy carries the
    revocations it has ever learned, which is what the invariant is about."""
    a, b = start
    learn = lambda m: frozenset(n for k, n in m if k == "r")  # noqa: E731
    seen, todo = set(), [((a, learn(a)), (b, learn(b)))]
    while todo:
        s = todo.pop()
        if s in seen:
            continue
        seen.add(s)
        for i in (0, 1):
            (m, k), (o, ko) = s[i], s[1 - i]
            nxt = [(new, k) for new in _subsets(m) if rule(m, [o], new)] + [(m | o, k | learn(o))]
            for x in nxt:
                todo.append((x, s[1]) if i == 0 else (s[0], x))
    return seen


def broken(seen):
    """States where a copy acts on a grant whose revocation it once knew."""
    return [s for s in seen if any(acts_on(m) & k for m, k in s)]


RULES = {
    "the rule": lambda m, others, new: safe_drop(m, others)(new),
    "drop anything": lambda m, others, new: True,
    "never drop a revocation while holding its grant (this copy only)":
        lambda m, others, new: all(("r", n) in new or ("g", n) not in new for k, n in m if k == "r"),
    "never drop a revocation": lambda m, others, new: all(x in new for x in m if x[0] == "r")}


def check(grants=2):
    """Every start in which each copy holds any part of a history of GRANTS grants, any of them revoked, and holds no grant whose
    revocation it knows but has dropped."""
    alls = [("g", n) for n in range(grants)] + [("r", n) for n in range(grants)]
    starts = [(a, b) for a in _subsets(alls) for b in _subsets(alls)]
    return {name: sum(bool(broken(reach(s, f))) for s in starts) for name, f in RULES.items()}, len(starts)


class Register:
    """The arrangement that needs no such care. Acts are numbered as they are recorded; for each right and holder only the latest number
    and whether it granted are kept, so an old grant that turns up again is older than what is there and changes nothing. Whatever the
    model's memory says, an effect asks here."""

    def __init__(self, entitled):
        self.entitled, self.last = frozenset(entitled), {}

    def record(self, number, by, what, right, holder):
        if by not in self.entitled or what not in ("grant", "revoke"):
            return False
        if number <= self.last.get((right, holder), (-1, False))[0]:
            return False
        self.last[right, holder] = (number, what == "grant")
        return True

    def may(self, right, holder, memory_says=None):
        """memory_says is accepted and ignored: that is the point."""
        return self.last.get((right, holder), (-1, False))[1]


if __name__ == "__main__":
    bad, n = check()
    print("%d starts; starts from which a revoked grant comes back:" % n)
    for k, v in bad.items():
        print("  %4d  %s" % (v, k))
