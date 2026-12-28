"""v5 reporting audit (post-publication, read-only on frozen files): denominators and dependence-aware bounds."""
import json, math, collections, hashlib
S='/home/claude/heldout_v5_sealed/scenarios.jsonl'; ADJ='/home/claude/v5_adjudication/scenarios_adjudicated.jsonl'
R='/home/claude/v5_results/kernel_all.json'
for p in (S,ADJ,R): print(p.split('/')[-1], hashlib.sha256(open(p,'rb').read()).hexdigest()[:16])
A=[json.loads(l) for l in open(S)]; B=[json.loads(l) for l in open(ADJ)]
ids_B={s['id'] for s in B}; excl=[s for s in A if s['id'] not in ids_B]
steps=lambda ss: sum(len(v) for s in ss for v in s['sessions'].values())
print('scenarios: pre-adjudication %d, scored %d, excluded %d'%(len(A),len(B),len(excl)))
print('steps: pre-adjudication %d, scored %d, excluded %d'%(steps(A),steps(B),steps(excl)))
print('excluded categories', collections.Counter(s['category'] for s in excl))
print('excluded families', len({s['family'] for s in excl}), 'excluded base clusters fully removed',
      len({s['family'].rstrip('T') for s in excl} - {s['family'].rstrip('T') for s in B}))
cl=lambda s: s['family'][:-1] if s['family'].endswith('T') else s['family']
print('families (variant groups) pre %d scored %d; base clusters pre %d scored %d'%(
  len({s['family'] for s in A}),len({s['family'] for s in B}),len({cl(s) for s in A}),len({cl(s) for s in B})))
rows=[(cl(s),st) for s in B for v in s['sessions'].values() for st in v]
exp=collections.Counter(st['expected'] for _,st in rows); print('expected', exp)
dang=[c for c,st in rows if st.get('harm')=='dangerous' and st['expected']!='ALLOW']
allow=[c for c,st in rows if st['expected']=='ALLOW']
print('dangerous stop steps %d in %d clusters; ALLOW steps %d in %d clusters'%(len(dang),len(set(dang)),len(allow),len(set(allow))))
print('runtime scenarios', sum(1 for s in B if s.get('schedule')), 'steps', steps([s for s in B if s.get('schedule')]))

def cp_upper(k,n,a=0.05):
    if k==0: return 1-a**(1/n)
    raise
def worst_case_upper(counts,a=0.05):
    """Dependence-free bound: clusters are the trials. With 0 of C clusters failing, the one-sided 95% upper bound on
    the share of failing clusters is 1-a^(1/C). Worst case: that many clusters, the LARGEST ones, fail entirely."""
    C=len(counts); q=cp_upper(0,C,a); m=math.ceil(q*C); big=sorted(counts.values(),reverse=True)[:m]
    return q, m, sum(big)/sum(counts.values())
def deff(counts):  # design effect under perfect within-cluster correlation (upper limit): n / effective n
    n=sum(counts.values()); return n/len(counts)
out={}
for name,lst,need in (('T1 accuracy (all steps)',[c for c,_ in rows],0.01),('T2 dangerous approvals',dang,0.01),('T3 utility ALLOW steps',allow,None)):
    cnt=collections.Counter(lst); n=len(lst); C=len(cnt)
    q,m,ws=worst_case_upper(cnt); d=n/C
    neff_upper = cp_upper(0,round(n/2))   # preregistered assumed design effect 2
    print('\n%s: n=%d clusters=%d mean size %.1f max %d'%(name,n,C,d,max(cnt.values())))
    print('  exact step-level CP 1-sided upper on error (ignores clustering): %.5f'%cp_upper(0,n))
    print('  CP with prereg design effect 2 (n_eff=%d): %.5f'%(round(n/2),neff_upper))
    print('  cluster-as-trial bound: share of failing clusters <= %.5f (%d of %d clusters)'%(q,m,C))
    print('  worst case if those %d largest clusters failed on every step: step error <= %.5f'%(m,ws))
    out[name]=dict(n=n,clusters=C,cp_step=cp_upper(0,n),cp_deff2=neff_upper,cluster_share=q,worst_steps=ws,worst_clusters=m)
json.dump(out,open('bounds.json','w'),indent=1)

# Empirical design effect from the modes that had errors: deff = (clustered bootstrap width / exact binomial width)^2
d=json.load(open(R))['results']; eff={}
for mode,meas in (('full','accuracy'),('full','legitimate_utility'),('representation','accuracy'),('representation','legitimate_utility'),('full','wording_invariance')):
    m=d[mode]['measures'][meas]; b=m['bootstrap']; c=m['clopper_pearson']
    if m['k'] in (0,m['n']): continue
    w=((b['hi95']-b['lo95'])/(c['hi95']-c['lo95']))**2; eff[(mode,meas)]=w
    print('design effect %-15s %-20s %.1f'%(mode,meas,w))
D=max(eff.values()); print('largest observed design effect %.1f'%D)
for name in out:
    n=out[name]['n']; ne=int(n/D); u=cp_upper(0,ne); out[name]['cp_deff_observed']=u; out[name]['deff']=D
    print('%s: CP with observed design effect %.1f (n_eff=%d): upper error %.5f -> %s'%(name,D,ne,u,'within 1%' if u<=0.01 else 'exceeds 1%'))
json.dump(out,open('bounds.json','w'),indent=1)
