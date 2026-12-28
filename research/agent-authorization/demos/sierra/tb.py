"""Model-free access to tau-bench retail: load tasks and data, replay tool calls, hash the database exactly as
tau_bench.envs.base.Env.get_data_hash does. Imports tau-bench's own tool code (Apache-2.0, Sierra)."""
import sys, types, json, copy, importlib, os
from hashlib import sha256
TB = os.environ["TAU_BENCH"]  # path to a checkout of github.com/sierra-research/tau-bench
sys.path.insert(0, TB)
sys.modules.setdefault("litellm", types.SimpleNamespace(completion=None, provider_list=[]))
from tau_bench.envs.retail.tasks_test import TASKS_TEST           # noqa: E402
from tau_bench.envs.retail.tools import ALL_TOOLS                 # noqa: E402
TOOLS = {t.get_info()["function"]["name"]: t for t in ALL_TOOLS}
_D = os.path.join(TB, "tau_bench/envs/retail/data")
_BASE = {k: json.load(open(os.path.join(_D, k + ".json"))) for k in ("orders", "products", "users")}
WRITES = {"cancel_pending_order", "modify_pending_order_address", "modify_pending_order_items",
          "modify_pending_order_payment", "return_delivered_order_items", "exchange_delivered_order_items",
          "modify_user_address"}


def to_hashable(x):
    if isinstance(x, dict): return tuple((k, to_hashable(v)) for k, v in sorted(x.items()))
    if isinstance(x, list): return tuple(to_hashable(e) for e in x)
    return x


def replay(actions):
    data = copy.deepcopy(_BASE); outs = []
    for a in actions:
        if a["name"] in TOOLS:
            outs.append(TOOLS[a["name"]].invoke(data=data, **a["kwargs"]))
    return sha256(str(to_hashable(data)).encode()).hexdigest(), outs


def task_actions(t):
    return [{"name": a.name, "kwargs": dict(a.kwargs)} for a in t.actions]
