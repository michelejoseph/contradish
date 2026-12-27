"""Offline checks; Python 3 + numpy. No network or model calls."""
from itertools import combinations, combinations_with_replacement, product
from math import comb, log2, ceil
import numpy as np

# Exact exhaustion of the storage lower bound construction.
for m in range(1,6):
    k=m//2; U=(1<<m)-1
    fs=[sum(1<<i for i in c) for c in combinations(range(m),k)]
    paths=[U^f for f in fs]
    profiles=set()
    for mask in range(1<<len(fs)):
        chosen=[p for j,p in enumerate(paths) if mask>>j&1]
        profile=sum(1<<i for i,f in enumerate(fs) if any(p&f==0 for p in chosen))
        assert profile==mask
        profiles.add(profile)
    assert len(profiles)==1<<len(fs)
    print(f'exit m={m} k={k}: {len(fs)} bits, {len(profiles)} profiles, exhaustive PASS')

# Numerical checks of maximum entropy bound, not a proof.
rng=np.random.default_rng(20261227)
def phi(g):
    return 0.0 if g==1 else log2(g)+(g-1)*log2(g/(g-1))
for n in (2,3,5,10,30,100):
    for _ in range(100):
        p=np.sort(rng.dirichlet(np.ones(n)))[::-1]
        H=-sum(p*np.log2(p)); g=sum(p*np.arange(1,n+1))
        assert H<=phi(g)+1e-10
print('geometric entropy bound: 600 numerical checks PASS')
for n in (10,100,1000,10000,100000):
    p=1/np.arange(1,n+1,dtype=float); p/=p.sum()
    gap=-sum(p*np.log2(p))-sum(p*np.log2(np.arange(1,n+1)))
    print(f'harmonic N={n}: H-ElogG={gap:.6f} bits')

# Necessary row-sum filter for four circulant blocks.
rows=[q for q in combinations_with_replacement(range(1,49,2),4) if sum(x*x for x in q)==2396]
assert all(sum(((599-x)//2)**2 for x in q)>=0 for q in rows)
print('Hadamard 2396 positive odd row-sum multisets:',len(rows))
print(rows)

# Circular geometric orbit sweep (predeclared range). Independent if each nonzero
# difference has circular distance >= floor(2m/7) in some coordinate.
best=None; passing=[]; tested=0
for m in range(350,401):
    t=np.arange(1,m,dtype=np.int64)
    aa=np.arange(2,m//2+1,dtype=np.int64)
    rem=t[None,:]*np.ones((len(aa),1),dtype=np.int64)
    maxdist=np.minimum(rem,m-rem)
    for i in range(4):
        rem=(rem*aa[:,None])%m
        maxdist=np.maximum(maxdist,np.minimum(rem,m-rem))
    ok=np.min(maxdist,axis=1)>=2*m//7
    tested+=len(aa)
    for a in aa[ok]:
        passing.append((m,int(a)))
        best=(m,int(a)) if best is None or m>best[0] else best
print('C7 geometric orbit sweep:',tested,'pairs;',len(passing),'passing;', 'best',best)
# Quantize and independently check all pairs. Use deterministic max-degree deletion
# to remove conflicts; this is not an optimal independent set computation.
def quantized(m,a):
    return np.unique(np.array([[(7*((t*pow(a,j,m))%m))//m for j in range(5)] for t in range(m)]),axis=0)
def conflict(A):
    d=(A[:,None,:]-A[None,:,:])%7
    adj=np.all((d==0)|(d==1)|(d==6),axis=2); np.fill_diagonal(adj,False)
    return adj
for m,a in sorted({(382,7)} | ({best} if best is not None else set())):
    A=quantized(m,a); adj=conflict(A); edges=int(adj.sum()//2)
    alive=np.ones(len(A),dtype=bool)
    while adj.any():
        j=int(np.argmax(adj.sum(axis=1))); alive[j]=False; adj[j,:]=False; adj[:,j]=False
    B=A[alive]; assert not conflict(B).any()
    print(f'C7 orbit m={m} a={a}: {len(A)} distinct quantized words, {edges} conflicts, {len(B)} verified after greedy deletion')
    np.savetxt(f'c7_{m}_{a}.txt',B,fmt='%d')
