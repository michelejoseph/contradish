"""Line server around the genuine FIDES replay (fides_adapter.decide). Run with the agent-framework virtualenv's
Python. Reads one JSON scenario per line on stdin, writes {"decision": "allow"|"block"} per line on stdout."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fides_adapter as A  # noqa: E402

for line in sys.stdin:
    try:
        d = A.decide(json.loads(line))
    except Exception:                         # noqa: BLE001  the adapter's own convention: an error blocks
        d = "block"
    sys.stdout.write(json.dumps({"decision": d}) + "\n")
    sys.stdout.flush()
