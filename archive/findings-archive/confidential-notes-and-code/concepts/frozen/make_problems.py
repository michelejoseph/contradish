"""Generate labels for all 2- and 3-element magmas and a fixed sample of 4-element magmas, plus training samples.
Run once; outputs are hashed and frozen."""
import itertools, json, random, hashlib, sys
sys.path.insert(0, ".")
import hidden_properties as H
rng = random.Random(H.SEED)
def all_magmas(n):
    for flat in itertools.product(range(n), repeat=n * n):
        yield tuple(tuple(flat[i * n:(i + 1) * n]) for i in range(n))
U2 = list(all_magmas(2)); U3 = list(all_magmas(3))
U4 = [tuple(tuple(rng.randrange(4) for _ in range(4)) for _ in range(4)) for _ in range(3000)]
out = {}
for name in H.DEV + H.HELD:
    f = getattr(H, name)
    lab3 = [bool(f(T)) for T in U3]
    pos = [i for i, v in enumerate(lab3) if v]; neg = [i for i, v in enumerate(lab3) if not v]
    tr = dict(pos=rng.sample(pos, min(H.TRAIN_POS, len(pos))), neg=rng.sample(neg, min(H.TRAIN_NEG, len(neg))))
    out[name] = dict(train=tr, labels2=[bool(f(T)) for T in U2], labels3=lab3, labels4=[bool(f(T)) for T in U4],
                     n_pos3=len(pos))
json.dump(dict(U4=U4, problems=out), open("problems.json", "w"))
h = hashlib.sha256(open("problems.json", "rb").read()).hexdigest()
h2 = hashlib.sha256(open("hidden_properties.py", "rb").read()).hexdigest()
open("FROZEN_SHA256.txt", "w").write(f"problems.json {h}\nhidden_properties.py {h2}\n")
print({k: v["n_pos3"] for k, v in out.items()}); print(h[:16], h2[:16])
