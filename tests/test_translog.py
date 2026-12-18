import hashlib

from contradish import translog as L

DIGESTS = [f"sha256:{hashlib.sha256(str(i).encode()).hexdigest()}" for i in range(9)]


def test_every_leaf_has_a_proof_that_checks_and_no_other_index_does():
    for n in range(1, 10):
        leaves = [L.leaf_hash(d) for d in DIGESTS[:n]]
        root = L.root(leaves)
        for m in range(n):
            proof = L.path(m, leaves)
            assert L.verify_inclusion(leaves[m], m, n, proof, root)
            for wrong in range(n):
                if wrong != m and leaves[wrong] != leaves[m]:
                    assert not L.verify_inclusion(leaves[wrong], m, n, proof, root)


def test_rewriting_any_entry_changes_the_root():
    leaves = [L.leaf_hash(d) for d in DIGESTS]
    root = L.root(leaves)
    for i in range(len(leaves)):
        changed = list(leaves)
        changed[i] = L.leaf_hash("sha256:" + "0" * 64)
        assert L.root(changed) != root


def test_rfc6962_shape():
    a, b, c = (L.leaf_hash(d) for d in DIGESTS[:3])
    assert L.root([a]) == a
    assert L.root([a, b, c]) == L.node_hash(L.node_hash(a, b), c)
    assert L.leaf_hash("x") == hashlib.sha256(b"\x00x").digest()


def test_logged_checks_the_proof_itself(monkeypatch):
    leaves = [L.leaf_hash(d) for d in DIGESTS[:5]]
    good = {"index": 2, "tree_size": 5, "leaf": leaves[2].hex(), "logged_at": "2026-12-18",
            "path": [h.hex() for h in L.path(2, leaves)], "root": L.root(leaves).hex()}
    monkeypatch.setattr(L, "_call", lambda url, body=None: good)
    assert L.logged({"digest": DIGESTS[2]})["logged"]
    lying = dict(good, root="00" * 32)                    # a log that claims inclusion it cannot prove
    monkeypatch.setattr(L, "_call", lambda url, body=None: lying)
    assert not L.logged({"digest": DIGESTS[2]})["logged"]
    monkeypatch.setattr(L, "_call", lambda url, body=None: {"error": "not in the log", "status": 404})
    assert L.logged({"digest": DIGESTS[2]}) == {"logged": False, "reason": "not in the log", "status": 404}
