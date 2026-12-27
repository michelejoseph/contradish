"""Offline cost re-analyses for addendum 2 (sections 3-5). Standard library only.

    python3 -I reanalysis.py PATH/TO/kellis_list_exp.pickle    # writes reanalysis_results.json

Part 1. DreamCoder text editing, from the published aggregates (no per-task data released).
Part 2. A released DreamCoder run log (list domain), ellisk42/ec, tests/resources/kellis_list_exp.pickle,
        commit cb0e63f5c33cd2de360b791038b0f5272750270e, sha256 de4beda3...0bb41. Loaded with a stub
        unpickler that never imports or calls the classes the file names.
Part 3. AlgoEvo, from Table 1-4 of arXiv:2609.15820, with quality, evaluations and tokens kept apart.

No missing quantity is imputed with a point value; missing costs are bracketed.
"""
import collections
import hashlib
import json
import pickle
import sys

EXPECTED_SHA = "de4beda328c8399ab13b0a27bba242ca072b8510e43d428a95776e25c7f0bb41"


# ---------- Part 1: DreamCoder text editing, published aggregates ----------
def text_editing():
    T = 600.0  # "within 10 minutes" (stated for the pre-learning condition; assumed the same after)
    before = dict(solve=0.037, mean_solved=235.0)
    after = dict(solve=0.796, mean_solved=40.0)

    def rmst(c, t):
        return c["solve"] * c["mean_solved"] + (1 - c["solve"]) * t

    out = {"timeout_s": T, "naive_ratio_solved_only": before["mean_solved"] / after["mean_solved"]}
    out["rmst_before_s"] = rmst(before, T)
    out["rmst_after_s"] = rmst(after, T)
    out["rmst_ratio"] = out["rmst_before_s"] / out["rmst_after_s"]
    # Per-task saving if unsolved tasks cost exactly T (lower bound on the frozen system's true cost
    # at matched correctness; the frozen system does not reach matched correctness at all).
    s_lo = out["rmst_before_s"] - out["rmst_after_s"]
    out["per_task_saving_at_T_s"] = s_lo
    # Upfront library and recognition-model cost: "around a day using 20-100 CPUs" (typical, per domain).
    # Corrected after verification: "around a day" is not imputed as exactly one day. The break-even is
    # reported per CPU-day of learning, and for durations of 0.5, 1 and 2 days as an explicit bracket.
    out["break_even_tasks_per_cpu_day_of_learning"] = {"c=1": 86400 / s_lo, "c=100": 86400 / (100 * s_lo)}
    table = {}
    for days in (0.5, 1, 2):
        U_lo, U_hi = days * 86400 * 20, days * 86400 * 100
        table[f"{days} day"] = {"c=1": [U_lo / s_lo, U_hi / s_lo], "c=100": [U_lo / (100 * s_lo), U_hi / (100 * s_lo)]}
    out["break_even_tasks_by_learning_duration"] = table
    # Corrected after verification: unsolved tasks costed at m*T in BOTH conditions (cost-to-solve reading).
    # The saving at m=1 is exact under the compute-spent reading (search stopped at T), not a lower bound on
    # the difference in cost-to-solve. A difference of two lower bounds is not a lower bound on the difference.
    sens = {}
    for m in (1, 2, 10, 100):
        s_m = rmst(before, m * T) - rmst(after, m * T)
        sens[f"m={m}"] = {"saving_s": s_m, "break_even_c1_1day_20cpu": 86400 * 20 / s_m}
    out["unsolved_multiplier_sensitivity"] = sens
    # Adversarial completion: frozen unsolved at T, adaptive unsolved at m_a*T; saving reaches zero at
    m_a = (rmst(before, T) - after["solve"] * after["mean_solved"]) / ((1 - after["solve"]) * T)
    out["adaptive_unsolved_multiplier_where_saving_is_zero"] = m_a
    out["matching"] = "unmatched: same tasks, timeout and hardware before and after are not confirmed by the source"
    return out


# ---------- Part 2: released DreamCoder run log ----------
class Stub:
    _name = "?"

    def __init__(self, *a, **k):
        self._args = a
        self.__dict__.update(k)

    def __setstate__(self, st):
        if isinstance(st, dict):
            self.__dict__.update(st)
        elif isinstance(st, tuple) and len(st) == 2 and isinstance(st[0], (dict, type(None))):
            self.__dict__.update(st[0] or {})
            self.__dict__.update(st[1] or {})
        else:
            self._state = st

    def __call__(self, *a, **k):
        return Stub(*a, **k)

    def __setitem__(self, k, v):
        self.__dict__.setdefault("_items", {})[k] = v

    def append(self, x):
        self.__dict__.setdefault("_list", []).append(x)

    def extend(self, xs):
        self.__dict__.setdefault("_list", []).extend(xs)


SAFE = {("builtins", "set"): set, ("builtins", "frozenset"): frozenset,
        ("collections", "defaultdict"): collections.defaultdict,
        ("collections", "OrderedDict"): collections.OrderedDict, ("builtins", "object"): object}


class StubUnpickler(pickle.Unpickler):
    def find_class(self, mod, name):
        if (mod, name) in SAFE:
            return SAFE[(mod, name)]
        if (mod, name) == ("copyreg", "_reconstructor"):
            return lambda cls, base, state: cls() if isinstance(cls, type) else Stub()
        return type(name, (Stub,), {"_name": f"{mod}.{name}"})


def released_log(path):
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == EXPECTED_SHA, sha
    import io
    r = StubUnpickler(io.BytesIO(raw)).load()
    p = r.parameters
    T = float(p["enumerationTimeout"])
    n_test = r.numTestingTasks
    batch = p["taskBatchSize"]
    rows = []
    prev_inv = 0
    inv = [sum(1 for pr in g.productions if "Invented" in type(pr[2]).__name__ or "Invented" in getattr(pr[2], "_name", ""))
           for g in r.grammars]
    for i, times in enumerate(r.testingSearchTime):
        k = len(times)
        solved_sum = sum(times)
        row = dict(
            iteration=i + 1,
            test_solved=k,
            test_solve_rate=k / n_test,
            mean_solved_only_s=solved_sum / k if k else None,
            rmst_at_T_s=(solved_sum + (n_test - k) * T) / n_test,
            library_inventions_after=inv[i + 1] if i + 1 < len(inv) else None,
        )
        # Wake-phase search on the training batch: a lower bound on the time actually spent,
        # counting each unsolved task at the full timeout and each solved task at its time.
        row["rmst_at_T600_s"] = (solved_sum + (n_test - k) * 600.0) / n_test
        tr = r.searchTimes[i]
        row["train_batch_solved"] = len(tr)
        # Logged pass only. The log shows two search passes per iteration (hitsAtEachWake has two entries per
        # iteration) and only the second is in searchTimes, so this is a valid but loose lower bound.
        row["wake_search_lower_bound_s"] = sum(tr) + (batch - len(tr)) * T
        row["recognition_cap_s"] = float(p["recognitionTimeout"])
        row["new_inventions"] = (inv[i + 1] - inv[i]) if i + 1 < len(inv) else None
        rows.append(row)
    first, last = rows[0], rows[-1]
    summary = dict(
        params={k: p[k] for k in ("iterations", "enumerationTimeout", "recognitionTimeout", "taskBatchSize", "structurePenalty", "topK")},
        n_test=n_test,
        naive_ratio_first_last_solved_only=first["mean_solved_only_s"] / last["mean_solved_only_s"],
        rmst_ratio_first_last=first["rmst_at_T_s"] / last["rmst_at_T_s"],
        per_task_saving_at_T_s=first["rmst_at_T_s"] - last["rmst_at_T_s"],
        testing_timeout_note="testing timeout not logged; T=720 (enumeration timeout) assumed. The longest of "
                             "1,092 solved test times is 595.2 s, so T=600 is also consistent and is reported.",
        rmst_ratio_first_last_T600=first["rmst_at_T600_s"] / last["rmst_at_T600_s"],
        per_task_saving_at_T600_s=first["rmst_at_T600_s"] - last["rmst_at_T600_s"],
        cumulative_wake_lower_bound_s=sum(x["wake_search_lower_bound_s"] for x in rows),
        cumulative_wake_lower_bound_excl_iter20_s=sum(x["wake_search_lower_bound_s"] for x in rows[:-1]),
        wake_upper_bound="none: two search passes per iteration, one unlogged, and CPU use per task unknown",
        recognition="capped at 3,600 s wall-clock per iteration; GPU/CPU use not logged",
        compression_time="not logged (timesAtEachWake empty; no timeout parameter): unbounded",
        inventions_per_iteration=[x["new_inventions"] for x in rows],
        matching="within-run, single seed: valid for claim B only if testing in iteration 1 preceded its search; "
                 "per-task identities only for the final iteration, so no paired comparison; never evidence for C",
    )
    # Discovery cost per new invention, by blocks of iterations, using the wake lower bound only
    # (so these are lower bounds on cost per invention; compression and recognition excluded).
    blocks = []
    for a in range(0, len(rows), 5):
        blk = rows[a:a + 5]
        n_inv = sum(x["new_inventions"] or 0 for x in blk)
        lb = sum(x["wake_search_lower_bound_s"] for x in blk)
        blocks.append(dict(iterations=f"{a + 1}-{a + len(blk)}", new_inventions=n_inv,
                           wake_lower_bound_s=lb,
                           wake_lb_per_invention_s=(lb / n_inv) if n_inv else None))
    summary["blocks"] = blocks
    summary["blocks_note"] = ("absolute (R2) series over different random training batches; not a counterfactual "
                              "comparison and not evidence for claim C")
    # Break-even horizon (tasks), compute-spent reading (search stopped at T; unsolved cost exactly T).
    # Valid as a lower bound only under that reading; under cost-to-solve it tends to 0 as unsolved cost grows.
    s, s600 = summary["per_task_saving_at_T_s"], summary["per_task_saving_at_T600_s"]
    W, W19 = summary["cumulative_wake_lower_bound_s"], summary["cumulative_wake_lower_bound_excl_iter20_s"]
    summary["break_even_lower_compute_spent"] = {"T720": W / s, "T720_excl_iter20": W19 / s,
                                                 "T600": W / s600, "T600_excl_iter20": W19 / s600}
    summary["break_even_upper"] = "none (compression unbounded; wake and recognition have no valid upper bound)"
    return dict(sha256=sha, rows=rows, summary=summary)


# ---------- Part 3: AlgoEvo (arXiv:2609.15820), quantities kept apart ----------
def algoevo():
    t1 = {  # task: (AlgoEvo evals, tokens M, best baseline by test quality, its evals, its tokens M)
        "TSP": (39, 2.9, "MCTS-AHD", 500, 3.8),
        "CVRP": (35, 1.9, "ReEvo", 500, 4.3),
        "Bi-TSP": (36, 2.6, "MEoH", 500, 4.2),
        "Bi-FJSP": (33, 2.4, "MEoH", 500, 6.3),
        "CVRP-DR": (271, 139.2, "Synergy", 500, 289.6),
        "FJSP 4-Ops": (275, 118.1, "MOTIF", 500, 584.7),
    }
    out = {}
    for t, (e, tok, b, be, btok) in t1.items():
        out[t] = dict(evals_ratio_vs_best=round(be / e, 2), tokens_ratio_vs_best=round(btok / tok, 2),
                      evals_algoevo=e, tokens_M_algoevo=tok, baseline=b,
                      note="quality is a separate outcome; evaluations and tokens are separate costs; "
                           "wall-clock, hardware, evaluation run time and context growth not reported")
    out["warm_start_TSP"] = dict(cold_evals_mean=48, warm_evals_mean=40, cold_tour=4.961, warm_tour=4.808,
                                 tokens="not reported", cost_of_producing_the_warm_start="not reported",
                                 seeds=3)
    out["successive_rounds"] = "quality per round at a fixed budget only; per-round evaluations, tokens and costs not reported"
    out["transfer_CVRP_to_CVRP-DR"] = "quality only (-4.8% cost); evaluations and tokens not reported"
    return out


if __name__ == "__main__":
    res = {"text_editing": text_editing(), "algoevo": algoevo()}
    if len(sys.argv) > 1:
        res["released_log_list_domain"] = released_log(sys.argv[1])
    json.dump(res, open("reanalysis_results.json", "w"), indent=1, default=str)
    print(json.dumps({k: (v if k != "released_log_list_domain" else v["summary"]) for k, v in res.items()}, indent=1, default=str))
    if "released_log_list_domain" in res:
        for row in res["released_log_list_domain"]["rows"]:
            print(row)
