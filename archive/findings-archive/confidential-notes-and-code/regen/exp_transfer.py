"""Apply the mechanism to models built before it existed, and compare with what was chosen by hand."""
import json, sys
import regen as R
# 1. The exhaustive model of future_correctability/model.py, encoded as regeneration rules (what challengers can do
#    there, and nothing else). Its hand-built generative gate protects H R E K X N.
names = ["H", "R", "E", "I", "J", "A", "K", "N", "X", "T", "J2"]
ix = {x: i for i, x in enumerate(names)}
rules = [
    ({"N"}, "I", 1, "ind"),                 # organise an independent challenger
    ({"N"}, "J", 2, "ind"),                 # found an independent corrector
    ({"N"}, "A", 2, "ind"),                 # ... with independent appointment
    ({"A", "J"}, "T", 1, "ind"),            # independent appointer renews the term
    ({"N", "X"}, "J2", 2, "ind"),           # found a corrector for the new kind, on evidence X
    (set(), "T", 1, "int"),                 # the authority can reappoint (not independent)
    (set(), "J2", 1, "int"),                # the authority can create the new corrector (not independent)
]
inst = R.Instance(len(names), [({ix[p] for p in P}, ix[c], w, o) for P, c, w, o in rules],
                  fragile={ix["J"], ix["T"]}, budget=4, names=names)
S = set(range(len(names)))
auto = [names[c] for c in R.must_preserve(inst, S)]
print("model 1, protected automatically:", auto, "| by hand: ['H','R','E','K','N','X']")
res = {"model1": {"automatic": auto, "by_hand": ["H", "R", "E", "K", "N", "X"]}}
# sensitivity: with a slower founding process the same rules give a different answer
for b in (1, 2, 3, 4, 6):
    inst.b = b
    res["model1"][f"budget_{b}"] = [names[c] for c in R.must_preserve(inst, S)] if R.good_time(inst, S) else "unrecoverable even with everything held"
    print(f"  budget {b}:", res["model1"][f"budget_{b}"])
json.dump(res, open("exp_transfer.json", "w"), indent=1)
