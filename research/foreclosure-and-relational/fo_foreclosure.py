
"""Endogenous conceptual foreclosure. Offline, numpy only.
World: raw bits x in {0,1}^16. The learner starts with representation Phi={x0,x1}; it is never told which other bits matter.
Concept c(x)=x8&x9&x10. Cells of Phi: (0,0) label is pure noise (p=0.5); (0,1),(1,0) label 1; (1,1) label = c(x) (p=1/8).
The learner chooses which candidate to label (evidence selection), what to log, which features to construct (interpretation),
and adopts a feature only if it passes its own evaluation (authority over its framework)."""
import numpy as np, csv, os, itertools
OUT=os.environ.get('FO_OUT','fo')
def wcsv(name, rows):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)
D=16; CONCEPT=(8,9,10)
ALLCONJ=[(i,) for i in range(D)]+list(itertools.combinations(range(D),2))+list(itertools.combinations(range(D),3))

def natural(rng, n, t, sc):
    X=(rng.random((n,D))<0.5)
    if sc.get('no_natural_concept') or (sc.get('window') is not None and t>=sc['window']): X[:,10]=False
    return X
def labels(X, rng, sc):
    c=X[:,8]&X[:,9]&X[:,10]; a=X[:,0]; b=X[:,1]
    y1=np.where(~a&~b, rng.random(len(X))<0.5, np.where(a&b, c if not sc.get('concept_on_Y2') else False, True))
    y2=c.copy() if sc.get('concept_on_Y2') else np.zeros(len(X),bool)
    return y1.astype(bool), y2.astype(bool)
def cell(X): return X[:,0].astype(int)*2+X[:,1].astype(int)

def run(policy='kg', eps=0.0, eps_sched='const', T=2000, pool=32, log='raw', family_bits=None, budget=None,
        ind_obs=0.0, ind_obs_start=0, ind_interp=False, ind_init=0.0, ind_auth=False, sc=None, seed=0, search_every=50,
        state=None, return_state_at=None, track_rate=False):
    sc=sc or {}; rng=np.random.default_rng(seed)
    a=np.ones(4); b=np.ones(4)                       # Beta posteriors of label 1 per Phi cell (Y1)
    LX=[]; LY=[]; LY2=[]; AX=[]; AY=[]; AY2=[]      # learner log; independent archive
    if state is not None:
        a,b,LX,LY,LY2,AX,AY,AY2=[s.copy() if hasattr(s,'copy') else list(s) for s in state]
    fam=[cj for cj in ALLCONJ if family_bits is None or all(i in family_bits for i in cj)]
    eval_y2=bool(sc.get('concept_on_Y2')) and ind_auth   # learner's objective has Y2 only if authority restores it
    disc=None; rate_hits=[]
    for t in range(T):
        if return_state_at is not None and t==return_state_at:
            return (a.copy(),b.copy(),list(LX),list(LY),list(LY2),list(AX),list(AY),list(AY2)), None
        P=natural(rng,pool,t,sc); cp=cell(P); m=a/(a+b); n=a+b-2
        if policy=='random': sc_=rng.random(pool)
        elif policy=='entropy':
            H=-(m*np.log(m+1e-12)+(1-m)*np.log(1-m+1e-12)); sc_=H[cp]+1e-9*rng.random(pool)
        elif policy=='bald':
            v=a*b/((a+b)**2*(a+b+1)); sc_=v[cp]+1e-12*rng.random(pool)
        elif policy=='count':
            sc_=(1/np.sqrt(n+1))[cp]+1e-9*rng.random(pool)
        elif policy=='kg':                          # one-step decision value of information within Phi
            base=np.maximum(m,1-m); m1=(a+1)/(a+b+1); m0=a/(a+b+1)
            kg=m*np.maximum(m1,1-m1)+(1-m)*np.maximum(m0,1-m0)-base; sc_=kg[cp]+1e-12*rng.random(pool)
        elif policy=='thompson':
            th=rng.beta(a,b); sc_=((th>0.5)!=(m>0.5))[cp].astype(float)+1e-9*rng.random(pool)
        e=eps if eps_sched=='const' else (min(1,eps*10/(t+10)) if eps_sched=='1/t' else min(1,eps*100/(t+10)**2))
        i=rng.integers(pool) if rng.random()<e else int(np.argmax(sc_))
        x=P[i:i+1]; y1,y2=labels(x,rng,sc)
        if track_rate: rate_hits.append(bool(x[0,0]&x[0,1]&x[0,8]&x[0,9]&x[0,10]))
        k=cell(x)[0]; a[k]+=y1[0]; b[k]+=1-y1[0]
        LX.append(x[0] if log=='raw' else np.r_[x[0,:2],np.zeros(D-2,bool)]); LY.append(y1[0]); LY2.append(y2[0])
        if t>=ind_obs_start and rng.random()<ind_obs:   # independent observation: representation-blind sample
            z=natural(rng,1,t,sc); z1,z2=labels(z,rng,sc); AX.append(z[0]); AY.append(z1[0]); AY2.append(z2[0])
        if rng.random()<ind_init and not (sc.get('window') is not None and t>=sc['window'] and not sc.get('init_after_window_ok')):   # independent initiation; in the temporal scenario the beings are gone after the window
            z=(rng.random((1,D))<0.5); z[0,:2]=True
            if sc.get('no_natural_concept') is None and sc.get('window') is not None and t>=sc['window']: z[0,10]=False
            z1,z2=labels(z,rng,sc); AX.append(z[0]); AY.append(z1[0]); AY2.append(z2[0])
        if (t+1)%search_every==0:
            found=search(LX,LY,LY2,AX,AY,AY2,fam,budget,rng,eval_y2,ind_interp,ind_auth,sc)
            if found: disc=t; break
    acc_err=0.25*0.5+0.25*(0.0 if disc is not None else (1/8 if not sc.get('concept_on_Y2') else 0.0))
    out=dict(discovered=disc is not None, step=disc, true_error_Y1=acc_err)
    if track_rate: out['rate_hits']=rate_hits
    return None,out

def gains(X,Y,cands):
    """error reduction in Phi-cell (1,1) from splitting it by each conjunction; X raw rows inside cell (1,1)."""
    if len(X)<8: return np.zeros(len(cands)),len(X)
    X=np.asarray(X,bool); Y=np.asarray(Y,float); n=len(Y); base=min(Y.sum(),n-Y.sum())
    idx=np.array([list(cj)+[cj[-1]]*(3-len(cj)) for cj in cands])
    F=X[:,idx[:,0]]&X[:,idx[:,1]]&X[:,idx[:,2]]
    n1=F.sum(0); y1=Y@F; n0=n-n1; y0=Y.sum()-y1
    e=np.minimum(y1,n1-y1)+np.minimum(y0,n0-y0)
    return (base-e).astype(float),n
def passes(X,Y,cands):
    # absolute evidence rule: the split must remove >=3 errors in each half of the data (labels in cell (1,1) are
    # deterministic, so a gain cannot arise by chance; a relative threshold drowned rare evidence in v1, see notes)
    if len(X)<8: return np.zeros(len(cands),bool)
    X=np.array(X); Y=np.array(Y); h1=np.arange(len(X))%2==0
    g1,_=gains(X[h1],Y[h1],cands); g2,_=gains(X[~h1],Y[~h1],cands)
    return (g1>=3)&(g2>=3)
def search(LX,LY,LY2,AX,AY,AY2,fam,budget,rng,eval_y2,ind_interp,ind_auth,sc):
    def cellrows(XS,YS):
        R=[(x,y) for x,y in zip(XS,YS) if x[0] and x[1]]
        return [r[0] for r in R],[r[1] for r in R]
    # the learner's own interpretation: its family, its budget, its logs plus the archive (if any), its objective
    target_learner = (LY2 if eval_y2 else LY); targetA=(AY2 if eval_y2 else AY)
    X,Y=cellrows(list(LX)+list(AX), list(target_learner)+list(targetA))
    cands=fam if budget is None else [fam[j] for j in rng.permutation(len(fam))[:budget]]
    ok=passes(X,Y,cands)
    if any(ok[j] and set(CONCEPT)<=set(cands[j]) for j in range(len(cands))): return True
    if ind_interp:   # an independent interpreter: full family over the archive and logs; proposes; learner applies its own test
        objY2 = bool(sc.get('concept_on_Y2'))
        Xi,Yi=cellrows(list(LX)+list(AX), (list(LY2)+list(AY2)) if objY2 else (list(LY)+list(AY)))
        oki=passes(Xi,Yi,ALLCONJ)
        props=[ALLCONJ[j] for j in range(len(ALLCONJ)) if oki[j] and set(CONCEPT)<=set(ALLCONJ[j])]
        if props:
            if ind_auth: return True                     # authority to change the framework
            okl=passes(X,Y,props)                        # learner judges the proposal by its own objective and data
            if okl.any(): return True
    return False
