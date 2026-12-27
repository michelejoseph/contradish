from itertools import combinations
from fractions import Fraction
from functools import lru_cache
import random

def rank(S):
    b={}
    for v in S:
        while v:
            k=v.bit_length()-1
            if k not in b:
                b[k]=v; break
            v ^= b[k]
    return len(b)

def mul(a,b,s,p):
    out=0
    while b:
        if b&1: out ^= a
        b >>= 1; a <<= 1
        if a>>s: a ^= p
    return out

def menu(s,p):
    q=1<<s
    A=set(range(1,q))|{q<<i for i in range(s)}
    G={x|(mul(mul(x,x,s,p),x,s,p)<<s) for x in range(q)}
    sums={a^b for a,b in combinations(G,2)}
    assert len(sums)==q*(q-1)//2
    B=G-{0}
    for i in range(2*s):
        if rank(B|{1<<i})>rank(B): B.add(1<<i)
    for i in range(1,q*q):
        if len(B)==len(A): break
        B.add(i)
    assert len(A)==len(B) and rank(A)==rank(B)==2*s
    return A,B

def cover(S,k):
    seen={0}; front={0}
    for _ in range(k):
        front={a^b for a in front for b in S}-seen
        seen|=front
    return seen

print('s sensors A_2 B_2 pA pB ratio A_mean_min B_mean_min')
for s,p in [(2,0b111),(3,0b1011),(4,0b10011),(5,0b100101),(6,0b1000011),(7,0b10000011),(8,0b100011011),(9,0b1000010001),(10,0b10000001001)]:
    A,B=menu(s,p); q=1<<s; N=q*q-1
    a=len(cover(A,2))-1; b=len(cover(B,2))-1
    assert a==(s+1)*q-1+s*(s-1)//2
    assert b>=q*(q-1)//2
    # Exact mean cost via BFS for s<=8; larger pair counts alone.
    means=[]
    for S in [A,B]:
        if s>8: means.append('-'); continue
        seen={0}; front={0}; cost=0; d=0
        while len(seen)<N+1:
            d+=1; front={u^v for u in front for v in S}-seen
            assert front
            cost+=d*len(front); seen|=front
        means.append(f'{cost/N:.6f}')
    print(s,len(A),a,b,f'{a/N:.8f}',f'{b/N:.8f}',f'{b/a:.4f}',*means,flush=True)

# Independent exhaustive adaptive decision-tree optimal accuracy for small instances.
# Integer score is number of states answered correctly, branch subsets disjoint.
rng=random.Random(2127); count=0
for n in range(2,5):
    for _ in range(24):
        S=tuple(sorted(rng.sample(range(1,1<<n),rng.randint(1,min(7,(1<<n)-1)))))
        for g in range(1,1<<n):
            target=tuple((x&g).bit_count()%2 for x in range(1<<n))
            @lru_cache(None)
            def dp(xs,k):
                ones=sum(target[x] for x in xs)
                best=max(ones,len(xs)-ones)
                if k==0 or best==len(xs): return best
                for a in S:
                    p=tuple(x for x in xs if (x&a).bit_count()%2)
                    z=tuple(x for x in xs if not (x&a).bit_count()%2)
                    if p and z: best=max(best,dp(p,k-1)+dp(z,k-1))
                return best
            for k in range(4):
                expect=(1<<n) if g in cover(S,k) else (1<<(n-1))
                assert dp(tuple(range(1<<n)),k)==expect
                count+=1
print('Independent adaptive decision-tree checks:',count)
