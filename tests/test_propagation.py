import math
import random
import subprocess
import sys
from pathlib import Path

from contradish import propagation as PG

ROOT = Path(__file__).resolve().parents[1]


def test_formal_propagation_checks_pass():
    p = subprocess.run([sys.executable, str(ROOT / "formal" / "propagation.py")], capture_output=True, text=True,
                       timeout=300)
    assert p.returncode == 0, p.stdout + p.stderr
    assert p.stdout.count("CHECKED") == 5


def _synthetic(b, n=3000, seed=1):
    rng = random.Random(seed)
    its = []
    for i in range(n):
        ds = [rng.uniform(0.6, 0.9), rng.uniform(0.0, 0.6), rng.uniform(0.0, 0.6)]
        st = [True]
        for d in ds:
            if st[-1]:
                st.append(rng.random() > 1 / (1 + math.exp(-(-3 + b * d))))
            else:
                st.append(rng.random() < 0.1)
        its.append({"model": ["haiku", "sonnet", "opus"][i % 3], "variant": "plain", "kind": "x", "states": st,
                    "d": ds})
    return its


def test_fit_recovers_rewrite_dependence():
    par = PG.fit(_synthetic(3.0), True)
    assert 2.0 < par["b"] < 4.0 and abs(par["rho"] - 0.1) < 0.05
    assert abs(PG.fit(_synthetic(0.0), True)["b"]) < 0.8


def test_replicate_runs_on_synthetic_cells():
    r = PG.replicate(_synthetic(3.0))
    assert r["mae_rewrite_law"] is not None and r["loss_rate_high_rewrite"] > r["loss_rate_low_rewrite"]
