
"""Discovery-cost model for closure inference (confidential, contradish research, 2026-12-24).
Hidden matroid behind a rank oracle (unit cost per call). Policies answer closure queries "e in cl(S)?"
and are charged oracle calls, elementary operations and stored bits. Standard library + numpy/pandas."""
import random, itertools, math, collections
pc = (lambda x: x.bit_count()) if hasattr(int,'bit_count') else (lambda x: bin(x).count('1'))
def bits(m):
    while m:
        b = m & -m; yield b.bit_length()-1; m ^= b
def gf2_rank(vs):
    basis=[]
    for v in vs:
        for b in basis: v=min(v,v^b)
        if v: basis.append(v)
    return len(basis)
def gf3_rank(vs, rho):
    rows=[list(v) for v in vs]; r=0; m=len(rows)
    for c in range(rho):
        piv=next((i for i in range(r,m) if rows[i][c]%3),None)
        if piv is None: continue
        rows[r],rows[piv]=rows[piv],rows[r]
        inv=1 if rows[r][c]==1 else 2
        rows[r]=[(x*inv)%3 for x in rows[r]]
        for i in range(m):
            if i!=r and rows[i][c]:
                f=rows[i][c]; rows[i]=[(a-f*b)%3 for a,b in zip(rows[i],rows[r])]
        r+=1
        if r==m: break
    return r
def det3(M):
    k=len(M); A=[row[:] for row in M]; d=1
    for c in range(k):
        piv=next((i for i in range(c,k) if A[i][c]%3),None)
        if piv is None: return 0
        if piv!=c: A[c],A[piv]=A[piv],A[c]; d=-d
        d=d*A[c][c]; inv=1 if A[c][c]==1 else 2
        for i in range(c+1,k):
            if A[i][c]:
                f=(A[i][c]*inv)%3; A[i]=[(a-f*b)%3 for a,b in zip(A[i],A[c])]
    return d%3
class Mat:
    def __init__(s,n): s.n=n; s._c={}
    def rank(s,m):
        r=s._c.get(m)
        if r is None: r=s._rank(m); s._c[m]=r
        return r
    @property
    def r(s): return s.rank((1<<s.n)-1)
class Bin(Mat):
    def __init__(s,cols): super().__init__(len(cols)); s.cols=cols
    def _rank(s,m): return gf2_rank([s.cols[i] for i in bits(m)])
class Ter(Mat):
    def __init__(s,cols,rho): super().__init__(len(cols)); s.cols=cols; s.rho=rho
    def _rank(s,m): return gf3_rank([s.cols[i] for i in bits(m)], s.rho)
class Graphic(Mat):
    def __init__(s,edges): super().__init__(len(edges)); s.edges=edges
    def _rank(s,m):
        par={}
        def f(x):
            while par.get(x,x)!=x: x=par[x]
            return x
        r=0
        for i in bits(m):
            u,v=s.edges[i]; a,b=f(u),f(v)
            if a!=b: par[a]=b; r+=1
        return r
class SparsePaving(Mat):
    def __init__(s,n,rr,CH): super().__init__(n); s.rr=rr; s.CH=set(CH)
    def _rank(s,m):
        k=pc(m)
        if k<s.rr: return k
        if k==s.rr: return s.rr-1 if m in s.CH else s.rr
        return s.rr
class Relaxed(Mat):
    def __init__(s,base,X): super().__init__(base.n); s.base=base; s.X=X
    def _rank(s,m): return s.base.r if m==s.X else s.base.rank(m)
class Oracle:
    def __init__(s,M): s.M=M; s.calls=0
    def rank(s,m): s.calls+=1; return s.M.rank(m)
def learn_basis(O,n):
    B=[]; mB=0
    for e in range(n):
        if O.rank(mB|1<<e)>len(B): B.append(e); mB|=1<<e
    return B,mB
def learn_supports(O,n,B,mB,elems=None):
    rho=len(B); supp={}
    for e in (elems if elems is not None else range(n)):
        if mB>>e&1 or e in supp: continue
        c=0
        for i,b in enumerate(B):
            if O.rank((mB^(1<<b))|(1<<e))==rho: c|=1<<i
        supp[e]=c
    return supp
def binary_model(n,B,mB,supp):
    cols=[0]*n
    for i,b in enumerate(B): cols[b]=1<<i
    for e,c in supp.items(): cols[e]=c
    return Bin(cols)
def bfs_path(adj,s,t):
    prev={s:None}; dq=collections.deque([s])
    while dq:
        u=dq.popleft()
        if u==t: break
        for w in adj[u]:
            if w not in prev: prev[w]=u; dq.append(w)
    if t not in prev: return None
    p=[t]
    while prev[p[-1]] is not None: p.append(prev[p[-1]])
    return p[::-1]
def learn_signs(O,n,B,mB,supp):
    """Ternary signs from supports: a spanning forest of the support graph is scaled to 1; each other entry
    is fixed by one rank query on the set of a chordless cycle (the undetermined edge whose shortest completing
    cycle through determined edges is shortest; such a cycle is induced in the support graph)."""
    rho=len(B)
    edges=[(i,e) for e in supp for i in range(rho) if supp[e]>>i&1]
    adj=collections.defaultdict(list)
    for (i,e) in edges: adj[('r',i)].append(('c',e)); adj[('c',e)].append(('r',i))
    seen=set(); val={}
    for st in list(adj):
        if st in seen: continue
        seen.add(st); dq=collections.deque([st])
        while dq:
            u=dq.popleft()
            for w in adj[u]:
                if w not in seen:
                    seen.add(w); dq.append(w)
                    val[(u[1],w[1]) if u[0]=='r' else (w[1],u[1])]=1
    undet=set(edges)-set(val); calls=0; maxcyc=0
    while undet:
        dadj=collections.defaultdict(list)
        for (i,e) in val: dadj[('r',i)].append(('c',e)); dadj[('c',e)].append(('r',i))
        best=None
        for (i,e) in sorted(undet):
            p=bfs_path(dadj,('r',i),('c',e))
            if p is not None and (best is None or len(p)<len(best[1])): best=((i,e),p)
        (i,e),p=best
        rows=[x[1] for x in p if x[0]=='r']; cs=[x[1] for x in p if x[0]=='c']
        X=(mB & ~sum(1<<B[r] for r in rows)) | sum(1<<c for c in cs)
        indep = O.rank(X)==rho; calls+=1; maxcyc=max(maxcyc,len(rows))
        ok=False
        for sgn in (1,2):
            val[(i,e)]=sgn
            M=[[val.get((r,c),0) for c in cs] for r in rows]
            if (det3(M)!=0)==indep: ok=True; break
        assert ok, 'no sign fits'
        undet.discard((i,e))
    return val, calls, maxcyc
def ternary_model(n,B,mB,supp,val):
    rho=len(B); cols=[None]*n
    for i,b in enumerate(B): cols[b]=tuple(1 if j==i else 0 for j in range(rho))
    for e in range(n):
        if cols[e] is None: cols[e]=tuple(val.get((i,e),0) for i in range(rho))
    return Ter(cols,rho)
def same_matroid(M1,M2): return all(M1.rank(m)==M2.rank(m) for m in range(1<<M1.n))
def first_diff(M1,M2):
    for m in range(1<<M1.n):
        if M1.rank(m)!=M2.rank(m): return m
    return None
def rand_binary(n,rho,rng):
    while True:
        cols=rng.sample(range(1,1<<rho),n)
        if gf2_rank(cols)==rho: return Bin(cols)
def rand_ternary(n,rho,rng):
    pts=[v for v in itertools.product(range(3),repeat=rho) if any(v) and v[next(i for i,x in enumerate(v) if x)]==1]
    while True:
        cols=rng.sample(pts,n)
        if gf3_rank(cols,rho)==rho: return Ter(cols,rho)
def rand_graphic(nv,ne,rng):
    allE=list(itertools.combinations(range(nv),2))
    while True:
        E=rng.sample(allE,ne); G=Graphic(E)
        if G.r==nv-1: return G
def rand_sparse_paving(n,rr,rng):
    S=[sum(1<<i for i in c) for c in itertools.combinations(range(n),rr)]; rng.shuffle(S); CH=[]
    for X in S:
        if all(pc(X&Y)<=rr-2 for Y in CH): CH.append(X)
    return SparsePaving(n,rr,CH)
def AG32():
    return Bin([1 | (v[0]<<1) | (v[1]<<2) | (v[2]<<3) for v in itertools.product(range(2),repeat=3)])
def circuit_hyperplanes(M):
    r=M.r; out=[]
    for c in itertools.combinations(range(M.n),r):
        X=sum(1<<i for i in c)
        if M.rank(X)==r-1 and all(M.rank(X^(1<<i))==r-1 for i in c) and all(M.rank(X|1<<y)==r for y in range(M.n) if not X>>y&1):
            out.append(X)
    return out
LOG2=math.log2
class Base:
    def __init__(s,M,rng):
        s.M=M; s.O=Oracle(M); s.n=M.n; s.ops=0; s.rng=rng; s.memo={}
    def r(s,m):
        v=s.memo.get(m)
        if v is None: v=s.O.rank(m); s.memo[m]=v
        return v
    def storage(s): return len(s.memo)*(s.n+3)
class Direct(Base):
    name='direct (no reuse)'
    def answer(s,S,e): s.ops+=1; return s.O.rank(S|1<<e)==s.O.rank(S)
    def storage(s): return 0
class Memo(Base):
    name='memo (proof cache)'
    def answer(s,S,e): s.ops+=1; return s.r(S|1<<e)==s.r(S)
class Axiom(Base):
    """Sound for every matroid: rank bounds from stored facts by monotonicity and unit increase."""
    name='rank-bound reasoner (all matroids)'
    def bounds(s,Y):
        if Y in s.memo: return s.memo[Y],s.memo[Y]
        k=pc(Y); lo=0; hi=k
        for F,rF in s.memo.items():
            s.ops+=1
            if F&Y==F: lo=max(lo,rF); hi=min(hi,rF+k-pc(F))
            elif F&Y==Y: hi=min(hi,rF); lo=max(lo,rF-(pc(F)-k))
        return lo,hi
    def answer(s,S,e):
        T=S|1<<e; l1,h1=s.bounds(S); l2,h2=s.bounds(T)
        if h2<=l1: return True
        if l2>h1: return False
        return s.r(T)==s.r(S)
class EBL(Base):
    """Explanation-based rules: each positive answer is explained by a minimal circuit (stored, chained);
    each negative answer becomes a nogood, optionally generalised to a maximal set avoiding e."""
    def __init__(s,M,rng,gen):
        super().__init__(M,rng); s.circ=[]; s.nog=[]; s.gen=gen
        s.name='rules: circuits + nogoods'+(' generalised' if gen else '')
    def chain(s,S):
        D=S; ch=True
        while ch:
            ch=False
            for C in s.circ:
                s.ops+=1; rest=C&~D
                if rest and rest&(rest-1)==0: D|=rest; ch=True
        return D
    def incl(s,S,e): return s.r(S|1<<e)==s.r(S)
    def answer(s,S,e):
        if S>>e&1: return True
        D=s.chain(S)
        if D>>e&1: return True
        for (T,x) in s.nog:
            s.ops+=1
            if x==e and D&T==D: return False
        if s.incl(S,e):
            A=S
            for y in list(bits(S)):
                if s.incl(A^(1<<y),e): A^=1<<y
            s.circ.append(A|1<<e); return True
        T=S
        if s.gen:
            for y in range(s.n):
                if y!=e and not T>>y&1 and not s.incl(T|1<<y,e): T|=1<<y
        s.nog.append((s.chain(T),e)); return False
    def storage(s): return super().storage()+(len(s.circ)+len(s.nog))*(s.n+4)
class SPPrior(Base):
    """Sound under the sparse-paving prior: a found circuit-hyperplane certifies every adjacent r-set a basis."""
    name='sparse-paving prior reasoner'
    def __init__(s,M,rng,rr):
        super().__init__(M,rng); s.rr=rr; s.CH=[]; s.free_by_pos=0
    def rk(s,Y):
        k=pc(Y)
        if k!=s.rr: return min(k,s.rr)
        if Y in s.memo: return s.memo[Y]
        for C in s.CH:
            s.ops+=1
            if pc(C&Y)==s.rr-1: s.free_by_pos+=1; return s.rr
        v=s.r(Y)
        if v==s.rr-1: s.CH.append(Y)
        return v
    def answer(s,S,e): return s.rk(S|1<<e)==s.rk(S)
class Structure(Base):
    """Structure learner under a field prior; learner queries go through the memo so evidence is kept.
    spot>0: answers are spot-checked; on any contradiction (including with already-paid evidence) the policy
    falls back to the rank-bound reasoner, which inherits every oracle answer paid so far."""
    def __init__(s,M,rng,field,lazy=False,spot=0.0):
        super().__init__(M,rng); s.field=field; s.lazy=lazy; s.spot=spot; s.fallback=None; s.refuted_at=None; s.t=0
        s.name={('bin',False,0.0):'structure learner, binary prior',('bin',True,0.0):'structure learner, binary prior, lazy',
                ('ter',False,0.0):'structure learner, ternary prior'}.get((field,lazy,spot),f'binary prior + spot checks p={spot}, fallback')
        s.B,s.mB=learn_basis(s,s.n); s.supp={}; s.model=None
        if not lazy: s.build(range(s.n))
    def rank(s,m): return s.r(m)
    def build(s,elems):
        new=[e for e in elems if not s.mB>>e&1 and e not in s.supp]
        if not new and s.model is not None: return
        s.supp.update(learn_supports(s,s.n,s.B,s.mB,new))
        if s.field=='ter' and not s.lazy:
            val,_,_=learn_signs(s,s.n,s.B,s.mB,s.supp); s.model=ternary_model(s.n,s.B,s.mB,s.supp,val)
        else:
            sup=dict(s.supp)
            for e in range(s.n):
                if not s.mB>>e&1 and e not in sup: sup[e]=0
            s.model=binary_model(s.n,s.B,s.mB,sup)
        s.check_evidence()
    def go_fallback(s):
        s.refuted_at=s.t; s.fallback=Axiom(s.M,s.rng); s.fallback.O=s.O; s.fallback.memo=s.memo
    def check_evidence(s):
        for F,rF in s.memo.items():
            if s.lazy and any((not s.mB>>x&1) and x not in s.supp for x in bits(F)): continue
            s.ops+=1
            if s.model.rank(F)!=rF:
                if s.spot>0 and s.fallback is None: s.go_fallback()
                return False
        return True
    def answer(s,S,e):
        s.t+=1
        if s.fallback is not None: return s.fallback.answer(S,e)
        if s.lazy: s.build(list(bits(S|1<<e)))
        k=pc(S)+1; s.ops+=k*len(s.B)*(len(s.B) if s.field=='ter' else 1)
        a=s.model.rank(S|1<<e)==s.model.rank(S)
        if s.spot>0 and s.rng.random()<s.spot:
            truth=s.r(S|1<<e)==s.r(S)
            if truth!=a: s.go_fallback(); return truth
        return a
    def storage(s):
        rho=len(s.B); nn=len(s.supp)
        return super().storage()+int(rho*nn*(LOG2(3) if s.field=='ter' else 1))+s.n
def make_policies(M,rng):
    return [Direct(M,rng),Memo(M,rng),Axiom(M,rng),EBL(M,rng,False),EBL(M,rng,True),
            Structure(M,rng,'bin'),Structure(M,rng,'bin',lazy=True),Structure(M,rng,'ter'),Structure(M,rng,'bin',spot=0.02)]
def workload(n,rho,T,rng,local):
    hot=rng.sample(range(n),min(n,rho+2)); Q=[]
    for _ in range(T):
        s=rng.randint(1,rho)
        if local:
            pick=set()
            while len(pick)<s+1: pick.add(rng.choice(hot) if rng.random()<0.9 else rng.randrange(n))
            pick=sorted(pick); rng.shuffle(pick)
        else: pick=rng.sample(range(n),s+1)
        e=pick[-1]; S=sum(1<<x for x in pick[:-1]); Q.append((S,e))
    return Q
def flippable_lb(M,Q):
    """Distinct r-sets X asked as (X-x, x) whose rank can change with every other rank fixed: in a sparse paving
    matroid, circuit-hyperplanes and bases sharing at most r-2 elements with every circuit-hyperplane."""
    if not isinstance(M,SparsePaving): return None
    seen=set()
    for S,e in Q:
        X=S|1<<e
        if pc(S)==M.rr-1 and not S>>e&1 and X not in seen:
            if X in M.CH or all(pc(X&Y)<=M.rr-2 for Y in M.CH): seen.add(X)
    return len(seen)
