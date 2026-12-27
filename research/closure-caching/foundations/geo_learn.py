
"""Self-taught geometry for closure caching (confidential, 2026-12-24).
A reasoner caches at most m independent elements (FIFO over its own geometry) and must decide, for each request e,
whether e is determined by the cache. It is given no dependencies. Its geometry is built only from the outcomes of
its own checks (one oracle question "is e in cl(L)?" per uncertified case):
  success -> a circuit inside L+e is extracted and added to its geometry;
  failure -> e is acquired (cost 1) and the exclusion (L, e) is stored.
Priors decide how outcomes compose:
  'memo'   : exact (L, e) answers only;
  'rules'  : sound for every matroid: circuits compose by chaining (cl is idempotent); exclusions apply to subsets;
  'linear' : binary prior: found circuits are GF(2) relations and compose by span;
  lift=True: an exclusion (F, e) also certifies e not in cl(S) for every S inside the current closure of F."""
import random, collections
class GeoAgent:
    def __init__(s, M, m, prior, lift=True, nogoods=True, verify=True, spot=0.0, rng=None):
        s.M=M; s.n=M.n; s.m=m; s.O=Oracle(M); s.memo={}; s.prior=prior; s.lift=lift; s.nogoods=nogoods; s.verify=verify
        s.spot=spot; s.rng=rng or random.Random(0); s.Rb=[]; s.circ=[]; s.nog=[]; s.exact={}; s.ver=0; s.clcache={}
        s.L=[]; s.c=collections.Counter(); s.refuted_at=None; s.t=0
    def r(s,m):
        v=s.memo.get(m)
        if v is None: v=s.O.rank(m); s.memo[m]=v
        return v
    def truth_in(s,L,e): return s.r(L|1<<e)==s.r(L)
    def chain(s,S):
        D=S; ch=True
        while ch:
            ch=False
            for C in s.circ:
                s.c['ops']+=1; rest=C&~D
                if rest and rest&(rest-1)==0: D|=rest; ch=True
        return D
    def k_in(s,L,e):
        if s.prior=='linear':
            s.c['ops']+=1; return gf2_rank(s.Rb+[L|1<<e])==gf2_rank(s.Rb+[L]) if False else gf2_rank(s.Rb+[1<<i for i in bits(L|1<<e)])==gf2_rank(s.Rb+[1<<i for i in bits(L)])
        if s.prior=='rules': return bool(s.chain(L)>>e&1)
        return False
    def clK(s,F):
        key=(F,s.ver)
        if key not in s.clcache:
            if s.prior=='linear':
                base=gf2_rank(s.Rb+[1<<i for i in bits(F)]); cl=F
                for x in range(s.n):
                    if not F>>x&1 and gf2_rank(s.Rb+[1<<i for i in bits(F|1<<x)])==base: cl|=1<<x
                s.c['ops']+=s.n
            elif s.prior=='rules': cl=s.chain(F)
            else: cl=F
            s.clcache[key]=cl
        return s.clcache[key]
    def excluded(s,L,e):
        for (F,x) in s.nog:
            if x!=e: continue
            s.c['ops']+=1
            if L&F==L: return 'plain'
            if s.lift and s.prior in ('linear','rules'):
                cl=s.clK(F)
                if L&cl==L and not cl>>e&1: return 'lifted'
        return None
    def learn_success(s,L,e):
        A=L
        for y in list(bits(L)):
            if s.truth_in(A^(1<<y),e): A^=1<<y
        C=A|1<<e
        if s.prior=='linear':
            v=C
            for b in s.Rb: v=min(v,v^b)
            if v: s.Rb.append(v); s.ver+=1; s.clcache.clear()
            s.circ.append(C)          # kept only to attribute certifications (no oracle cost)
        elif s.prior=='rules': s.circ.append(C); s.ver+=1; s.clcache.clear()
    def decide(s,e):
        """returns True if e is treated as determined by the cache (no acquisition)."""
        s.t+=1; L=sum(1<<x for x in s.L)
        if s.L.count(e) or (L>>e&1): return True
        if s.prior=='memo' and (L,e) in s.exact: s.c['cert_memo']+=1; return s.exact[(L,e)]
        if s.k_in(L,e):
            if s.prior=='linear':
                direct=bool(s.chain(L)>>e&1)
                s.c['cert_direct' if direct else 'cert_composed']+=1
                if s.spot>0 and s.rng.random()<s.spot:
                    s.c['spot_calls_before']=s.O.calls
                    if not s.truth_in(L,e): s.refute(); return False
            else: s.c['cert_rules']+=1
            return True
        if s.nogoods:
            ex=s.excluded(L,e)
            if ex: s.c['cert_excl_'+ex]+=1; return False
        if not s.verify: return False
        ans=s.truth_in(L,e)
        if s.prior=='memo': s.exact[(L,e)]=ans
        if ans: s.c['success']+=1; s.learn_success(L,e); return True
        s.c['failure']+=1
        if s.nogoods and s.prior!='memo': s.nog.append((L,e))
        return False
    def refute(s):
        # the binary prior is refuted by a checked certification: keep every paid answer, circuit and exclusion,
        # drop span composition, continue with the sound all-matroid rules
        s.refuted_at=s.t; s.prior='rules'; s.ver+=1; s.clcache.clear(); s.c['refutations']+=1
    def request(s,e,true_in):
        hit=s.decide(e)
        if hit and not true_in: s.c['errors']+=1
        if not hit:
            s.c['acq']+=1; s.L.append(e)
            if len(s.L)>s.m: s.L.pop(0)
        return hit
    def storage(s):
        return len(s.memo)*(s.n+4)+len(s.Rb)*s.n+len(s.circ)*s.n+len(s.nog)*(s.n+6)+len(s.exact)*(s.n+6)
def omniscient_fifo(M,m,seq):
    L=[]; acq=0; trace=[]
    for e in seq:
        Lm=sum(1<<x for x in L); hit=(Lm>>e&1) or M.rank(Lm|1<<e)==M.rank(Lm)
        trace.append(hit)
        if not hit:
            acq+=1; L.append(e)
            if len(L)>m: L.pop(0)
    return acq,trace
def pg_binary(k):
    return Bin([v for v in range(1,1<<k)])


# faster exclusion test: index exclusions by element; the lifted test uses one rank computation per exclusion
def _excluded(s,L,e):
    for F in s.nogi.get(e,()):
        s.c['ops']+=1
        if L&F==L: return 'plain'
        if s.lift and s.prior=='linear':
            key=(F,s.ver)
            if key not in s.clcache: s.clcache[key]=gf2_rank(s.Rb+[1<<i for i in bits(F)])
            if gf2_rank(s.Rb+[1<<i for i in bits(F|L)])==s.clcache[key]: return 'lifted'
        elif s.lift and s.prior=='rules':
            key=(F,s.ver)
            if key not in s.clcache: s.clcache[key]=s.chain(F)
            if L&s.clcache[key]==L: return 'lifted'
    return None
GeoAgent.excluded=_excluded
_old_decide=GeoAgent.decide
def _decide(s,e):
    if not hasattr(s,'nogi'): s.nogi={}
    before=len(s.nog); h=_old_decide(s,e)
    if len(s.nog)>before:
        F,x=s.nog[-1]; s.nogi.setdefault(x,[]).append(F)
    return h
GeoAgent.decide=_decide
def short_circuits(M,k):
    import itertools as it
    cnt=0
    for c in it.combinations(range(M.n),k):
        X=sum(1<<i for i in c)
        if M.rank(X)==k-1 and all(M.rank(X^(1<<i))==k-1 for i in c): cnt+=1
    return cnt


# ---- completeness certificates for a learned linear geometry K_R (sound: the truth M is a quotient of K_R).
# Lemma: if r_K(X) = r_M(X) then r_K(Y) = r_M(Y) for every Y inside X (quotient inequality applied to Y in X and to
# the empty set in Y). So one oracle call on a region certifies the learned geometry exactly on all of it, forever,
# because further learning only moves K towards M and the gap r_K - r_M is monotone in the set.
def _rkK(s,X): return gf2_rank(s.Rb+[1<<i for i in bits(X)])-len(s.Rb)
GeoAgent.rkK=_rkK
_base_decide=GeoAgent.decide
def _decide2(s,e):
    mode=getattr(s,'complete','none')
    if mode=='none' or s.prior!='linear': return _base_decide(s,e)
    if not hasattr(s,'rE'): s.rE=s.r((1<<s.n)-1); s.regions=[]; s.nogi={}
    L=sum(1<<x for x in s.L)
    if (L>>e&1): s.t+=1; return True
    if s.k_in(L,e):
        s.t+=1; direct=bool(s.chain(L)>>e&1); s.c['cert_direct' if direct else 'cert_composed']+=1
        if s.spot>0 and s.rng.random()<s.spot and not s.truth_in(L,e): s.refute(); return False
        return True
    if s.n-len(s.Rb)==s.rE: s.t+=1; s.c['cert_complete_global']+=1; return False
    T=L|1<<e
    if mode=='regions':
        for X in s.regions:
            s.c['ops']+=1
            if T&X==T: s.t+=1; s.c['cert_complete_region']+=1; return False
        ex=s.excluded(L,e) if s.nogoods else None
        if ex: s.t+=1; s.c['cert_excl_'+ex]+=1; return False
        X=T
        base=s.rkK(T)
        for x in range(s.n):
            if not X>>x&1 and s.rkK(T|1<<x)==base: X|=1<<x
        s.c['region_tests']+=1
        if s.r(X)==s.rkK(X): s.regions.append(X); s.t+=1; s.c['cert_complete_region']+=1; return False
    return _base_decide(s,e)
GeoAgent.decide=_decide2
class Deliberate:
    """Deliberate experimentation under the binary prior: basis and fundamental circuits first (n + rho*nu calls),
    then every decision from the learned representation."""
    def __init__(s,M,m):
        s.M=M; s.n=M.n; s.m=m; s.O=Oracle(M); s.memo={}; s.L=[]; s.c=collections.Counter(); s.refuted_at=None
        B,mB=learn_basis(s,s.n); supp=learn_supports(s,s.n,B,mB); s.model=binary_model(s.n,B,mB,supp); s.Rb=[0]*(s.n-len(B)); s.circ=[]; s.nog=[]
    def rank(s,m):
        v=s.memo.get(m)
        if v is None: v=s.O.rank(m); s.memo[m]=v
        return v
    def request(s,e,true_in):
        L=sum(1<<x for x in s.L); hit=bool(L>>e&1) or s.model.rank(L|1<<e)==s.model.rank(L)
        if hit and not true_in: s.c['errors']+=1
        if not hit:
            s.c['acq']+=1; s.L.append(e)
            if len(s.L)>s.m: s.L.pop(0)
        return hit
    def storage(s): return len(s.memo)*(s.n+4)+len(s.Rb)*s.n
