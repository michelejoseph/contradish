import math, random
exec(open("scratch/tip.py").read().split('print(" reliability')[0])
def run(N,s,r,P,years):
    for _ in range(years): N,s,c,det=step(N,s,r,P)
    return N,s,det
print("hysteresis, proper test: hold at high reliability for 80 years, then lower it and wait 80 years")
for hi in (0.990,0.993,0.996,0.999):
    N,s,det=run(100.0,1.0,hi,P,80)
    row="  held at %.3f: checkers %5.1f | then lowered to:"%(hi,N)
    for lo in (0.98,0.95,0.90):
        N2,s2,d2=run(N,s,lo,P,80)
        row+="  %.2f -> %5.1f"%(lo,N2)
    print(row)
print("\nsame reliabilities reached from a healthy start, for comparison:")
for lo in (0.98,0.95,0.90):
    print("  %.2f from a healthy start -> %5.1f checkers"%(lo,run(100.0,1.0,lo,P,80)[0]))

print("\nrobustness: 300 random parameter settings (each parameter scaled by 0.5x to 2x)")
rng=random.Random(3)
collapse=hyst=nonmono=0; n=300
for _ in range(n):
    Q={k:v*math.exp(rng.uniform(-math.log(2),math.log(2))) for k,v in P.items()}
    Nh=run(100.0,1.0,0.95,Q,80)[0]
    if Nh<20: n-=1; continue                       # no healthy community to begin with: skip
    Nhi,shi,_=run(100.0,1.0,0.999,Q,120)
    if Nhi<0.1*Nh: collapse+=1
    if Nhi<0.1*Nh and run(Nhi,shi,0.95,Q,120)[0]<0.5*Nh: hyst+=1
    harms=[]
    for r in (0.95,0.97,0.98,0.99,0.995,0.999):
        N,s,_=run(100.0,1.0,r,Q,80); c=min(1,(1-r)/Q["eps0"]); det=Q["lam"]*N*s*c
        harms.append((1-r)*(1-min(1,c*s*min(1,N/50)))*1000+0.2*math.exp(-det)*500)
    if max(harms[1:])>harms[0]: nonmono+=1
print("  settings with a healthy community at 0.95 reliability: %d"%n)
print("  checkers collapse (below 10%% of healthy) at 0.999 reliability: %d (%.0f%%)"%(collapse,100*collapse/n))
print("  ... and do NOT recover when reliability returns to 0.95: %d (%.0f%% of collapses)"%(hyst,100*hyst/max(collapse,1)))
print("  expected harm higher somewhere above 0.95 than at 0.95: %d (%.0f%%)"%(nonmono,100*nonmono/n))
