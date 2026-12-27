
"""Value of structural knowledge for closure caching (confidential). Knowledge state = a subspace R of the true
relation space Z (linear dependencies over GF(2) among the ground elements); the agent's matroid K_R represents
element i by e_i modulo R, so K_R is sound (the truth is a quotient of it) and K_Z is the truth."""
import numpy as np, itertools, random
from scipy.optimize import linprog
def relation_space(cols,n):
    Z=[]
    for z in range(1<<n):
        acc=0
        for i in bits(z): acc^=cols[i]
        if acc==0: Z.append(z)
    return Z
def span(vs):
    S={0}
    for v in vs:
        if v not in S: S|={s^v for s in S}
    return frozenset(S)
def reduce_basis(vs):
    basis=[]
    for v in vs:
        for b in basis: v=min(v,v^b)
        if v: basis.append(v)
    return basis
class KR(Mat):
    def __init__(s,n,R):
        super().__init__(n); s.Rb=reduce_basis(sorted(R)); s.d=len(s.Rb)
    def _rank(s,m): return gf2_rank(s.Rb+[1<<i for i in bits(m)])-s.d
def flats_upto(K,m):
    n=K.n; out=set()
    for k in range(m+1):
        for c in itertools.combinations(range(n),k):
            S=sum(1<<i for i in c)
            if K.rank(S)!=k: continue
            cl=S
            for x in range(n):
                if not S>>x&1 and K.rank(S|1<<x)==k: cl|=1<<x
            out.add(cl)
    return sorted(out,key=lambda F:(K.rank(F),F))
def opt_dp(K,m,seqs):
    Fl=flats_upto(K,m); F=len(Fl); rf=np.array([K.rank(x) for x in Fl],float)
    C=np.array([[rf[j]-K.rank(Fl[i]&Fl[j]) for j in range(F)] for i in range(F)])
    cont=np.array([[Fl[j]>>e&1 for j in range(F)] for e in range(K.n)],bool)
    N,L=seqs.shape; dp=np.full((N,F),np.inf); dp[:,Fl.index(min(Fl,key=lambda x:(K.rank(x),x)))]=0
    for t in range(L):
        cand=(dp[:,:,None]+C[None,:,:]).min(axis=1)
        cand[~cont[seqs[:,t]]]=np.inf; dp=cand
    return dp.min(axis=1)
def fifo_online(K,m,seqs):
    out=[]
    for seq in seqs:
        Lst=[]; cost=0
        for e in seq:
            mL=sum(1<<x for x in Lst)
            if K.rank(mL|1<<e)==K.rank(mL): continue
            cost+=1; Lst.append(e)
            if len(Lst)>m: Lst.pop(0)
        out.append(cost)
    return np.array(out,float)
def level_game(K,flats,U=0):
    """max over distributions x on E\\U of min over rank-m flats F containing U of x(E\\F) (LP)."""
    E=[e for e in range(K.n) if not U>>e&1]; Fs=[F for F in flats if F&U==U]
    if not E or not Fs: return 0.0
    k=len(E); c=np.zeros(k+1); c[-1]=-1
    A=[[-(0 if F>>e&1 else 1) for e in E]+[1] for F in Fs]
    res=linprog(c,A_ub=A,b_ub=np.zeros(len(Fs)),A_eq=[[1]*k+[0]],b_eq=[1],bounds=[(0,None)]*k+[(None,None)],method='highs')
    return -res.fun
def state_metrics(K,m,seqs):
    Fl=flats_upto(K,m); top=[F for F in Fl if K.rank(F)==m]
    opt=opt_dp(K,m,seqs); on=fifo_online(K,m,seqs); L=seqs.shape[1]
    pts=sorted({F for F in Fl if K.rank(F)==1})
    dyn=max(level_game(K,top,U) for U in pts) if m==2 else np.nan
    return dict(rank=K.r,opt_per_request=opt.mean()/L,online_per_request=on.mean()/L,empirical_ratio=on.mean()/opt.mean(),
                capacity_max=max(pc(F) for F in top),capacity_mean=float(np.mean([pc(F) for F in top])),
                level_game_top=level_game(K,top,0),packing_ratio_m2=1+dyn), opt, on
