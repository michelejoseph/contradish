
import time, itertools, random, collections
import pandas as pd, numpy as np
def make(M,m,kw):
    if kw.get('deliberate'): return Deliberate(M,m)
    kw=dict(kw); comp=kw.pop('complete','none'); A=GeoAgent(M,m,**kw); A.complete=comp; return A
def run_inst(name,M,m,T,seed,policies,seq=None,ckpts=20):
    rng=random.Random(seed); seq=seq or [rng.randrange(M.n) for _ in range(T)]
    acq_o,trace=omniscient_fifo(M,m,seq); rows=[]; T=len(seq)
    marks=set(int(T*(i+1)/ckpts) for i in range(ckpts))
    for pname,kw in policies:
        A=make(M,m,kw); mism=0
        for t,(e,tr) in enumerate(zip(seq,trace),1):
            h=A.request(e,tr); mism+=(h!=tr)
            if t in marks:
                c=A.c; rows.append(dict(instance=name,m=m,seed=seed,policy=pname,t=t,acq=c['acq'],calls=A.O.calls,
                    successes=c['success'],failures=c['failure'],region_tests=c['region_tests'],
                    cert_composed=c['cert_composed'],cert_direct=c['cert_direct']+c['cert_rules'],cert_excl_plain=c['cert_excl_plain'],
                    cert_excl_lifted=c['cert_excl_lifted'],cert_complete=c['cert_complete_global']+c['cert_complete_region'],
                    errors=c['errors'],refuted_at=A.refuted_at,dimR=len(A.Rb),circuits=len(A.circ),exclusions=len(A.nog),
                    ops=c['ops'],bits=A.storage(),omniscient_acq=sum(1 for x in trace[:t] if not x),decision_mismatches=mism))
    return rows
