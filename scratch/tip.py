import math
def step(N,s,r,P):
    eps=1-r
    c=min(1.0, eps/P["eps0"])                 # reliability-dependent checking (complacency)
    p=max(c+P["u0"], P.get("drill",0))        # practice: checking plus unaided work (plus drills)
    s=s+0.3*(min(1.0,p/P["p0"])-s)            # skill follows practice
    D=max(c+P["u0"], P.get("demand_floor",0)) # demand for independent human work
    new=P["g"]*s*D*N*N/(N+P["K"])*max(0.0,1-N/P["J"])   # mentoring density (Allee) and jobs
    N=max(0.0, N+new-P["a"]*N)
    det=P["lam"]*N*s*c                        # rate at which skilled checks catch a systematic error
    return N,s,c,det
P=dict(eps0=0.05,u0=0.02,p0=0.3,g=0.9,K=20,J=100,a=0.05,lam=0.004)
def steady(r,P,years=80,N=100.0,s=1.0):
    for _ in range(years): N,s,c,det=step(N,s,r,P)
    pdet=1-math.exp(-sum(step(N,s,r,P)[3] for _ in range(1))*5)
    return N,s,c,det,pdet
print(" reliability  checkers  skill  checking  P(detect a systematic error within 5y)")
for r in (0.80,0.85,0.90,0.93,0.95,0.96,0.97,0.975,0.98,0.985,0.99,0.995,0.999):
    N,s,c,det,pd=steady(r,P)
    print("  %8.3f  %8.1f  %5.2f  %8.2f  %6.2f"%(r,N,s,c,pd))

print("\nfine sweep (steady state from a healthy start):")
for r in [0.986+0.001*i for i in range(10)]:
    N,s,c,det,pd=steady(r,P)
    print("  %6.3f  checkers %6.1f  P(detect) %4.2f"%(r,N,pd))

print("\nhysteresis: reliability rises 0.90 -> 0.999 over 40 years, then falls back over 40 years")
N,s=100.0,1.0
path=[0.90+(0.999-0.90)*t/40 for t in range(41)]+[0.999-(0.999-0.90)*t/40 for t in range(1,41)]
for t,r in enumerate(path):
    N,s,c,det=step(N,s,r,P)
    if t%8==0 or t in (40,):
        print("  year %2d  reliability %.3f  checkers %6.1f  skill %.2f  detection rate %.3f"%(t,r,N,s,det))

print("\nexpected harm per year (routine errors missed + a systematic error left undetected), volume 1000, systematic cost 500")
for r in (0.95,0.97,0.98,0.985,0.99,0.993,0.995,0.999):
    N,s,c,det,pd=steady(r,P)
    routine=(1-r)*(1-min(1,c*s*min(1,N/50)))*1000
    systematic=0.2*math.exp(-det)*500
    print("  %6.3f  routine %6.1f  systematic %6.1f  total %6.1f"%(r,routine,systematic,routine+systematic))

print("\nwhat moves the threshold (first reliability at which checkers fall below 10):")
def thresh(P):
    for r in [0.95+0.0005*i for i in range(100)]:
        if steady(r,P)[0]<10: return r
    return None
for label,mod in (("baseline",{}),("drills keep practice at 0.3",{"drill":0.3}),
                  ("independent training floor (demand 0.3)",{"demand_floor":0.3}),
                  ("both",{"drill":0.3,"demand_floor":0.3}),
                  ("more jobs (J 200)",{"J":200}),("slower attrition (a 0.03)",{"a":0.03}),
                  ("stronger mentoring (g 1.5)",{"g":1.5})):
    Q=dict(P); Q.update(mod); print("  %-42s %s"%(label, thresh(Q)))
