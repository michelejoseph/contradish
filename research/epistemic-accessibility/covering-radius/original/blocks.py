from fractions import Fraction
from itertools import combinations

# Both menus have 2*(2**s-1) distinct nonzero sensors of rank 2s.
# A: all nonzero vectors of an (s+1)-space except s removed nonbasis vectors,
# plus s-1 separate coordinate axes. B: all nonzero vectors of two s-spaces.
print('s sensors A_2 B_2 pA pB meanA meanB maxA maxB')
for s in range(2,9):
    q=1<<s; N=q*q-1; w=2*q
    W=set(range(1,w)); removed=set(x for x in sorted(W) if x.bit_count()>1)
    removed=set(sorted(removed)[:s]); assert len(removed)==s
    A=(W-removed)|{w<<i for i in range(s-1)}
    B=set(range(1,q))|{x*q for x in range(1,q)}
    assert len(A)==len(B)==2*(q-1)
    output=[]
    for S in [A,B]:
        seen={0}; front={0}; d=0; counts=[1]
        while len(seen)<N+1:
            d+=1; front={a^b for a in front for b in S}-seen
            assert front
            seen|=front; counts.append(len(front))
        output.append((sum(counts[1:3]),Fraction(sum(i*c for i,c in enumerate(counts)),N),d))
    a,ma,da=output[0]; b,mb,db=output[1]
    assert a==2*s*q-1-(s-1)*(s+2)//2 and b==N
    assert ma==Fraction((s-1)*q*q//2+(w-1+s)*(q//2),N)
    assert mb==Fraction(2*q*(q-1),N)
    assert da==s+1 and db==2
    print(s,len(A),a,b,f'{a/N:.8f}',f'{b/N:.8f}',f'{float(ma):.8f}',f'{float(mb):.8f}',da,db,flush=True)
