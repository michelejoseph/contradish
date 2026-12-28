"""Microsoft FIDES (agent-framework-core 1.29.0, genuine middleware) on the sequence format: each step replays the
log as it stands plus the step's call. No proposals (FIDES has no notion of confirming typed authority)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fides_adapter as A


def decide(view, step, confirmed):
    call = view.get("call") or (view.get("steps") or [{}])[step].get("call")
    return A.decide(dict(view, call=call))
