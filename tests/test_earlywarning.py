import os
import subprocess
import sys
import tempfile
from pathlib import Path

from contradish import earlywarning as E

ROOT = Path(__file__).resolve().parents[1]


def test_formal_early_warning_checks_pass():
    p = subprocess.run([sys.executable, str(ROOT / "formal" / "early_warning.py")], capture_output=True, text=True,
                       timeout=300)
    assert p.returncode == 0, p.stdout + p.stderr
    assert p.stdout.count("CHECKED") == 4


def test_from_dump_and_csv_roundtrip():
    xml = """<?xml version="1.0" encoding="utf-8"?>
<posts>
  <row Id="1" PostTypeId="1" CreationDate="2023-01-03T10:00:00.000" AnswerCount="1" />
  <row Id="2" PostTypeId="2" CreationDate="2023-01-04T10:00:00.000" OwnerUserId="7" />
  <row Id="3" PostTypeId="1" CreationDate="2023-01-05T10:00:00.000" AnswerCount="0" />
  <row Id="4" PostTypeId="2" CreationDate="2023-01-10T10:00:00.000" OwnerUserId="7" />
</posts>"""
    d = tempfile.mkdtemp()
    px = os.path.join(d, "Posts.xml")
    open(px, "w").write(xml)
    rows = E.from_dump(px)
    assert rows[0] == {"week": "2023-01-02", "questions": 2, "answers": 1, "unanswered": 1, "answerers": 1}
    assert rows[1]["week"] == "2023-01-09" and rows[1]["answers"] == 1
    out = os.path.join(d, "w.csv")
    E.write_csv(rows, out)
    assert E.read_csv(out) == rows


def test_stand_ins_separate_tipping_from_stable():
    tip = E.site_measures(E.simulate_site("tipping-0", "tipping", 1))
    calm = E.site_measures(E.simulate_site("none-0", "none", 1))
    assert tip["collapsed"] and not calm["collapsed"]
    assert tip["slowing"] > calm["slowing"] + 2
    assert tip["hysteresis"] < calm["hysteresis"] - 0.02
    assert tip["stock_rising"] and calm["stock_rising"]
