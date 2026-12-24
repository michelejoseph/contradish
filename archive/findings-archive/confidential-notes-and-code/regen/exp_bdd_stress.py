import json, time, signal
import regen as R, exp_scale as E
class TO(Exception): pass
def handler(s,f): raise TO()
signal.signal(signal.SIGALRM, handler)
rows=[]
for fam in ("random","hub","cyclic","layered"):
    for n in (50,100,200,400):
        for fanin,b in ((3,8),(6,20)):
            inst=R.random_instance(n, 3, family=fam, fanin=fanin, n_rules=4*n, budget=b, wmax=4)
            t0=time.perf_counter(); signal.alarm(60)
            try:
                bdd,good,names=E.build_bdd(inst); ok=True; nodes=len(bdd)
            except TO:
                ok=False; nodes=None
            signal.alarm(0)
            bt=time.perf_counter()-t0
            t0=time.perf_counter(); R.good_time(inst,set(range(n))); kt=time.perf_counter()-t0
            rows.append(dict(family=fam,n=n,fanin=fanin,budget=b,bdd_ok=ok,bdd_s=round(bt,3),bdd_nodes=nodes,knuth_ms=round(kt*1000,3)))
            print(rows[-1], flush=True)
json.dump(rows,open("exp_bdd_stress.json","w"),indent=1)
