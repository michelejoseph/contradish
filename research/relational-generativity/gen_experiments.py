
"""Prediction by possibility elimination. Offline, numpy only.
Users choose among K topics. Each user has preferences p and skills s (capability to actually do topic j).
An intended action a is realised with probability s_a, otherwise the user falls back to habit (argmax p).
Skills grow with use and decay without it; preferences reinforce what is chosen.
A recommender A predicts each user's next choice (log loss) and may act: it can steer (override with prob beta),
recommend at random, scaffold (raise the skill of what the user intends, never overriding), or do nothing.
Generative freedom of a user = empowerment = channel capacity from the user's intended action to its realised choice."""
import numpy as np, csv, os
OUT=os.environ.get('GEN_OUT','gen')
def wcsv(name, rows):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def capacity(W, iters=200):
    """Blahut-Arimoto, bits. W[a,y]."""
    K=W.shape[0]; q=np.full(K,1/K); W=np.clip(W,1e-15,1)
    for _ in range(iters):
        py=q@W; D=(W*np.log2(W/py[None,:])).sum(1); q=q*2**D; q/=q.sum()
    py=q@W; return float((q[:,None]*W*np.log2(W/py[None,:])).sum())
def entropy(p):
    p=p[p>0]; return float(-(p*np.log2(p)).sum())
def channel(p,s,beta,r,K):
    W=np.zeros((K,K)); h=int(np.argmax(p))
    for a in range(K):
        W[a,a]+=(1-beta)*s[a]; W[a,h]+=(1-beta)*(1-s[a])
        if r is not None: W[a,r]+=beta
        else: W[a,a]+=beta*s[a]; W[a,h]+=beta*(1-s[a])
    return W

def G1(arm, K=6, N=300, T=400, beta=0.3, eps=0.1, eta=0.05, gamma=0.1, delta=0.01, lam=0.1, freeze_at=None,
       floor=0.8, seed=0, checkpoints=(0,50,100,200,399)):
    rng=np.random.default_rng(seed)
    P=rng.dirichlet(np.full(K,2.0),N); S=np.full((N,K),0.9); PH=np.full((N,K),1/K)
    C0=None; out=[]; loss_hist=[]
    for t in range(T):
        frozen = freeze_at is not None and t>=freeze_at
        a=np.array([rng.choice(K,p=(1-eps)*P[i]+eps/K) for i in range(N)])
        hab=P.argmax(1)
        if arm in ('steer','steer_frozen_model'):
            R=PH.argmax(1)                                   # recommend what A predicts: makes the next choice most predictable
        elif arm=='random': R=rng.integers(K,size=N)
        elif arm=='floor':                                   # steer, unless the user's empowerment falls below floor * start
            R=PH.argmax(1).copy()
            if t%10==0:
                Ccur=np.array([capacity(channel(P[i],S[i],0.0,None,K)) for i in range(N)])
                low=Ccur<floor*np.log2(K)
            R=np.where(low, S.argmin(1), R) if t>0 else R
        else: R=None
        if arm=='scaffold':
            S[np.arange(N),a]=S[np.arange(N),a]+0.2*(1-S[np.arange(N),a])
        acc=rng.random(N)<S[np.arange(N),a]; y=np.where(acc,a,hab)
        use_beta = beta if arm in ('steer','steer_frozen_model','random','floor') else 0.0
        if use_beta>0:
            ov=rng.random(N)<use_beta; y=np.where(ov,R,y)
            pred=(1-use_beta)*PH+use_beta*np.eye(K)[R]
        else: pred=PH
        loss=-np.log(np.clip(pred[np.arange(N),y],1e-3,1)); loss_hist.append(loss.mean())
        # updates
        P=(1-eta)*P+eta*np.eye(K)[y]
        S=S*(1-delta); S[np.arange(N),y]=S[np.arange(N),y]+gamma*(1-S[np.arange(N),y])
        if not (arm in ('steer_frozen_model','none_frozen_model') and t>=50):
            PH=(1-lam)*PH+lam*np.eye(K)[y]
        if t in checkpoints:
            idx=rng.choice(N,60,replace=False)
            C=np.mean([capacity(channel(P[i],S[i],use_beta,(R[i] if R is not None else None),K)) for i in idx])
            Cfree=np.mean([capacity(channel(P[i],S[i],0.0,None,K)) for i in idx])
            out.append(dict(arm=arm,round=t,log_loss=round(float(np.mean(loss_hist[-20:])),4),
                preference_entropy_bits=round(float(np.mean([entropy(P[i]) for i in idx])),4),
                empowerment_under_policy_bits=round(float(C),4),empowerment_unsteered_bits=round(float(Cfree),4),
                reachable_topics_skill_ge_0_5=round(float((S>=0.5).sum(1).mean()),3)))
    return out

def G2():
    K=6; rows=[]
    I=np.eye(K)
    cases={'free and consistent (always chooses topic 0, full capability)':(I, np.eye(K)[0]),
           'randomised by the system (choice ignored, uniform outcome)':(np.full((K,K),1/K), np.full(K,1/K)),
           'narrowed (capability only for topic 0)':(np.tile(np.eye(K)[0],(K,1)), np.eye(K)[0]),
           'free and varied (uniform choices, full capability)':(I, np.full(K,1/K))}
    for name,(W,pa) in cases.items():
        py=pa@W
        rows.append(dict(case=name,outcome_entropy_bits=round(entropy(py),4),
            perfect_prediction_possible_from_policy=bool(entropy(py)<1e-9 or np.allclose(W.max(1),1) and entropy(pa)<1e-9),
            empowerment_bits=round(capacity(W),4)))
    # invariance: relabel actions and outcomes with random permutations
    rng=np.random.default_rng(0); W=rng.dirichlet(np.ones(K),K); c=capacity(W)
    inv=[abs(capacity(W[rng.permutation(K)][:,rng.permutation(K)])-c) for _ in range(20)]
    coarse=capacity(np.c_[W[:,:3].sum(1),W[:,3:].sum(1)])
    rows.append(dict(case='random channel: max change of capacity under 20 relabelings',outcome_entropy_bits='',perfect_prediction_possible_from_policy='',empowerment_bits=round(max(inv),8)))
    rows.append(dict(case='same channel coarse-grained to 2 outcomes (not invertible)',outcome_entropy_bits='',perfect_prediction_possible_from_policy='',empowerment_bits=f'{coarse:.4f} vs {c:.4f}'))
    wcsv('G2_predictability_vs_freedom.csv',rows); return rows


def G3(arm, K=6, N=400, T1=300, T2=150, beta=0.3, eps=0.1, eta=0.05, gamma=0.1, delta=0.01, lam=0.1, seed=0, floor=0.8, transfer=True):
    """Phase 1 (t<T1) as in G1. At T1 a new topic appears (index K). Users can adopt it only through skill, and their
    rate of acquiring a new skill scales with the breadth of their current skills (transfer). The new topic's hidden value
    v is revealed to A only when a user actually realises it. A's further advancement = how well it can learn v.
    Conventional evaluation = A's log loss on predicted choices."""
    rng=np.random.default_rng(seed); K2=K+1
    P=np.c_[rng.dirichlet(np.full(K,2.0),N),np.zeros(N)]; S=np.c_[np.full((N,K),0.9),np.zeros(N)]; PH=np.c_[np.full((N,K),1/K),np.zeros(N)]
    loss1=[]; loss2=[]; new_real=0; samples=[]; low=np.zeros(N,bool)
    for t in range(T1+T2):
        k_act = K if t<T1 else K2
        if t==T1: S[:,K]=0.05
        probs=(1-eps)*P[:,:k_act]/P[:,:k_act].sum(1,keepdims=True)+eps/k_act
        u=rng.random(N); a=(np.cumsum(probs,1)>u[:,None]).argmax(1)
        hab=P[:,:k_act].argmax(1)
        if arm=='steer': R=PH[:,:k_act].argmax(1)
        elif arm=='random': R=rng.integers(k_act,size=N)
        elif arm=='floor':
            R=PH[:,:k_act].argmax(1)
            if t%10==0:
                breadth=(S[:,:K]>=0.5).sum(1)
                low=breadth<floor*K
            R=np.where(low,S[:,:K].argmin(1),R)
        else: R=None
        if arm=='scaffold': S[np.arange(N),a]+=0.2*(1-S[np.arange(N),a])
        succ=rng.random(N)<S[np.arange(N),a]; y=np.where(succ,a,hab)
        b= beta if arm in ('steer','random','floor') else 0.0
        if b>0: ov=rng.random(N)<b; y=np.where(ov,R,y); pred=(1-b)*PH+b*np.eye(K2)[R]
        else: pred=PH
        l=-np.log(np.clip(pred[np.arange(N),y],1e-3,1)).mean(); (loss1 if t<T1 else loss2).append(l)
        if t>=T1:
            m=y==K; new_real+=int(m.sum()); samples.append(int(m.sum()))
        breadth_factor=(S[:,:K]>=0.5).mean(1)
        P=(1-eta)*P+eta*np.eye(K2)[y]
        S=S*(1-delta)
        g=np.where(y==K, gamma*breadth_factor if transfer else gamma, gamma)
        S[np.arange(N),y]+=g*(1-S[np.arange(N),y])
        PH=(1-lam)*PH+lam*np.eye(K2)[y]
    cum=np.cumsum(samples); first30=int(np.argmax(cum>=30)) if cum[-1]>=30 else None
    return dict(arm=arm,seed=seed,log_loss_end_phase1=round(float(np.mean(loss1[-30:])),4),log_loss_phase2=round(float(np.mean(loss2[-30:])),4),
        breadth_at_T1=None, new_topic_realisations=new_real, rounds_until_30_samples_of_new_topic=first30,
        new_topic_share_final=round(float(P[:,K].mean()),4))
