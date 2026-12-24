import math
exec(open("scratch/tip.py").read().split('print(" reliability')[0])
def run(N,s,r,P,years):
    for _ in range(years): N,s,c,det=step(N,s,r,P)
    return N,s,det
print("is harm higher at some reliability above 0.95 than at 0.95? by cost and yearly chance of a systematic error")
print("  cost \\ chance   0.02   0.05   0.10   0.20")
for cost in (20,50,100,200,500):
    row="  %10d    "%cost
    for pr in (0.02,0.05,0.10,0.20):
        harms=[]
        for r in (0.95,0.97,0.98,0.99,0.995,0.999):
            N,s,_=run(100.0,1.0,r,P,80); c=min(1,(1-r)/P["eps0"]); det=P["lam"]*N*s*c
            harms.append((1-r)*(1-min(1,c*s*min(1,N/50)))*1000+pr*math.exp(-det)*cost)
        row+="  %5s"%("yes" if max(harms[1:])>harms[0]+1e-9 else "no")
    print(row)
