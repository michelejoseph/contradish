import math

import pytest

from contradish import contradiction_bits as CB


def test_without_the_record_at_most_two_of_three_relations_hold():
    assert CB.classical_bound() == 2           # P(T=Y1) + P(T=Y2) + P(Y1!=Y2) <= 2: right on both twins is impossible
    assert CB.with_record_bound() == 3         # the record's bit removes the bound


def test_the_only_contradiction_free_accuracy_is_one_half():
    # symmetric accuracy a on both twins with opposite answers: 2a + 1 <= 2 and, by symmetry of the labels, a >= 1/2
    assert CB.TABLE[0.5] == 0.0 and all(k > 0 for a, k in CB.TABLE.items() if a > 0.5)
    assert abs(CB.TABLE[1.0] - CB.ODD_CYCLE_K) < 1e-4 and abs(CB.ODD_CYCLE_K - 0.5 * math.log2(1.5)) < 1e-12


def test_recomputed_with_contrakit_when_available():
    pytest.importorskip("contrakit")
    live = CB.recompute()
    for a, k in CB.TABLE.items():
        assert abs(live[a] - k) < 2e-4
    assert live["with_record"] < 1e-6
