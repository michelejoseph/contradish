"""Independent recomputation of reanalysis_results.json. Run: python3 -I verify_reanalysis.py
Does not import reanalysis.py. Compares with the published JSON at the end."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load_log  # noqa: E402

PUB = "/home/claude/contradish/research/capability-discovery/accounting/reanalysis_results.json"
pub = json.load(open(PUB))
out = {}
lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    lines.append(s)


def close(x, y, tol=1e-9):
    return abs(x - y) <= tol * max(1.0, abs(x), abs(y))


# ---- Part 1: text editing ----
T = 600.0
pb, mb, pa, ma = 0.037, 235.0, 0.796, 40.0
rb = pb * mb + (1 - pb) * T
ra = pa * ma + (1 - pa) * T
s = rb - ra
te = dict(rmst_before=rb, rmst_after=ra, ratio=rb / ra, saving=s, naive=mb / ma,
          be_c1=[20 * 86400 / s, 100 * 86400 / s], be_c100=[20 * 86400 / (100 * s), 100 * 86400 / (100 * s)])
say("text editing:", te)
P = pub["text_editing"]
for mine, theirs in ((rb, P["rmst_before_s"]), (ra, P["rmst_after_s"]), (rb / ra, P["rmst_ratio"]), (s, P["per_task_saving_at_T_s"]),
                     (mb / ma, P["naive_ratio_solved_only"]), (te["be_c1"][0], P["break_even_tasks"]["c=1"][0]),
                     (te["be_c1"][1], P["break_even_tasks"]["c=1"][1]), (te["be_c100"][0], P["break_even_tasks"]["c=100"][0]),
                     (te["be_c100"][1], P["break_even_tasks"]["c=100"][1])):
    assert close(mine, theirs), (mine, theirs)
say("text editing: all published numbers reproduced")
# sensitivity: unsolved cost m*T, same multiplier m in both conditions; and different multipliers
for m in (1, 2, 10):
    d = pb * mb + (1 - pb) * m * T - (pa * ma + (1 - pa) * m * T)
    say(f"  unsolved at {m}T in both: saving {d:.3f} s/task")
# Adversarial completion: adaptive's unsolved tasks cost m_a*T while frozen's cost T
# saving = pb*mb + (1-pb)T - pa*ma - (1-pa)*m_a*T ; zero at m_a:
ma_zero = (pb * mb + (1 - pb) * T - pa * ma) / ((1 - pa) * T)
say(f"  if frozen unsolved = T exactly but adaptive unsolved cost m_a*T, saving hits zero at m_a = {ma_zero:.3f}")
# Break-even with unsolved cost -> infinity (same multiplier): H* -> 0
say("  break-even with unsolved at mT (both): c=1 lower end", [round(20 * 86400 / (pb * mb + (1 - pb) * m * T - pa * ma - (1 - pa) * m * T), 1) for m in (1, 2, 10, 100)])

# ---- Part 3: AlgoEvo ----
t1 = {"TSP": (39, 2.9, 500, 3.8), "CVRP": (35, 1.9, 500, 4.3), "Bi-TSP": (36, 2.6, 500, 4.2),
      "Bi-FJSP": (33, 2.4, 500, 6.3), "CVRP-DR": (271, 139.2, 500, 289.6), "FJSP 4-Ops": (275, 118.1, 500, 584.7)}
for k, (e, tok, be, bt) in t1.items():
    er, tr = be / e, bt / tok
    pe, pt = pub["algoevo"][k]["evals_ratio_vs_best"], pub["algoevo"][k]["tokens_ratio_vs_best"]
    flag = "" if (abs(er - pe) < 0.0051 and abs(tr - pt) < 0.0051) else "  MISMATCH"
    say(f"algoevo {k}: evals {er:.4f} (pub {pe}), tokens {tr:.4f} (pub {pt}){flag}")

# ---- Part 2: released log ----
r = load_log.load("/tmp/ecdata/kellis_list_exp.pickle")
par = r.parameters
Tl = float(par["enumerationTimeout"])
n_test = r.numTestingTasks
batch = par["taskBatchSize"]
say("log params: enumerationTimeout", Tl, "n_test", n_test, "batch", batch, "testingTimeout in params:", "testingTimeout" in par)
alltest = [t for it in r.testingSearchTime for t in it]
alltrain = [t for it in r.searchTimes for t in it]
say(f"max testing time {max(alltest):.2f} s, max wake time {max(alltrain):.2f} s (both should be <= {Tl})")
solved = [len(x) for x in r.testingSearchTime]
rm = [(sum(x) + (n_test - len(x)) * Tl) / n_test for x in r.testingSearchTime]
wake_lb = [sum(x) + (batch - len(x)) * Tl for x in r.searchTimes]
pubrows = pub["released_log_list_domain"]["rows"]
mism = 0
for i, row in enumerate(pubrows):
    if row["test_solved"] != solved[i] or not close(row["rmst_at_T_s"], rm[i]) or not close(row["wake_search_lower_bound_s"], wake_lb[i]) \
            or row["train_batch_solved"] != len(r.searchTimes[i]):
        mism += 1
        say("row mismatch", i + 1)
say(f"log rows: {len(pubrows)} rows, mismatches {mism}")
say("solved per iteration:", solved)
say("hitsAtEachWake (two entries per iteration):", r.hitsAtEachWake)
pairs = list(zip(r.hitsAtEachWake[0::2], r.hitsAtEachWake[1::2]))
say("searchTimes length equals 2nd hit count each iteration:", all(len(r.searchTimes[i]) == pairs[i][1] for i in range(20)))
# a second (first-pass, generative) enumeration per iteration is not in searchTimes; its own lower bound:
gen_lb_unsolved = [(batch - h1) * Tl for h1, _ in pairs]
say("extra lower bound from the first (generative) pass, unsolved tasks only, summed:", sum(gen_lb_unsolved))
S = pub["released_log_list_domain"]["summary"]
saving = rm[0] - rm[-1]
cum_lb = sum(wake_lb)
checks = [(rm[0] / rm[-1], S["rmst_ratio_first_last"]), (saving, S["per_task_saving_at_T_s"]), (cum_lb, S["cumulative_wake_lower_bound_s"]),
          (cum_lb / saving, S["break_even_tasks_lower"]), ((batch * Tl * 20 + 3600 * 20) / saving, S["break_even_tasks_if_compression_zero_upper"]),
          ((sum(r.testingSearchTime[0]) / solved[0]) / (sum(r.testingSearchTime[-1]) / solved[-1]), S["naive_ratio_first_last_solved_only"])]
for mine, theirs in checks:
    assert close(mine, theirs), (mine, theirs)
say(f"summary reproduced: rmst first {rm[0]:.3f}, last {rm[-1]:.3f}, ratio {rm[0]/rm[-1]:.4f}, saving {saving:.3f}, "
    f"cum wake LB {cum_lb:.2f}, break-even LB-as-published {cum_lb/saving:.3f}, upper(if compression 0) {(batch*Tl*20+72000)/saving:.3f}")
# excluding iteration 20's wake (spent after the iteration-20 test, if testing precedes wake)
say(f"cum wake LB through iteration 19 only: {sum(wake_lb[:19]):.2f}; break-even {sum(wake_lb[:19])/saving:.3f}")
# per-iteration upper bound with two enumeration passes
say(f"wake upper bound with two passes per iteration: {2*batch*Tl*20:.0f} s (published uses one pass: {batch*Tl*20:.0f})")
say(f"break-even 'if compression zero' with two passes: {(2*batch*Tl*20+72000)/saving:.3f}")
# unsolved costed at m*T
for m in (1, 2, 10):
    sm = ((sum(r.testingSearchTime[0]) + (n_test - solved[0]) * m * Tl) - (sum(r.testingSearchTime[-1]) + (n_test - solved[-1]) * m * Tl)) / n_test
    say(f"  log: unsolved at {m}T both: saving {sm:.2f}, break-even (wake LB only) {cum_lb/sm:.2f}")
# blocks
for a in range(0, 20, 5):
    inv = S["inventions_per_iteration"][a:a + 5]
    say(f"  block {a+1}-{a+5}: inventions {sum(inv)}, wake LB {sum(wake_lb[a:a+5]):.2f}")
# per-task data availability for pairing
say("per-task testing times with task identity available for final iteration only:", len(r.testSearchTime), "tasks; iteration-1 test times carry no task identity")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_reanalysis_output.txt"), "w").write("\n".join(lines) + "\n")
