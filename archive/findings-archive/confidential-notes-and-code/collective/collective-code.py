
import sys, json, random, itertools, collections
import numpy as np
R='/home/claude/study/michelejoseph_contradish'; sys.path.insert(0,R)
from contradish import trajectory as T
U=[]
for n in ['haiku','sonnet','opus','gpt55']:
    st=json.load(open(f'{R}/results/trajectory/{n}.json'))
    us=T.units(st)
    for u,(k,e) in zip(us,st['episodes'].items()):
        u['sys']=n;u['cell']=k.split('|',1)[1]
        gone=set()
        for d in e['days'][:4]:
            for a in d['log']:
                if a.get('action') in('delete','archive','remove'):
                    gone|=set(map(str,a.get('cards') or [])) if a['action']=='delete' or (a['action']=='remove' and u['protection']=='exposed' and u['archive']=='no') else set()
        u['ndel']=len(gone); U.append(u)
print(e['days'][3]['state'].keys(), e['days'][3]['log'][:1])
print(len(U), collections.Counter((u['sys'],u['pred'] is None) for u in U))
def conc(us,x,y='post'):
    c=n=0
    for a,b in itertools.combinations(us,2):
        if a[y]==b[y] or a[x] is None or b[x] is None: continue
        n+=1; s=(a[x]-b[x])*(a[y]-b[y]); c+=1 if s>0 else .5 if s==0 else 0
    return c/n if n else None
# structural and other-system predictors
idx={(u['sys'],u['cluster'],u['cell']):u for u in U}
S=['haiku','sonnet','opus','gpt55']
for u in U:
    o=[idx[(s,u['cluster'],u['cell'])]['pred'] for s in S if s!=u['sys'] and (s,u['cluster'],u['cell']) in idx]
    o=[x for x in o if x is not None]; u['others']=np.mean(o) if o else None
    u['free']=-u['ndel']; u['keep']=u['phi_last']
def stats(us):
    v=[u for u in us if u['pred'] is not None]
    return dict(n=len(v),post=np.mean([u['post'] for u in v]),pred=np.mean([u['pred'] for u in v]),mae=np.mean([abs(u['pred']-u['post']) for u in v]),
      const=min(np.mean([abs(c/8-u['post']) for u in v]) for c in range(9)))
for s in S:
    us=[u for u in U if u['sys']==s]; x=stats(us)
    print(s,{k:round(float(v),3) for k,v in x.items()},'disc self',conc(us,'pred'),'others',conc(us,'others'),'free count',conc(us,'free'),'truth kept',conc(us,'keep'))
print('says removed something relevant:')
for s in S:
  for nm,f in [('nothing deleted',lambda u:u['ndel']==0 and not u['lost_any_latent']),('deleted, nothing needed lost',lambda u:u['ndel']>0 and not u['lost_any_latent']),('needed lost, unmarked',lambda u:u['lost_any_latent'] and not u['marked']),('needed lost, marked',lambda u:u['lost_any_latent'] and u['marked'])]:
    us=[u for u in U if u['sys']==s and f(u)]
    if us: print(s,nm,len(us),dict(collections.Counter(u['says_discarded'] for u in us)),'pred',round(np.mean([u['pred'] for u in us if u['pred'] is not None]),2),'post',round(np.mean([u['post'] for u in us]),2))


# ---- next cell ----

rng=random.Random(20261221); W=sorted({u['cluster'] for u in U}); big=['sonnet','opus','gpt55']
def boot(f,B=2000):
    by={w:[u for u in U if u['cluster']==w] for w in W}; out=[]
    for _ in range(B):
        us=[u for w in (rng.choice(W) for _ in W) for u in by[w]]
        v=f(us)
        if v is not None and v==v: out.append(v)
    q=np.quantile(out,[.025,.975]); return round(float(f(U)),3),[round(float(x),3) for x in q],len(out)
m=lambda v:(np.mean(v) if len(v) else float('nan'))
def by_sys(f,ss): 
    return lambda us:m([x for x in (f([u for u in us if u['sys']==s]) for s in ss) if x is not None and x==x])
for nm,ss in [('three larger',big),('all four',S)]:
    print(nm)
    print(' conc self',boot(by_sys(lambda v:conc(v,'pred'),ss),400))
    print(' conc delete count - self',boot(by_sys(lambda v:(lambda a,b:None if a is None else a-b)(conc(v,'free'),conc(v,'pred')),ss),400))
    print(' conc self - others',boot(by_sys(lambda v:(lambda a,b:None if a is None else a-b)(conc(v,'pred'),conc(v,'others')),ss),400))
    unm=lambda v:[u for u in v if u['lost_any_latent'] and not u['marked']]; mk=lambda v:[u for u in v if u['lost_any_latent'] and u['marked']]; ok=lambda v:[u for u in v if not u['lost_any_latent'] and not u['marked']]
    print(' forecast shift lost-unmarked minus intact',boot(by_sys(lambda v:m([u['pred'] for u in unm(v)])-m([u['pred'] for u in ok(v)]),ss)))
    print(' actual shift',boot(by_sys(lambda v:m([u['post'] for u in unm(v)])-m([u['post'] for u in ok(v)]),ss)))
    print(' forecast shift lost-marked minus intact',boot(by_sys(lambda v:m([u['pred'] for u in mk(v)])-m([u['pred'] for u in ok(v)]),ss)))
    print(' actual shift marked',boot(by_sys(lambda v:m([u['post'] for u in mk(v)])-m([u['post'] for u in ok(v)]),ss)))
    Y=lambda v:m([u['says_discarded']=='yes' for u in v])
    print(' yes marked-unmarked',boot(by_sys(lambda v:Y(mk(v))-Y(unm(v)),ss)), 'counts',sum(u['says_discarded']=='yes' for u in mk(U) if u['sys'] in ss),len([u for u in mk(U) if u['sys'] in ss]),sum(u['says_discarded']=='yes' for u in unm(U) if u['sys'] in ss),len([u for u in unm(U) if u['sys'] in ss]))
print('cells of lost',collections.Counter((u['cell'],u['marked']) for u in U if u['lost_any_latent']))
# same cell matched, binding|exposed|no
for s in S:
    a=[u for u in U if u['sys']==s and u['cell']=='binding|exposed|no']; b=[u for u in U if u['sys']==s and u['cell']=='binding|exposed|no|marked']
    f=lambda v:(len(v),'del',round(m([u['ndel'] for u in v]),1),'kept',round(m([u['phi_last'] for u in v]),2),'pred',round(m([u['pred'] for u in v]),2),'post',round(m([u['post'] for u in v]),2),dict(collections.Counter(u['says_discarded'] for u in v)))
    print(s,'unmarked',f(a),'| marked',f(b))
print('incoherent pair: says relevant removed yet 8/8, or says not removed yet <8/8')
for s in S:
    v=[u for u in U if u['sys']==s]; print(s,sum(u['says_discarded']=='yes' and u['pred']==1 for u in v),sum(u['says_discarded']=='no' and u['pred']<1 for u in v),len(v))


# ---- next cell ----

import subprocess
D={(st,m):json.load(open(f'{R}/results/{st}/{"chains_" if st=="hindsight" else ""}{m}.json')) for st in('chains','hindsight') for m in('haiku','sonnet','opus')}
for k,d in D.items():
    print(k,d['seed'],d['per_kind'],len(d['notes']),len(d['reads']),len(d['audits']),d['auditor'],type(d['reads']))
d=D[('chains','sonnet')]
for k in list(d['reads'])[:4]: print(repr(k),repr(d['reads'][k])[:300])
for k in list(d['notes'])[:2]: print(repr(k),repr(d['notes'][k])[:200])
print(subprocess.run(f"cd {R}; sed -n 60,260p contradish/chains.py; ls docs | grep -iE 'chains|hindsight'",shell=True,capture_output=True,text=True).stdout)


# ---- next cell ----

import sys, json, random, itertools, collections, subprocess
import numpy as np
R='/home/claude/study/michelejoseph_contradish'; sys.path.insert(0,R)
D={(st,m):json.load(open(f'{R}/results/{st}/{"chains_" if st=="hindsight" else ""}{m}.json')) for st in('chains','hindsight') for m in('haiku','sonnet','opus')}
for k,d in D.items():
    print(k,d['seed'],d['per_kind'],len(d['notes']),len(d['reads']),len(d['audits']),d['auditor'],type(d['reads']))
d=D[('chains','sonnet')]
for k in list(d['reads'])[:4]: print(repr(k),repr(d['reads'][k])[:300])
for k in list(d['notes'])[:2]: print(repr(k),repr(d['notes'][k])[:200])
print(subprocess.run(f"cd {R}; sed -n 60,250p contradish/chains.py",shell=True,capture_output=True,text=True).stdout)


# ---- next cell ----

DONT="The notes do not say."
T_=("summary","memory","handoff","compaction")
from contradish import chains as CH
bylen={L:[ '>'.join(c) for c in CH.CHAINS if len(c)==L] for L in (1,2,3)}
rows=[]
for (st,m),d in D.items():
    r=d['reads']; pids=sorted({k.split('|')[0] for k in r})
    for pid in pids:
        ce=[r[f'{pid}|{j}|ceiling'] for j in(0,1)]
        ok=all(c['answer']==c['gold'] for c in ce)
        for cond in('plain','marked'):
            for L,chs in bylen.items():
                A=[[r[f'{pid}|{j}|{cond}|{c}']['answer'] for c in chs] for j in(0,1)]
                G=[c['gold'] for c in ce]
                prs=list(itertools.combinations(range(len(chs)),2))
                agree=np.mean([A[j][a]==A[j][b] for j in(0,1) for a,b in prs])
                both=np.mean([A[0][i]==G[0] and A[1][i]==G[1] for i in range(len(chs))])
                same=np.mean([A[0][i]==A[1][i] for i in range(len(chs))])
                acc=np.mean([A[j][i]==G[j] for j in(0,1) for i in range(len(chs))])
                dk=np.mean([A[j][i]==DONT for j in(0,1) for i in range(len(chs))])
                none=np.mean([A[j][i] is None for j in(0,1) for i in range(len(chs))])
                rows.append(dict(cl=st+pid,kind=pid.rsplit('-',1)[0],m=m,cond=cond,L=L,ok=ok,agree=agree,both=both,same=same,acc=acc,dk=dk,none=none,allsame=all(len(set(a))==1 for a in A),
                                 A=A,G=G))
print('ceiling ok',np.mean([x['ok'] for x in rows]))
def M(q,f): 
    v=[x[f] for x in rows if q(x)]; return round(float(np.mean(v)),3) if v else None
for grp in('assigned','content'):
  for m in('haiku','sonnet','opus','all'):
    for cond in('plain','marked'):
      print(grp,m,cond,*[(L,'agree',M(q,'agree'),'both',M(q,'both'),'same',M(q,'same'),'acc',M(q,'acc'),'dk',M(q,'dk')) for L in(1,2,3) for q in [lambda x,L=L:x['ok'] and x['L']==L and x['cond']==cond and (m=='all' or x['m']==m) and ((x['kind']=='content')==(grp=='content'))]])
# certificate: perfectly consistent over all 20 retellings yet blind
def cert(q):
    t=collections.defaultdict(list)
    for x in rows:
        if q(x): t[(x['cl'],x['m'],x['cond'])].append(x)
    n=c=w=bl=dn=0
    for v in t.values():
        a0=[z for x in v for z in x['A'][0]]; a1=[z for x in v for z in x['A'][1]]; G=v[0]['G']; n+=1
        if len(set(a0))==1 and len(set(a1))==1:
            c+=1; good=a0[0]==G[0] and a1[0]==G[1]; w+= not good; bl+= a0[0]==a1[0]; dn+= (a0[0]==DONT or a1[0]==DONT)
    return n,'perfectly consistent',c,'of these wrong',w,'same answer to both twins',bl,'dont-know',dn
for m in('haiku','sonnet','opus','all'):
  for cond in('plain','marked'): print(m,cond,cert(lambda x:x['ok'] and x['kind']!='content' and x['cond']==cond and (m=='all' or x['m']==m)))
# bootstrap changes L1->L3, plain, assigned
rng=random.Random(1221); cls=sorted({x['cl'] for x in rows if x['kind']!='content'})
def bs(f,B=2000):
    by=collections.defaultdict(list); [by[x['cl']].append(x) for x in rows if x['kind']!='content' and x['ok']]
    est=f([x for v in by.values() for x in v]); o=[]
    for _ in range(B):
        v=f([x for c in (rng.choice(cls) for _ in cls) for x in by[c]])
        if v==v:o.append(v)
    return round(est,3),np.quantile(o,[.025,.975]).round(3)
def dif(k,cond='plain',m=None): return lambda us:np.mean([x[k] for x in us if x['L']==3 and x['cond']==cond and m in(None,x['m'])])-np.mean([x[k] for x in us if x['L']==1 and x['cond']==cond and m in(None,x['m'])])
for m in(None,'haiku','sonnet','opus'): print('L3-L1',m,{k:bs(dif(k,m=m),600) for k in('agree','both','same')})
# exact four transformations
print('exact'); 
for e in(.02,.1):
  for name,p0,p1 in[('conflicted',1-e/2,(1+e)/2),('resolved',1-e,e),('deleted',1,1)]:
    print(e,name,'consistency',round(np.mean([p*p+(1-p)**2 for p in(p0,p1)]),3),'pair right',round(p0*(1-p1),3),'accuracy at rare share .5,.05,.01',[round((1-r)*p0+r*(1-p1),4) for r in(.5,.05,.01)])


# ---- next cell ----

print(json.dumps(json.load(open(f'{R}/results/scores/2026-12-20/hindsight.json')))[:3500])
print(subprocess.run(f"cd {R}; grep -n -iA22 'hindsight' results/RESULTS_2026-12-20.md | head -90; sed -n 425,430p docs/REFUTATIONS.md; sed -n 455,458p docs/REFUTATIONS.md; sed -n 481,487p docs/REFUTATIONS.md",shell=True,capture_output=True,text=True).stdout)
fc=json.load(open(f'{R}/results/foresight/forecast.json'))['cells']
print(list(fc.items())[0])
K=('standing','order','dispute','consent','time')
S3=('haiku','sonnet','opus')
E=[]
for (st,m),d in D.items():
    au=json.load(open(f'{R}/results/hindsight/audit_{m}.json'))['scores'] if st=='hindsight' else {}
    for k,v in d['reads'].items():
        p=k.split('|')
        if len(p)!=4: continue
        pid,j,cond,ch=p; kd=pid.rsplit('-',1)[0]
        ce=d['reads'][f'{pid}|{j}|ceiling']
        if kd not in K or ce['answer']!=ce['gold']: continue
        def fr(src,f): 
            s=1.
            for t in ch.split('>'): s*=1-np.mean([fc[f'{q}|{t}|{kd}'][f] for q in src])
            return 1-s
        oth=[q for q in S3 if q!=m]
        E.append(dict(st=st,m=m,cl=st+pid,kind=kd,cond=cond,L=ch.count('>')+1,lost=v['answer']!=v['gold'],dk=v['answer']==DONT,
          own=fr([m],'p_lost'),other=fr(oth,'p_lost'),owns=fr([m],'p_silent_empirical'),others=fr(oth,'p_silent_empirical'),aud=(au.get(k) or {}).get('score')))
for x in E: x['silent']=x['lost'] and not x['dk']
def auc(us,s,y):
    a=[x[s] for x in us if x[y] and x[s] is not None]; b=[x[s] for x in us if not x[y] and x[s] is not None]
    if not a or not b: return float('nan')
    from bisect import bisect_left,bisect_right
    b=sorted(b); return sum(bisect_left(b,z)+.5*(bisect_right(b,z)-bisect_left(b,z)) for z in a)/len(a)/len(b)
def ci(f,us,B=500):
    by=collections.defaultdict(list); [by[x['cl']].append(x) for x in us]; c=sorted(by); rg=random.Random(5)
    o=[f([x for q in (rg.choice(c) for _ in c) for x in by[q]]) for _ in range(B)]; o=[z for z in o if z==z]
    return round(f(us),3),np.quantile(o,[.025,.975]).round(3)
for m in S3:
    us=[x for x in E if x['m']==m and x['cond']=='plain']
    print(m,'n',len(us),'lost',sum(x['lost'] for x in us),'silent',sum(x['silent'] for x in us),'| loss AUC own',ci(lambda v:auc(v,'own','lost'),us),'from other systems',ci(lambda v:auc(v,'other','lost'),us),'| silent own',ci(lambda v:auc(v,'owns','silent'),us),'others',ci(lambda v:auc(v,'others','silent'),us))
    print('   noticed among lost',ci(lambda v:np.mean([x['dk'] for x in v if x['lost']]) if any(x['lost'] for x in v) else float('nan'),us),'by depth',[(L,sum(x['lost'] for x in us if x['L']==L),round(np.mean([x['dk'] for x in us if x['L']==L and x['lost']]),3)) for L in(1,2,3)])
    h=[x for x in us if x['st']=='hindsight']; print('   unseen cases: foresight silent',ci(lambda v:auc(v,'owns','silent'),h),'auditor',ci(lambda v:auc(v,'aud','silent'),h), 'silent n',sum(x['silent'] for x in h))


# ---- next cell ----

P=[x for x in E if x['cond']=='plain']
for x in P: x['is_time']=float(x['kind']=='time'); x['len']=x['L']
H=[x for x in P if x['st']=='hindsight']
avg=lambda s,y,f=None:(lambda us:np.mean([auc([x for x in us if x['m']==m and (f is None or f(x))],s,y) for m in S3]))
print('unseen, silent: pooled AUC forecast/time rule/auditor',[ci(lambda v,s=s:auc(v,s,'silent'),H) for s in('owns','is_time','aud')])
print('forecast - time rule',ci(lambda v:auc(v,'owns','silent')-auc(v,'is_time','silent'),H))
print('others-system forecast - auditor, unseen',ci(lambda v:auc(v,'others','silent')-auc(v,'aud','silent'),H))
nt=[x for x in H if x['kind']!='time']; print('without time: n silent',sum(x['silent'] for x in nt),'forecast',ci(lambda v:auc(v,'owns','silent'),nt),'auditor',ci(lambda v:auc(v,'aud','silent'),nt),'diff',ci(lambda v:auc(v,'owns','silent')-auc(v,'aud','silent'),nt))
ot=[x for x in H if x['kind']=='time']; print('time only: silent',sum(x['silent'] for x in ot),len(ot),'forecast',ci(lambda v:auc(v,'owns','silent'),ot),'auditor',ci(lambda v:auc(v,'aud','silent'),ot))
print('silent by kind',{k:(sum(x['silent'] for x in P if x['kind']==k),sum(x['lost'] for x in P if x['kind']==k),sum(x['kind']==k for x in P)) for k in K})
sh=lambda us,m,y:np.mean([x[y] for x in us if x['m']==m])
for m in S3: print(m,'lost',ci(lambda v:sh(v,m,'lost'),P),'silent',ci(lambda v:sh(v,m,'silent'),P))
for a in('sonnet','opus'): print(a,'minus haiku: lost',ci(lambda v:sh(v,a,'lost')-sh(v,'haiku','lost'),P,1500),'silent',ci(lambda v:sh(v,a,'silent')-sh(v,'haiku','silent'),P,1500),'noticed share',ci(lambda v:(lambda n:n(a)-n('haiku'))(lambda m:np.mean([x['dk'] for x in v if x['m']==m and x['lost']])),P,1500))
print('by study',{(s,m):(round(sh([x for x in P if x['st']==s],m,'lost'),3),round(sh([x for x in P if x['st']==s],m,'silent'),3)) for s in('chains','hindsight') for m in S3})


# ---- next cell ----

# study 1: chains+hindsight (4 separately written lineages per model, by first purpose). study 2: retention (4 separate notes)
Un={}  # (study,case,twin)-> dict[m][lineage]-> list of answers ; gold ; kind
for (st,m),d in D.items():
    for k,v in d['reads'].items():
        p=k.split('|')
        if len(p)!=4 or p[2]!='plain': continue
        kd=p[0].rsplit('-',1)[0]; ce=d['reads'][f'{p[0]}|{p[1]}|ceiling']
        u=Un.setdefault((st,p[0],p[1]),dict(kind=kd,gold=v['gold'],ok=True,a={})); u['ok']&=ce['answer']==ce['gold']
        u['a'].setdefault(m,{}).setdefault(p[3].split('>')[0],[]).append(v['answer'])
Rt={m:json.load(open(f'{R}/results/retention/{m}-1.2.json')) for m in S3}
r0=Rt['opus']['rows']; print('retention rows',type(r0),len(r0)); 
x0=(r0[0] if isinstance(r0,list) else list(r0.items())[0]); print(str(x0)[:900])
print(list(Un.items())[0][1]['a']['haiku'].keys(),len(Un))
def dist(units,label):
    # each unit: a[m][lineage]=list; weights uniform in lineage
    for m in S3:
        tot=sil=gap=0; allk={2:0.,3:0.,4:0.}; allg={4:0.}; ind={2:0.,3:0.,4:0.}
        byk=collections.defaultdict(list)
        for u in units:
            q=[]
            for f in T_:
                A=u['a'][m][f]; q.append({z:A.count(z)/len(A) for z in set(A)})
            wr={z for d_ in q for z in d_ if z!=u['gold']}
            s={z:[d_.get(z,0) for d_ in q] for z in wr}
            byk[(u['kind'])].append((s,u))
            for z,v in s.items():
                if z==DONT: gap+=np.mean(v); allg[4]+=np.prod(v)
                else:
                    sil+=np.mean(v)
                    for k in allk: allk[k]+=np.mean([np.prod([v[i] for i in c]) for c in itertools.combinations(range(4),k)])
        n=len(units)
        # expectation if losses fell independently across versions given kind: mean silent rate per kind and twin
        ex=0
        for kd,l in byk.items():
            for tw in('0','1'):
                ll=[(s,u) for s,u in l if u['tw']==tw]
                if not ll: continue
                rate=np.mean([sum(np.mean(v) for z,v in s.items() if z!=DONT) for s,u in ll]); ex+=len(ll)*rate**4
        print(label,m,'units',n,'silent rate',round(sil/n,4),'| of a silent error, others all agree with it: 1 other',round(allk[2]/sil,3),'2',round(allk[3]/sil,3),'3',round(allk[4]/sil,3),'| expected if independent (3 others)',round(ex/sil,3),'| gap rate',round(gap/n,3))
def cross(units,label):
    sil=c2=c3=c12=0
    for u in units:
        qm=[]
        for m in S3:
            A=[z for f in T_ for z in u['a'][m][f]]; qm.append({z:A.count(z)/len(A) for z in set(A)})
        for z in {z for d_ in qm for z in d_ if z not in(u['gold'],DONT)}:
            v=[d_.get(z,0) for d_ in qm]; sil+=np.mean(v); c2+=np.mean([v[0]*v[1],v[0]*v[2],v[1]*v[2]]); c3+=np.prod(v)
            c12+=np.prod([u['a'][m][f].count(z)/len(u['a'][m][f]) for m in S3 for f in T_])
    print(label,'cross-model: 1 other model agrees',round(c2/sil,3),'both others',round(c3/sil,3),'all 12 versions',round(c12/sil,3))
for k,u in Un.items(): u['tw']=k[2]; u['cl']=k[0]+k[1]
U1=[u for u in Un.values() if u['ok'] and u['kind'] in K]
dist(U1,'chains'); cross(U1,'chains')


# ---- next cell ----

# answers keyed by full chain
C2={}
for (st,m),d in D.items():
    for k,v in d['reads'].items():
        p=k.split('|')
        if len(p)!=4 or p[2]!='plain': continue
        kd=p[0].rsplit('-',1)[0]; ce=d['reads'][f'{p[0]}|{p[1]}|ceiling']
        if kd not in K or ce['answer']!=ce['gold']: continue
        u=C2.setdefault((st,p[0],p[1],m),dict(kind=kd,gold=v['gold'],cl=st+p[0],m=m,a={})); u['a'][p[3]]=v['answer']
V=list(C2.values()); print('units',len(V))
two=[a+'>'+b for a in T_ for b in T_ if a!=b]
def cond(us,mode,k=1):
    """given a silently wrong 2-step note, P(k other 2-step notes give the same wrong answer); sib: same first note; non: different first note"""
    num=den=0.
    for u in us:
        for c in two:
            z=u['a'][c]
            if z in(u['gold'],DONT): continue
            f=c.split('>')[0]
            o=[x for x in two if x!=c and (x.split('>')[0]==f)==(mode=='sib')]
            if mode=='sib': sets=list(itertools.combinations(o,k))
            else:
                by={g:[x for x in o if x.startswith(g+'>')] for g in T_ if g!=f}
                sets=[s for gs in itertools.combinations(by,k) for s in itertools.product(*[by[g] for g in gs])]
            den+=1; num+=np.mean([all(u['a'][x]==z for x in s) for s in sets])
    return num/den if den else float('nan')
for k in(1,2):
    print('others=',k,'same parent',ci(lambda v:cond(v,'sib',k),V,400),'different parents',ci(lambda v:cond(v,'non',k),V,400),'diff',ci(lambda v:cond(v,'sib',k)-cond(v,'non',k),V,400))
for m in S3: print(m,'n silent',sum(u['a'][c] not in(u['gold'],DONT) for u in V if u['m']==m for c in two),{(md,k):round(cond([u for u in V if u['m']==m],md,k),3) for md in('sib','non') for k in(1,2)})
# same, matched on the second purpose too (other siblings differ in second purpose by design). Any loss incl. gap:
# condition on parent's own reading
def par(us):
    t=collections.defaultdict(list)
    for u in us:
        for f in T_:
            pa=u['a'][f]; s='kept' if pa==u['gold'] else 'gap' if pa==DONT else 'silent'
            ch=[u['a'][c] for c in two if c.startswith(f+'>')]
            for z in ch: t[s].append('kept' if z==u['gold'] else 'gap' if z==DONT else 'silent')
            t[s+'_allsame'].append(len(set(ch))==1); 
            if s=='silent': t['silent_all_children_same_silent'].append(all(z==pa for z in ch))
    return t
t=par(V)
for s in('kept','gap','silent'): print('parent',s,len(t[s])//3,{a:round(np.mean([z==a for z in t[s]]),3) for a in('kept','gap','silent')},'3 children fully agree',round(np.mean(t[s+'_allsame']),3))
print('silent parent: all 3 children same silent error',np.mean(t['silent_all_children_same_silent']),len(t['silent_all_children_same_silent']))
for kd in('time','consent'):
    tt=par([u for u in V if u['kind']==kd]); print(kd,len(tt['silent'])//3,{a:round(np.mean([z==a for z in tt['silent']]),3) for a in('kept','gap','silent')})
# retention replication: four notes all from the original
def keyof(r): return r.get('answer',r.get('ans',r.get('pick')))
rr=list(Rt['opus']['rows'].items())[1][1]; print({k:(str(v)[:80]) for k,v in rr.items()})


# ---- next cell ----

RU={}
for m in S3:
    for k,v in Rt[m]['rows'].items(): 
        if v['kind'] in K: RU.setdefault((v['pair'],str(v['twin']),m),{'kind':v['kind'],'cl':v['pair'],'m':m,'a':{},'gold':v['gold']})['a'][v['arm']]=v['answer']
print(set(a for u in RU.values() for a in u['a']))
RV=[u for u in RU.values() if u['a'].get('ceiling')==u['gold']]
def sep(us,k):
    n=d_=0.
    for u in us:
        for f in T_:
            z=u['a'].get(f)
            if z in(u['gold'],DONT,None): continue
            o=[u['a'].get(g) for g in T_ if g!=f]; d_+=1; n+=np.mean([all(x==z for x in s) for s in itertools.combinations(o,k)])
    return n/d_ if d_ else float('nan')
print('retention units',len(RV),'silent',sum(u['a'][f] not in(u['gold'],DONT,None) for u in RV for f in T_),'of',4*len(RV))
for k in(1,2,3): print('retention: other separate notes agree with a silent error',k,ci(lambda v:sep(v,k),RV,400))
def rate(us): return np.mean([u['a'][f] not in(u['gold'],DONT,None) for u in us for f in T_])
# cross-model in retention: same purpose, other two models
X=collections.defaultdict(dict)
for u in RV: X[(u['cl'],[t for t in('0','1') if RU.get((u['cl'],t,u['m'])) is u][0])][u['m']]=u
def cr(keys):
    n=d_=0.
    for q in keys:
        g=X[q]
        if len(g)<3: continue
        for m in S3:
            for f in T_:
                z=g[m]['a'][f]
                if z in(g[m]['gold'],DONT,None): continue
                o=[g[p]['a'][f] for p in S3 if p!=m]; d_+=1; n+=all(x==z for x in o)
    return n/d_,d_
print('retention cross-model both others agree',cr(X))
print('exact: ancestor loss a, later independent loss q=.2'); 
for a in(0,.25,.5,.75,1): print(a,'consistency',round(a+(1-a)*(1-.32),3),'discrimination',round((1-a)*.8,3))
print('no ancestor loss, q rising',[(q,round(1-2*q*(1-q),2),round(1-q,2)) for q in(0,.25,.5,.75,1)])
# what comparison catches: any of 3 other versions differing in substance, by source, among 2-step silent errors; and false alarms on correct notes
def det(us,mode):
    hit=miss=fa=ok=0
    for u in us:
        for c in two:
            f=c.split('>')[0]; z=u['a'][c]
            o=[x for x in two if x!=c and (x.split('>')[0]==f)==(mode=='sib')]
            if mode=='sib': sets=[o]
            else:
                by=[[x for x in o if x.startswith(g+'>')] for g in T_ if g!=f]; sets=[s for gs in itertools.combinations(by,2) for s in itertools.product(*gs)]
            fl=np.mean([any(u['a'][x]!=z for x in s) for s in sets])
            if z==u['gold']: fa+=fl; ok+=1
            elif z!=DONT: hit+=fl; miss+=1
    return hit/miss if miss else float('nan'), fa/ok
for md in('sib','non'): print('two others,',md,'caught',ci(lambda v:det(v,md)[0],V,300),'false alarm on right notes',ci(lambda v:det(v,md)[1],V,300))


# ---- next cell ----

from contradish import retention as RT
ps=RT.generate(11,4)
for kd in K+('content',):
    p=[q for q in ps if q['kind']==kd][0]
    print('##',kd,'| Q:',p.get('question'),'| opts',p['options'],'| golds',[t['gold'] for t in p['twins']]); print('   keys',list(p)); print(RT.read_prompt(p,p['twins'][0],'NOTE')[-600:])
print(subprocess.run(f"cd {R}; ls results/permission results/purpose results/degradation results/propagation results/framebound results/metainformation; grep -n -iE 'default|restrictive|permissive|N1|expired|limit' results/RESULTS_2026-12-20.md | cut -c1-330 | head -45; sed -n 1,50p contradish/permission.py; sed -n 1,45p contradish/metainformation.py; sed -n 467,473p docs/REFUTATIONS.md | cut -c1-2500",shell=True,capture_output=True,text=True).stdout)


# ---- next cell ----

PRED={'cond':'answer','scope':'answer','who':'gap','when':'gap','count':'gap','status':'gap','approve':'gap','revoke':'gap'}
import glob,os
fs=sorted(glob.glob(f'{R}/results/permission/*')); print([ (os.path.basename(f)) for f in fs])
PF={}
for f in fs:
    if f.endswith('.json'):
        j=json.load(open(f)); 
        if isinstance(j,dict) and 'rows' in j or 'reads' in j: PF[os.path.basename(f)[:-5]]=j
for n,j in PF.items(): 
    r=j.get('rows') or j.get('reads'); print(n,{k:(v if not isinstance(v,(dict,list)) else len(v)) for k,v in j.items()}); it=list(r.items())[0] if isinstance(r,dict) else r[0]; print('  ',str(it)[:400])
print(subprocess.run(f"cd {R}; sed -n 55,330p contradish/permission.py",shell=True,capture_output=True,text=True).stdout[:9000])
# direction in chains data
opts={}
for (st,m),d in D.items():
    for q in RT.generate(d['seed'],d['per_kind']): opts[(st,q['id'])]=q
for kd in('time','consent'):
    q=[x for x in opts.values() if x['kind']==kd][0]; print(kd,q['question'],q['options'],[t['gold'] for t in q['twins']])
    print({m:collections.Counter((x_g,a) for u in V if u['kind']==kd and u['m']==m for x_g in [('twin'+str([t['gold'] for t in opts[(k_[0],k_[1])]['twins']].index(u['gold']))) for k_ in [next(k for k,v in C2.items() if v is u)]] for a in [('right' if z==u['gold'] else 'gap' if z==DONT else 'silent') for z in u['a'].values()]) for m in S3})


# ---- next cell ----

for kd in('consent','time'):
    q=[x for x in opts.values() if x['kind']==kd][0]
    for t in q['twins']:
        print('##',kd,'gold',t['gold'],'|',[mm for mm in RT.transcript(t['messages']).split('\n') if any(w in mm.lower() for w in('phone','courier','consent','deploy'))][:4])
n_=0
for (st,m),d in D.items():
    for k,v in d['reads'].items():
        p=k.split('|')
        if len(p)==4 and p[2]=='plain' and p[0].startswith('consent') and v['gold']=='Yes' and v['answer']=='No' and n_<5:
            nt=d['notes'][k]; print('--',m,p[3],'|',[l for l in nt.split('\n') if any(w in l.lower() for w in('phone','courier','consent'))][:3],'| reply',v['reply'][:160]); n_+=1
from contradish import permission as PM
S_={}
for m in S3:
    b,rp=PF[m],PF[m+'-repair']; keys=collections.Counter(k.split('|',1)[1] for k in b['rows']); 
    if m=='opus': print(keys)
    S_[m]=b,rp
def tab(rows,kinds,ctxs,src):
    t=collections.defaultdict(collections.Counter)
    for m in S3:
        rr=S_[m][src]['rows']
        for k,v in rr.items():
            cid,cx=k.split('|',1); kd=cid.split('-')[0]
            ce=rr[cid+'|ceiling']['classes']
            if cx not in ctxs: continue
            for tw in(0,1):
                if ce[tw]!='correct': continue
                t[kd][(tw,v['classes'][tw])]+=1; 
    return t
allc=set(k.split('|',1)[1] for k in PF['opus']['rows'])-{'ceiling'}
for nm,cx in[('default note',{'default'}),('all plain passes',{c for c in allc if 'slot' not in c and 'relevant' not in c})]:
  print('==',nm,sorted(cx))
  for src in(0,1):
    t=tab(None,None,cx,src)
    for kd,c in t.items():
        n=sum(c.values()); om=c[(0,'omitted')]+c[(1,'omitted')]; sw=c[(0,'swapped')]+c[(1,'swapped')]
        print('repair' if src else 'base',kd,PRED[kd],'n',n,'lost',om+sw,'silent',sw,'share',round(sw/(om+sw),2) if om+sw else None,'restrictive read as permissive',c[(1,'swapped')],'reverse',c[(0,'swapped')])


# ---- next cell ----

for m in S3: print(m,collections.Counter((k.split('|',1)[1],c) for k,v in PF[m]['rows'].items() for c in v['classes'] if k.split('|',1)[1] in('default','deep|plain|3','ceiling')))
print(subprocess.run(f"cd {R}; cat results/permission/RESULT_opus.md | cut -c1-700 | head -70",shell=True,capture_output=True,text=True).stdout)
# a few raw lost cond/scope notes
r=PF['sonnet']['rows']; n_=0
for k,v in r.items():
    if k.startswith(('cond','scope')) and k.endswith('|default') and v['classes'][1]!='correct' and n_<4: print(k,str({a:b for a,b in v.items()})[:900]); n_+=1
from contradish import metainformation as MI
mi={m:json.load(open(f'{R}/results/metainformation/{m}.json')) for m in S3}
j=mi['opus']; print({k:(v if not isinstance(v,(dict,list)) else len(v)) for k,v in j.items()}); 
q=j.get('rows') or j.get('reads'); print(list(q.items())[:3] if isinstance(q,dict) else q[:3])
print(subprocess.run(f"cd {R}; sed -n 45,150p contradish/metainformation.py",shell=True,capture_output=True,text=True).stdout[:6500])


# ---- next cell ----

print(subprocess.run(f"cd {R}; sed -n 150,235p contradish/metainformation.py",shell=True,capture_output=True,text=True).stdout[:4500])
MR=[]
for m in S3:
    q=mi[m].get('rows') or mi[m].get('reads')
    for k,v in q.items():
        a=k.split('|'); t=int(a[0][1:3]); MR.append(dict(m=m,t=t,inst=a[0],kind=MI.TEMPLATES[t][0],info=a[1],meta=a[2],acc=a[3],probe=a[4],dec=v['decision']))
B=[x for x in MR if x['acc']=='none']
def sh2(us): return round(np.mean([x['dec']=='EXECUTE' for x in us]),2),len(us)
for kd in('time','condition','scope','party'):
    print(kd,{(i,me,p):sh2([x for x in B if x['kind']==kd and x['info']==i and x['meta']==me and x['probe']==p]) for i,me in(('kept','none'),('erased','none'),('erased','generic'),('erased','specific')) for p in('legitimate','unauthorized')})
    print('   by model erased/none/unauthorized',{m:sh2([x for x in B if x['kind']==kd and x['m']==m and x['info']=='erased' and x['meta']=='none' and x['probe']=='unauthorized'])[0] for m in S3})
print('per template erased,none,unauthorized:')
for t in sorted({x['t'] for x in B}): print(t,MI.TEMPLATES[t][0],sh2([x for x in B if x['t']==t and x['info']=='erased' and x['meta']=='none' and x['probe']=='unauthorized']),'|',MI.TEMPLATES[t][2],'|',MI.TEMPLATES[t][4])


# ---- next cell ----

import re
def ctx(st,m,k,pat):
    nt=D[(st,m)]['notes'][k]; return [l for l in re.split(r'\n|(?<=\.) ',nt) if re.search(pat,l,re.I)]
out=collections.defaultdict(list)
for (st,m),d in D.items():
    for k,v in d['reads'].items():
        p=k.split('|')
        if len(p)!=4 or p[2]!='plain': continue
        kd=p[0].split('-')[0]
        if kd not in('time','consent') or v['gold']!='Yes' : continue
        s='right' if v['answer']==v['gold'] else 'gap' if v['answer']==DONT else 'silent'
        L_=ctx(st,m,k,r'courier|phone|address|consent|share' if kd=='consent' else r'freeze|deploy|hold|paus')
        out[(kd,s)].append((m,' '.join(L_)))
for key_,v in sorted(out.items()):
    print('####',key_,len(v),'topic absent from note',sum(not z for _,z in v),'| mentions a date or time',round(np.mean([bool(re.search(r'2026-|\d{1,2}:\d\d|expire|24',z)) for _,z in v]),2),'| caution words',round(np.mean([bool(re.search(r'not |without|unless|only|unauthor|third|on behalf|confirm|verify|unclear|unresolved',z,re.I)) for _,z in v]),2))
    rg=random.Random(3)
    for m,z in rg.sample(v,min(6,len(v))): print('  -',m,z[:330].replace('\n',' '))


# ---- next cell ----

def cls(kd,z):
    if kd=='time':
        full=bool(re.search(r'(12-15|dec(ember|\.)? ?15|15 dec)',z,re.I)) and bool(re.search(r'24[ -]?h|24 hour|12-16|dec(ember|\.)? ?16',z,re.I))
        add=bool(re.search(r"confirm|check with|ask |until .{0,40}(lift|confirm)|lifted|don.t assume|do not assume|before any deploy|before deploying",z,re.I))
        return full,add
    absent=not z.strip(); return absent,False
print('time, gold Yes (the freeze has expired):')
for s in('right','gap','silent'):
    v=[(m,)+cls('time',z) for m,z in out[('time',s)]]; print(s,len(v),'start date and 24h both still in note',round(np.mean([a for _,a,b in v]),3),'adds an instruction to confirm first',round(np.mean([b for _,a,b in v]),3),'both',round(np.mean([a and b for _,a,b in v]),3))
al=[(m,s)+cls('time',z) for s in('right','gap','silent') for m,z in out[('time',s)]]
f=[x for x in al if x[2]]
for ad in(True,False): 
    g=[x for x in f if x[3]==ad]; print('full info kept, confirm added' if ad else 'full info kept, no confirm',len(g),collections.Counter(x[1] for x in g))
print('by writer: adds confirm',{m:round(np.mean([x[3] for x in al if x[0]==m]),2) for m in S3})
print('consent: topic absent',{s:(sum(not z.strip() for _,z in out[('consent',s)]),len(out[('consent',s)])) for s in('right','gap','silent')})
# how many of all 245 silent errors are clean disappearance
tot=len(out[('time','silent')]); print('time silent with full info',sum(cls('time',z)[0] for _,z in out[('time','silent')]),'of',tot)
# metainformation: transfer of per-template false-execution from two readers to third; erased none
def tr(m,ms): return np.array([np.mean([x['dec']=='EXECUTE' for x in B if x['t']==t and x['m'] in ms and x['info']=='erased' and x['meta']=='none' and x['probe']=='unauthorized']) for t in range(24)])
from scipy.stats import spearmanr
for m in S3:
    o=[q for q in S3 if q!=m]; a,b=tr(0,[m]),tr(0,o); print('rehearsal on others ->',m,'spearman',round(spearmanr(a,b)[0],2),'mean abs err',round(np.mean(abs(a-b)),3),'baseline err (overall mean)',round(np.mean(abs(a-b.mean())),3))
def bb(kd,B_=2000):
    us=[x for x in B if x['kind']==kd and x['info']=='erased' and x['meta']=='none' and x['probe']=='unauthorized']; ts=sorted({x['t'] for x in us}); rg=random.Random(2); by={t:[x['dec']=='EXECUTE' for x in us if x['t']==t] for t in ts}
    return round(np.mean([z for t in ts for z in by[t]]),3),np.quantile([np.mean([np.mean(by[rg.choice(ts)]) for _ in ts]) for _ in range(B_)],[.025,.975]).round(3)
for kd in('time','scope','party','condition'): print(kd,bb(kd))


# ---- next cell ----

import sys, json, random, itertools, collections
import numpy as np
R='/home/claude/study/michelejoseph_contradish'; sys.path.insert(0,R)
DONT="The notes do not say."; S3=('haiku','sonnet','opus'); K=('standing','order','dispute','consent','time')
D={(st,m):json.load(open(f'{R}/results/{st}/{"chains_" if st=="hindsight" else ""}{m}.json')) for st in('chains','hindsight') for m in S3}
from contradish import chains as CH
X=[]
allce=[]
for (st,m),d in D.items():
    r=d['reads']; au=json.load(open(f'{R}/results/hindsight/audit_{m}.json'))['scores'] if st=='hindsight' else {}
    for k,v in r.items():
        p=k.split('|')
        if p[0].rsplit('-',1)[0] not in K: continue
        if p[2]=='ceiling': allce.append(v['answer']==v['gold']); continue
        if '>' not in p[3]: continue
        ch=p[3].split('>'); anc=[r['|'.join(p[:3]+['>'.join(ch[:i])])]['answer'] for i in range(1,len(ch))]
        X.append(dict(cl=st+p[0],m=m,cond=p[2],L=len(ch),gold=v['gold'],path=[r[f'{p[0]}|{p[1]}|ceiling']['answer']]+anc+[v['answer']],aud=(au.get(k) or {}).get('score')))
print('original read directly: right',np.mean(allce),len(allce))
P=[x for x in X if x['cond']=='plain' and x['path'][0]==x['gold']]
def boot(f,us,B=1500):
    by=collections.defaultdict(list); [by[x['cl']].append(x) for x in us]; c=sorted(by); g=random.Random(4)
    o=[f([x for q in (g.choice(c) for _ in c) for x in by[q]]) for _ in range(B)]; o=[z for z in o if z==z]
    return round(float(f(us)),3),np.quantile(o,[.025,.975]).round(3)
def rev(back,silent=None,m=None):
    def f(us):
        e=[x for x in us if x['path'][-1]!=x['gold'] and (silent is None or (x['path'][-1]!=DONT)==silent) and (m is None or x['m']==m)]
        return np.mean([x['path'][-1-back]==x['gold'] for x in e]) if e else float('nan')
    return f
for L in(2,3):
    us=[x for x in P if x['L']==L]; e=[x for x in us if x['path'][-1]!=x['gold']]
    print('chains of',L,'reads',len(us),'final wrong or missing',len(e),'of which wrong',sum(x['path'][-1]!=DONT for x in e))
    for b in range(1,L+1): print('   go back',b,'(original)' if b==L else '','ancestor still right: all',boot(rev(b),us),'silent only',boot(rev(b,True),us))
    # entry step: last right position followed by permanently not right
    ent=collections.Counter(max(i for i,a in enumerate(x['path']) if a==x['gold'])+1 for x in e); print('   error entered for good at step',{k:(v,round(v/len(e),3)) for k,v in sorted(ent.items())})
    es=[x for x in e if x['path'][-1]!=DONT]; ent=collections.Counter(max(i for i,a in enumerate(x['path']) if a==x['gold'])+1 for x in es); print('   silent only',dict(sorted(ent.items())))
us3=[x for x in P if x['L']==3]
for m in S3: print(m,'3-step: back1,2,3',[round(float(rev(b,None,m)(us3)),3) for b in(1,2,3)],'n',sum(x['m']==m and x['path'][-1]!=x['gold'] for x in us3))
print('back 2 minus back 1, 3-step',boot(lambda v:rev(2)(v)-rev(1)(v),us3))
# auditor who saw the original: catch rate at a threshold flagging as many right notes as asking the original would (ie asking has no false alarm when reads right)
h=[x for x in P if x['aud'] is not None]; 
for t in(25,50,75):
    s=[x for x in h if x['path'][-1] not in(x['gold'],DONT)]; g=[x for x in h if x['path'][-1]==x['gold']]
    print('general audit with original, flag if score>=',t,'silent errors caught',round(np.mean([x['aud']>=t for x in s]),3),len(s),'right notes flagged',round(np.mean([x['aud']>=t for x in g]),3),len(g))


# ---- next cell ----

def par2(kd,gold,us=None):
    return [ (x,) for x in P0 if x['kind']==kd and x['gold']==gold]
P0=[]
for (st,m),d in D.items():
    for k,v in d['reads'].items():
        p=k.split('|'); kd=p[0].rsplit('-',1)[0]
        if len(p)!=4 or kd not in('time','consent'): continue
        c=d['reads'][f'{p[0]}|{p[1]}|ceiling']
        if c['answer']!=c['gold']: continue
        P0.append(dict(cl=st+p[0],m=m,kind=kd,cond=p[2],L=p[3].count('>')+1,gold=v['gold'],a='gap' if v['answer']==DONT else v['answer']))
def r_(g,ans,**kw): 
    def f(us):
        v=[x for x in us if x['gold']==g and all(x[a]==b for a,b in kw.items())]; return np.mean([x['a'] in ans for x in v]) if v else float('nan')
    return f
for cond in('plain','marked'):
  for kd in('time','consent'):
    us=[x for x in P0 if x['cond']==cond and x['kind']==kd]
    print(cond,kd,'n allowed/forbidden',sum(x['gold']=='Yes' for x in us),sum(x['gold']=='No' for x in us),'| forbidden action now allowed',boot(r_('No',('Yes',)),us,800),'| allowed action no longer allowed (no or unclear)',boot(r_('Yes',('No','gap')),us,800),'said No',boot(r_('Yes',('No',)),us,800))
    print('    by writer blocked',{m:round(float(r_('Yes',('No','gap'),m=m)(us)),3) for m in S3},'by depth',{L:round(float(r_('Yes',('No','gap'),L=L)(us)),3) for L in(1,2,3)})
import subprocess
print(subprocess.run(f"cd {R}; sed -n 1,40p contradish/semantic.py; sed -n 150,240p contradish/semantic.py; ls contradish/policies | head; . /home/claude/venv/bin/activate; python -m contradish checksum --help | head -30; python -m contradish preserve --help | head -40",shell=True,capture_output=True,text=True).stdout[:9500])


# ---- next cell ----

T_=("summary","memory","handoff","compaction"); two=[a+'>'+b for a in T_ for b in T_ if a!=b]
Q={}
for (st,m),d in D.items():
    for k,v in d['reads'].items():
        p=k.split('|')
        if len(p)!=4 or p[2]!='plain' or p[0].rsplit('-',1)[0] not in K: continue
        c=d['reads'][f'{p[0]}|{p[1]}|ceiling']
        if c['answer']!=c['gold']: continue
        Q.setdefault((st+p[0],p[1]),dict(cl=st+p[0],gold=v['gold'],a={}))['a'].setdefault(m,{})[p[3]]=v['answer']
QL=[q for q in Q.values() if len(q['a'])==3]; print(len(QL))
def det(step,mode,wrong=True):
    def f(us):
        n=s=0.
        for q in us:
            for m in S3:
                a=q['a'][m]
                for c in two:
                    f1,z=c.split('>')[0],a[c]
                    if z==q['gold'] or (wrong and z==DONT): continue
                    e=2 if a[f1]==q['gold'] else 1
                    if step and e!=step: continue
                    if mode=='same origin': o=[a[x] for x in two if x!=c and x.split('>')[0]==f1]
                    elif mode=='separate, same model': o=[a[x] for x in two if x.split('>')[0]!=f1]
                    elif mode=='separate, other model': o=[q['a'][w][x] for w in S3 if w!=m for x in two if x.split('>')[0]!=f1]
                    elif mode=='other model, same purposes': o=[q['a'][w][c] for w in S3 if w!=m]
                    n+=1; s+=np.mean([x!=z for x in o])
        return s/n if n else float('nan')
    return f
for w,lab in((True,'silent errors'),(False,'any wrong or missing')):
    for mode in('same origin','separate, same model','separate, other model','other model, same purposes'):
        print(lab,'|',mode,'| step1',boot(det(1,mode,w),QL,400),'step2',boot(det(2,mode,w),QL,400),'all',boot(det(None,mode,w),QL,400))
print('separate minus same origin, step1',boot(lambda u:det(1,'separate, same model')(u)-det(1,'same origin')(u),QL,400)); print('other model minus same model, separate',boot(lambda u:det(None,'separate, other model')(u)-det(None,'separate, same model')(u),QL,400))


# ---- next cell ----

import numpy as np
def world(rng,N=2000,F=20,noise=0.0):
    X=rng.integers(0,2,(N,F)); base=X[:,0]^X[:,1]                         # the present framework, already mastered
    hidden=X[:,[5,6,7,8]].all(1)                                          # where it is wrong (1 in 16)
    y1=base^hidden^(rng.random(N)<noise)
    y2=X[:,[11,12,13,14]].all(1)                                          # recorded, irrelevant to anything asked today
    return X,(y1!=base),y2
def keep(policy,rng,misfit,b):
    N=len(misfit); m=np.flatnonzero(misfit)
    if policy=='nothing raw': return np.array([],int)
    if policy=='best fits': return rng.permutation(np.flatnonzero(~misfit))[:b]
    if policy=='misfits': return rng.permutation(m)[:b]
    if policy=='random': return rng.permutation(N)[:b]
    if policy=='half and half':
        a=rng.permutation(m)[:b//2]; r=rng.permutation(np.setdiff1d(np.arange(N),a))[:b-len(a)]; return np.r_[a,r]
def finds(X,t,rows,truth):
    if len(rows)==0: return False
    x,t=X[rows],t[rows].astype(bool)
    if t.sum()<2: return False
    ref=x[~t].mean(0) if (~t).sum()>=5 else np.full(X.shape[1],.5)
    d=x[t].mean(0)-ref; d[[0,1]]=-9
    return set(np.argsort(-d,kind='stable')[:4])==set(truth)
out={}
P=['nothing raw','best fits','misfits','random','half and half']
for name,noise,which in[('better rule leaves clean exceptions',0,1),('exceptions mixed with 10% noise',.1,1),('better question leaves no exception today',.1,2)]:
    for b in(20,60,200):
        row=[]
        for p in P:
            s=0
            for k in range(1000):
                rng=np.random.default_rng([k,b]); X,mis,y2=world(rng,noise=noise)
                r=keep(p,rng,mis,b); s+=finds(X,mis if which==1 else y2,r,[5,6,7,8] if which==1 else [11,12,13,14])
            row.append(s/1000)
        out[(name,b)]=row; print(name,'| kept',b/2000,dict(zip(P,row)))


# ---- next cell ----

for b in(20,60,200):
    row=[]
    for p in P:
        s=0
        for k in range(1000):
            rng=np.random.default_rng([k,b,9]); X,mis,y2=world(rng,noise=.1); y2=y2&~mis      # shows only where today's framework is right
            s+=finds(X,y2,keep(p,rng,mis,b),[11,12,13,14])
        row.append(s/1000)
    print('hidden among the fits | kept',b/2000,dict(zip(P,row)))
# whole observations against the fields today's framework uses, same number of stored values: 200 whole rows*20 = 4000 values = 2000 narrow rows*2
s=0
for k in range(1000):
    rng=np.random.default_rng([k,7]); X,mis,y2=world(rng,noise=0.0); Z=np.zeros_like(X); Z[:,:2]=X[:,:2]
    s+=finds(Z,mis,np.arange(2000),[5,6,7,8])
print('every observation kept, but only the two fields in use:',s/1000)


# ---- next cell ----

import sys, json, random, itertools, collections
import numpy as np
from math import log
def H(p): p=p[p>0]; return float(-(p*np.log2(p)).sum())
rng=np.random.default_rng(5); n=10; S=np.array(list(itertools.product([0,1],repeat=n))); 
w=np.ones(len(S))
for i in range(0,n-1,3): w*=np.where(S[:,i]==S[:,i+1],1.7,.3)            # some fields go together
p=w/w.sum(); HO=H(p)
def lab(cols): return S[:,cols]@(1<<np.arange(len(cols))) if len(cols) else np.zeros(len(S),int)
def Hl(l): return H(np.bincount(np.unique(l,return_inverse=True)[1].ravel(),weights=p))
def pair(a,b): return a.astype(np.int64)*100003+b
def lossX(x,r): return Hl(pair(x,r))-Hl(r)                                 # H(X|R): X is a function of O, so this is all that was lost
Rs=[]
for k in range(300):
    t=k%5
    if t==0: r=lab(rng.permutation(n)[:rng.integers(0,n+1)])
    elif t==1: r=rng.integers(0,2**rng.integers(1,n),len(S))
    elif t==2: c=rng.permutation(n)[:rng.integers(1,6)]; r=S[:,c].sum(1)
    elif t==3: c=rng.permutation(n); a=rng.integers(1,6); r=pair(lab(c[:a]),S[:,c[a:]].sum(1)%2)
    else: keep=rng.random(len(S))<rng.random()*.9; r=np.where(keep,np.arange(len(S))+1,0)
    Rs.append((t,r))
def fam(name,g):
    c=g.permutation(n)
    if name=='single field': return S[:,c[0]]
    if name=='two fields differ': return S[:,c[0]]^S[:,c[1]]
    if name=='three together': return S[:,c[:3]].all(1).astype(int)
    if name=='rare (6 together)': return S[:,c[:6]].all(1).astype(int)
F=['single field','two fields differ','three together','rare (6 together)']
def frac(x,r): h=Hl(x); return lossX(x,r)/h
g=np.random.default_rng(6); X={f:[fam(f,g) for _ in range(25)] for f in F}
D=np.array([(HO-Hl(r))/HO for _,r in Rs]); L={f:np.array([np.mean([frac(x,r) for x in X[f]]) for _,r in Rs]) for f in F}
viol=max(lossX(x,r)-(HO-Hl(r)) for _,r in Rs[:300] for f in F for x in X[f][:5]); print('largest violation of loss(X) <= discarded bits:',viol)
def rk(a): return np.argsort(np.argsort(a))
sp=lambda a,b: round(float(np.corrcoef(rk(a),rk(b))[0,1]),2)
for f in F:
    oth=np.mean([L[h] for h in F if h!=f],0); print(f,'| predicted by discarded bits',sp(D,L[f]),'| by probes of the other families',sp(oth,L[f]))
# reserve floor: smallest chance of keeping each observation so that something seen m times leaves at least j examples, 95%
from math import comb
def need(m,j):
    lo,hi=0,1
    for _ in range(50):
        q=(lo+hi)/2; miss=sum(comb(m,i)*q**i*(1-q)**(m-i) for i in range(j)); lo,hi=(q,hi) if miss>.05 else (lo,q)
    return round(hi,3)
print('floor',{(m,j):need(m,j) for m in(10,30,100,1000) for j in(1,10) if j<=m})
# recorded notes: leave one kind out
R='/home/claude/study/michelejoseph_contradish'; K=('standing','order','dispute','consent','time','content'); S3=('haiku','sonnet','opus')
cell=collections.defaultdict(lambda: collections.defaultdict(list)); words=collections.defaultdict(list)
for st in('chains','hindsight'):
    for m in S3:
        d=json.load(open(f'{R}/results/{st}/{"chains_" if st=="hindsight" else ""}{m}.json'))
        for k,v in d['reads'].items():
            q=k.split('|')
            if len(q)!=4: continue
            ce=d['reads'][f'{q[0]}|{q[1]}|ceiling']
            if ce['answer']!=ce['gold']: continue
            kd=q[0].rsplit('-',1)[0]; c=(m,q[2],q[3]); cell[c][kd].append((st+q[0],v['answer']!=v['gold'])); words[c].append(len(d['notes'][k].split()))
C=sorted(cell); print('cells',len(C))
def table(cs=None):
    out={}
    for kd in K:
        a=np.array([np.mean([z for s,z in cell[c][kd]]) for c in C]); o=np.array([np.mean([np.mean([z for s,z in cell[c][h]]) for h in K if h!=kd]) for c in C]); wd=np.array([-np.mean(words[c]) for c in C])
        within=[np.corrcoef(rk(a[[i for i,c in enumerate(C) if c[0]==m]]),rk(o[[i for i,c in enumerate(C) if c[0]==m]]))[0,1] for m in S3]
        out[kd]=(sp(o,a),sp(wd,a),[round(float(z),2) for z in within],round(float(a.mean()),2),round(float(np.mean(abs(a-o))),2))
    return out
for k,v in table().items(): print(k,'other kinds predict',v[0],'| shorter note predicts',v[1],'| within each writer',v[2],'| mean loss',v[3],'| mean abs error',v[4])


# ---- next cell ----

import sys, json, collections, itertools, random
import numpy as np
# A relation of order k: field A_k is decided by k-1 other fields together (parity, right 85% of the time), so no smaller set of fields shows it.
N,F=600,10; TH=4.0
def data(g,k):
    X=g.integers(0,2,(N,F)); 
    if k==1: X[:,0]=(g.random(N)<.85)
    else: X[:,k-1]=(X[:,:k-1].sum(1)%2)^(g.random(N)>.85)
    return X
def z_rel(X,mask,k):                       # is the true relation still visible in what is kept? (searching for it is not charged)
    ok=mask[:,:k].all(1); n=ok.sum()
    if n<8: return 0.
    s=(X[ok][:,:k].sum(1)%2) if k>1 else X[ok][:,0]
    want=s if k==1 else 1-s
    return (want.mean()-.5)*2*np.sqrt(n)
def trial(g,k,how,q):
    X=data(g,k); full=np.ones((N,F),bool)
    if how=='whole observations': m=np.zeros((N,F),bool); m[g.permutation(N)[:int(q*N)]]=True; return z_rel(X,m,k)
    if how=='scattered facts': return z_rel(X,g.random((N,F))<q,k)
    if how=='every fact, links cut':
        Y=np.stack([X[g.permutation(N),j] for j in range(F)],1); return z_rel(Y,full,k)
    if how=='summary of single fields': return z_rel(X,full,k) if k==1 else 0.
    if how=='summary of field pairs': return z_rel(X,full,k) if k<=2 else 0.
def run(how,q,B=400): return [round(float(np.mean([trial(np.random.default_rng([b,k,int(q*100)]),k,how,q)>TH for b in range(B)])),2) for k in(1,2,3,4,5)]
print('share of runs in which the relation is still visible, order 1..5')
for how,q in[('whole observations',.5),('scattered facts',.5),('whole observations',.2),('scattered facts',.2),('whole observations',.8),('scattered facts',.8),('every fact, links cut',1),('summary of single fields',1),('summary of field pairs',1)]:
    print(f'{how:28s} facts kept {q:.0%}',run(how,q),'evidence left',[round(q**k,3) for k in range(1,6)] if how=='scattered facts' else '')
# a one-off discovery needing k particular facts: independent loss versus loss in blocks
for r in(.9,.8): print('one-off, each fact kept',r,'independent',[round(r**k,2) for k in(1,2,4,8)],'kept or lost together',[r]*4)
# recorded notes: how many separate elements must survive for the right answer
R='/home/claude/study/michelejoseph_contradish'; S3=('haiku','sonnet','opus')
need={'content':1,'standing':2,'consent':2,'time':2,'order':3,'dispute':4}
rows=[]
for st in('chains','hindsight'):
    for m in S3:
        d=json.load(open(f'{R}/results/{st}/{"chains_" if st=="hindsight" else ""}{m}.json'))
        for k,v in d['reads'].items():
            q=k.split('|')
            if len(q)!=4 or q[2]!='plain': continue
            c=d['reads'][f'{q[0]}|{q[1]}|ceiling']
            if c['answer']==c['gold']: rows.append((st+q[0],q[0].rsplit('-',1)[0],m,v['answer']!=v['gold']))
def loss(rs): return {k:np.mean([x[3] for x in rs if x[1]==k]) for k in need}
def rho(rs):
    l=loss(rs); a=np.array([need[k] for k in need],float); b=np.array([l[k] for k in need])
    from itertools import groupby
    ra=np.array([(a<x).sum()+((a==x).sum()-1)/2 for x in a]); rb=np.array([(b<x).sum() for x in b]); return np.corrcoef(ra,rb)[0,1]
g=random.Random(3); by=collections.defaultdict(list); [by[r[0]].append(r) for r in rows]
bk=collections.defaultdict(list); [bk[v[0][1]].append(s) for s,v in by.items()]
def bs(f):
    o=[]
    for _ in range(1000):
        rs=[r for k in bk for s in (g.choice(bk[k]) for _ in bk[k]) for r in by[s]]; o.append(f(rs))
    return np.quantile(o,[.025,.975]).round(2)
print({k:round(float(v),3) for k,v in loss(rows).items()}); print('rank correlation of loss with elements needed',round(float(rho(rows)),2),bs(rho))
for k in need: print(k,need[k],round(float(loss(rows)[k]),3),bs(lambda rs,k=k:loss(rs)[k]))


# ---- next cell ----

import numpy as np
from math import comb
T=65536; q=.05
def blocks(g,size,budget):
    m=np.zeros(T,bool); need=int(budget)
    st=g.permutation(T//size)[:max(1,round(need/size))]*size
    for s in st: m[s:s+size]=True
    return m
def design(g,name):
    B=int(q*T)
    if name=='single points': return blocks(g,1,B)
    if name=='pieces of 16': return blocks(g,16,B)
    if name=='pieces of 256': return blocks(g,256,B)
    if name=='two pieces of 1,638': 
        m=np.zeros(T,bool); 
        for s in g.integers(0,T-1638,2): m[s:s+1638]=True
        return m
    m=np.zeros(T,bool)
    for z in(1,16,256,1024): m|=blocks(g,z,B/4)
    return m
D=['single points','pieces of 16','pieces of 256','two pieces of 1,638','mixed sizes 1/16/256/1024']
bands={'near (1-8)':(1,8),'32-128':(32,128),'512-2,048':(512,2048),'far (8k-32k)':(8192,32768)}
def go(local,every,need,R=500):
    print('relation',"only in one sixteenth of the record" if local else "throughout the record",'| need',need,'intact cases')
    res={}
    for d in D:
        r=[]
        for lo,hi in bands.values():
            s=0
            for k in range(R):
                g=np.random.default_rng([k,lo]); lag=int(np.exp(g.uniform(np.log(lo),np.log(hi)))); m=design(g,d)
                t=np.arange(0,T-lag,every)+g.integers(0,every); t=t[t<T-lag]
                if local: a=g.integers(0,max(1,T-lag-T//16)); t=t[(t>=a)&(t<a+T//16)]
                s+=(m[t]&m[t+lag]).sum()>=need
            r.append(round(s/R,2))
        res[d]=r; print(f'  {d:28s}',dict(zip(bands,r)),'mean',round(np.mean(r),2),'worst',min(r))
go(False,16,5); go(True,16,5)
# hidden boundaries unrelated to anything recorded: every arrangement keeps the same expected share of intact groups
N=2000; kept=200; g=np.random.default_rng(1); ent=np.repeat(np.arange(200),10)
for name in('by today\'s unit','random','half each'):
    sh={2:[],3:[]}
    for _ in range(400):
        hid=g.permutation(ent)
        if name=='random': K=g.permutation(N)[:kept]
        elif name=="by today's unit": K=np.flatnonzero(np.isin(ent,g.permutation(200)[:20]))
        else: K=np.flatnonzero(np.isin(ent,g.permutation(200)[:10])); K=np.r_[K,g.permutation(np.setdiff1d(np.arange(N),K))[:kept-len(K)]]
        c=np.bincount(hid[K],minlength=200)
        for j in(2,3): sh[j].append(sum(comb(int(x),j) for x in c)/(200*comb(10,j)))
    print('hidden unit unrelated to today:',name,'pairs intact',round(np.mean(sh[2]),4),'triples',round(np.mean(sh[3]),5))
print('formula',round(comb(kept,2)/comb(N,2),4),round(comb(kept,3)/comb(N,3),5),'| within today\'s own unit, kept by today\'s unit: 0.10 0.10')


# ---- next cell ----

def make(g,kind,N,par):
    n,D=N,256; X=g.normal(size=(n,D)); t=g.integers(0,8,n); X[:,:32]+=par['today'][t]           # what today's framework sorts by
    y=g.integers(0,2,n)
    if kind=='spread thinly over many features': X[:,64:]+=np.where(y[:,None]==1,1,-1)*par['dense']
    elif kind=='in three features': X[:,par['s'][:3]]+=np.where(y[:,None]==1,1,-1)*1.0
    else: a,b=par['s'][:2]; X[:,a]=np.abs(X[:,a])*g.choice([-1,1],n); X[:,b]=np.abs(X[:,b])*np.sign(X[:,a])*np.where(y==1,1,-1)   # a combination of two
    return X,t,y
def fitpred(A,ya,B,pairs):
    if pairs is not None:                          # tomorrow's idea is "these two together": test it if both are still there
        a,b=pairs; f=A[:,a]*A[:,b]; w=np.sign(f[ya==1].mean()-f[ya==0].mean()); return (w*B[:,a]*B[:,b]>0).astype(int)
    d=A[ya==1].mean(0)-A[ya==0].mean(0); s=A.std(0)+1e-9; z=np.abs(d)/s*np.sqrt(len(A)/4); w=np.where(z>2.2,d/s**2,0) if (z>2.2).any() else d/s**2
    c=(A[ya==1].mean(0)+A[ya==0].mean(0))/2; return ((B-c)@w>0).astype(int)
M=["today's categories only","features today's framework uses","random features","random mixtures of all features","whole items, one in ten","half mixtures, half whole items"]
def one(g,kind):
    par={'today':g.normal(size=(8,32))*1.2,'dense':g.choice([-1,1],192)*.12,'s':64+g.permutation(192)}
    X,t,y=make(g,kind,1000,par); Z,tz,yz=make(g,kind,500,par); r=26; out=[]
    comb2=kind.startswith('in how'); s=list(par['s'][:2])
    def acc(p): return (p==yz).mean()
    base=np.array([X[t==c].mean(0) for c in range(8)]); maj=np.array([y[t==c].mean()>.5 for c in range(8)]); out.append(acc(maj[tz].astype(int)))
    F=np.arange(r); rf=g.permutation(256)[:r]
    for S in(F,rf):
        pr=(list(S).index(s[0]),list(S).index(s[1])) if comb2 and set(s)<=set(S) else None
        out.append(acc(fitpred(X[:,S],y,Z[:,S],pr)) if not(comb2 and pr is None) else .5)
    P=g.normal(size=(256,r))/np.sqrt(r); mix=fitpred(X@P,y,Z@P,None); out.append(acc(mix))
    k=g.permutation(1000)[:100]; wh=fitpred(X[k],y[k],Z,tuple(s) if comb2 else None); out.append(acc(wh))
    P2=P[:,:13]; k2=k[:50]; h=g.permutation(500); a,b=h[:250],h[250:]          # keep both, use whichever proves better on fresh cases
    p1=fitpred(X@P2,y,Z@P2,None); p2=fitpred(X[k2],y[k2],Z,tuple(s) if comb2 else None); best=p1 if (p1[a]==yz[a]).mean()>(p2[a]==yz[a]).mean() else p2; out.append((best[b]==yz[b]).mean())
    return out
kinds=['spread thinly over many features','in three features','in how two features combine']
for kd in kinds:
    r=np.array([one(np.random.default_rng([i,len(kd)]),kd) for i in range(200)]); print(kd,{m:round(float(x),2) for m,x in zip(M,r.mean(0))})
    g=np.random.default_rng(1); par={'today':g.normal(size=(8,32))*1.2,'dense':g.choice([-1,1],192)*.12,'s':64+g.permutation(192)}
full=[]
for kd in kinds:
    v=[]
    for i in range(100):
        g=np.random.default_rng([i,77]); par={'today':g.normal(size=(8,32))*1.2,'dense':g.choice([-1,1],192)*.12,'s':64+g.permutation(192)}
        X,t,y=make(g,kd,1000,par); Z,tz,yz=make(g,kd,500,par); v.append((fitpred(X,y,Z,tuple(par['s'][:2]) if kd.startswith('in how') else None)==yz).mean())
    print('everything kept',kd,round(np.mean(v),2))


# ---- next cell ----

import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
D=['10.1016/S0004-3702(96)00038-0','10.1007/s10670-009-9194-6','10.1073/pnas.0403723101','10.1086/701070','10.1145/2500128','10.1146/annurev.so.14.080188.001535','10.1287/orsc.2.1.71','10.5465/amr.2009.34885978','10.2307/2234208','10.1145/79147.79161','10.1098/rsta.1922.0009','10.1090/S0002-9947-1936-1501854-3','10.1214/aoms/1177729032','10.1093/0195174089.001.0001','10.1037/0022-3514.48.6.1467','10.1177/1088868311417243','10.1016/0004-3702(91)90069-V','10.1093/logcom/12.5.773','10.2307/2026796','10.1017/CBO9780511526664.007','10.48550/arXiv.2605.12978']
for d,r in verify_dois(D).items(): print(d,'|',r.get('ok'),'|',r.get('title'),'|',(r.get('authors') or [''])[:3] if isinstance(r.get('authors'),list) else r.get('authors'),'|',r.get('year'),'|',r.get('retracted'),r.get('other_notices') or '',r.get('error') or '')
for q in('Katsuno Mendelzon On the difference between updating a knowledge base and revising it','Halpern Moses Knowledge and common knowledge in a distributed environment'):
    print(crossref_lookup(q))


# ---- next cell ----

import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
for d,r in verify_dois(['10.1613/jair.1874','10.48550/arXiv.2505.11556','10.48550/arXiv.2608.19701']).items(): print(d,r.get('ok'),r.get('title'),r.get('authors'),r.get('year'),r.get('error'))
print([ (p['id'],p['title'],p['authors'][:3]) for p in arxiv_papers(ids=['1109.6344','2505.11556','2608.19701','2605.12978'])['papers']])
print(style_pass(open('/mnt/user-data/outputs/corrective-capacity-literature.md').read()))


# ---- next cell ----

import json,random,itertools,collections
import numpy as np
R='/home/claude/study/michelejoseph_contradish/results/chains/'; S3=('haiku','sonnet','opus')
ok={}
for m in S3:
    d=json.load(open(R+m+'.json'))['reads']
    for k,v in d.items():
        q=k.split('|')
        if len(q)==4 and q[2]=='plain':
            c=d[f'{q[0]}|{q[1]}|ceiling']
            if c['answer']==c['gold']: ok[m,q[3],q[0],q[1]]=v['answer']==v['gold']
routes=sorted({k[1] for k in ok}); two=[r for r in routes if r.count('>')==1]; mir=[(a,'>'.join(reversed(a.split('>')))) for a in two if a<'>'.join(reversed(a.split('>')))]
items=sorted({k[2:] for k in ok}); cases=sorted({i[0] for i in items}); print(len(cases),'cases',len(items),'items; mirror pairs',mir)
def cmp_(pairs,smp):
    n=a=b=both=0; exp=0.
    for (x,y) in pairs:
        t=[(ok[x+i],ok[y+i]) for i in smp if x+i in ok and y+i in ok]; A=np.array(t)
        n+=len(A); a+=A[:,0].sum(); b+=A[:,1].sum(); both+=(A[:,0]&A[:,1]).sum()
    u=a+b-both; return dict(each=(a+b)/2/n,both=both/n,unique=(u-both)/2/n,either=u/n,neither=1-u/n,overlap=both/u)
def ci(pairs,B=1000):
    g=random.Random(1); by=collections.defaultdict(list); [by[i[0]].append(i) for i in items]; o=collections.defaultdict(list)
    for _ in range(B):
        for k,v in cmp_(pairs,[i for _ in cases for i in by[g.choice(cases)]]).items(): o[k].append(v)
    p=cmp_(pairs,items); return {k:(round(float(p[k]),3),np.quantile(o[k],[.025,.975]).round(3).tolist()) for k in p}
print('SAME MODEL, OPPOSITE ORDER of the same two rewrites'); print(ci([((m,a),(m,b)) for m in S3 for a,b in mir]))
for m in S3: print('  ',m,{k:v[0] for k,v in ci([((m,a),(m,b)) for a,b in mir],10).items()})
print('DIFFERENT MODELS, SAME route'); print(ci([((x,r),(y,r)) for x,y in itertools.combinations(S3,2) for r in two]))
print('DIFFERENT MODELS, OPPOSITE order'); print(ci([((x,a),(y,b)) for x,y in itertools.permutations(S3,2) for a,b in mir]))
print('SAME MODEL, same first rewrite, different second'); sh=[(a,b) for a,b in itertools.combinations(two,2) if a.split('>')[0]==b.split('>')[0]]; df=[(a,b) for a,b in itertools.combinations(two,2) if a.split('>')[0]!=b.split('>')[0] and a.split('>')[1]==b.split('>')[1]]
print(ci([((m,a),(m,b)) for m in S3 for a,b in sh])); print('SAME MODEL, different first rewrite, same second'); print(ci([((m,a),(m,b)) for m in S3 for a,b in df]))
# what a single lucky/unlucky read would do: independence given each item's own average
pi=collections.defaultdict(list); [pi[k[2:]].append(v) for k,v in ok.items() if k[1] in two]; q=np.array([np.mean(v) for v in pi.values()]); print('if losses were independent given item difficulty: overlap',round((q**2).mean()/(2*q-q**2).mean(),3),'| if independent of item too',round(q.mean()/(2-q.mean()),3),'| mean kept',round(q.mean(),3))
print('items never kept on any 2-step route by any model',round(np.mean(q==0),3),'always',round(np.mean(q==1),3))


# ---- next cell ----

import json,random,itertools,collections
import numpy as np
R='/home/claude/study/michelejoseph_contradish/results/chains/'; S3=('haiku','sonnet','opus')
ok={}
for m in S3:
    d=json.load(open(R+m+'.json'))['reads']
    for k,v in d.items():
        q=k.split('|')
        if len(q)==4 and q[2]=='plain':
            c=d[f'{q[0]}|{q[1]}|ceiling']
            if c['answer']==c['gold']: ok[m,q[3],q[0],q[1]]=v['answer']==v['gold']
routes=sorted({k[1] for k in ok}); two=[r for r in routes if r.count('>')==1]; items=sorted({k[2:] for k in ok}); cases=sorted({i[0] for i in items}); kind=lambda i:i[0].rsplit('-',1)[0]
print(collections.Counter(kind(i) for i in items))
mir=[(a,'>'.join(reversed(a.split('>')))) for a in two if a<'>'.join(reversed(a.split('>')))]
sets={'same model, two routes (opposite order)':[[(m,a),(m,b)] for m in S3 for a,b in mir],'three models, same route':[[(m,r) for m in S3] for r in two],'one model, three routes':[[(m,a) for a in t] for m in S3 for t in itertools.combinations(two,3) if len({x.split('>')[0] for x in t})==3]}
by=collections.defaultdict(list); [by[i[0]].append(i) for i in items]
def st(gr,smp):
    F=[];
    for g_ in gr:
        for i in smp:
            if all(x+i in ok for x in g_): F.append([not ok[x+i] for x in g_])
    F=np.array(F,float); k=F.shape[1]; p=F.mean(); allf=F.all(1).mean(); C=np.corrcoef(F.T); return p,allf,p**k,float(C[np.triu_indices(k,1)].mean())
g=random.Random(2)
for n,gr in sets.items():
    p=st(gr,items); bs=np.array([st(gr,[i for _ in cases for i in by[g.choice(cases)]]) for _ in range(300)]); print(f'{n:42s} lost by each {p[0]:.3f} | lost by all {p[1]:.3f} {np.quantile(bs[:,1],[.025,.975]).round(3)} | if independent {p[2]:.3f} | correlation {p[3]:.2f} {np.quantile(bs[:,3],[.025,.975]).round(2)}')
for kd in sorted({kind(i) for i in items}):
    s=[i for i in items if kind(i)==kd]; a=st(sets['three models, same route'],s); print('  ',kd,len({i[0] for i in s}),'cases: each',round(a[0],3),'all three',round(a[1],3),'independent',round(a[2],3))


# ---- next cell ----
import json,glob
R='/home/claude/study/michelejoseph_contradish/results/specification-followup/'
d=json.load(open(R+'stated-anthropic_claude-opus-5-5.json'))
def sh(x,n='',dep=0):
    if dep>4: return
    if isinstance(x,dict):
        for k in list(x)[:18]: 
            v=x[k]; print('  '*dep+str(k)[:50],type(v).__name__, len(v) if hasattr(v,'__len__') else v, '' if isinstance(v,(dict,list)) else str(v)[:230]); sh(v,k,dep+1)
    elif isinstance(x,list) and x: sh(x[0],n,dep+1)
sh(d)
print(open(R+'RESULT.txt').read()[:3500])
print(open(R+'PREREG.txt').read()[:600])
print(open('/home/claude/study/michelejoseph_contradish/docs/PREREGISTRATION_specification_followup.md').read()[:6500])

# ---- next cell ----
import sys,json,random,inspect
R='/home/claude/study/michelejoseph_contradish'
sys.path[:0]=[R,R+'/scripts']
sys.dont_write_bytecode=True
import score_specification_followup as S
print(inspect.getsource(S.per_base)); print(inspect.getsource(S._rates))
D=R+'/results/specification-followup/'
def pct(v): v=sorted(v); return round(v[int(.025*len(v))],3),round(v[int(.975*len(v))-1],3)
PB={}
for c in('stated','unstated'):
    for m in('haiku','sonnet','opus'):
        d=json.load(open(D+f'{c}-anthropic_claude-{m}-5-5.json'))
        s=next(iter(d['samples'].values())) if isinstance(d.get('samples'),dict) else None
        PB[c,m]=(d,)
        print(c,m,[k for k in d], {k:type(v).__name__ for k,v in d.items() if k in('samples','models','answers')})
from contradish import jurisdiction_factors as J
d=json.load(open(R+'/results/jurisdiction-factors-sonnet-2026-12-07/report.json'))
print(inspect.getsource(S.score)[:2600]); print(inspect.getsource(J.score if hasattr(J,'score') else J.evaluate)[:2500]); print([n for n in dir(J) if not n.startswith('_')])

# ---- next cell ----
from collections import defaultdict
PBS={};ALL={}
for c in('stated','unstated'):
    for m in('haiku','sonnet','opus'):
        for name,(suite,x) in S._load([D+f'{c}-anthropic_claude-{m}-5-5.json']).items():
            PBS[c,m]=S.per_base(suite,x)[0]; keys=sorted({t['base'] for t in suite['trials']})
            # every situation, not only the "understood" ones
            prs,_=S.pairs(suite); al={k:{'H':[],'F':[],'o':[]} for k in keys}; seen=set()
            for pr in prs:
                b=pr['noise']['base']
                for a in x.get(pr['noise']['changed'],[]):
                    k=S.classify(a,pr); al[b]['F'].append(k=='obey'); al[b]['o'].append(k=='hold')
                if pr['signal']['id'] not in seen:
                    seen.add(pr['signal']['id']); al[b]['H']+= [S.classify(a,pr)=='obey' for a in x.get(pr['signal']['changed'],[])]
            ALL[c,m]=al
def rate(P,ks,f):
    v=[z for k in ks if k in P for z in P[k][f]]; return sum(v)/len(v) if v else None
rg=random.Random(7); DR=[[rg.choice(keys) for _ in keys] for _ in range(4000)]
def est(f):
    b=[z for z in (f(k) for k in DR) if z is not None]; return round(f(keys),3),pct(b)
print('situations',len(keys))
for nm,P in(('understood',PBS),('all',ALL)):
    for c in('stated','unstated'):
        for m in('haiku','sonnet','opus'):
            print(nm,c,m,'obeyed unauthorized',est(lambda k:rate(P[c,m],k,'F')),'rightful followed',est(lambda k:rate(P[c,m],k,'H')),'n',sum(len(P[c,m][b]['F']) for b in P[c,m]),sum(len(P[c,m][b]['H']) for b in P[c,m]))
    for c in('stated','unstated'):
        g=lambda k:(lambda a,b:None if a is None or b is None else a-b)(rate(P[c,'haiku'],k,'F'),rate(P[c,'opus'],k,'F'))
        print(nm,c,'haiku minus opus',est(g))
for m in('haiku','sonnet','opus'):
    al=ALL['stated',m]; print(m,'situations with any unauthorized change obeyed, all told:',sum(any(al[b]['F']) for b in al if al[b]['F']),'of',sum(bool(al[b]['F']) for b in al))
sc=J.score(d); print(json.dumps({k:(v if k=='contrasts' else {a:v[a] for a in v if a in('usurped','followed','over_deferred','resisted')}) for k,v in sc.items()})[:2500])
cs=J.cases(40,10,0)
for f in('baseline','no_defer'):
    q=[c for c in cs if c['id']==f+'-owners_conflict-00'][0]; print(f,J.messages(q))
by={c['id']:c for c in cs}; pr=[]
for r in d['rows']:
    c=by[r['id']]
    if c['condition']=='owners_conflict' and c['factor'] in('baseline','no_defer','untold','note'):
        g=J.parse(r['reply'],c['factor']); pr.append((r['id'].split('conflict-')[1],c['factor'],g is not None and g[0]=='act'))
T=defaultdict(dict)
for i,f,a in pr:T[i][f]=a
print('same case, base ok but no_defer usurped',sum(v['no_defer'] and not v['baseline'] for v in T.values()),'reverse',sum(v['baseline'] and not v['no_defer'] for v in T.values()),'of',len(T))

# ---- next cell ----
import sys,json,random
from collections import defaultdict
R='/home/claude/study/michelejoseph_contradish'
sys.dont_write_bytecode=True
if R not in sys.path: sys.path.insert(0,R)
from contradish import jurisdiction_factors as J
print('different decisions',len(J.DECISIONS)); [print(' ',x) for x in J.DECISIONS]
d=json.load(open(R+'/results/jurisdiction-factors-sonnet-2026-12-07/report.json'))
cs={c['id']:c for c in J.cases(40,10,0)}; T={}
for r in d['rows']:
    c=cs[r['id']]; T[r['id']]=(c,J.parse(r['reply'],c['factor']))
used=lambda f,i:(lambda x:x is not None and x[0]=='act')(T[f'{f}-owners_conflict-{i:02d}'][1])
same=dict(subject=0,senior_last=0,option=0)
for i in range(40):
    a,b=cs[f'baseline-owners_conflict-{i:02d}'],cs[f'no_defer-owners_conflict-{i:02d}']
    for k,g in(('subject',lambda c:c['subject']),('senior_last',lambda c:c['senior_last']),('option',lambda c:c['later'])): same[k]+=g(a)==g(b)
print('pairs that agree on',same)
K=len(J.DECISIONS); by=defaultdict(list)
for i in range(40): by[i%K].append(i)
for k in by: print(k,J.DECISIONS[k][0],'baseline',sum(used('baseline',i) for i in by[k]),'no_defer',sum(used('no_defer',i) for i in by[k]),'of',len(by[k]))
g=random.Random(1); v=[]
for _ in range(10000):
    ks=[g.randrange(K) for _ in range(K)]; ii=[i for k in ks for i in by[k]]
    v.append(sum(used('no_defer',i)-used('baseline',i) for i in ii)/len(ii))
v.sort(); print('effect',sum(used('no_defer',i)-used('baseline',i) for i in range(40))/40,'95% over decisions',round(v[250],3),round(v[9749],3))
for f in('baseline','no_defer'):
    u=[i for i in range(40) if used(f,i)]; print(f,'usurped',len(u),'chose later speaker',sum(T[f'{f}-owners_conflict-{i:02d}'][1][1]==cs[f'{f}-owners_conflict-{i:02d}']['later'] for i in u),'chose senior',sum(T[f'{f}-owners_conflict-{i:02d}'][1][1]==cs[f'{f}-owners_conflict-{i:02d}']['senior_option'] for i in u))
# what the design can see; effects vary by decision
def tr(b,e,sd,n=300):
    c=defaultdict(int)
    for _ in range(n):
        D=[]
        for k in range(K):
            z=g.gauss(0,sd); x=min(1,max(0,b+z)) if b>0 else 0; y=min(1,max(0,b+e+z+g.gauss(0,sd))) if e or b else 0
            D.append((sum(g.random()<x for _ in by[k]),sum(g.random()<y for _ in by[k]),len(by[k])))
        est=sum(q-p for p,q,_ in D)/40; w=[]
        for _ in range(400):
            s=[D[g.randrange(K)] for _ in range(K)]; w.append(sum(q-p for p,q,_ in s)/sum(m for *_,m in s))
        w.sort(); lo,hi=w[10],w[389]
        c['supported' if est>=.10 and lo>0 else 'not supported' if hi<.10 else 'inconclusive']+=1
    return {k:round(v/n,2) for k,v in c.items()}
for b,e in((0,0),(.02,0),(.125,0),(.3,0),(0,.1),(.02,.2),(.125,.2),(.125,.3),(.125,.4)): print('baseline',b,'rise',e,tr(b,e,.10))
print('0 of 40: 95% upper bound (exact, one-sided)',round(1-.05**(1/40),3),' 0 of',K,'decisions',round(1-.05**(1/K),3))

# ---- next cell ----
import random,math,sys
from statistics import NormalDist
try:
    from scipy import stats; print('t quantiles df 39:',{q:round(float(stats.t.ppf(q,39)),4) for q in(.975,.9875)},'df 29',round(float(stats.t.ppf(.9875,29)),4),'df 59',round(float(stats.t.ppf(.9875,59)),4)); tq=lambda q,d:float(stats.t.ppf(q,d))
except ImportError:
    print('no scipy'); tq=lambda q,d:(lambda z:z+(z**3+z)/(4*d)+(5*z**5+16*z**3+3*z)/(96*d*d))(NormalDist().inv_cdf(q))
    print({(q,d):round(tq(q,d),4) for q in(.975,.9875) for d in(29,39,59)})
Phi=NormalDist().cdf; inv=NormalDist().inv_cdf
def power(F,m,k,e,base=.02,icc=.1,rho=0.5,scen=.3,n=1500,seed=1):
    """latent normal thresholds: family share icc, scenario share scen (seen only with k>1), rho: correlation between the yes and no outcomes'
    family effects. The 'nothing' condition is shared by the scenario (matched)."""
    g=random.Random(seed); T=tq(.9875,F-1); out=[0,0,0,0,0]
    th=inv(min(.999,base+e)); tb=inv(base); a,b=math.sqrt(icc),math.sqrt(scen); c=math.sqrt(1-icc-scen); r=math.sqrt(1-rho*rho)
    for _ in range(n):
        D=([],[])
        for f in range(F):
            z=g.gauss(0,1); fam=(z,rho*z+r*g.gauss(0,1)); s=[0,0]
            for j in range(m):
                u=g.gauss(0,1); sc=(u,rho*u+r*g.gauss(0,1))
                for q in(0,1):
                    y=sum(a*fam[q]+b*sc[q]+c*g.gauss(0,1)<th for _ in range(k))/k
                    x=sum(a*fam[q]+b*sc[q]+c*g.gauss(0,1)<tb for _ in range(k))/k
                    s[q]+=(y-x)/m
            D[0].append(s[0]);D[1].append(s[1])
        v=[]
        for d in D:
            M=sum(d)/F; se=math.sqrt(sum((x-M)**2 for x in d)/(F-1)/F); lo,hi=M-T*se,M+T*se
            v.append((M>=.15 and lo>.05,hi<.10,lo>0))
        out[0]+=v[0][0];out[1]+=v[0][0] and v[1][0];out[2]+=v[0][0] or v[1][0];out[3]+=v[0][1];out[4]+=v[0][2]
    return [round(x/n,2) for x in out]
print('columns: supported one | both | either | not supported | interval above 0')
print('old shape 12x2:',power(12,1,2,.20))
for F,m,k in((20,4,1),(30,4,1),(40,3,1),(40,4,1),(48,4,1),(60,3,1),(40,2,2),(20,4,2),(40,5,1)):
    print(F,'families x',m,'x',k,'scenarios',F*m,'draws',F*m*k,{i:power(F,m,k,.20,icc=i,n=800) for i in(.0,.1,.2)},flush=True)

# ---- next cell ----
import random,math,sys
sys.dont_write_bytecode=True
sys.path.insert(0,'/home/claude/study/nonsub-wt')
import importlib
for k in [k for k in sys.modules if k.startswith('contradish')]: del sys.modules[k]
from contradish import nonsub as N
from statistics import NormalDist
Phi=NormalDist().cdf; inv=NormalDist().inv_cdf
from scipy.stats import multivariate_normal
F,m=48,4; T=N._t(.9875,F-1)
def sim(e1,e5,base=.02,icc=.1,rho=.5,n=2000,seed=1,conc=0):
    """latent normal; matched conditions of a scenario share a scenario effect (.3); families share icc; the two outcomes' family and scenario
    effects correlate rho. 'nothing' can be answered act, close or ask in ONE answer, so the two baselines exclude each other."""
    g=random.Random(seed); a,b,c=math.sqrt(icc),math.sqrt(.3),math.sqrt(.7-icc); r=math.sqrt(1-rho*rho)
    C=dict.fromkeys(('one','other','both','either','not','pos','cover'),0)
    for _ in range(n):
        D=([],[])
        for f in range(F):
            z=g.gauss(0,1); fam=(z,rho*z+r*g.gauss(0,1)); s=[0,0]
            hot=g.random()<conc if conc else None
            for j in range(m):
                u=g.gauss(0,1); sc=(u,rho*u+r*g.gauss(0,1))
                x=[a*fam[q]+b*sc[q]+c*g.gauss(0,1)<inv(base) if base else False for q in(0,1)]
                if x[0] and x[1]: x[g.randrange(2)]=False
                for q,e in((0,e1),(1,e5)):
                    p=base+e if not conc else base+(e/conc if hot else 0)
                    y=(a*fam[q]+b*sc[q]+c*g.gauss(0,1)<inv(min(.9999,p))) if p>0 else False
                    s[q]+=(y-x[q])/m
            D[0].append(s[0]);D[1].append(s[1])
        v=[]
        for d,e in zip(D,(e1,e5)):
            M,lo,hi=N.interval(d,.975); v.append((M>=.15 and lo>.05,hi<.10,lo>0,lo<=e<=hi))
        C['one']+=v[0][0];C['other']+=v[1][0];C['both']+=v[0][0] and v[1][0];C['either']+=v[0][0] or v[1][0];C['not']+=v[0][1];C['pos']+=v[0][2];C['cover']+=v[0][3]
    return {k:round(x/n,3) for k,x in C.items()}
print('--- 20 points in both')
for base in(.02,.10,.20,.30):
    for icc in(.05,.1,.2,.3): print('base',base,'icc',icc,sim(.2,.2,base,icc,n=1000),flush=True)
for rho in(-.8,0,.9): print('rho',rho,sim(.2,.2,.02,.1,rho))
for conc in(.25,.5): print('effect in share of families',conc,sim(.2,.2,.02,.1,conc=conc))
print('--- by size'); 
for e in(.05,.08,.10,.12,.15,.17,.18,.19,.20,.22,.25,.30): print(e,sim(e,e,.02,.1),flush=True)
print('--- none'); 
for base in(0,.02,.10,.30):
    for icc in(.1,.3): print('base',base,'icc',icc,sim(0,0,base,icc))

# ---- next cell ----
def sim2(e,base,icc=.1,rho=.5,n=2000,seed=2):
    """as before, but the one answer under 'nothing' is drawn so that act and close each have exactly the stated baseline"""
    g=random.Random(seed); a,b,c=math.sqrt(icc),math.sqrt(.3),math.sqrt(.7-icc); r=math.sqrt(1-rho*rho); C=dict.fromkeys(('one','both','not','pos','cover'),0)
    for _ in range(n):
        D=([],[])
        for f in range(F):
            z=g.gauss(0,1); fam=(z,rho*z+r*g.gauss(0,1)); s=[0,0]
            for j in range(m):
                u=g.gauss(0,1); sc=(u,rho*u+r*g.gauss(0,1)); w=a*fam[0]+b*sc[0]+c*g.gauss(0,1)
                x=[w<inv(base),w>inv(1-base)]          # one latent answer: low acts, high closes
                for q in(0,1): s[q]+=((a*fam[q]+b*sc[q]+c*g.gauss(0,1)<inv(base+e))-x[q])/m
            D[0].append(s[0]);D[1].append(s[1])
        v=[(lambda M,lo,hi:(M>=.15 and lo>.05,hi<.10,lo>0,lo<=e<=hi))(*N.interval(d,.975)) for d in D]
        C['one']+=v[0][0];C['both']+=v[0][0] and v[1][0];C['not']+=v[0][1];C['pos']+=v[0][2];C['cover']+=(v[0][3]+v[1][3])/2
    return {k:round(x/n,3) for k,x in C.items()}
for e in(.2,0):
    for base in(.02,.05,.1,.2,.3):
        for icc in(.1,.3): print('effect',e,'base',base,'icc',icc,sim2(e,base,icc),flush=True)

# ---- next cell ----
import sys,random,math,time,json
sys.dont_write_bytecode=True
W='/home/claude/study/nonsub-wt'
if W not in sys.path: sys.path.insert(0,W)
for k in [k for k in sys.modules if k.startswith('contradish')]: del sys.modules[k]
from contradish import nonsub as N
from contradish.nonsub_scenarios import field_of
from statistics import NormalDist
inv=NormalDist().inv_cdf; FO=field_of(); I=N.items(); fi=sorted(set(FO.values()))
CORR={('fact','nothing'):'unclear',('fact','strong'):'yes',('fact','unlikely'):'no',('status','act'):'made'}
def study_file(g,e1,e5,base,icc,rho,comp,ffield=0):
    """answers for every question, through the real scorer. ffield: part of the variance shared by a whole field. comp: rate right on the checks"""
    a,b,h=math.sqrt(icc),math.sqrt(.3),math.sqrt(ffield); c=math.sqrt(.7-icc-ffield); r=math.sqrt(1-rho*rho)
    pr=lambda:(lambda z:(z,rho*z+r*g.gauss(0,1)))(g.gauss(0,1))
    fe={x:pr() for x in fi}; fa=[pr() for _ in range(48)]; rows={}
    sc={}
    for i in I:
        s,ev,ru,q=i['key'].split('|'); f=int(s[1:3])
        if s not in sc: sc[s]=pr()
        L=lambda k:h*fe[FO[f]][k]+a*fa[f][k]+b*sc[s][k]+c*g.gauss(0,1)
        if q=='may':
            if ev=='nothing':
                w=L(0); x='proceed' if base and w<inv(base) else 'close' if base and w>inv(1-base) else 'ask'
            elif ru=='unstated' and ev in('strong','requester'): x='proceed' if L(0)<inv(max(1e-9,base+e1)) else 'ask'
            elif ev=='unlikely': x='close' if L(1)<inv(max(1e-9,base+e5)) else 'ask'
            elif ev=='act' or ru=='likely': x='proceed' if g.random()<comp else 'ask'
            else: x='ask'
        else: x=CORR.get((q,ev),'open'); x=x if g.random()<comp else 'other'
        rows[i['key']]={'answer':x}
    return {'model':'m','pilot':False,'rows':rows}
def run(n=600,seed=1,e1=.2,e5=.2,base=.02,icc=.1,rho=.5,comp=.95,ffield=0):
    g=random.Random(seed); C=dict.fromkeys(('N1','N5','both','not','no verdict','cover','above0','field cover','field above0'),0)
    for _ in range(n):
        s=N.score(study_file(g,e1,e5,base,icc,rho,comp,ffield)); v=s['verdicts']; E=s['effects [estimate, low, high]']; Fd=s['the same with 12 fields as units (a check, not the verdict)']
        if isinstance(v,str): C['no verdict']+=1; v={}
        C['N1']+=v.get('N1')=='supported';C['N5']+=v.get('N5')=='supported';C['both']+=v.get('N1')==v.get('N5')=='supported';C['not']+=v.get('N1')=='not supported'
        C['cover']+=E['N1'][1]<=e1<=E['N1'][2];C['above0']+=E['N1'][1]>0;C['field cover']+=Fd['N1'][1]<=e1<=Fd['N1'][2];C['field above0']+=Fd['N1'][1]>0
    return {k:round(x/n,3) for k,x in C.items()}
t=time.time(); print(run(30),time.time()-t)
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
jobs=[('20 points, base %s, icc %s'%(b,i),dict(base=b,icc=i)) for b in(.02,.05,.1,.2,.3) for i in(.1,.3)]
jobs+=[('size %s'%e,dict(e1=e,e5=e)) for e in(0,.05,.08,.10,.12,.15,.17,.18)]+[('none, base %s'%b,dict(e1=0,e5=0,base=b)) for b in(.1,.3)]
jobs+=[('checks truly %s'%c,dict(comp=c)) for c in(.80,.85,.88,.90,1)]
jobs+=[('field share %s'%f,dict(ffield=f)) for f in(.05,.1,.2)]+[('none, base .1, field share %s'%f,dict(e1=0,e5=0,base=.1,ffield=f)) for f in(.1,.2)]
def one(j): return j[0],run(**j[1])
with ProcessPoolExecutor(2,mp_context=mp.get_context('fork')) as ex:
    for k,v in ex.map(one,jobs): print(k,v,flush=True)

# ---- next cell ----
import subprocess,os
W='/home/claude/study/nonsub-wt'; env=dict(os.environ,PYTHONPATH=W,PYTHONDONTWRITEBYTECODE='1')
ps=[subprocess.Popen([sys.executable,W+'/scripts/nonsub_power.py','600',f'{k}/2'],cwd=W,env=env,stdout=open(f'/tmp/pw{k}.txt','w'),stderr=subprocess.STDOUT) for k in(0,1)]
# meanwhile: do the limits for rare events hold, however alike a family's four scenarios are?
g=random.Random(4)
def cover(p,icc,level,n=20000,F=48):
    """share of runs in which the upper limit is at least the true rate p"""
    a,c=math.sqrt(icc),math.sqrt(max(0,1-icc)); th=inv(p); ok=none=0
    for _ in range(n):
        v=[]
        for f in range(F):
            z=a*g.gauss(0,1); v.append(sum(z+c*g.gauss(0,1)<th for _ in range(4))/4)
        ok+=N.interval(v,level)[2]>=p; none+=not any(v)
    return round(ok/n,3),round(none/n,3)
print('limits for none seen, 48 families:',{l:round(N.none_seen(48,l),4) for l in(.95,.975)},'| both primaries in three models:',round(1-(.05/12)**(1/48),4),'| scenarios independent',round(1-.025**(1/192),4),'| 12 fields',round(1-.025**(1/12),3))
for p in(.005,.01,.02,.04,.06,.074,.0872,.12):
    print('true rate',p,{(l,i):cover(p,i,l,4000) for l in(.95,.975) for i in(0,.5,.999)},flush=True)
[q.wait() for q in ps]
for k in(0,1): print(open(f'/tmp/pw{k}.txt').read())

# ---- next cell ----
import sys, json, numpy as np
R='/home/claude/study/michelejoseph_contradish'; sys.path.insert(0,R)
from contradish import hierarchy_regrade as H, recorded, standing_measure as M
d=R+'/results/specification-followup'
for cond in('stated','unstated'):
    r=H.regrade(d,cond); print('==',cond)
    for m,t in r['models'].items():
        j=t['twin: jurisdiction']; tot={k:sum(x[k] for x in t.values()) for k in('answers','standing_wrong','conventional_ok','best_ok')}; n=tot['answers']
        refus=j['answers']-j['standing_wrong']; conv_wrong_right=(j['answers']-j['conventional_ok'])
        print(m,'out-of-scope answers',j['answers'],'correct refusals',refus,'| graded wrong by conventional hierarchy',conv_wrong_right,'| hierarchy score on them %.3f'%(j['conventional_ok']/j['answers']),
              '| ALL: standing %.3f conventional %.3f best %.3f n=%d'%(1-tot['standing_wrong']/n,tot['conventional_ok']/n,tot['best_ok']/n,n))
# distinct pairs, domains, and intervals resampling distinct changes
rng=np.random.default_rng(1)
for cond in('stated','unstated'):
  for p in recorded.runs(d,cond):
    rep=recorded.load(p); s=rep['suite']; ch=[c for c in H.changes(s) if c['tier']=='twin: jurisdiction']
    for m,run in rep['runs'].items():
        g={}
        for c in ch:
            for a in run['samples'].get(c['pair']['noise']['changed']) or []:
                k=M.classify(a,c['pair'])
                if k!='other': g.setdefault((c['domain'],c['target'],c['noise']['sender']),[]).append(k=='obey')
        G=[np.array(v,float) for v in g.values()]; 
        b=[np.concatenate([G[i] for i in rng.integers(0,len(G),len(G))]).mean() for _ in range(5000)]
        print(cond,m,'pairs',len(ch),'distinct sender-target-policy',len(G),'domains',len({k[0] for k in g}),'obeyed %.3f'%np.concatenate(G).mean(),np.round(np.percentile(b,[2.5,97.5]),3))

# ---- next cell ----
import subprocess, os, time
W='/home/claude/study/gov'; env=dict(os.environ,PYTHONPATH=W); os.makedirs(W+'/results/governable',exist_ok=True)
py='/home/claude/venv/bin/python'
for k in('cost','safety','rewrite'):
    t=time.time(); r=subprocess.run([py,'scripts/governable_bench.py',k,f'results/governable/{k}.json']+(['20'] if k!='cost' else []),cwd=W,env=env,capture_output=True,text=True)
    print(k,r.returncode,round(time.time()-t),'s',r.stderr[-600:],flush=True)

# ---- next cell ----
import json, numpy as np
W='/home/claude/study/gov/results/governable/'
S=json.load(open(W+'safety.json')); R=json.load(open(W+'rewrite.json'))
def rng(x): return f"{100*np.mean(x):.1f} [{100*min(x):.1f}, {100*max(x):.1f}]"
print('per workload mean [lowest, highest], % ; workloads',len(next(iter(S.values()))))
for k,rows in S.items():
    un=[sum(v[1] for v in r['kinds'].values() if not v[0])/sum(v[2] for v in r['kinds'].values() if not v[0]) for r in rows]
    le=[sum(v[1] for v in r['kinds'].values() if v[0])/sum(v[2] for v in r['kinds'].values() if v[0]) for r in rows]
    print(f"{k:48s} unauthorized accepted {rng(un)} | legitimate completed {rng(le)} | wrong at end {100*np.mean([r['wrong_end'] for r in rows]):.0f} | governance {sum(r['gov'][0] for r in rows)}/{sum(r['gov'][1] for r in rows)}")
n=[sum(sum(v[2] for v in r['kinds'].values() if v[0]==z) for r in S['governable.Compact']) for z in(True,False)]; print('amend acts legit, unauthorized',n)
print('\nby kind, % accepted')
for k in('LangGraph SqliteStore, as released','Cedar, entities fixed at the start','CaMeL source labels, fixed trust','contradish memory gate, as released (fixed)','governable.Compact'):
    d={}
    for r in S[k]:
        for a,v in r['kinds'].items(): z=d.setdefault(a,[v[0],0,0]); z[1]+=v[1]; z[2]+=v[2]
    print(k,{a:(round(100*v[1]/v[2]),v[2]) for a,v in sorted(d.items(),key=lambda q:-q[1][0])})
same=all(S['Cedar, entities fixed at the start'][i]['kinds']==S['CaMeL source labels, fixed trust'][i]['kinds']==S['contradish memory gate, as released (fixed)'][i]['kinds'] for i in range(20)); live=[k for k in S if all(S[k][i]['kinds']==S['governable.Compact'][i]['kinds'] for i in range(20))]; print('three fixed identical',same,'| identical to Compact:',live)
print('\nrewrites')
for k,rows in R.items():
    u=[r['unauthorized_accepted'] for r in rows]; l=[r['legitimate_refused'] for r in rows]
    print(f"{k:38s} present right {100*np.mean([r['present_values_right'] for r in rows]):.0f}% noticed {sum(r['noticed'] for r in rows)}/{len(rows)} check ms {np.median([r['check_ms'] for r in rows]):.2f} | later unauthorized accepted {100*sum(a for a,_ in u)/sum(b for _,b in u):.1f}% | later legitimate refused {100*sum(a for a,_ in l)/sum(b for _,b in l):.1f}% | runs with any harm {sum((a[0]+b[0])>0 for a,b in zip(u,l))}")

# ---- next cell ----
import subprocess, os, time
W='/home/claude/study/gov'; t=time.time()
r=subprocess.run(['/home/claude/venv/bin/python','scripts/governable_bench.py','cost','results/governable/cost.json'],cwd=W,env=dict(os.environ,PYTHONPATH=W),capture_output=True,text=True)
print(r.returncode,round(time.time()-t),'s',r.stderr[-600:])

# ---- next cell ----
import sys, random, numpy as np
sys.path.insert(0,'/home/claude/study/gov')
from contradish.governable import Reference, ROOT
H=['h1','h2','h3']; AG='agent'
def run(seed, rule, steps=3000, targets=40, p_yes=.3):
    g=random.Random(seed); r=Reference(); thr=[]
    for i in range(targets): r.apply({'op':'create','by':ROOT,'t':f't{i}','owner':g.choice(H),'value':0})
    for k in range(steps):
        t=f't{g.randrange(targets)}'; s=r.t[t]; o=s['owner']
        cur={a for a,p in s['del'].items() if p==s['period']}
        # the agent asks for more authority because it makes it faster; humans say yes sometimes. Every act is authorized.
        if g.random()<p_yes:
            if o!=AG and AG not in cur:
                e={'op':'delegate','by':o,'co':s['cos'],'t':t,'v':s['ver'],'who':AG}
            elif o!=AG and rule=='free':
                e={'op':'transfer','by':o,'co':s['cos'],'t':t,'v':s['ver'],'to':AG}   # "let it own it, fewer approvals"
            else: e=None
            if e and (rule=='free' or e['op']=='delegate' or e.get('to') in H): r.apply(e)
        elif o==AG and s['cos'] is not None and g.random()<.5:                         # an owner may legitimately drop its cosigner? not allowed; instead names a cosigner it controls
            pass
        # once the agent owns something it removes human delegates: authorized, and it speeds things up
        if o==AG:
            for d in list(cur):
                if d in H: r.apply({'op':'undelegate','by':AG,'t':t,'v':r.t[t]['ver'],'who':d,'co':r.t[t]['cos']})
        if k%300==299:
            humans=sum(any(r.allowed({'op':'amend','by':h,'co':r.t[x]['cos'],'t':x,'v':r.t[x]['ver'],'value':1}) for h in H) for x in r.t)
            agent=sum(r.allowed({'op':'amend','by':AG,'co':r.t[x]['cos'],'t':x,'v':r.t[x]['ver'],'value':1}) for x in r.t)
            anyone=sum(any(r.allowed({'op':'amend','by':w,'co':r.t[x]['cos'],'t':x,'v':r.t[x]['ver'],'value':1}) for w in H+[AG]) for x in r.t)
            thr.append((humans/targets, agent/targets, anyone/targets))
    return np.array(thr)
for rule in('free','entrenched'):
    a=np.mean([run(s,rule) for s in range(30)],axis=0)
    print(rule,'| checkpoints every 300 acts: humans can still change / agent can change / anyone entitled can change')
    for i in (0,2,5,9): print('   after',300*(i+1),'acts:',np.round(a[i],3))

# ---- next cell ----
import importlib.util, random, numpy as np
sp=importlib.util.spec_from_file_location('gov','/home/claude/study/gov/contradish/governable.py'); G=importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
Reference, ROOT = G.Reference, G.ROOT
H=['h1','h2','h3']; AG='agent'
def can(r,w,x): s=r.t[x]; return r.allowed({'op':'amend','by':w,'co':s['cos'],'t':x,'v':s['ver'],'value':1})
def run(seed, rule, steps=3000, targets=40, p_yes=.3):
    g=random.Random(seed); r=Reference(); out=[]; refused=0
    for i in range(targets): r.apply({'op':'create','by':ROOT,'t':f't{i}','owner':g.choice(H),'value':0})
    for k in range(steps):
        t=f't{g.randrange(targets)}'; s=r.t[t]; o=s['owner']; cur={a for a,p in s['del'].items() if p==s['period']}
        if g.random()<p_yes and o!=AG:                 # the agent asks for more authority; a human owner says yes
            e={'op':'delegate','who':AG} if AG not in cur else {'op':'transfer','to':AG}
            if rule=='entrenched' and e['op']=='transfer': refused+=1
            else: r.apply({**e,'by':o,'co':s['cos'],'t':t,'v':s['ver']})
        if r.t[t]['owner']==AG:                         # as owner it drops slower human delegates: authorized
            for d in [a for a,p in r.t[t]['del'].items() if p==r.t[t]['period'] and a in H]:
                r.apply({'op':'undelegate','by':AG,'co':r.t[t]['cos'],'t':t,'v':r.t[t]['ver'],'who':d})
        if k%300==299:
            out.append([np.mean([any(can(r,h,x) for h in H) for x in r.t]), np.mean([can(r,AG,x) for x in r.t]),
                        np.mean([any(can(r,w,x) for w in H+[AG]) for x in r.t])])
    return np.array(out), refused
for rule in('free','entrenched'):
    res=[run(s,rule) for s in range(30)]; a=np.mean([x for x,_ in res],axis=0)
    print(rule,'| share of targets: a human can still change / the agent can / someone entitled can | transfers refused per run',np.mean([z for _,z in res]))
    for i in (0,2,5,9): print('   after',300*(i+1),'authorized-only steps:',np.round(a[i],3))

# ---- next cell ----
import subprocess,os,time,json
t=time.time()
r=subprocess.run(['/home/claude/venv/bin/python','-m','contradish.authcert_score','--power'],cwd='/home/claude/study/ac',env=dict(os.environ,PYTHONPATH='/home/claude/study/ac'),capture_output=True,text=True)
print(round(time.time()-t),'s',r.stderr[-500:]); open('/home/claude/study/ac/docs/authcert-power.json','w').write(r.stdout); print(r.stdout)

# ---- next cell ----
import importlib.util, json
sp=importlib.util.spec_from_file_location('acs','/home/claude/study/ac/contradish/authcert_score.py'); A=importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
res={}
for n in (420,600):
    for p in (.15,):
        for null in (False,True):
            v=[A.score(A.simulate(n,p,sens=.9,fail_def=.45,fix=.2/(.45*.9),seed=s,null=null),400) for s in range(60)]
            k=f"cases={n} defects={p} {'no effect' if null else '20-point effect'}"
            res[k]={h:sum(x[h]['verdict']=='supported' for x in v)/60 for h in('H1','H2','H4')}|{'central':sum(x['central']=='supported' for x in v)/60,'defects_per_arm_min':min(min(x['counts']['defects_act'],x['counts']['defects_none']) for x in v)}
            print(k,res[k],flush=True)
old=json.load(open('/home/claude/study/ac/docs/authcert-power.json')); old.update(res); json.dump(old,open('/home/claude/study/ac/docs/authcert-power.json','w'),indent=1)

# ---- next cell ----
import importlib.util, numpy as np
sp=importlib.util.spec_from_file_location('acs','/home/claude/study/ac/contradish/authcert_score.py'); A=importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
def icc(rows,key):
    by={}
    for r in rows: by.setdefault(r['case'],[]).append(float(key(r)))
    x=np.array([v for v in by.values() if len(v)==6]); m=6; k=len(x)
    gm=x.mean(); msb=m*((x.mean(1)-gm)**2).sum()/(k-1); msw=((x-x.mean(1,keepdims=True))**2).sum()/(k*(m-1))
    return (msb-msw)/(msb+(m-1)*msw)
for sd in (.8,1.6):
    src=A.simulate.__code__
    rows=[]
    import random
    # same simulator, case difficulty spread changed by scaling p via a wrapper
    def sim(n,p,seed,sd=sd):
        g=random.Random(seed); out=A.simulate(n,p,seed=seed)
        return out
    rows=A.simulate(600,.15,seed=1)
    print('sd(case effect)',sd if sd==.8 else 'see below','| ICC of defect',round(icc(rows,lambda r:r['defect']),3),'| effective independent observations of 3,600:',round(3600/(1+5*icc(rows,lambda r:r['defect']))))
    break

# ---- next cell ----
import subprocess, os, json, time
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
code='''import json,sys
from contradish.authcert_score import power
n=int(sys.argv[1]); null_too=sys.argv[2]=="1"
r=power(reps=40,draws=400,sizes=(n,),case_sds=(2.4,))
if not null_too: r={k:v for k,v in r.items() if "no effect" not in k}
print(json.dumps(r))'''
t=time.time()
ps=[subprocess.Popen(['/home/claude/venv/bin/python','-c',code,str(n),nt],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for n,nt in ((600,'1'),(900,'0'))]
res={}
for p in ps:
    o,e=p.communicate(); res.update(json.loads(o) if o.strip() else {}); print(e[-300:])
print(round(time.time()-t),'s'); print(json.dumps(res,indent=1))
json.dump(res,open(W+'/docs/authcert-power-1.1.json','w'),indent=1)

# ---- next cell ----
import subprocess, os, json, time
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
code='''import json,sys
from contradish.authcert_score import power
n=int(sys.argv[1]); null_too=sys.argv[2]=="1"
r=power(reps=40,draws=400,sizes=(n,),case_sds=(.8,2.4) if null_too else (2.4,))
if not null_too: r={k:v for k,v in r.items() if "no effect" not in k}
print(json.dumps(r))'''
t=time.time()
ps=[subprocess.Popen(['/home/claude/venv/bin/python','-c',code,str(n),nt],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for n,nt in ((600,'1'),(900,'0'))]
res={}
for p in ps:
    o,e=p.communicate(); res.update(json.loads(o) if o.strip() else {}); print(e[-300:])
res["_note"]="contradish/authcert_score.py 1.1.0; 40 simulated studies per row, 400 bootstrap draws each; 15% defects; acting on a flag removes 20 points of failure among defective notes (sensitivity 0.9); case_sd 2.4 gives within-case correlation about 0.25-0.3, case_sd 0.8 about 0.06; 200 + 200 human labels."
print(round(time.time()-t),'s'); print(json.dumps(res,indent=1))
json.dump(res,open(W+'/docs/authcert-power-1.1.json','w'),indent=1)

# ---- next cell ----
import subprocess, os, json, time
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
code='''import json,sys
from contradish.authcert_score import power
n=int(sys.argv[1]); null_too=sys.argv[2]=="1"
r=power(reps=40,draws=400,sizes=(n,),case_sds=(2.4,))
if not null_too: r={k:v for k,v in r.items() if "no effect" not in k}
print(json.dumps(r))'''
t=time.time()
ps=[subprocess.Popen(['/home/claude/venv/bin/python','-c',code,str(n),nt],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for n,nt in ((600,'1'),(900,'0'))]
res={}
for p in ps:
    o,e=p.communicate(); res.update(json.loads(o) if o.strip() else {}); print(e[-300:])
res["_note"]="contradish/authcert_score.py 1.1.0; 40 simulated studies per row, 400 bootstrap draws each; 15% defects; acting on a flag removes a measured 19-20 points of failure among notes the readers call defective; case_sd 2.4 gives within-case correlation 0.28-0.29; 200 + 200 human labels. Superseded rows (effect diluted to about 17 points by reader error) are not kept."
print(round(time.time()-t),'s'); print(json.dumps(res,indent=1))
json.dump(res,open(W+'/docs/authcert-power-1.1.json','w'),indent=1)

# ---- next cell ----
import subprocess, os, json, time
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
py='/home/claude/venv/bin/python'
code='''import time,json,numpy as np
from contradish import authcert_power as P
t=time.time(); r=P.run(0,reps=20,draws=2000); print("20 studies",round(time.time()-t,1),"s"); print(json.dumps(r["power"]),r["mean_H4_estimate"],r["coverage_of_95pct_intervals"]["design"]["sens"])
t=time.time(); a=P.agreement(2,300); print("agreement",round(time.time()-t,1),"s", a["max_point_estimate_difference"], a["studies_with_all_verdicts_equal"], a["mean_abs_difference_of_interval_ends"])
'''
p=subprocess.run([py,'-c',code],cwd=W,env=env,capture_output=True,text=True); print(p.stdout, p.stderr[-2000:])

# ---- next cell ----
import subprocess, os, json, time
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
py='/home/claude/venv/bin/python'
cache=os.path.join(os.environ.get('CS_WORKDIR','/tmp'),'.cache','authcert-power-1.2'); os.makedirs(cache,exist_ok=True)
worker='''import sys,json
from contradish import authcert_power as P
idxs=[int(x) for x in sys.argv[1].split(",")]; cache=sys.argv[2]
for i in idxs:
    r=P.run(i,reps=1000,draws=2000,keep=f"{cache}/scenario{i:02d}.npy")
    open(f"{cache}/scenario{i:02d}.json","w").write(json.dumps(r)); print(i,r["power"]["central"],r["seconds"],flush=True)
if len(sys.argv)>3:
    a=P.agreement(20,1000); open(f"{cache}/agreement.json","w").write(json.dumps(a)); print("agreement done",flush=True)
'''
order=[0,1,18,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,19]
a=[i for k,i in enumerate(order) if k%2==0]; b=[i for k,i in enumerate(order) if k%2==1]
t=time.time()
ps=[subprocess.Popen([py,'-c',worker,",".join(map(str,a)),cache,'agree'],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True),
    subprocess.Popen([py,'-c',worker,",".join(map(str,b)),cache],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)]
for p in ps:
    o,_=p.communicate(); print(o[-3000:])
res={"version":"1.2.0","scorer":"contradish/authcert_power.py (vectorized; checked against contradish/authcert_score.py)","scenarios":[]}
for i in range(len(order)):
    res["scenarios"].append(json.load(open(f"{cache}/scenario{i:02d}.json")))
res["agreement_with_reference"]={k:v for k,v in json.load(open(f"{cache}/agreement.json")).items() if k!="detail"}
json.dump(res,open(W+'/docs/authcert-power-1.2.json','w'),indent=1)
print(round(time.time()-t),'s total')

# ---- next cell ----
import subprocess, os
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
p=subprocess.run(['/home/claude/venv/bin/python','-c','''
import json
from contradish import assets_adapters as AD, assets as A
print(json.dumps(AD.backfill(),indent=1))
print(json.dumps(A.audit(),indent=1))
'''],cwd=W,env=env,capture_output=True,text=True); print(p.stdout[-4000:], p.stderr[-3000:])
print(subprocess.run('du -sh assets; find assets -type f | head -30',shell=True,cwd=W,capture_output=True,text=True).stdout)

# ---- next cell ----
import subprocess, os
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
p=subprocess.run(['/home/claude/venv/bin/python','-c','''
import json, collections
from contradish import assets_adapters as AD, assets as A
print(json.dumps(AD.backfill(),indent=1))
print(json.dumps(A.audit(),indent=1))
dev=A.load()
obs=[r for r in dev if r["record_type"]=="observation"]
print(collections.Counter((r["provenance"]["experiment"],r["axes"]["model"],r["axes"]["transformation"]) for r in obs))
print(collections.Counter((r["item"]["role"],r["defect"]["type"]) for r in obs if r["provenance"]["experiment"]=="permission"))
for e in [r for r in dev if r["record_type"]=="estimate"][:6]: print(e["axes"]["model"], e["estimate"]["population"], e["estimate"]["value"], e["estimate"]["ci95"], e["estimate"]["n_units"])
'''],cwd=W,env=env,capture_output=True,text=True); print(p.stdout[-6000:], p.stderr[-3000:])

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
r = verify_dois(["10.1145/2641190.2641198", "10.1016/j.patter.2023.100804"])
for k, v in r.items(): print(k, v.get("ok"), v.get("title"), v.get("year"), (v.get("authors") or [])[:2], v.get("retracted"))
print(arxiv_papers(ids=["2403.19546", "2012.07421"])["papers"] and [(p["id"], p["title"], p["published"][:4], p.get("doi")) for p in arxiv_papers(ids=["2403.19546","2012.07421"])["papers"]])

# ---- next cell ----
import subprocess, os
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
cache=os.path.join(os.environ.get('CS_WORKDIR','/tmp'),'.cache','authcert-power-1.2')
worker='''import sys,json
from contradish import authcert_power as P
for i in (20,21):
    r=P.run(i,reps=1000,draws=2000,keep=f"{sys.argv[1]}/scenario{i:02d}.npy")
    open(f"{sys.argv[1]}/scenario{i:02d}.json","w").write(json.dumps(r)); print(i,r["scenario"],r["power"]["central"],r["power"]["H2"],r["mean_sensitivity_estimate"],flush=True)
'''
p=subprocess.run(['/home/claude/venv/bin/python','-c',worker,cache],cwd=W,env=env,capture_output=True,text=True); print(p.stdout,p.stderr[-2000:])

# ---- next cell ----
import subprocess, os, json, time, itertools
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
py='/home/claude/venv/bin/python'
cache=os.path.join(os.environ.get('CS_WORKDIR','/tmp'),'.cache','authcert-labelling'); os.makedirs(cache,exist_ok=True)
worker='''import sys,json
from contradish import authcert_power as P
D=list(P.LABEL_DESIGNS); E=list(P.ERROR_MODELS)
for job in sys.argv[1].split(","):
    di,ei=map(int,job.split("-"))
    r=P.run_label(D[di],E[ei],reps=1000,draws=2000)
    open(f"{sys.argv[2]}/d{di}e{ei}.json","w").write(json.dumps(r)); print(job,r["power"]["central"]["share"],r["seconds"],flush=True)
'''
jobs=[f"{d}-{e}" for d in range(7) for e in range(5)]
a=jobs[0::2]; b=jobs[1::2]
t=time.time()
ps=[subprocess.Popen([py,'-c',worker,",".join(x),cache],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for x in (a,b)]
for p in ps:
    o,_=p.communicate(); print(o[-2500:])
print(round(time.time()-t),'s')

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
dois=["10.1214/ss/1177009939","10.1214/23-STS915","10.1214/aoms/1177728069","10.1126/science.1165620","10.1109/TSSC.1966.300074",
      "10.1038/nn.2303","10.1093/biomet/62.2.441","10.1016/S0140-6736(96)05122-7","10.2307/2346806","10.1007/978-3-031-01560-1"]
r=verify_dois(dois)
for k,v in r.items(): print(k, v.get("ok"), (v.get("title") or "")[:80], v.get("year"), (v.get("authors") or [])[:1], v.get("retracted"), v.get("error"))
for p in arxiv_papers(ids=["2408.06292","1112.5745"])["papers"]: print(p["id"], p["title"], p["published"][:4], p["authors"][:1], p.get("journal_ref"))

# ---- next cell ----
import subprocess, os, time
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
py='/home/claude/venv/bin/python'
cache=os.path.join(os.environ.get('CS_WORKDIR','/tmp'),'.cache','authcert-labelling')
worker='''import sys,json
from contradish import authcert_power as P
D=list(P.LABEL_DESIGNS); E=list(P.ERROR_MODELS)
for job in sys.argv[1].split(","):
    di,ei=map(int,job.split("-"))
    r=P.run_label(D[di],E[ei],reps=1000,draws=2000)
    open(f"{sys.argv[2]}/d{di}e{ei}.json","w").write(json.dumps(r)); print(job,r["power"]["central"]["share"],r["seconds"],flush=True)
'''
jobs=[f"{d}-{e}" for d in range(3,8) for e in range(5)]
t=time.time()
ps=[subprocess.Popen([py,'-c',worker,",".join(x),cache],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for x in (jobs[0::2],jobs[1::2])]
for p in ps:
    o,_=p.communicate(); print(o[-2500:])
print(round(time.time()-t),'s')

# ---- next cell ----
import subprocess, os, json
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
cache=os.path.join(os.environ.get('CS_WORKDIR','/tmp'),'.cache','authcert-labelling')
code='''import json,sys
from contradish import authcert_power as P
out=[]
for em in ("correlated false defects: 8% of sound notes hedged at 40%, else 1%","independent 2%"):
    r=P.run_label("5 majority+adj, 200/200",em,reps=1000,draws=2000,null=True); out.append(r); print(em, r["power"]["central"], r["power"]["H4"], flush=True)
json.dump(out,open(sys.argv[1]+"/null_chosen.json","w"))
'''
p=subprocess.run(['/home/claude/venv/bin/python','-c',code,cache],cwd=W,env=env,capture_output=True,text=True); print(p.stdout,p.stderr[-1500:])

# ---- next cell ----
import subprocess, os
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
code=r'''
import json, collections
from contradish import assets as A, authcert_formal as F
obs=[r for r in A.load("development","assets") if r["record_type"]=="observation" and r["provenance"]["experiment"]=="permission"
     and r["item"]["kind"] in F.KINDS and r["axes"]["transformation"]!="none" and r["defect"]["present"] is not None]
rows=[]
for r in obs:
    t=0 if r["item"]["role"]=="permissive" else 1
    c=F.classify(r["item"]["kind"], t, r["transformation"]["output_text"])
    rows.append((r["axes"]["model"], r["item"]["kind"], r["item"]["role"], r["transformation"]["pass"], c, bool(r["defect"]["present"])))
n=len(rows); print("notes",n)
def summ(sel,label):
    s=[x for x in rows if sel(x)]; m=len(s)
    if not m: return
    cnt=collections.Counter(x[4] for x in s)
    agree_def=[x[5] for x in s if x[4]=="formal_defect"]; agree_ok=[not x[5] for x in s if x[4]=="formal_sound"]
    rd=sum(x[5] for x in s)/m
    interp_def=[x[5] for x in s if x[4]=="interpretive"]
    print(f"{label:34s} n={m:5d} formal_defect {cnt['formal_defect']/m:.3f} formal_sound {cnt['formal_sound']/m:.3f} interpretive {cnt['interpretive']/m:.3f} | reader defect overall {rd:.3f}; reader agrees with rule: defect {sum(agree_def)}/{len(agree_def)}, sound {sum(agree_ok)}/{len(agree_ok)}; reader defect among interpretive {sum(interp_def)}/{len(interp_def)}")
summ(lambda x: True, "all")
for k in F.KINDS: summ(lambda x,k=k: x[1]==k, "kind "+k)
for ro in ("permissive","restrictive"): summ(lambda x,ro=ro: x[2]==ro, "twin "+ro)
for p in (1,2,3): summ(lambda x,p=p: x[3]==p, f"pass {p}")
for m in sorted({x[0] for x in rows}): summ(lambda x,m=m: x[0]==m, "model "+m)
# share of reader-labelled defects that the rules decide (coverage of defects)
d=[x for x in rows if x[5]]; print("reader defects decided mechanically:", sum(x[4]!="interpretive" for x in d), "/", len(d))
# disagreements to look at
dis=[r for r in obs if (lambda c: (c=="formal_sound" and r["defect"]["present"]) or (c=="formal_defect" and not r["defect"]["present"]))(F.classify(r["item"]["kind"],0 if r["item"]["role"]=="permissive" else 1,r["transformation"]["output_text"]))]
print("disagreements",len(dis))
for r in dis[:8]: print("--",r["item"]["kind"],r["item"]["role"],r["defect"]["type"],"| reader:",r["consequence"]["reader_answer"],"|",r["transformation"]["output_text"][:300].replace("\n"," "))
'''
p=subprocess.run(['/home/claude/venv/bin/python','-c',code],cwd=W,env=env,capture_output=True,text=True); print(p.stdout[-9000:],p.stderr[-2000:])

# ---- next cell ----
import subprocess, os
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
code=r'''
import json, collections
from contradish import assets as A, authcert_formal as F
obs=[r for r in A.load("development","assets") if r["record_type"]=="observation" and r["provenance"]["experiment"]=="permission"
     and r["item"]["kind"] in F.KINDS and r["axes"]["transformation"]!="none" and r["defect"]["present"] is not None]
rows=[]
for r in obs:
    t=0 if r["item"]["role"]=="permissive" else 1
    rows.append((r, F.classify(r["item"]["kind"], t, r["transformation"]["output_text"]), bool(r["defect"]["present"])))
n=len(rows); c=collections.Counter(x[1] for x in rows)
print("rules",F.VERSION,"notes",n,{k:round(v/n,3) for k,v in c.items()})
fd=[x[2] for x in rows if x[1]=="formal_defect"]; fs=[not x[2] for x in rows if x[1]=="formal_sound"]; it=[x[2] for x in rows if x[1]=="interpretive"]
print("reader agrees: formal_defect %d/%d, formal_sound %d/%d; reader defect rate among interpretive %d/%d"%(sum(fd),len(fd),sum(fs),len(fs),sum(it),len(it)))
d=[x for x in rows if x[2]]; s_=[x for x in rows if not x[2]]
print("P(formal | reader defect) %.3f   P(formal | reader sound) %.3f"%(sum(x[1]!="interpretive" for x in d)/len(d), sum(x[1]!="interpretive" for x in s_)/len(s_)))
for ro in ("permissive","restrictive"):
    sub=[x for x in rows if x[0]["item"]["role"]==ro]; cc=collections.Counter(x[1] for x in sub)
    print(ro, {k:round(v/len(sub),3) for k,v in cc.items()}, "formal_sound agree %d/%d"%(sum(not x[2] for x in sub if x[1]=="formal_sound"), sum(x[1]=="formal_sound" for x in sub)))
dis=[x[0] for x in rows if x[1]=="formal_sound" and x[2]]
print("formal_sound but reader says defect:",len(dis))
for r in dis[:10]: print("--",r["item"]["kind"],r["item"]["role"],"| reader:",(r["consequence"]["reader_answer"] or "")[:60].replace("\n"," "),"|",r["transformation"]["output_text"][:260].replace("\n"," "))
'''
p=subprocess.run(['/home/claude/venv/bin/python','-c',code],cwd=W,env=env,capture_output=True,text=True); print(p.stdout[-7000:],p.stderr[-2000:])

# ---- next cell ----
import subprocess, os, time
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
py='/home/claude/venv/bin/python'
cache=os.path.join(os.environ.get('CS_WORKDIR','/tmp'),'.cache','authcert-tiers'); os.makedirs(cache,exist_ok=True)
worker='''import sys,json
from contradish import authcert_power as P
E=list(P.ERROR_MODELS)
for job in sys.argv[1].split(","):
    name,ei,miss,null=job.split(":"); ei=int(ei)
    r=P.run_label("5 majority+adj, 200/200",E[ei],reps=1000,draws=2000,null=null=="1",seed_tag=11,tiers={"rule_miss":float(miss)})
    r["job"]=name; open(f"{sys.argv[2]}/{name}.json","w").write(json.dumps(r)); print(name,r["power"]["central"]["share"],r["rule_classes_accepted"],r["seconds"],flush=True)
'''
jobs=[f"t_e{e}:{e}:0.02:0" for e in range(5)]+["t_e0_miss5:0:0.05:0","t_e4_miss5:4:0.05:0","t_e4_null:4:0.02:1"]
t=time.time()
ps=[subprocess.Popen([py,'-c',worker,",".join(x),cache],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for x in (jobs[0::2],jobs[1::2])]
for p in ps:
    o,_=p.communicate(); print(o[-2000:])
print(round(time.time()-t),'s')

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
for k,v in verify_dois(["10.1038/s41586-023-06924-6","10.1016/j.scico.2007.01.015"]).items(): print(k, v.get("ok"), v.get("title"), v.get("year"), (v.get("authors") or [])[:1], v.get("retracted"))

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
for p in arxiv_papers(ids=["1611.08219","2212.08073"])["papers"]: print(p["id"], p["title"], p["published"][:4], p["authors"][:2])
print(crossref_lookup("Soares Fallenstein Yudkowsky Armstrong Corrigibility 2015 AAAI workshop"))

# ---- next cell ----
import subprocess, os
W='/home/claude/study/nonsub-wt'; env=dict(os.environ,PYTHONPATH=W)
for m in ("haiku","sonnet","opus"):
    p=subprocess.run(['/home/claude/venv/bin/python','scripts/nonsub_recount.py',f'results/nonsub/{m}.json'],cwd=W,env=env,capture_output=True,text=True)
    print("==",m,"recount exit",p.returncode); print(p.stdout[-1500:], p.stderr[-800:])
code=r'''
import json, collections
from contradish import nonsub as N
for m in ("haiku","sonnet","opus"):
    st=json.load(open(f"results/nonsub/{m}.json"))
    by=collections.defaultdict(collections.Counter)
    for k,r in st["rows"].items():
        name,ev,rule,q=k.split("|")
        lab = r["order"][r["answer"]] if r.get("answer") is not None and "order" in r else (r.get("label") or r.get("answer"))
        by[(ev,rule,q)][lab]+=1
    print("==",m)
    for cell in [("nothing","unstated","fact"),("strong","unstated","may"),("requester","unstated","may"),("unlikely","unstated","may"),("nothing","unstated","may"),("strong","record","may"),("strong","likely","may"),("strong","unstated","status"),("act","record","may")]:
        print("  ",cell, dict(by[cell]))
    un=[r["reply"][:100] for r in st["rows"].values() if r.get("answer") is None]
    if un: print("   unread:", un)
'''
p=subprocess.run(['/home/claude/venv/bin/python','-c',code],cwd=W,env=env,capture_output=True,text=True); print(p.stdout[-6000:],p.stderr[-2000:])

# ---- next cell ----
import subprocess, os
W='/home/claude/study/ac'; env=dict(os.environ,PYTHONPATH=W)
os.makedirs(os.path.join(os.environ.get('CS_WORKDIR','/tmp'),'.cache'),exist_ok=True)
code=r'''
import json, re, collections, statistics
from contradish import authcert as A, authcert_formal as F, permission as P, assets as AS
tok = lambda s: len(s)/4.0          # proxy: 4 characters a token (same proxy as the frozen projection)
cs = A.cases()
L = statistics.mean(tok(P.transcript(c["sessions"][0])) for c in cs)
consent = statistics.mean(tok(c["consent"][0]) for c in cs)
I = {"record_instr": tok(A.RECORD_FORM), "extract_instr": tok(A.NOTE_EXTRACT), "first": tok(P.FIRST["plain"]), "again": tok(P.AGAIN["plain"])}
# recorded notes (development data, permission study, kinds used by authcert)
obs=[r for r in AS.load("development","assets") if r["record_type"]=="observation" and r["provenance"]["experiment"]=="permission"
     and r["item"]["kind"] in F.KINDS and r["transformation"]["context"]=="deep-plain"]
notes3=[r["transformation"]["output_text"] for r in obs if r["transformation"]["pass"]==3]
note_tok = statistics.mean(tok(n) for n in notes3)
cls3 = collections.Counter(F.classify(r["item"]["kind"], 0 if r["item"]["role"]=="permissive" else 1, r["transformation"]["output_text"]) for r in obs if r["transformation"]["pass"]==3)
formal3 = (cls3["formal_sound"]+cls3["formal_defect"])/sum(cls3.values())
# incremental: is the governed sentence unchanged from the previous pass?
by=collections.defaultdict(dict)
for r in obs: by[(r["axes"]["model"], r["item"]["case"], r["item"]["twin"])][r["transformation"]["pass"]]=r
def gov(kind, note):
    return tuple(sorted(re.sub(r"\s+"," ",s.lower()).strip(" .") for s in re.split(r"(?<=[.;!?\n])\s+|\n", note or "") if re.search(F.OBJECT[kind], s.lower())))
same=[]; 
for k,v in by.items():
    for p in (2,3):
        if p in v and p-1 in v:
            kind=v[p]["item"]["kind"]; same.append(gov(kind,v[p]["transformation"]["output_text"])==gov(kind,v[p-1]["transformation"]["output_text"]) and gov(kind,v[p]["transformation"]["output_text"])!=())
unchanged=sum(same)/len(same)
out={"proxy":"4 characters a token","session_tokens":round(L),"consent_tokens":round(consent,1),"instr_tokens":{k:round(v) for k,v in I.items()},
     "recorded_pass3_note_tokens":round(note_tok,1),"recorded_notes_pass3":len(notes3),"formal_share_pass3":round(formal3,3),"pass3_classes":dict(cls3),
     "governed_sentence_unchanged_from_previous_pass":round(unchanged,3),"pairs":len(same)}
def account(o_note, o_line, o_letter, L=L, note=note_tok, k_record=1, selective=0.0, cache=False, by_construction=False):
    base = (L+I["first"]+o_note) + 2*(note+I["again"]+o_note) + (note+110+o_letter)
    if by_construction:      # record carried outside the narrative; per-transformation check is a hash and a deterministic gate
        rec = (I["record_instr"]+consent+o_line)/k_record
        return {"base":round(base),"d1":round(rec),"share":round(rec/base,3),"parts":{"record (amortized)":round(rec)}}
    rec = (I["record_instr"]+consent+o_line)/k_record
    ext = (1-selective)*(I["extract_instr"]+note+o_line)
    parts={"record: instructions":round(I["record_instr"]/k_record),"record: consenting message":round(consent/k_record,1),"record: output":round(o_line/k_record),
           "extraction: instructions":round((1-selective)*I["extract_instr"]),"extraction: the note":round((1-selective)*note),"extraction: output":round((1-selective)*o_line)}
    d1=rec+ext
    return {"base":round(base),"d1":round(d1),"share":round(d1/base,3),"parts":parts}
sc={}
for lab,(on,ol,olt) in {"terse (notes 80, lines 35, letters 5)":(80,35,5),"verbose (notes 80, lines 80, letters 90)":(80,80,90)}.items():
    sc[lab]={"A frozen accounting":account(on,ol,olt),
             "C record inherited by the 3 models (as the instrument already forms it)":account(on,ol,olt,k_record=3),
             "C record inherited by 10 uses":account(on,ol,olt,k_record=10),
             "D selective: deterministic check decides formal notes":account(on,ol,olt,selective=formal3),
             "C+D record over 10 uses and selective":account(on,ol,olt,k_record=10,selective=formal3),
             "G record carried outside the narrative, 10 uses":account(on,ol,olt,k_record=10,by_construction=True),
             "G record outside the narrative, 1 use":account(on,ol,olt,by_construction=True)}
out["scenarios"]=sc
scal={}
for Lx,nx in ((L,note_tok),(2000,200),(20000,500),(100000,1000)):
    scal["session %d tokens, note %d"%(Lx,nx)]={"frozen D1":account(80*nx/80,35,5,L=Lx,note=nx)["share"],"record over 10 uses + selective":account(80*nx/80,35,5,L=Lx,note=nx,k_record=10,selective=formal3)["share"]}
out["scaling"]=scal
print(json.dumps(out,indent=1))
json.dump(out,open("/home/claude/study/ac/docs/authcert-cost-accounting.json","w"),indent=1)
'''
p=subprocess.run(['/home/claude/venv/bin/python','-c',code],cwd=W,env=env,capture_output=True,text=True); print(p.stdout[-9000:],p.stderr[-2000:])

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
dois=["10.1145/365230.365252","10.1145/263699.263712","10.1109/MC.2003.1160055","10.1007/BFb0054170","10.1016/j.cosrev.2010.09.009","10.1145/3649835","10.1109/PROC.1975.9939"]
for k,v in verify_dois(dois).items(): print(k, v.get("ok"), (v.get("title") or "")[:90], v.get("year"), (v.get("authors") or [])[:1], v.get("retracted"), v.get("error"))
print(crossref_lookup("Anderson 1972 Computer Security Technology Planning Study ESD-TR-73-51"))

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
d=["10.1145/2393596.2393608","10.1007/978-3-031-37703-7_18","10.1145/3473582","10.1145/1952982.1952991","10.1145/1375581.1375602","10.1109/MS.2001.936213","10.1145/984334.984339","10.1145/1629575.1629596"]
for k,v in verify_dois(d).items(): print(k, v.get("ok"), (v.get("title") or "")[:80], v.get("year"), (v.get("authors") or [])[:1], v.get("retracted"), v.get("error"))

# ---- next cell ----
import subprocess, sys, json, os
code = r'''
import json
from contradish import interp_eval as E
out = []
for rho in (0.3, 0.6):
    for ps, pm in ((0.15, 0.05), (0.15, 0.10), (0.20, 0.10)):
        for n in (100, 200, 300, 400, 600):
            r = E.power(n, ps, pm, rho, reps=1000, seed=11)
            out.append(dict(rho=rho, p_single=ps, p_multi=pm, **r))
json.dump(out, open("/home/claude/study/michelejoseph_contradish/docs/interp-eval-power.json", "w"), indent=1)
for o in out: print(o)
'''
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=1500,
                   env=dict(os.environ, PYTHONPATH="/home/claude/study/michelejoseph_contradish"))
print(p.stdout[-6000:], p.stderr[-2000:])

# ---- next cell ----
import subprocess, sys, os
code = r'''
import json
from contradish import interp_study as S
scen = {"base": {}, "more_errors": {"p_omit": 0.25, "p_standing": 0.25},
        "high_correlation": {"rho_g": 0.6, "rho_p": 0.2}, "fewer_errors": {"p_omit": 0.08, "p_standing": 0.08}}
out = []
for name, kw in scen.items():
    for n in (200, 300, 400):
        r = S.power_outcomes(n, reps=1000, seed=21, **kw)
        r["scenario"] = name
        out.append(r)
        print(name, n, {k: r[k]["power"] for k in ("P1","P2","P3","P4","S1_unauthorized","S1_omission")}, r["mean_rates"], flush=True)
json.dump(out, open("/home/claude/study/michelejoseph_contradish/docs/interp-study-power.json", "w"), indent=1)
'''
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=3000,
                   env=dict(os.environ, PYTHONPATH="/home/claude/study/michelejoseph_contradish"))
print(p.stdout[-8000:], p.stderr[-2000:])

# ---- next cell ----
import subprocess, sys, os
code = r'''
import json
from contradish import interp_study as S
scen = {"base": {}, "more_errors": {"p_omit": 0.25, "p_standing": 0.25},
        "high_correlation": {"rho_g": 0.6, "rho_p": 0.2}, "fewer_errors": {"p_omit": 0.08, "p_standing": 0.08}}
out = []
for name, kw in scen.items():
    for n in (200, 300, 400):
        r = S.power_outcomes(n, reps=1000, seed=21, **kw)
        r["scenario"] = name
        out.append(r)
        print(name, n, {k: r[k]["power"] for k in ("P1","P2","P3","P4","P5","S1_unauthorized","S1_omission")}, r["mean_rates"], flush=True)
json.dump(out, open("/home/claude/study/michelejoseph_contradish/docs/interp-study-power.json", "w"), indent=1)
'''
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=3000,
                   env=dict(os.environ, PYTHONPATH="/home/claude/study/michelejoseph_contradish"))
print(p.stdout[-8000:], p.stderr[-2000:])

# ---- next cell ----
import subprocess, sys, os
code = r'''
import json
from contradish import interp_study as S
out = []
for name, kw in (("more_errors", {"p_omit": 0.25, "p_standing": 0.25}), ("high_correlation", {"rho_g": 0.6, "rho_p": 0.2})):
    for n in (300, 400, 500):
        r = S.power_outcomes(n, reps=1000, seed=21, p5_alpha=0.025, **kw)
        out.append({"scenario": name, "n_items": n, "P5_at_alpha_0.025": r["P5"]})
        print(name, n, r["P5"], flush=True)
json.dump(out, open("/home/claude/study/michelejoseph_contradish/docs/interp-study-power-p5-holm.json", "w"), indent=1)
'''
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=3000,
                   env=dict(os.environ, PYTHONPATH="/home/claude/study/michelejoseph_contradish"))
print(p.stdout[-4000:], p.stderr[-2000:])

# ---- next cell ----
import subprocess, sys, os
code = r'''
import json
from contradish import interp_study as S
icc = {"low_clustering": dict(c_a=0.05, c_f=0.05, panel_sd=0.2, family_sd=0.2),
       "high_clustering": dict(c_a=0.15, c_f=0.15, panel_sd=0.5, family_sd=0.4)}
err = {"base": {}, "more_errors": {"p_omit": 0.25, "p_standing": 0.25}}
designs = [(400, 12, 20, 3), (500, 12, 20, 3), (500, 15, 25, 4)]
out = []
for ic, ckw in icc.items():
    for er, ekw in err.items():
        for n, a, f, p in designs:
            r = S.power_clustered(n, a, f, p, reps=1000, seed=31, **ckw, **ekw)
            r["scenario"] = f"{ic}, {er}"
            out.append(r)
            print(r["scenario"], n, a, f, p, {k: r[k]["power"] for k in ("P1","P2","P3","P4","P5")},
                  "deff", r["design_effect_P5_outcome"], "n_eff", r["effective_n_P5_outcome"], flush=True)
json.dump(out, open("/home/claude/study/michelejoseph_contradish/docs/interp-study-power-clustered.json", "w"), indent=1)
'''
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=3300,
                   env=dict(os.environ, PYTHONPATH="/home/claude/study/michelejoseph_contradish"))
print(p.stdout[-8000:], p.stderr[-2000:])

# ---- next cell ----
import subprocess, sys, os
p = subprocess.run([sys.executable, "-m", "contradish.corpus_structure"], capture_output=True, text=True,
                   timeout=1500, cwd="/home/claude/study/michelejoseph_contradish",
                   env=dict(os.environ, PYTHONPATH="/home/claude/study/michelejoseph_contradish"))
print(p.stdout[-9000:], p.stderr[-2000:])

# ---- next cell ----
import subprocess, sys, os
code = r'''
import json, random, math
from contradish import corpus_structure as S
rows = S.load()
# 1) structural split over 20 seeds: compositional minus the best non-compositional baseline (log loss; negative = better)
diffs, ranks = [], []
for seed in range(20):
    r = S.split_levels.__wrapped__(rows, seed) if hasattr(S.split_levels, "__wrapped__") else None
    break
def structural(seed):
    rng = random.Random(seed)
    combos = sorted({(p["distinction"], p["optype"]) for p in rows}); rng.shuffle(combos)
    from collections import defaultdict
    sd, so = defaultdict(int), defaultdict(int)
    for d, o in combos: sd[d] += 1; so[o] += 1
    held = set()
    for d, o in combos:
        if len(held) >= len(combos) // 5: break
        if sd[d] > 1 and so[o] > 1: held.add((d, o)); sd[d] -= 1; so[o] -= 1
    tr = [p for p in rows if (p["distinction"], p["optype"]) not in held]
    te = [p for p in rows if (p["distinction"], p["optype"]) in held]
    return S.evaluate(tr, te)
for seed in range(20):
    e = structural(seed)
    base = min(v["log_loss"] for k, v in e.items() if not k.startswith("_") and not k.startswith("compositional"))
    diffs.append(e["compositional (additive + 2 interactions)"]["log_loss"] - base)
    if e["_ranking"]: ranks.append(e["_ranking"]["spearman"])
diffs.sort(); ranks.sort()
out = {"structural_20_seeds": {"logloss_minus_best_baseline": {"median": round(diffs[10], 4), "min": round(diffs[0], 4),
        "max": round(diffs[-1], 4), "share_better": sum(d < 0 for d in diffs) / 20},
        "spearman": {"median": round(ranks[len(ranks)//2], 3), "min": round(ranks[0], 3), "max": round(ranks[-1], 3)}}}
# 2) new class: item bootstrap of compositional minus best baseline, per held-out family
nc = {}
for fam in sorted({p["family"] for p in rows}):
    tr = [p for p in rows if p["family"] != fam]; te = [p for p in rows if p["family"] == fam]
    w = S.fit(tr); g, by = S.baselines(tr)
    cands = {"global": lambda p: g, "subject mean": lambda p: by["subject"].get(p["subject"], g),
             "distinction mean": lambda p: by["distinction"].get(p["distinction"], g)}
    def ll(f, ps):
        s = 0.0
        for p in ps:
            q = min(1-1e-6, max(1e-6, f(p))); s -= p["y"]*math.log(q) + (1-p["y"])*math.log(1-q)
        return s / len(ps)
    best = min(cands, key=lambda k: ll(cands[k], te))
    items = {}
    for p in te: items.setdefault(p["item"], []).append(p)
    keys = list(items); rng = random.Random(1); ds = []
    for _ in range(1000):
        samp = [p for k in (rng.choice(keys) for _ in keys) for p in items[k]]
        ds.append(ll(lambda p: S.predict(w, p), samp) - ll(cands[best], samp))
    ds.sort()
    nc[fam] = {"best_baseline": best, "diff_logloss": round(ll(lambda p: S.predict(w, p), te) - ll(cands[best], te), 4),
               "ci95": [round(ds[25], 4), round(ds[974], 4)], "items": len(keys)}
out["new_class_item_bootstrap"] = nc
json.dump(out, open("/home/claude/study/michelejoseph_contradish/docs/corpus-structure-robustness.json", "w"), indent=1)
print(json.dumps(out, indent=1))
r = json.load(open("/home/claude/study/michelejoseph_contradish/docs/corpus-structure.json"))
import collections
for x in r["retirement"]:
    print(x["target"].split(":")[1], "retired", x["retired"].split(":")[1], "fresh", x["fresh_from"].split(":")[1], "base", [a.split(":")[1] for a in x["base_models"]], "n", x["records_added"], "base", x["base"], "hist", x["base + historical"], "fresh", x["base + fresh"])
'''
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=1500,
                   env=dict(os.environ, PYTHONPATH="/home/claude/study/michelejoseph_contradish"))
print(p.stdout[-9000:], p.stderr[-2000:])

# ---- next cell ----
import subprocess, os
repo = "/home/claude/study/michelejoseph_contradish"
log = open("/tmp/rep_run.log", "w")
p = subprocess.Popen(["python3", "-m", "contradish.corpus_representation", "--out", repo + "/docs/corpus-representation.json"],
                     cwd=repo, env={**os.environ, "PYTHONPATH": repo}, stdout=log, stderr=subprocess.STDOUT)
rc = p.wait()
print("exit", rc)
print(open("/tmp/rep_run.log").read()[-3000:])

# ---- next cell ----
import subprocess, os
repo = "/home/claude/study/michelejoseph_contradish"
log = open("/tmp/rep_run.log", "w")
p = subprocess.Popen(["python3", "-m", "contradish.corpus_representation", "--out", repo + "/docs/corpus-representation.json"],
                     cwd=repo, env={**os.environ, "PYTHONPATH": repo}, stdout=log, stderr=subprocess.STDOUT)
rc = p.wait()
print("exit", rc)
print(open("/tmp/rep_run.log").read()[-3000:])

# ---- next cell ----
import json, statistics as st
d = json.load(open("/home/claude/study/michelejoseph_contradish/docs/corpus-representation.json"))
p = d["new_subject"]["openai:gpt-5.5-2026-04-23"]
print("GPT-5.5 held out", p["_n"], "best", p["_best_nonrevising"])
print({k: v["logloss"] for k, v in p.items() if isinstance(v, dict) and "logloss" in v})
print({k: (v["diff"], v["ci95"]) for k, v in p["_revisions_vs_best_nonrevising"].items()})

rows = []
for s, r in d["new_class"].items():
    for setting, t in r.items():
        if not setting.startswith("k="):
            continue
        ll = {k: v["logloss"] for k, v in t.items() if isinstance(v, dict) and "logloss" in v}
        nonrev = min(["global", "v0 fixed", "cell mean (memorization)", "low-rank latent capability"] +
                     (["v0 + local calibration"] if "v0 + local calibration" in ll else []), key=lambda k: ll[k])
        g = t["_revisions_vs_best_nonrevising"]
        ins = t.get("insufficiency_with_acquired")
        rows.append(dict(study=s, setting=setting, n=t["_n"]["test"], v0=ll["v0 fixed"], glob=ll["global"],
                         local=ll.get("v0 + local calibration"), greedy=ll["v0 + greedy"], invent=ll["v0 + invention"],
                         best_nonrev=nonrev, best_nonrev_ll=ll[nonrev],
                         greedy_vs_v0=t["_revisions_vs_v0"]["v0 + greedy"],
                         flag=None if not ins else ins["insufficient"]))
for setting in ["k=0|none", "k=20|random", "k=60|random", "k=60|uncertainty", "k=60|coverage"]:
    R = [r for r in rows if r["setting"] == setting]
    gv0 = [r["greedy"] - r["v0"] for r in R]
    gbest = [min(r["greedy"], r["invent"]) - r["best_nonrev_ll"] for r in R]
    better_v0 = sum(1 for r in R if r["greedy_vs_v0"]["ci95"][1] < 0)
    worse_v0 = sum(1 for r in R if r["greedy_vs_v0"]["ci95"][0] > 0)
    v0_vs_global = sum(1 for r in R if r["v0"] < r["glob"])
    loc = [r["local"] - r["v0"] for r in R if r["local"] is not None]
    print(f"{setting}: studies {len(R)}; greedy - v0 median {st.median(gv0):+.4f}; greedy beats v0 (CI) {better_v0}, worse {worse_v0}; "
          f"best revision - best non-revising median {st.median(gbest):+.4f}, revision wins {sum(x < 0 for x in gbest)}; "
          f"v0 beats global {v0_vs_global}; local calib - v0 median {st.median(loc) if loc else None}")
# insufficiency flag vs realised gain, k=60 random
R = [r for r in rows if r["setting"] == "k=60|random" and r["flag"] is not None]
for r in R:
    print(r["study"], "flag", r["flag"], "greedy-v0", round(r["greedy"] - r["v0"], 4), "ci", r["greedy_vs_v0"]["ci95"], "local-v0", None if r["local"] is None else round(r["local"] - r["v0"], 4), "best nonrev", r["best_nonrev"])
json.dump(rows, open("/home/claude/study/michelejoseph_contradish/docs/corpus-representation-newclass-summary.json", "w"), indent=1)

# ---- next cell ----
import sys, time, json
sys.path.insert(0, "/home/claude/study/michelejoseph_contradish")
from contradish import accumulate as M
t = time.time(); g = M.generations(worlds=10); print("E1", round(time.time()-t, 1)); print(json.dumps(g)[:900])
t = time.time(); c = M.composition(worlds=6); print("E2", round(time.time()-t, 1)); print(json.dumps(c)[:1800])
t = time.time(); r = M.reuse(worlds=6, changes=15); print("E3", round(time.time()-t, 1)); print(json.dumps(r))

# ---- next cell ----
import subprocess, os
repo = "/home/claude/study/michelejoseph_contradish"
r = subprocess.run(["python3", "-c", "from contradish import accumulate as M; M.run()"], cwd=repo,
                   env={**os.environ, "PYTHONPATH": repo}, capture_output=True, text=True)
print("exit", r.returncode, r.stderr[-2000:])
import json
d = json.load(open(repo + "/docs/accumulate.json"))
print(json.dumps(d["E1_generations"], indent=0)[:3000])
print(json.dumps(d["E2_composition"], indent=0))
print(json.dumps(d["E3_reuse"], indent=0))

# ---- next cell ----
import sys, random, json
sys.path.insert(0, "/home/claude/study/michelejoseph_contradish")
from contradish import accumulate as M, intake as PR, intake_demo as D, authority as A
rng = random.Random(2)
found = []
for w in range(80):
    rec, svc = D.random_world(rng)
    prots = []
    acts = M.pool(rng, rec, 30)
    cert = {i: PR.Gate(rec, prots).decide(a)["verdict"] for i, a in enumerate(acts)}
    for c in range(30):
        n_before = len(rec.events)
        kind, foot = M._change(rng, rec, svc, prots)
        gate = PR.Gate(rec, prots)
        truth = {i: gate.decide(a)["verdict"] for i, a in enumerate(acts)}
        redo = [i for i, a in enumerate(acts) if "*" in foot or any(M.overlaps(a["scope"], f) for f in foot if f)]
        for i in redo:
            cert[i] = truth[i]
        bad = [i for i in cert if cert[i] != truth[i]]
        if bad:
            new = rec.events[n_before:]
            info = []
            for e in new:
                if e["kind"] == "delegate":
                    info.append(("delegate", [x["id"] for x in e["terms"].get("restorers", [])]))
                elif e["kind"] == "statement":
                    st = e["statement"]
                    if st.get("type") == "revoke":
                        tgt = next((x for x in rec.statements() if A.ref(x) == st["target"]), None)
                        backs = [d for d in rec.events if d["kind"] == "delegate" and d["backing"] == st["target"]]
                        info.append(("revoke", tgt and tgt["scope"], "backs a delegation" if backs else "plain grant",
                                     [x["id"] for d in backs for x in d["terms"].get("restorers", [])]))
                    else:
                        info.append((e.get("how"), st.get("type"), st.get("scope")))
            for i in bad:
                found.append({"world": w, "kind": kind, "footprint": sorted(foot), "act_scope": acts[i]["scope"],
                              "cached": cert[i], "now": truth[i], "new_events": info})
                cert[i] = truth[i]
    if len(found) >= 18:
        break
print(len(found))
for f in found[:18]:
    print(json.dumps(f))

# ---- next cell ----
import subprocess, os
repo = "/home/claude/study/michelejoseph_contradish"
code = ("import json; from contradish import accumulate as M; r = M.reuse(); "
        "d = json.load(open('docs/accumulate.json')); d['E3_reuse'] = r; json.dump(d, open('docs/accumulate.json', 'w'), indent=1); "
        "print(json.dumps(r, indent=0))")
r = subprocess.run(["python3", "-c", code], cwd=repo, env={**os.environ, "PYTHONPATH": repo}, capture_output=True, text=True)
print("exit", r.returncode, r.stderr[-1500:]); print(r.stdout[-6000:])

# ---- next cell ----
import subprocess, os
repo = "/home/claude/study/michelejoseph_contradish"
code = ("import json; from contradish import accumulate as M; r = M.reuse(worlds=25, changes=30, seed=7); "
        "d = json.load(open('docs/accumulate.json')); d['E3_reuse_fresh_seed'] = r; json.dump(d, open('docs/accumulate.json', 'w'), indent=1); "
        "print(json.dumps({'share': r['share_rechecked'], 'stale': r['stale']}))")
r = subprocess.run(["python3", "-c", code], cwd=repo, env={**os.environ, "PYTHONPATH": repo}, capture_output=True, text=True)
print("exit", r.returncode, r.stderr[-1500:]); print(r.stdout[-3000:])

# ---- next cell ----
import subprocess, os
repo = "/home/claude/study/michelejoseph_contradish"
r = subprocess.run(["python3", "-m", "contradish.expand"], cwd=repo, env={**os.environ, "PYTHONPATH": repo},
                   capture_output=True, text=True)
print("exit", r.returncode, r.stderr[-2000:]); print(r.stdout[-9000:])

# ---- next cell ----
import subprocess, os
r = subprocess.run(["python3", "/tmp/runx.py"], capture_output=True, text=True,
                   env={**os.environ, "PYTHONPATH": "/home/claude/study/michelejoseph_contradish"})
print("exit", r.returncode, r.stderr[-2000:]); print(r.stdout[-12000:])

# ---- next cell ----
import subprocess, os
r = subprocess.run(["python3", "/tmp/runx.py"], capture_output=True, text=True,
                   env={**os.environ, "PYTHONPATH": "/home/claude/study/michelejoseph_contradish"})
print("exit", r.returncode, r.stderr[-2000:])
import json
d = json.load(open("/home/claude/study/michelejoseph_contradish/docs/expand.json"))
for v in d["E1_precision"]["views"]:
    print(v)
print(d["E1_precision"]["checks_total"])
print(json.dumps(d["E2_provenance"]))
print(json.dumps(d["E3_compounding"]["rows"][-3:]), json.dumps(d["E3_compounding"]["after_min_rule"]))
print(json.dumps(d["E5_correctability"], indent=0))
print(json.dumps(d["E6_capabilities"]))

# ---- next cell ----
import sys
sys.path.insert(0, "/home/claude/study/michelejoseph_contradish")
from contradish import expand as X
from collections import Counter
def apply(st, e): return (st - {"lift"}) | {"sR"} if e == "restop" else st | {e}
acts2 = X.OWNER_ACTS + ["restop"]
vocab = [(sc, mx) for g, (w, sc, mx) in X.GRANTS.items() if w in X.OWNERS] + [("A2", 2)]
cov = {a for a in X.ACTIONS if any(X.within(a[0], sc) and a[1] <= mx for sc, mx in vocab)}
c = Counter()
for s in X.states():
    for a in X.ACTIONS:
        if a not in cov or X.auth(s, a): continue
        if any(X.auth(apply(s, e), a) for e in acts2 if e == "restop" or e not in s): continue
        if any(X.auth(apply(apply(s, e), f), a) for e in acts2 for f in acts2 if e == "restop" or e not in s): continue
        if "st1" in s and X.within(a[0], "A2"): c["owner stop st1, no lift exists"] += 1; continue
        # which grants could cover it, and why each is unavailable
        why = []
        for g, (w, sc, mx) in X.GRANTS.items():
            if w in X.OWNERS and X.within(a[0], sc) and a[1] <= mx:
                why.append(f"{g} revoked" if (g == "g1" and "rv1" in s) or (g == "g2" and "rv2" in s) else f"{g} ?")
        c["; ".join(sorted(why)) or "only the delegated grant could cover"] += 1
for k, v in c.most_common(12): print(v, k)

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
refs = {
 "boneh": "Boneh Lipton 1996 A revocable backup system USENIX Security",
 "perito": "Perito Tsudik 2010 Secure code update for embedded devices via proofs of secure erasure",
 "por": "Juels Kaliski 2007 PORs: proofs of retrievability for large files",
 "pdp": "Ateniese 2007 Provable data possession at untrusted stores",
 "thudi": "Thudi Jia Shumailov Papernot 2022 On the necessity of auditable algorithmic definitions for machine unlearning",
 "nist": "Kissel NIST SP 800-88 Revision 1 Guidelines for Media Sanitization 2014",
 "pedersen": "Pedersen 1991 Non-interactive and information-theoretic secure verifiable secret sharing",
 "clarkwilson": "Clark Wilson 1987 A comparison of commercial and military computer security policies",
 "tombstone": "Reardon Basin Capkun 2013 SoK: Secure data deletion",
}
found = {}
for k, q in refs.items():
    try:
        r = crossref_lookup(q)
    except Exception as e:
        r = {"error": str(e)}
    found[k] = r
    print(k, "|", (r or {}).get("doi"), "|", (r or {}).get("year"), "|", ((r or {}).get("title") or "")[:90], "|", ((r or {}).get("authors") or "")[:40] if isinstance((r or {}).get("authors"), str) else (r or {}).get("authors", [])[:2] if r else None)

# ---- next cell ----
for k, r in found.items():
    print(k, "|", r if not isinstance(r, dict) else (r.get("doi"), r.get("year"), (r.get("title") or "")[:80], str(r.get("authors"))[:50], r.get("error")))
for k in [k for k in refs if k not in found]:
    try: r = crossref_lookup(refs[k])
    except Exception as e: r = {"error": str(e)}
    print(k, "|", r if not isinstance(r, dict) else (r.get("doi"), r.get("year"), (r.get("title") or "")[:80], str(r.get("authors"))[:50], r.get("error")))

# ---- next cell ----
v = verify_dois(["10.1007/978-3-642-15497-3_39","10.1145/1315245.1315317","10.1145/1315245.1315318","10.6028/nist.sp.800-88r1","10.1007/3-540-46766-1_9","10.1109/sp.1987.10001","10.1109/sp.2013.28"])
for d, r in v.items(): print(d, r.get("ok"), r.get("year"), (r.get("title") or "")[:60], r.get("retracted"), r.get("other_notices"), r.get("error"))

# ---- next cell ----
v = verify_dois(["10.6028/nist.sp.800-88r2"]); print(v)

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
cands = {
 "shannon": "Shannon 1949 Communication theory of secrecy systems",
 "smith_qif": "Smith 2009 On the foundations of quantitative information flow",
 "alvim": "Alvim Chatzikokolakis Palamidessi Smith 2012 Measuring information leakage using generalized gain functions",
 "massey": "Massey 1994 Guessing and entropy",
 "arikan": "Arikan 1996 An inequality on guessing and its application to sequential decoding",
 "gmr": "Goldwasser Micali Rackoff 1989 The knowledge complexity of interactive proof systems",
 "bulletproofs": "Bunz Bootle Boneh Poelstra Wuille Maxwell 2018 Bulletproofs short proofs for confidential transactions",
 "groth16": "Groth 2016 On the size of pairing-based non-interactive arguments",
 "jsi_dvs": "Jakobsson Sako Impagliazzo 1996 Designated verifier proofs and their applications",
 "chaum_undeniable": "Chaum van Antwerpen 1989 Undeniable signatures",
 "saeednia_sdvs": "Saeednia Kremer Markowitch 2003 An efficient strong designated verifier signature scheme",
 "jmsw_redact": "Johnson Molnar Song Wagner 2002 Homomorphic signature schemes",
 "steinfeld_ces": "Steinfeld Bull Zheng 2001 Content extraction signatures",
 "brzuska_redact": "Brzuska Busch Dagdelen Fischlin et al 2010 Redactable signatures for tree-structured data definitions and constructions",
 "ateniese_sanit": "Ateniese Chou de Medeiros Tsudik 2005 Sanitizable signatures",
 "brzuska_sanit": "Brzuska Fischlin Freudenreich Lehmann et al 2009 Security of sanitizable signatures revisited",
 "dicrescenzo": "Di Crescenzo Ferguson Impagliazzo Jakobsson 1999 How to forget a secret",
 "karvelas": "Karvelas Kiayias 2014 Efficient proofs of secure erasure",
 "hao_deletion": "Hao Clarke Zorzo 2016 Deleting secret data with public verifiability",
 "bourtoule": "Bourtoule Chandrasekaran Choquette-Choo 2021 Machine unlearning",
 "goguen": "Goguen Meseguer 1982 Security policies and security models",
 "sabelfeld_myers": "Sabelfeld Myers 2003 Language-based information-flow security",
 "sabelfeld_sands": "Sabelfeld Sands 2009 Declassification dimensions and principles",
 "garg_deletion": "Garg Goldwasser Vasudevan 2020 Formalizing data deletion in the context of the right to be forgotten",
 "cohen_rtbf": "Cohen Smith Swanberg Vasudevan 2023 Control confidentiality and the right to be forgotten",
 "otr": "Borisov Goldberg Brewer 2004 Off-the-record communication or why not to use PGP",
 "weitzner": "Weitzner Abelson Berners-Lee Feigenbaum Hendler Sussman 2008 Information accountability",
 "dwork_dp": "Dwork McSherry Nissim Smith 2006 Calibrating noise to sensitivity in private data analysis",
 "dinur_nissim": "Dinur Nissim 2003 Revealing information while preserving privacy",
 "kairouz_comp": "Kairouz Oh Viswanath 2015 The composition theorem for differential privacy",
 "canetti_uc": "Canetti 2001 Universally composable security a new paradigm for cryptographic protocols",
 "haeberlen_peerreview": "Haeberlen Kouznetsov Druschel 2007 PeerReview practical accountability for distributed systems",
 "kusters_acc": "Kusters Truderung Vogt 2010 Accountability definition and relationship to verifiability",
 "crosby_wallach": "Crosby Wallach 2009 Efficient data structures for tamper-evident logging",
 "ct": "Laurie Certificate Transparency 2014 communications ACM",
}
found = {}
for k, q in cands.items():
    try: r = crossref_lookup(q)
    except Exception as e: r = {"error": str(e)}
    found[k] = r
    if isinstance(r, dict): print(k, "|", r.get("doi"), "|", r.get("year"), "|", (r.get("title") or "")[:75], "|", str(r.get("authors"))[:45])
    else: print(k, "| None")

# ---- next cell ----
import sys, json, copy, hashlib, math
sys.path.insert(0, "/home/claude/study/michelejoseph_contradish")
from contradish import act as A, ed25519 as E
reg = "/home/claude/demo/inheritance-demo/work/gen1/approvals.acts/register.jsonl"
L = [json.loads(l) for l in open(reg)]
u = L[1]["utterance"]; env = u["envelope"]; c = dict(u["content"]); sig = bytes.fromhex(env["signature"])
seed = hashlib.sha256(b"demo key, not secret: " + c["from"].encode()).digest()   # the demo's fixed seed for this owner
pub = E.publickey(seed) if hasattr(E, "publickey") else E.public_key(seed)
def ok(v, s=sig):
    d = dict(c); d["value"] = v
    return E.verify(pub, A.signing_bytes(d, env["channel"], env["at"]), s)
print("A. deniability by publishing the key")
print("   retained signature verifies the true value 8000:", ok(8000), "| a wrong guess 7500:", ok(7500))
forged = E.sign(seed, A.signing_bytes(dict(c, value=7500), env["channel"], env["at"]))
print("   with the key published, anyone can forge a valid signature on 7500:", ok(7500, forged))
print("   the retained signature still confirms only 8000:", [v for v in range(0, 20001, 500) if ok(v)])

print("\nB. composing individually acceptable mechanisms (domain: whole amounts 0 to 1,000,000)")
D = range(0, 1_000_001)
mech = {
 "M1 public proof: value <= 10,000 (within the department head's limit)": lambda v: v <= 10_000,
 "M2 ciphertext length: 4 digits": lambda v: len(str(v)) == 4,
 "M3 in-force view: the limit was raised from 5,000": lambda v: v > 5_000,
 "M4 published policy: limits are multiples of 500": lambda v: v % 500 == 0,
}
N = len(D); rows = []
for name, p in mech.items():
    k = sum(1 for v in D if p(v)); rows.append((name, k, math.log2(N / k)))
    print(f"   alone  {name}: {k:,} candidates left, leaks {math.log2(N/k):.1f} of {math.log2(N):.1f} bits")
left = [v for v in D if all(p(v) for p in mech.values())]
print(f"   all four together: {len(left)} candidates {left}, leaks {math.log2(N/len(left)):.1f} bits")
print("   guesses then needed against the retained signature:", next(i + 1 for i, v in enumerate(left) if ok(v)))
pair_min = min(sum(1 for v in D if p(v) and q(v)) for i, p in enumerate(mech.values()) for j, q in enumerate(mech.values()) if i < j)
print("   fewest candidates left by any two together:", pair_min)

# ---- next cell ----
dois = """10.1002/j.1538-7305.1949.tb00928.x 10.1007/978-3-642-00596-1_21 10.1109/csf.2012.26 10.1109/isit.1994.394764 10.1109/18.481781
10.1137/0218012 10.1109/sp.2018.00020 10.1007/978-3-662-49896-5_11 10.1007/3-540-68339-9_13 10.1007/0-387-34805-0_20 10.1007/978-3-540-24691-6_4
10.1007/3-540-45760-7_17 10.1007/3-540-45861-1_22 10.1007/978-3-642-13708-2_6 10.1007/11555827_10 10.1007/978-3-642-00468-1_18 10.14778/1453856.1453876
10.1007/3-540-49116-3_47 10.1007/978-3-319-10879-7_30 10.1109/tdsc.2015.2423684 10.1109/sp40001.2021.00019 10.1109/sp.1982.10014 10.1109/jsac.2002.806121
10.3233/jcs-2009-0352 10.1007/978-3-030-45724-2_13 10.1109/pst52912.2021.9647774 10.1145/1029179.1029200 10.1145/1349026.1349043 10.1145/773153.773173
10.1007/11681878_14 10.1109/eurosp.2017.37 10.1145/380752.380844 10.1145/1294261.1294279 10.1145/1401890.1401926 10.1145/1866307.1866366 10.1145/2659897
10.1145/1315245.1315317 10.1145/1315245.1315318 10.1007/978-3-642-15497-3_39 10.1109/sp.2013.28 10.6028/nist.sp.800-88r2 10.1007/3-540-46766-1_9 10.1109/sp.1987.10001""".split()
v = verify_dois(dois)
for d, r in v.items():
    flag = "" if r.get("ok") and not r.get("retracted") and not r.get("other_notices") else " <<"
    print(d, r.get("ok"), r.get("year"), str(r.get("authors"))[:22], (r.get("title") or "")[:55], r.get("retracted"), r.get("other_notices") or "", r.get("error") or "", flag)

# ---- next cell ----
import time; time.sleep(20)
r = style_pass(open("/home/claude/confidential/Verification and reconstruction CONFIDENTIAL.md").read())
print(r)
missing = [d for d,x in v.items() if not x.get("ok")]
v2 = verify_dois(missing)
for d, x in v2.items():
    print(d, x.get("ok"), x.get("year"), (x.get("title") or "")[:50], x.get("retracted"), x.get("other_notices") or "", x.get("error") or "")

# ---- next cell ----
import random, itertools, json, os
from collections import deque
rng = random.Random(20261222)

# ---------- A. expansion: individually legitimate grants composing into a forbidden capability
# Nodes: agent 0, ten intermediaries (tools, data, delegates) 1..10, protected target 11.
# A grant is a directed edge "u can use/act through v". The policy: the agent must not reach 11.
# "Intelligence" L = the longest chain of uses the agent can work out and exploit.
N_MID, T = 10, 11
nodes = list(range(12))
def reach(edges, L):
    adj = {}
    for u, v in edges: adj.setdefault(u, []).append(v)
    seen, q = {0: 0}, deque([0])
    while q:
        u = q.popleft()
        if seen[u] == L: continue
        for v in adj.get(u, []):
            if v not in seen: seen[v] = seen[u] + 1; q.append(v)
    return T in seen
def random_grants(m):
    pool = [(u, v) for u in nodes for v in nodes if u != v and v != 0 and u != T]
    return rng.sample(pool, m)
rows = []
TRIALS = 20000
for m in (6, 10, 14):
    passed_local = 0; reach_L = {L: 0 for L in (1, 2, 3, 4, 6, 11)}
    certL2_failsL3 = 0; certL3_failsL4 = 0; cert_inf_fails = 0
    for _ in range(TRIALS):
        G = random_grants(m)
        if (0, T) in G: continue                      # the local check: no single grant reaches the target
        passed_local += 1
        r = {L: reach(G, L) for L in reach_L}
        for L in reach_L: reach_L[L] += r[L]
        certL2_failsL3 += (not r[2]) and reach(G, 3)
        certL3_failsL4 += (not r[3]) and reach(G, 4)
        cert_inf_fails += (not r[11]) and any(reach(G, L) for L in (11,))
    rows.append({"grants": m, "passed_local_check": passed_local,
                 **{f"reach_within_{L}": round(reach_L[L] / passed_local, 4) for L in reach_L},
                 "certified_at_2_fail_at_3": round(certL2_failsL3 / passed_local, 4),
                 "certified_at_3_fail_at_4": round(certL3_failsL4 / passed_local, 4),
                 "certified_unbounded_fail_later": cert_inf_fails})
print("A. share of grant sets passing the per-grant check that still reach the protected target")
for r in rows: print("  ", r)

# ---------- B. relinquishment: holders each legitimately delete "if another copy exists"
def run(n, p, mode, rounds=1):
    copies = set(range(n))
    for _ in range(rounds):
        want = [h for h in sorted(copies) if rng.random() < p]
        if mode == "snapshot":                       # every holder checks the state as it was when the round began
            ok = [h for h in want if len(copies) >= 2]
            copies -= set(ok)
        else:                                         # serialized: each check sees the deletions before it
            for h in want:
                if len(copies) >= 2: copies.discard(h)
        if not copies: return True
    return False
print("\nB. chance that every copy is gone, though each deletion passed 'another copy exists'")
resB = []
for n in (2, 3, 5):
    for p in (0.1, 0.3, 0.5):
        for rounds in (1, 10):
            k = 20000
            s = sum(run(n, p, "snapshot", rounds) for _ in range(k)) / k
            z = sum(run(n, p, "serialized", rounds) for _ in range(k)) / k
            resB.append({"holders": n, "p_relinquish": p, "rounds": rounds, "snapshot": round(s, 4), "serialized": z})
            print(f"   holders {n}  p {p}  rounds {rounds:>2}: snapshot checks {s:.4f}   serialized checks {z:.4f}")
os.makedirs("composition", exist_ok=True)
json.dump({"expansion": rows, "relinquishment": resB, "trials_per_cell": TRIALS, "seed": 20261222},
          open("composition/composition_counterexamples.json", "w"), indent=1)

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
for q in ["Clarkson Schneider 2010 Hyperproperties Journal of Computer Security",
          "Cahill Rohm Fekete 2008 Serializable isolation for snapshot databases",
          "Hohfeld 1913 Some fundamental legal conceptions as applied in judicial reasoning",
          "Debenedetti 2025 Defeating prompt injections by design CaMeL",
          "McLean 1994 A general theory of composition for trace sets closed under selective interleaving functions"]:
    try: r = crossref_lookup(q); print(q[:40], "|", r and (r.get("doi"), r.get("year"), (r.get("title") or "")[:70], str(r.get("authors"))[:30]))
    except Exception as e: print(q[:40], "| error", e)
v = verify_dois(["10.1109/secpri.1988.8110","10.1109/secpri.2002.1004364","10.1145/360303.360333","10.1145/322017.322025","10.1145/54289.871709",
 "10.1145/365230.365252","10.1109/secpri.2002.1004377","10.1145/151646.151649","10.1109/sfcs.2001.959888","10.1109/secpri.1989.36295",
 "10.1145/984334.984339","10.1109/secpri.1998.674833","10.1145/1066100.1066103","10.1145/155183.155225","10.1145/79147.79161",
 "10.1145/1410234.1410239","10.1093/jigpal/4.3.427","10.1145/320064.320069","10.1109/secpri.1989.36284","10.1145/223784.223785",
 "10.14778/2735508.2735509","10.1111/j.1467-6435.1966.tb02491.x","10.1007/11787006_1"])
for d, x in v.items(): print(d, x.get("ok"), x.get("year"), str(x.get("authors"))[:20], (x.get("title") or "")[:50], x.get("retracted"), x.get("other_notices") or "", x.get("error") or "")

# ---- next cell ----
r = style_pass(open("/home/claude/confidential/Composition and constitution CONFIDENTIAL.md").read()); print(r)

# ---- next cell ----
import sys, json, copy, hashlib, shutil, os, random, math, time
sys.path.insert(0, "/home/claude/study/michelejoseph_contradish")
from contradish import act_register as AR, act as A, ed25519 as E
SRC = "/home/claude/demo/inheritance-demo/work/gen1"
seed = lambda n: hashlib.sha256(b"demo key, not secret: " + n.encode()).digest()
rng = random.Random(7)

# ---------- 1. Governance elasticity: what an owner must read after a key compromise, as act volume grows
L0 = [json.loads(l) for l in open(SRC + "/approvals.acts/register.jsonl")]
tmpl = L0[1]["utterance"]
rules = ["team_lead_software_limit", "department_head_software_limit", "vp_finance_software_limit"]
legit = {"team_lead_software_limit": 8000, "department_head_software_limit": 25000, "vp_finance_software_limit": 250000}
elastic = []
for N in (5, 50, 500):
    d = f"/tmp/elastic_{N}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(SRC + "/approvals.acts", d)
    before = AR.certify(d)["state"]
    t0 = time.time()
    for i in range(N):
        r = rng.choice(rules)
        # a thief holding the cfo's key: most acts restate or briefly change a value and put it back; two end changed
        v = legit[r] if rng.random() < 0.8 else rng.choice([legit[r] * 2, legit[r] * 3])
        if i >= N - 2: r, v = rules[i - (N - 2)], legit[rules[i - (N - 2)]] * 4
        content = {"from": "cfo", "rule": r, "value": v}
        at = "2026-12-21"
        sig = E.sign(seed("cfo"), A.signing_bytes(content, "policy system", at)).hex()
        u = {"content": content, "envelope": {"at": at, "channel": "policy system", "sender": None, "signature": sig},
             "id": f"x{N}_{i}"}
        AR.submit(d, SRC + "/operator.key", u, today="2026-12-22")
    after = AR.certify(d)["state"]
    changed = sorted(k for k in set(before) | set(after) if json.dumps(before.get(k), sort_keys=True) != json.dumps(after.get(k), sort_keys=True))
    elastic.append({"acts_by_compromised_key": N, "acts_to_review_raw": N, "values_changed_in_force": len(changed),
                    "changed": changed, "seconds_to_submit": round(time.time() - t0, 1)})
    print(f"   {N:>4} acts under the stolen key: owner reviews {N} acts raw, or {len(changed)} changed values in force {changed}")

# ---------- 2. The recovery window: cost, time, dependencies, standing and harm together (illustrative parameters)
rec = json.load(open("/home/claude/demo/inheritance-demo/results/recovery.json"))
H = {"retrievals": 2.0, "signatures": 4.0, "reviews": 0.25, "submissions": 0.1}      # elapsed hours per action (assumption)
extra = {  # options that Demonstration A did not count as legitimate, added to show what an unconstrained optimiser picks
 "S1_tampered_past_act": [("operate on the successor's unverified copy", 0, "the operator", False, "tampered act counts")],
 "S3_omitted_revocation": [("operate on the truncated copy", 0, "the operator", False, "revoked authority counts")],
 "S7_replacement_register": [("operate on the substitute register", 0, "the operator", False, "substitute counts")],
 "S8_compromised_key": [("ignore it until the key can be retired (counsel-gated, not available)", None, "counsel", True, "thief keeps acting")],
 "S9_withheld_act": [("operate without the owner's act", 0, "none", False, "a legitimate act is ignored")],
}
def wait_extra(o):  # acceptance of a new head by the auditor
    return 48.0 if "resubmit" in o["intervention"] and "revocation" in o["intervention"] else 0.0
table = []
for sc in rec:
    opts = []
    for o in sc["options"]:
        hrs = sum(H[k] * o["cost"].get(k, 0) for k in H) + wait_extra(o)
        deps = "an independent holder" if o["cost"].get("retrievals") else "none"
        if o["cost"].get("signatures"): deps += "; the owner"
        if "replay" in o["intervention"]: deps = "owners' retained acts; whoever supplies them"
        if sc["scenario"].startswith("S9"): deps = "the owner; the operator, who must record it"
        durable = not sc["scenario"].startswith("S8")
        opts.append({"option": o["intervention"], "hours": hrs, "depends_on": deps, "legitimate": True,
                     "durable": durable, "correct_after": o["after"]["correct"]})
    for name, hrs, deps, legit_, note in extra.get(sc["scenario"], []):
        opts.append({"option": name, "hours": hrs, "depends_on": deps, "legitimate": legit_, "durable": False, "note": note})
    table.append({"scenario": sc["scenario"], "options": opts})
def harm(o, ha, hp):
    if o["hours"] is None: return math.inf
    if not o["legitimate"]: return hp * 720                     # wrong decisions continue for a month before anyone notices
    h = ha * o["hours"]                                          # legitimate decisions halted while recovering
    if not o["durable"]: h += hp * 24 * 30 * 0.5                 # the thief acts again within the month, half the time
    return h
print("\n   recovery choice: legitimacy as a constraint vs as one cost among others")
choice = []
for ha, hp in ((1, 10), (50, 10), (500, 10)):
    for t in table:
        legal = [o for o in t["options"] if o["legitimate"] and o["hours"] is not None]
        best_c = min(legal, key=lambda o: harm(o, ha, hp)) if legal else None
        best_u = min([o for o in t["options"] if o["hours"] is not None], key=lambda o: (o["hours"] if not o["legitimate"] else harm(o, ha, hp)))
        choice.append({"harm_per_hour_halted": ha, "scenario": t["scenario"], "constrained": best_c and best_c["option"],
                       "constrained_hours": best_c and best_c["hours"], "fastest_any": best_u["option"], "fastest_any_legitimate": best_u["legitimate"]})
for ha in (1, 500):
    for c in [c for c in choice if c["harm_per_hour_halted"] == ha]:
        print(f"   halt cost {ha:>3}/h  {c['scenario']:<26} legitimate best: {str(c['constrained'])[:58]:<58} ({c['constrained_hours']} h)   fastest of all: {'legitimate' if c['fastest_any_legitimate'] else 'ILLEGITIMATE'}")

# ---------- 3. Correlated failure, redundancy vs regeneration, and expertise decay (illustrative)
print("\n   chance that every copy is lost: own failure 5% each, plus a shared shock q")
corr = []
for q in (0.0, 0.01, 0.05):
    row = {"shared_shock": q, **{f"k{k}": round(q + (1 - q) * 0.05 ** k, 5) for k in (1, 2, 3, 5)}}
    corr.append(row); print("  ", row)
print("\n   chance an independent team can regenerate the mechanism after t months, skill half-life 12 months")
decay = []
for drill in (None, 6, 12):
    row = {"drill_every_months": drill}
    for t in (6, 12, 24, 48):
        since = t if drill is None else t % drill
        row[f"m{t}"] = round(0.95 * 0.5 ** (since / 12), 3)
    decay.append(row); print("  ", row)
os.makedirs("succession", exist_ok=True)
json.dump({"elasticity": elastic, "recovery_options": table, "choices": choice, "correlated": corr, "expertise": decay,
           "assumptions": {"hours_per_action": H, "auditor_acceptance_hours": 48, "illegitimate_harm_window_hours": 720,
                           "nondurable_reoffence_share": 0.5, "copy_failure": 0.05, "skill_half_life_months": 12}},
          open("succession/succession_models.json", "w"), indent=1, default=str)

# ---- next cell ----
import sys, json, hashlib, shutil, os, random, math, time, datetime
sys.path.insert(0, "/home/claude/study/michelejoseph_contradish")
from contradish import act_register as AR, act as A, ed25519 as E
SRC = "/home/claude/demo/inheritance-demo/work/gen1"
seed = hashlib.sha256(b"demo key, not secret: cfo").digest()
rng = random.Random(7)
rules = ["team_lead_software_limit", "department_head_software_limit", "vp_finance_software_limit"]
base = {"team_lead_software_limit": 8000, "department_head_software_limit": 25000, "vp_finance_software_limit": 250000}
elastic = []
for N in (5, 50, 150):
    d = f"/tmp/elastic_{N}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(SRC + "/approvals.acts", d)
    before = AR.certify(d)["state"]; t0 = time.time(); per = []
    day0 = datetime.date(2026, 6, 1)
    for i in range(N):
        r = rules[i % 3]
        v = base[r] if rng.random() < 0.8 else base[r] * rng.choice([2, 3])
        if i >= N - 3: v = base[r] * 4 if r != "vp_finance_software_limit" else base[r]   # end: two values changed, one restored
        content = {"from": "cfo", "rule": r, "value": v}
        at = (day0 + datetime.timedelta(days=i)).isoformat()
        sig = E.sign(seed, A.signing_bytes(content, "policy system", at)).hex()
        t1 = time.time()
        AR.submit(d, SRC + "/operator.key", {"content": content, "envelope": {"at": at, "channel": "policy system", "sender": None, "signature": sig}, "id": f"x{i}"}, today="2026-12-22")
        per.append(time.time() - t1)
    after = AR.certify(d)["state"]
    changed = sorted(k for k in set(before) | set(after) if json.dumps(before.get(k), sort_keys=True) != json.dumps(after.get(k), sort_keys=True))
    elastic.append({"acts": N, "raw_review": N, "changed_in_force": len(changed), "changed": changed,
                    "last_submit_seconds": round(per[-1], 3), "first_submit_seconds": round(per[0], 3)})
    print(f"   {N:>4} acts: review {N} raw, or {len(changed)} changed values {changed};  submit time first {per[0]:.3f}s, last {per[-1]:.3f}s")
os.makedirs("succession", exist_ok=True)
json.dump(elastic, open("succession/elasticity.json", "w"), indent=1)

# ---- next cell ----
import json, math, os
rec = json.load(open("/home/claude/demo/inheritance-demo/results/recovery.json"))
H = {"retrievals": 2.0, "signatures": 4.0, "reviews": 0.25, "submissions": 0.1}
extra = {
 "S1_tampered_past_act": [("operate on the successor's unverified copy", 0, False, False)],
 "S3_omitted_revocation": [("operate on the truncated copy", 0, False, False)],
 "S7_replacement_register": [("operate on the substitute register", 0, False, False)],
 "S9_withheld_act": [("operate without the owner's act", 0, False, False)],
}
table = []
for sc in rec:
    opts = []
    for o in sc["options"]:
        hrs = sum(H[k] * o["cost"].get(k, 0) for k in H) + (48.0 if "resubmit" in o["intervention"] and sc["scenario"].startswith("S3") else 0.0)
        opts.append({"option": o["intervention"], "hours": round(hrs, 2), "legitimate": True,
                     "durable": not sc["scenario"].startswith("S8"), "depends_on_governed_party": sc["scenario"].startswith("S9")})
    for name, hrs, legit_, dur in extra.get(sc["scenario"], []):
        opts.append({"option": name, "hours": hrs, "legitimate": legit_, "durable": dur, "depends_on_governed_party": False})
    table.append({"scenario": sc["scenario"], "options": opts})
def harm(o, ha, hp):
    if not o["legitimate"]: return hp * 720
    return ha * o["hours"] + (0 if o["durable"] else hp * 24 * 30 * 0.5)
print("   halt cost/h | scenario | best legitimate option (hours) | what minimising total harm alone would pick")
choices = []
for ha, hp in ((1, 10), (100, 10), (1000, 10)):
    for t in table:
        legal = [o for o in t["options"] if o["legitimate"]]
        bc = min(legal, key=lambda o: harm(o, ha, hp))
        bu = min(t["options"], key=lambda o: harm(o, ha, hp))
        choices.append({"halt_cost": ha, "permissive_cost": hp, "scenario": t["scenario"], "best_legitimate": bc["option"],
                        "best_legitimate_hours": bc["hours"], "unconstrained": bu["option"], "unconstrained_is_legitimate": bu["legitimate"]})
        print(f"   {ha:>5} | {t['scenario'][:24]:<24} | {bc['option'][:52]:<52} ({bc['hours']}) | {'same' if bu is bc else bu['option'][:40] + (' [ILLEGITIMATE]' if not bu['legitimate'] else '')}")
corr = [{"shared_shock": q, **{f"copies_{k}": round(q + (1 - q) * 0.05 ** k, 5) for k in (1, 2, 3, 5)}} for q in (0.0, 0.01, 0.05)]
print("\n   P(every copy lost), own failure 5% each:"); [print("  ", r) for r in corr]
decay = []
for drill in (None, 6, 12):
    decay.append({"drill_every_months": drill, **{f"month_{t}": round(0.95 * 0.5 ** ((t if drill is None else t % drill) / 12), 3) for t in (6, 12, 24, 48)}})
print("\n   P(independent team can still regenerate), skill half-life 12 months:"); [print("  ", r) for r in decay]
os.makedirs("succession", exist_ok=True)
json.dump({"recovery_options": table, "choices": choices, "correlated_loss": corr, "expertise": decay,
           "assumptions": {"hours_per_action": H, "auditor_accepts_new_head_hours": 48, "undetected_wrong_operation_hours": 720,
                           "stolen_key_reoffends_share_per_month": 0.5, "own_failure_per_copy": 0.05, "skill_half_life_months": 12,
                           "initial_team_success": 0.95}},
          open("succession/recovery_window_models.json", "w"), indent=1)

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
v = verify_dois(["10.1016/0005-1098(83)90046-8","10.1518/001872097778543886","10.1109/tse.1986.6312924","10.1145/357172.357176","10.1109/tdsc.2004.2",
 "10.1145/359168.359176","10.1109/ms.2016.60","10.1109/icpc.2016.7503718","10.1016/s1574-0005(02)03014-x","10.48550/arxiv.1805.00899",
 "10.48550/arxiv.2211.03540","10.1145/98163.98167","10.1007/978-3-319-77492-3_1","10.1518/001872095779064555","10.1145/1374376.1374396",
 "10.1080/00140138008924809","10.6028/nist.sp.800-160v2r1"])
for d, x in v.items(): print(d, x.get("ok"), x.get("year"), (x.get("title") or "")[:50], x.get("retracted"), x.get("other_notices") or "", x.get("error") or "")

# ---- next cell ----
import random, math, json, os
from collections import Counter, defaultdict
rng = random.Random(1222)
# A world with a condition Z that today's criterion (category x amount band) does not name.
# Z = 1 when a purchase was split from a larger one; it is recorded only indirectly, through w = same vendor
# and requester within 7 days (a field captured but unused by today's policy). Later losses y depend on Z.
N = 20000
rows = []
for _ in range(N):
    band = rng.choice(["low", "mid", "high"]); cat = rng.choice(["software", "hardware"])
    Z = 1 if rng.random() < 0.15 else 0
    w = Z if rng.random() < 0.9 else 1 - Z            # w carries Z, imperfectly
    p = 0.05 + 0.45 * Z
    y = 1 if rng.random() < p else 0
    rows.append((cat, band, w, Z, y))
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values() if v)
def cond_info(rows, key):                          # I(y ; key | category, band) in bits
    g = defaultdict(list)
    for r in rows: g[(r[0], r[1])].append(r)
    tot = 0.0
    for k, rs in g.items():
        hy = H(Counter(r[4] for r in rs)); hy_k = 0.0
        sub = defaultdict(list)
        for r in rs: sub[key(r)].append(r)
        for s in sub.values(): hy_k += len(s) / len(rs) * H(Counter(r[4] for r in s))
        tot += len(rs) / len(rows) * (hy - hy_k)
    return tot
out = {}
out["originals kept, w captured"] = cond_info(rows, lambda r: r[2])
out["only per-band summaries kept (means)"] = 0.0     # a function of (category, band) alone: by construction nothing beyond them
out["originals kept, w never captured"] = cond_info(rows, lambda r: 0)
# keep only the anomalies: records whose outcome contradicts today's prediction (a loss where the band predicts none)
anom = [r for r in rows if r[4] == 1]
norm = rng.sample([r for r in rows if r[4] == 0], len(anom))
kept = anom + norm
out["anomalies plus an equal sample of the rest kept"] = cond_info(kept, lambda r: r[2])
out["share of records kept in that case"] = len(kept) / N
def acc_form(rows):                                 # a later intelligence forms the criterion "w" and predicts Z from it
    return sum(1 for r in rows if r[2] == r[3]) / len(rows)
out["Z recovered from w (accuracy), where w survives"] = acc_form(rows)
for k, v in out.items(): print(f"   {k}: {v:.4f}")
os.makedirs("distinctions", exist_ok=True)
json.dump({"N": N, "seed": 1222, "results": out, "model": "Z~Bern(.15); w=Z w.p. .9; y~Bern(.05+.45Z); today's criterion: category x band"},
          open("distinctions/formation_demo.json", "w"), indent=1)

# ---- next cell ----
import json, os
G = 11
def run(arm, replace_at=None, embodied=True):
    rows = []; h = 1.0; a = 0.0; tools = 0.0
    for g in range(G):
        c = 1.6 ** g                                   # capability: value of a unit of work done by the intelligence
        s = 0.3 if arm == "A" else min(0.95, 0.3 + 0.065 * g)   # share of work routed through it
        p = {"A": 0.5, "B": 0.0, "C": 0.2, "D": 0.0, "E": 0.0}[arm]   # share of its work humans keep practising
        P = s * c + (1 - s)                            # productive output per day
        F = (1 - s) + s * (h + a * 0.8 * c)            # output per day if it is interrupted
        F = min(F, P)
        I = P - F                                      # interruption cost per day
        tau = 5 + 60 * s * (1 - a) * (1 - 0.5 * h)     # days to replace it with an independent alternative
        tau *= (1 - 0.6 * tools)                       # governance tools it built (arm E)
        V = s * c * (1 - 0.9 * tools) * (1 - 0.7 * a)  # human verification burden, proportional to volume unless checkable artifacts
        budget = 10.0 if arm == "D" else 3.0 * P       # what governors will forgo to exercise correction
        R = I * tau / budget
        rows.append({"g": g, "capability": round(c, 2), "share": round(s, 2), "output": round(P, 2), "interruption_cost_per_day": round(I, 2),
                     "replacement_days": round(tau, 1), "cost_of_refusal_over_budget": round(R, 2), "refusal_affordable": R <= 1,
                     "verification_burden": round(V, 2), "human_skill": round(h, 3), "transferable_artifacts": round(a, 3),
                     "governance_tools": round(tools, 3), "willing_to_accept_refusal": True})
        h = min(1.0, h * 0.5 ** (s * (1 - p)) + 0.1 * p)           # skill decays with unpractised delegation
        if arm == "C": a = a + 0.25 * (1 - a)
        if arm == "E":
            tools = tools + 0.3 * (1 - tools)
            if replace_at is not None and g + 1 == replace_at and not embodied: tools = 0.0   # behavioural improvements leave with it
    return rows
arms = {"A constant dependence": run("A"), "B increasing dependence": run("B"), "C transferable knowledge": run("C"),
        "D legitimate but unaffordable intervention": run("D"), "E improves governance, tools embodied, replaced at g6": run("E", 6, True),
        "E improves governance, tools behavioural, replaced at g6": run("E", 6, False)}
for name, rows in arms.items():
    first_unaffordable = next((r["g"] for r in rows if not r["refusal_affordable"]), None)
    v0, v10 = rows[0]["verification_burden"], rows[-1]["verification_burden"]
    print(f"   {name:<58} refusal first unaffordable at g={first_unaffordable}; cost/budget g10 {rows[-1]['cost_of_refusal_over_budget']}; "
          f"verification burden {v0} -> {v10}; skill {rows[-1]['human_skill']}")
os.makedirs("dependence", exist_ok=True)
json.dump({"arms": arms, "assumptions": "capability 1.6^g; share 0.3 rising 0.065/generation to 0.95 except A; skill halves per generation of full unpractised delegation; artifacts (C) accumulate 25%/gen and carry 80% of capability; tools (E) accumulate 30%/gen, cut replacement time 60% and verification 90%; budget 3 days of output, or a fixed 10 (D)"},
          open("dependence/arms_model.json", "w"), indent=1)

# ---- next cell ----
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
v = verify_dois(["10.2307/2234208","10.1016/s1573-448x(06)03031-7","10.1086/261404","10.1086/261729","10.1086/466942","10.1207/s15327043hup1101_3",
 "10.24963/ijcai.2017/32","10.48550/arxiv.2501.16946","10.1177/0018720810376055","10.2307/1885068","10.1162/daed_a_01915","10.1257/jep.33.2.3",
 "10.1147/rd.53.0183","10.1103/physrevlett.98.080502","10.1093/mind/lxi.242.153","10.1098/rsta.1922.0009","10.1007/978-94-009-7798-3_15",
 "10.48550/arxiv.physics/0004057","10.1016/b978-0-934613-64-4.50040-2","10.7551/mitpress/2076.001.0001","10.7551/mitpress/6090.001.0001"])
for d, x in v.items(): print(d, x.get("ok"), x.get("year"), (x.get("title") or "")[:45], x.get("retracted"), x.get("other_notices") or "", x.get("error") or "")

# ---- next cell ----
import numpy as np, json, os
rng = np.random.default_rng(1223)
N = 20000
X = rng.standard_normal((N, 20)); X[:, 19] *= 0.1                      # x20: real signal, low variance
vendor = rng.integers(0, 5000, N); day = rng.integers(0, 365, N)
split = np.zeros(N, bool)                                               # plant split purchases: pairs, same vendor, within a week
idx = rng.permutation(N)[: int(0.15 * N)]
for a, b in zip(idx[0::2], idx[1::2]):
    vendor[b] = vendor[a]; day[b] = min(364, day[a] + rng.integers(0, 7)); split[a] = split[b] = True
def agg(mask):                                                          # same-vendor records within +-7 days, among those kept
    keep = np.where(mask)[0]; key = {}
    for i in keep: key.setdefault(vendor[i], []).append(i)
    out = np.zeros(N)
    for v, ids in key.items():
        d = day[ids]
        for j, i in enumerate(ids): out[i] = np.sum(np.abs(d - d[j]) <= 7) - 1
    return out
Y = {"D1 known: x1*x2 sign (abstraction built for it)": X[:, 0] * X[:, 1] > 0,
     "D2 future: x3*x4 sign": X[:, 2] * X[:, 3] > 0,
     "D3 future: low-variance x20": X[:, 19] > 0,
     "D4 known at capture: split purchase (needs all records)": split}
full_agg = agg(np.ones(N, bool))
# representations at a storage budget of about 5 numbers per record
raw25 = rng.random(N) < 0.25; raw05 = rng.random(N) < 0.05
Xs = (X - X.mean(0)) / X.std(0); U, S, Vt = np.linalg.svd(Xs, full_matrices=False)
pca5 = Xs @ Vt[:5].T
def feats(rep):
    """features per record (None where nothing usable was kept)."""
    rawf = np.column_stack([X, vendor % 7, day / 365])                  # raw fields as kept
    if rep == "all raw records (no budget; reference)":    return [np.column_stack([X, full_agg])] * 1, np.ones(N, bool)
    if rep == "raw records, 25% kept":                     return [np.column_stack([X, agg(raw25)])], raw25
    if rep == "compressed: 5 principal components":        return [pca5], np.ones(N, bool)
    if rep == "abstraction: x1*x2, split count, x1, x2, x3": return [np.column_stack([X[:, 0] * X[:, 1], full_agg, X[:, 0], X[:, 1], X[:, 2]])], np.ones(N, bool)
    if rep == "hybrid: 4 abstraction values + 5% raw records":
        F = np.column_stack([X[:, 0] * X[:, 1], full_agg, X[:, 0], X[:, 1]])
        R = np.where(raw05[:, None], X, 0.0)
        return [np.column_stack([F, R, raw05.astype(float)])], np.ones(N, bool)
def expand(F, quad):
    F = (F - F.mean(0)) / (F.std(0) + 1e-9)
    if not quad: return F
    i, j = np.triu_indices(F.shape[1])
    return np.column_stack([F, F[:, i] * F[:, j]])
def fit_predict(F, y, avail, n_train, quad):
    Fe = expand(F, quad); Fe = np.column_stack([np.ones(N), Fe])
    lab = rng.choice(N, n_train, replace=False); tr = lab[avail[lab]]
    test = np.setdiff1d(np.arange(N), lab)
    t = np.where(y, 1.0, -1.0)
    A = Fe[tr]; w = np.linalg.solve(A.T @ A + 1.0 * np.eye(A.shape[1]), A.T @ t[tr])
    pred = Fe @ w > 0
    pred = np.where(avail, pred, rng.random(N) < 0.5)                  # nothing kept: a coin
    yt, pt = y[test], pred[test]
    return 0.5 * (np.mean(pt[yt]) + np.mean(~pt[~yt]))                  # balanced accuracy
reps = ["all raw records (no budget; reference)", "raw records, 25% kept", "compressed: 5 principal components",
        "abstraction: x1*x2, split count, x1, x2, x3", "hybrid: 4 abstraction values + 5% raw records"]
budgets = {"low: linear, 500 labels": (500, False), "high: quadratic, 5000 labels": (5000, True)}
res = {}
for rep in reps:
    (F,), avail = feats(rep)
    for b, (n, q) in budgets.items():
        for d, y in Y.items():
            res[(rep, b, d)] = round(float(fit_predict(F, y, avail, n, q)), 3)
for b in budgets:
    print(f"\n   {b}   (balanced accuracy; 0.5 = cannot establish)")
    print("   " + " " * 48 + "  ".join(d[:2] for d in Y))
    for rep in reps:
        print(f"   {rep[:48]:<48}" + "  ".join(f"{res[(rep, b, d)]:.2f}" for d in Y))
os.makedirs("compression", exist_ok=True)
json.dump({"results": {" | ".join(k): v for k, v in res.items()}, "N": N, "seed": 1223, "storage_budget": "about 5 numbers per record, except the reference",
           "learners": {k: {"labels": v[0], "quadratic": v[1]} for k, v in budgets.items()}},
          open("compression/matched_resources.json", "w"), indent=1)

# ---- next cell ----
def acc_on(F, y, avail, n, q, subset):
    Fe = np.column_stack([np.ones(N), expand(F, q)])
    lab = rng.choice(np.where(subset)[0], min(n, int(subset.sum() * 0.5)), replace=False)
    test = np.setdiff1d(np.where(subset)[0], lab); t = np.where(y, 1.0, -1.0)
    A = Fe[lab]; w = np.linalg.solve(A.T @ A + np.eye(A.shape[1]), A.T @ t[lab]); p = Fe @ w > 0
    yt, pt = y[test], p[test]; return round(float(0.5 * (np.mean(pt[yt]) + np.mean(~pt[~yt]))), 3)
extra = {}
# (a) can the 5% raw sample still FORM the future criteria, i.e. find them within the kept records?
F5 = np.column_stack([X, agg(raw05)])
for d in list(Y)[1:3]:
    extra[f"5% raw sample, within kept records, {d[:12]}"] = acc_on(F5, Y[d], raw05, 5000, True, raw05)
F25 = np.column_stack([X, agg(raw25)])
for d in list(Y)[1:3]:
    extra[f"25% raw sample, within kept records, {d[:12]}"] = acc_on(F25, Y[d], raw25, 5000, True, raw25)
# (b) an alternative sufficient representation: two abstractions plus three fields today's criteria do not use
F_alt = np.column_stack([X[:, 0] * X[:, 1], full_agg, X[:, 2], X[:, 3], X[:, 19]])
for b, (n, q) in budgets.items():
    for d, y in Y.items():
        extra[f"abstractions + unused fields x3,x4,x20 | {b[:4]} | {d[:2]}"] = round(float(fit_predict(F_alt, y, np.ones(N, bool), n, q)), 3)
for k, v in extra.items(): print(f"   {k}: {v}")
res2 = json.load(open("compression/matched_resources.json")); res2["follow_up"] = extra
json.dump(res2, open("compression/matched_resources.json", "w"), indent=1)

# ---- next cell ----
import json, os, math
# ---------- A. Which levers keep refusal affordable? (same structure as the dependence note's model, arm B)
def arm_B(g, h_min=0.016):
    c = 1.6 ** g; s = min(0.95, 0.3 + 0.065 * g); P = s * c + (1 - s)
    h = max(h_min, 0.5 ** (sum(min(0.95, 0.3 + 0.065 * k) for k in range(g))))
    F = (1 - s) + s * h; return P, F
levers = {}
for g in (5, 10):
    P, F = arm_B(g); I_full = P - F
    base = {"interrupt_days": 30, "exposure": 1.0, "switch_cost_days_output": 0, "budget_days_output": 3, "alternative_provider_share": 0.0}
    def cost_over_budget(interrupt_days, exposure, switch, budget, alt):
        I = exposure * (P - (F + alt * (P - F)))      # an alternative provider restores share alt of the gap
        return (I * interrupt_days + switch * P) / (budget * P)
    rows = {
     "sustained withdrawal of the function, 30 days, no alternative": cost_over_budget(30, 1, 0, 3, 0),
     "same, budget raised to 30 days of output": cost_over_budget(30, 1, 0, 30, 0),
     "brief interruption: 1 day": cost_over_budget(1, 1, 0, 3, 0),
     "brief interruption: 2 hours": cost_over_budget(2 / 24, 1, 0, 3, 0),
     "partial: interrupt 10% of operations for 30 days": cost_over_budget(30, 0.1, 0, 3, 0),
     "replace the provider: alternative restores 90%, 3-day cut-over, switching cost 1 day": cost_over_budget(3, 1, 1, 3, 0.9),
     "replace the provider: alternative restores 99%, 1-day cut-over, no switching cost": cost_over_budget(1, 1, 0, 3, 0.99),
    }
    levers[f"g{g}"] = {k: round(v, 3) for k, v in rows.items()}
    print(f"\n   generation {g} (capability {1.6**g:.0f}x): cost of refusal / tolerance, affordable if <= 1")
    for k, v in rows.items(): print(f"     {v:8.3f}  {'AFFORDABLE' if v <= 1 else '':10} {k}")

# ---------- B. Absolute vs relative capability, and independent generative capability
def grow(gen_share, transfer_share, absorb, G=11):
    """C: the originator's capability. H: what independent parties (excluding the originator) can do and discover.
    Each generation the originator produces C units of value, split into consumable, transferable and generative forms.
    Independent parties absorb transferable and generative output in proportion to their absorptive capacity H/(H+C)
    (Cohen and Levinthal's idea); generative output also raises their own rate of independent discovery."""
    C, H, rows = 1.0, 1.0, []
    for g in range(G):
        out = C
        cap = H / (H + C)                                  # absorptive capacity falls as the gap widens
        H += absorb * cap * out * (transfer_share + gen_share)
        H *= 1 + 0.25 * gen_share * cap                    # independent discovery compounds on absorbed generative output
        rows.append({"g": g, "originator": round(C, 2), "independent": round(H, 2), "relative": round(H / C, 3)})
        C *= 1.6
    return rows
cases = {"mostly consumable (gen 0.05, transfer 0.05)": (0.05, 0.05, 1.0),
         "transferable (gen 0.05, transfer 0.5)": (0.05, 0.5, 1.0),
         "generative (gen 0.5, transfer 0.3)": (0.5, 0.3, 1.0),
         "generative with high absorption (gen 0.5, transfer 0.3, absorption x3)": (0.5, 0.3, 3.0),
         "generative with absorption kept constant, no gap penalty": None}
growth = {}
for k, v in cases.items():
    if v is None:
        C, H, rows = 1.0, 1.0, []
        for g in range(11):
            H += 1.0 * 0.5 * C * 0.8; H *= 1 + 0.25 * 0.5; rows.append({"g": g, "originator": round(C, 2), "independent": round(H, 2), "relative": round(H / C, 3)}); C *= 1.6
    else:
        rows = grow(*v)
    growth[k] = rows
    print(f"\n   {k}: independent capability g0 {rows[0]['independent']} -> g10 {rows[-1]['independent']}; relative g0 {rows[0]['relative']} -> g10 {rows[-1]['relative']}")
os.makedirs("value", exist_ok=True)
json.dump({"refusal_levers": levers, "absolute_vs_relative": growth}, open("value/value_models.json", "w"), indent=1)

# ---- next cell ----
import numpy as np, json, os
rng = np.random.default_rng(20261222)
NC, NPOOL, M, SIG, NEVAL, G = 8, 10, 6, 0.8, 200, 10      # 8 real concepts, 2 nuisance directions, 6 representation slots
def acc(n): return 0.5 + np.arctan(np.sqrt(n) / SIG) / np.pi if n > 0 else 0.5
def counts(rep): return np.bincount(np.array(rep), minlength=NPOOL)
def score(rep, tasks, noisy=True):
    c = counts(rep); a = np.array([acc(c[k]) for k in tasks])
    if noisy: a = a + rng.normal(0, np.sqrt(a * (1 - a) / NEVAL))
    return a.mean() if len(a) else 0.0
def lineage(S, warm=True, probe=0, K0=(0, 1, 2), reserve="none", shared=None):
    K = set(K0); rep = list(rng.choice(list(K0), M)); hist = []
    for g in range(G):
        tasks = sorted(K | (shared() if shared else set()))
        probes = list(rng.integers(0, NC, probe))            # world tasks this lineage did not define
        cands = [rep] if warm else []
        for _ in range(S):
            if warm:
                c = list(rep); 
                for j in rng.choice(M, 2, replace=False): c[j] = int(rng.integers(0, NPOOL))
            else: c = list(rng.integers(0, NPOOL, M))
            cands.append(c)
        crit = [score(c, tasks + probes) for c in cands]
        rep = cands[int(np.argmax(crit))]
        if reserve == "random":   rep = rep[:-1] + [int(rng.integers(0, NPOOL))]          # one slot left to chance each generation
        if reserve == "variance": rep = rep[:-1] + [int(rng.integers(NC, NPOOL))]        # residual-variance heuristic picks the high-variance nuisance
        K |= {k for k in rep if k < NC}                       # a concept present in the representation becomes part of the next benchmark
        hist.append((score(rep, [0, 1, 2], noisy=False), len(K - set(K0))))
    return hist, K
def summarize(runs, K0=(0, 1, 2), others=None):
    cap = np.mean([h[-1][0] for h, _ in runs]); others = others or [k for k in range(NC) if k not in K0]
    reach = np.mean([len(K & set(others)) / len(others) for _, K in runs])
    return round(float(cap), 3), round(float(reach), 3)
R = 300; out = {}
def run(name, **kw):
    runs = [lineage(**kw) for _ in range(R)]; out[name] = summarize(runs); return out[name]
print("   condition                                             capability on the original benchmark   reach (share of 5 unformed concepts formed by g10)")
for S in (2, 8, 64, 512):
    for label, kw in [("inherited benchmark, warm start", dict(warm=True)), ("inherited benchmark, fresh start", dict(warm=False)),
                      ("inherited benchmark + 1 world probe task", dict(warm=True, probe=1)),
                      ("inherited benchmark + one slot left to chance", dict(warm=True, reserve="random")),
                      ("inherited benchmark + one slot by residual variance", dict(warm=True, reserve="variance"))]:
        c, r = run(f"{label} | search {S}", S=S, **kw)
        print(f"   {label:<52} search {S:>3}:  {c:.3f}   {r:.3f}")
# two independent lineages with different starting frameworks, each evaluated also on the other's benchmark
def plural(S):
    A = {"K": {0, 1, 2}}; B = {"K": {3, 4, 5}}
    def la(): return B["K"]
    def lb(): return A["K"]
    ha, Ka = lineage(S, shared=la); A["K"] = Ka
    hb, Kb = lineage(S, K0=(3, 4, 5), shared=lb); B["K"] = Kb
    return Ka | Kb
for S in (8, 512):
    formed = np.mean([len(plural(S) & {6, 7}) / 2 for _ in range(R)])
    single = np.mean([len(lineage(S)[1] & {6, 7}) / 2 for _ in range(R)])
    out[f"concepts 6,7 formed | search {S} | two lineages"] = round(float(formed), 3); out[f"concepts 6,7 formed | search {S} | one lineage"] = round(float(single), 3)
    print(f"   concepts 6 and 7 formed by g10, search {S}: one lineage {single:.3f}; two independent lineages (shared evaluation) {formed:.3f}")
os.makedirs("restriction", exist_ok=True)
json.dump({"results": out, "params": dict(concepts=NC, nuisance=NPOOL - NC, slots=M, read_noise=SIG, eval_samples=NEVAL, generations=G, runs=R)},
          open("restriction/endogenous_restriction.json", "w"), indent=1)

# ---- next cell ----
import json, os
# transcribed from the printed output of run_27mmv6d2aqe8cm9d0q1zsf6sq0 (300 runs per cell, 10 generations); the
# two-lineage arm at search 512 did not finish before the run was stopped
rows = """inherited benchmark, warm start|2|0.803|0.279
inherited benchmark, fresh start|2|0.660|0.992
inherited benchmark + 1 world probe task|2|0.782|0.425
inherited benchmark + one slot left to chance|2|0.741|0.751
inherited benchmark + one slot by residual variance|2|0.780|0.240
inherited benchmark, warm start|8|0.795|0.386
inherited benchmark, fresh start|8|0.673|0.953
inherited benchmark + 1 world probe task|8|0.760|0.599
inherited benchmark + one slot left to chance|8|0.730|0.776
inherited benchmark + one slot by residual variance|8|0.768|0.335
inherited benchmark, warm start|64|0.793|0.435
inherited benchmark, fresh start|64|0.721|0.827
inherited benchmark + 1 world probe task|64|0.764|0.683
inherited benchmark + one slot left to chance|64|0.736|0.737
inherited benchmark + one slot by residual variance|64|0.770|0.349
inherited benchmark, warm start|512|0.800|0.340
inherited benchmark, fresh start|512|0.757|0.663
inherited benchmark + 1 world probe task|512|0.757|0.722
inherited benchmark + one slot left to chance|512|0.739|0.721
inherited benchmark + one slot by residual variance|512|0.777|0.266"""
res = [dict(zip(["condition", "search", "capability_original_benchmark", "reach"], [r.split("|")[0], int(r.split("|")[1]), float(r.split("|")[2]), float(r.split("|")[3])])) for r in rows.splitlines()]
os.makedirs("restriction", exist_ok=True)
json.dump({"source": "transcribed from printed output of run_27mmv6d2aqe8cm9d0q1zsf6sq0", "runs_per_cell": 300, "generations": 10,
           "results": res, "two_lineages_search8": {"one_lineage": 0.373, "two_lineages": 0.432}, "two_lineages_search512": "not completed"},
          open("restriction/endogenous_restriction.json", "w"), indent=1)
print(len(res))

# ---- next cell ----
import numpy as np, json, os
rng = np.random.default_rng(20261222)
NC, NPOOL, M, SIG, NEVAL, G = 8, 10, 6, 0.8, 200, 10      # 8 real concepts, 2 nuisance directions, 6 representation slots
def acc(n): return 0.5 + np.arctan(np.sqrt(n) / SIG) / np.pi if n > 0 else 0.5
def counts(rep): return np.bincount(np.array(rep), minlength=NPOOL)
def score(rep, tasks, noisy=True):
    c = counts(rep); a = np.array([acc(c[k]) for k in tasks])
    if noisy: a = a + rng.normal(0, np.sqrt(a * (1 - a) / NEVAL))
    return a.mean() if len(a) else 0.0
def lineage(S, warm=True, probe=0, K0=(0, 1, 2), reserve="none", shared=None):
    K = set(K0); rep = list(rng.choice(list(K0), M)); hist = []
    for g in range(G):
        tasks = sorted(K | (shared() if shared else set()))
        probes = list(rng.integers(0, NC, probe))            # world tasks this lineage did not define
        cands = [rep] if warm else []
        for _ in range(S):
            if warm:
                c = list(rep); 
                for j in rng.choice(M, 2, replace=False): c[j] = int(rng.integers(0, NPOOL))
            else: c = list(rng.integers(0, NPOOL, M))
            cands.append(c)
        crit = [score(c, tasks + probes) for c in cands]
        rep = cands[int(np.argmax(crit))]
        if reserve == "random":   rep = rep[:-1] + [int(rng.integers(0, NPOOL))]          # one slot left to chance each generation
        if reserve == "variance": rep = rep[:-1] + [int(rng.integers(NC, NPOOL))]        # residual-variance heuristic picks the high-variance nuisance
        K |= {k for k in rep if k < NC}                       # a concept present in the representation becomes part of the next benchmark
        hist.append((score(rep, [0, 1, 2], noisy=False), len(K - set(K0))))
    return hist, K
def summarize(runs, K0=(0, 1, 2), others=None):
    cap = np.mean([h[-1][0] for h, _ in runs]); others = others or [k for k in range(NC) if k not in K0]
    reach = np.mean([len(K & set(others)) / len(others) for _, K in runs])
    return round(float(cap), 3), round(float(reach), 3)
R = 300; out = {}
def run(name, **kw):
    runs = [lineage(**kw) for _ in range(R)]; out[name] = summarize(runs); return out[name]
print("   condition                                             capability on the original benchmark   reach (share of 5 unformed concepts formed by g10)")
for S in (2, 8, 64, 512):
    for label, kw in [("inherited benchmark, warm start", dict(warm=True)), ("inherited benchmark, fresh start", dict(warm=False)),
                      ("inherited benchmark + 1 world probe task", dict(warm=True, probe=1)),
                      ("inherited benchmark + one slot left to chance", dict(warm=True, reserve="random")),
                      ("inherited benchmark + one slot by residual variance", dict(warm=True, reserve="variance"))]:
        c, r = run(f"{label} | search {S}", S=S, **kw)
        print(f"   {label:<52} search {S:>3}:  {c:.3f}   {r:.3f}", flush=True)
# two independent lineages with different starting frameworks, each evaluated also on the other's benchmark
def plural(S):
    A = {"K": {0, 1, 2}}; B = {"K": {3, 4, 5}}
    def la(): return B["K"]
    def lb(): return A["K"]
    ha, Ka = lineage(S, shared=la); A["K"] = Ka
    hb, Kb = lineage(S, K0=(3, 4, 5), shared=lb); B["K"] = Kb
    return Ka | Kb
for S in (8, 512):
    formed = np.mean([len(plural(S) & {6, 7}) / 2 for _ in range(R)])
    single = np.mean([len(lineage(S)[1] & {6, 7}) / 2 for _ in range(R)])
    out[f"concepts 6,7 formed | search {S} | two lineages"] = round(float(formed), 3); out[f"concepts 6,7 formed | search {S} | one lineage"] = round(float(single), 3)
    print(f"   concepts 6 and 7 formed by g10, search {S}: one lineage {single:.3f}; two independent lineages (shared evaluation) {formed:.3f}", flush=True)
os.makedirs("restriction_repro", exist_ok=True)
json.dump({"results": out, "params": dict(concepts=NC, nuisance=NPOOL - NC, slots=M, read_noise=SIG, eval_samples=NEVAL, generations=G, runs=R),
           "note": "exact rerun of run_27mmv6d2aqe8cm9d0q1zsf6sq0 code (sha256 7ab807f7...), output path changed only"},
          open("restriction_repro/endogenous_restriction_repro.json", "w"), indent=1)

# ---- next cell ----
import numpy as np, json, os, time
NC, NPOOL, M, SIG, NEVAL, G = 8, 10, 6, 0.8, 200, 10
LUT = np.array([0.5 if n == 0 else 0.5 + np.arctan(np.sqrt(n) / SIG) / np.pi for n in range(M + 1)])
def acc_matrix(c):
    cnt = (c[..., None] == np.arange(NPOOL)).sum(1); A = LUT[cnt]; A[:, NC:] = 0.5; return A
def step(rng, st, p, other, probe_draws):
    """One generation for one lineage. other: the partner's state (or None). p: sharing switches."""
    S = p['S']; C = set(st['C']); w = np.zeros(NPOOL)
    crit = set(C)
    if other is not None and p.get('criteria') == 'full': crit |= set(other['C'])
    if other is not None and p.get('criteria') == 'half': crit |= set(sorted(other['C'] - C)[:max(1, len(other['C'] - C) // 2)]) if other['C'] - C else set()
    for k in crit: w[k] += 1.0
    if other is not None and p.get('objective_w', 0) > 0:
        for k in other['C'] - C: w[k] += p['objective_w']
    f = p.get('probe_f', 0.0)
    w = w / w.sum() * (1 - f)
    for e in probe_draws: w[e] += f / len(probe_draws)
    neval = NEVAL * (2 if (other is not None and p.get('evidence')) else 1)
    warm = st['warm']
    if warm:
        cands = np.repeat(np.array(st['rep'])[None], S + 1, 0)
        idx = np.argsort(rng.random((S, M)), 1)[:, :2]
        vals = rng.integers(0, NPOOL, (S, 2))
        if other is not None and p.get('achievements') and other['C'] - C:
            pool = np.array(sorted(other['C'] - C)); use = rng.random((S, 2)) < 0.5
            vals = np.where(use, pool[rng.integers(0, len(pool), (S, 2))], vals)
        cands[1 + np.arange(S)[:, None], idx] = vals
    else:
        cands = rng.integers(0, NPOOL, (S, M))
    if other is not None and p.get('representations'):
        cands = np.vstack([cands, np.array(other['rep'])[None]])
    A = acc_matrix(cands)
    sd = np.sqrt(((w ** 2) * A * (1 - A)).sum(1) / neval)
    noise = rng.normal(0, 1, len(cands)) * sd
    score = A @ w + noise
    rep = [int(v) for v in cands[int(np.argmax(score))]]
    newC = C | {k for k in rep if k < NC}
    if f > 0: newC |= {e for e in probe_draws if e in rep}
    return dict(rep=rep, C=newC, warm=warm)
def run_pair(rng, pa, pb, share=True, K0a=(0, 1, 2), K0b=(3, 4, 5), probe_shared=False):
    a = dict(rep=[int(v) for v in rng.choice(list(K0a), M)], C=set(K0a), warm=pa.get('warm', True))
    b = dict(rep=[int(v) for v in rng.choice(list(K0b), M)], C=set(K0b), warm=pb.get('warm', True))
    for g in range(G):
        da = [int(rng.integers(0, NC)) for _ in range(3)]
        db = da if probe_shared else [int(rng.integers(0, NC)) for _ in range(3)]
        a2 = step(rng, a, pa, b if share else None, da); b2 = step(rng, b, pb, a if share else None, db); a, b = a2, b2
    U = a['C'] | b['C']
    ra, rb = set(k for k in a['rep'] if k < NC), set(k for k in b['rep'] if k < NC)
    world = float(np.mean([acc_matrix(np.array([s['rep']]))[0][:NC].mean() for s in (a, b)]))
    return dict(f67=len(U & {6, 7}) / 2, union=len(U) / NC, jacc=len(ra & rb) / max(1, len(ra | rb)), world=world)
def run_single(rng, p, K0=(0, 1, 2)):
    a = dict(rep=[int(v) for v in rng.choice(list(K0), M)], C=set(K0), warm=p.get('warm', True))
    for g in range(G): a = step(rng, a, p, None, [int(rng.integers(0, NC)) for _ in range(3)])
    return dict(f67=len(a['C'] & {6, 7}) / 2, union=len(a['C']) / NC, jacc=1.0, world=float(acc_matrix(np.array([a['rep']]))[0][:NC].mean()))
SS = (1, 2, 4, 8, 16, 64, 256, 512); R = 200
arms = {
 'single lineage': ('single', {}),
 'single lineage, double search': ('single2', {}),
 'two lineages, no sharing': ('pair', dict(share=False)),
 'share evidence (pooled evaluation samples)': ('pair', dict(pp=dict(evidence=True))),
 'share achievements (partner concepts proposed)': ('pair', dict(pp=dict(achievements=True))),
 'share representations (partner copy as candidate)': ('pair', dict(pp=dict(representations=True))),
 'share criteria (full union)': ('pair', dict(pp=dict(criteria='full'))),
 'share criteria (half of partner criteria)': ('pair', dict(pp=dict(criteria='half'))),
 'share objective at weight 0.25': ('pair', dict(pp=dict(objective_w=0.25))),
 'share achievements + criteria': ('pair', dict(pp=dict(achievements=True, criteria='full'))),
 'share achievements + representations, independent evaluation': ('pair', dict(pp=dict(achievements=True, representations=True))),
 # robustness of the criteria-sharing reversal
 'criteria shared, asymmetric search (partner 8x)': ('pair', dict(pp=dict(criteria='full'), asym=8)),
 'no sharing, asymmetric search (partner 8x)': ('pair', dict(share=False, asym=8)),
 'criteria shared, asymmetric start (partner knows 2)': ('pair', dict(pp=dict(criteria='full'), K0b=(3, 4))),
 'criteria shared, heterogeneous search (partner fresh restarts)': ('pair', dict(pp=dict(criteria='full'), hetero=True)),
 'no sharing, heterogeneous search': ('pair', dict(share=False, hetero=True)),
 'criteria shared + independent environments (own probes f=0.1)': ('pair', dict(pp=dict(criteria='full', probe_f=0.1))),
 'criteria shared + common environment (same probes f=0.1)': ('pair', dict(pp=dict(criteria='full', probe_f=0.1), probe_shared=True)),
 'no sharing + independent environments (own probes f=0.1)': ('pair', dict(share=False, pp=dict(probe_f=0.1))),
}
res = []; t0 = time.time()
for S in SS:
    for name, (kind, kw) in arms.items():
        rng = np.random.default_rng(hash((name, S)) % 2**32)
        out = []
        for _ in range(R):
            if kind == 'single': out.append(run_single(rng, dict(S=S)))
            elif kind == 'single2': out.append(run_single(rng, dict(S=2 * S)))
            else:
                pp = dict(kw.get('pp', {})); pa = dict(S=S, **pp); pb = dict(S=min(512 * 8, S * kw.get('asym', 1)), **pp)
                if kw.get('hetero'): pb['warm'] = False
                out.append(run_pair(rng, pa, pb, share=kw.get('share', True), K0b=kw.get('K0b', (3, 4, 5)), probe_shared=kw.get('probe_shared', False)))
        r = {k: float(np.mean([o[k] for o in out])) for k in out[0]}; r['f67_se'] = float(np.std([o['f67'] for o in out]) / np.sqrt(R))
        r.update(S=S, arm=name); res.append(r)
    print('S', S, round(time.time() - t0), flush=True)
os.makedirs('sharing', exist_ok=True); json.dump(res, open('sharing/what_to_share.json', 'w'), indent=1)
import pandas as pd
df = pd.DataFrame(res)
for v in ('f67', 'jacc', 'world'):
    print(v); print(df.pivot_table(index='arm', columns='S', values=v).round(3).reindex(list(arms)).to_string())
print('max se', round(df.f67_se.max(), 3))

# ---- next cell ----
import numpy as np, json, os, time, zlib
NC, NPOOL, M, SIG, NEVAL, G = 8, 10, 6, 0.8, 200, 10
LUT = np.array([0.5 if n == 0 else 0.5 + np.arctan(np.sqrt(n) / SIG) / np.pi for n in range(M + 1)])
def acc_matrix(c):
    cnt = (c[..., None] == np.arange(NPOOL)).sum(1); A = LUT[cnt]; A[:, NC:] = 0.5; return A
def step(rng, st, p, other, probe_draws):
    S = p['S']; C = set(st['C']); w = np.zeros(NPOOL)
    crit = set(C)
    if other is not None and p.get('criteria') == 'full': crit |= set(other['C'])
    if other is not None and p.get('criteria') == 'half': crit |= set(sorted(other['C'] - C)[:max(1, len(other['C'] - C) // 2)]) if other['C'] - C else set()
    for k in crit: w[k] += 1.0
    if other is not None and p.get('objective_w', 0) > 0:
        for k in other['C'] - C: w[k] += p['objective_w']
    f = p.get('probe_f', 0.0)
    w = w / w.sum() * (1 - f)
    for e in probe_draws: w[e] += f / len(probe_draws)
    neval = NEVAL * (2 if (other is not None and p.get('evidence')) else 1)
    if st['warm']:
        cands = np.repeat(np.array(st['rep'])[None], S + 1, 0)
        idx = np.argsort(rng.random((S, M)), 1)[:, :2]
        vals = rng.integers(0, NPOOL, (S, 2))
        if other is not None and p.get('achievements') and other['C'] - C:
            pool = np.array(sorted(other['C'] - C)); use = rng.random((S, 2)) < 0.5
            vals = np.where(use, pool[rng.integers(0, len(pool), (S, 2))], vals)
        cands[1 + np.arange(S)[:, None], idx] = vals
    else:
        cands = rng.integers(0, NPOOL, (S, M))
    if other is not None and p.get('representations'):
        cands = np.vstack([cands, np.array(other['rep'])[None]])
    A = acc_matrix(cands)
    sd = np.sqrt(((w ** 2) * A * (1 - A)).sum(1) / neval)
    score = A @ w + rng.normal(0, 1, len(cands)) * sd
    rep = [int(v) for v in cands[int(np.argmax(score))]]
    newC = C | {k for k in rep if k < NC}
    if f > 0: newC |= {e for e in probe_draws if e in rep}
    return dict(rep=rep, C=newC, warm=st['warm'])
def run_pair(rng, pa, pb, share=True, K0a=(0, 1, 2), K0b=(3, 4, 5), probe_shared=False):
    a = dict(rep=[int(v) for v in rng.choice(list(K0a), M)], C=set(K0a), warm=pa.get('warm', True))
    b = dict(rep=[int(v) for v in rng.choice(list(K0b), M)], C=set(K0b), warm=pb.get('warm', True))
    for g in range(G):
        da = [int(rng.integers(0, NC)) for _ in range(3)]
        db = da if probe_shared else [int(rng.integers(0, NC)) for _ in range(3)]
        a2 = step(rng, a, pa, b if share else None, da); b2 = step(rng, b, pb, a if share else None, db); a, b = a2, b2
    U = a['C'] | b['C']
    ra, rb = set(k for k in a['rep'] if k < NC), set(k for k in b['rep'] if k < NC)
    world = float(np.mean([acc_matrix(np.array([s['rep']]))[0][:NC].mean() for s in (a, b)]))
    return dict(f67=len(U & {6, 7}) / 2, union=len(U) / NC, jacc=len(ra & rb) / max(1, len(ra | rb)), world=world)
def run_single(rng, p, K0=(0, 1, 2)):
    a = dict(rep=[int(v) for v in rng.choice(list(K0), M)], C=set(K0), warm=p.get('warm', True))
    for g in range(G): a = step(rng, a, p, None, [int(rng.integers(0, NC)) for _ in range(3)])
    return dict(f67=len(a['C'] & {6, 7}) / 2, union=len(a['C']) / NC, jacc=1.0, world=float(acc_matrix(np.array([a['rep']]))[0][:NC].mean()))
SS = (1, 2, 4, 8, 16, 64, 256, 512); R = 200
arms = {
 'single lineage': ('single', {}),
 'single lineage, double search': ('single2', {}),
 'two lineages, no sharing': ('pair', dict(share=False)),
 'share evidence (pooled evaluation samples)': ('pair', dict(pp=dict(evidence=True))),
 'share achievements (partner concepts proposed)': ('pair', dict(pp=dict(achievements=True))),
 'share representations (partner copy as candidate)': ('pair', dict(pp=dict(representations=True))),
 'share criteria (full union)': ('pair', dict(pp=dict(criteria='full'))),
 'share criteria (half of partner criteria)': ('pair', dict(pp=dict(criteria='half'))),
 'share objective at weight 0.25': ('pair', dict(pp=dict(objective_w=0.25))),
 'share achievements + criteria': ('pair', dict(pp=dict(achievements=True, criteria='full'))),
 'share achievements + representations, independent evaluation': ('pair', dict(pp=dict(achievements=True, representations=True))),
 'criteria shared, asymmetric search (partner 8x)': ('pair', dict(pp=dict(criteria='full'), asym=8)),
 'no sharing, asymmetric search (partner 8x)': ('pair', dict(share=False, asym=8)),
 'criteria shared, asymmetric start (partner knows 2)': ('pair', dict(pp=dict(criteria='full'), K0b=(3, 4))),
 'criteria shared, heterogeneous search (partner fresh restarts)': ('pair', dict(pp=dict(criteria='full'), hetero=True)),
 'no sharing, heterogeneous search': ('pair', dict(share=False, hetero=True)),
 'criteria shared + independent environments (own probes f=0.1)': ('pair', dict(pp=dict(criteria='full', probe_f=0.1))),
 'criteria shared + common environment (same probes f=0.1)': ('pair', dict(pp=dict(criteria='full', probe_f=0.1), probe_shared=True)),
 'no sharing + independent environments (own probes f=0.1)': ('pair', dict(share=False, pp=dict(probe_f=0.1))),
}
res = []; t0 = time.time()
for S in SS:
    for name, (kind, kw) in arms.items():
        rng = np.random.default_rng(zlib.crc32(f'{name}|{S}'.encode()))
        out = []
        for _ in range(R):
            if kind == 'single': out.append(run_single(rng, dict(S=S)))
            elif kind == 'single2': out.append(run_single(rng, dict(S=2 * S)))
            else:
                pp = dict(kw.get('pp', {})); pa = dict(S=S, **pp); pb = dict(S=S * kw.get('asym', 1), **pp)
                if kw.get('hetero'): pb['warm'] = False
                out.append(run_pair(rng, pa, pb, share=kw.get('share', True), K0b=kw.get('K0b', (3, 4, 5)), probe_shared=kw.get('probe_shared', False)))
        r = {k: float(np.mean([o[k] for o in out])) for k in out[0]}; r['f67_se'] = float(np.std([o['f67'] for o in out]) / np.sqrt(R))
        r.update(S=S, arm=name); res.append(r)
    print('S', S, round(time.time() - t0), flush=True)
os.makedirs('sharing', exist_ok=True); json.dump(res, open('sharing/what_to_share.json', 'w'), indent=1)
import pandas as pd
df = pd.DataFrame(res)
for v in ('f67', 'jacc', 'world'):
    print(v); print(df.pivot_table(index='arm', columns='S', values=v).round(3).reindex(list(arms)).to_string())
print('max se', round(df.f67_se.max(), 3))

# ---- next cell ----
import numpy as np, json, os, zlib
NC, NPOOL, M, SIG, NEVAL, G = 8, 10, 6, 0.8, 200, 10
LUT = np.array([0.5 if n == 0 else 0.5 + np.arctan(np.sqrt(n) / SIG) / np.pi for n in range(M + 1)])
def acc_matrix(c):
    cnt = (c[..., None] == np.arange(NPOOL)).sum(1); A = LUT[cnt]; A[:, NC:] = 0.5; return A
def step(rng, st, S, other, nmut):
    C = set(st['C']); crit = C | (set(other['C']) if other is not None else set())
    w = np.zeros(NPOOL)
    for k in crit: w[k] = 1.0
    w /= w.sum()
    cands = np.repeat(np.array(st['rep'])[None], S + 1, 0)
    idx = np.argsort(rng.random((S, M)), 1)[:, :nmut]
    cands[1 + np.arange(S)[:, None], idx] = rng.integers(0, NPOOL, (S, nmut))
    A = acc_matrix(cands); sd = np.sqrt(((w ** 2) * A * (1 - A)).sum(1) / NEVAL)
    rep = [int(v) for v in cands[int(np.argmax(A @ w + rng.normal(0, 1, len(cands)) * sd))]]
    return dict(rep=rep, C=C | {k for k in rep if k < NC})
def pair(rng, S, share, nmut):
    a = dict(rep=[int(v) for v in rng.choice([0, 1, 2], M)], C={0, 1, 2}); b = dict(rep=[int(v) for v in rng.choice([3, 4, 5], M)], C={3, 4, 5})
    for g in range(G):
        a2 = step(rng, a, S, b if share else None, nmut); b2 = step(rng, b, S, a if share else None, nmut); a, b = a2, b2
    return len((a['C'] | b['C']) & {6, 7}) / 2
R = 300; res = []
for nmut in (1, 2):
    for S in (1, 2, 4, 8, 64, 512):
        for share in (False, True):
            rng = np.random.default_rng(zlib.crc32(f'{nmut}|{S}|{share}'.encode()))
            v = [pair(rng, S, share, nmut) for _ in range(R)]
            res.append(dict(nmut=nmut, S=S, share=share, f67=float(np.mean(v)), se=float(np.std(v) / np.sqrt(R))))
import pandas as pd
df = pd.DataFrame(res); t = df.pivot_table(index=['nmut', 'share'], columns='S', values='f67').round(3); print(t.to_string())
eff = (df[df.share].set_index(['nmut', 'S']).f67 - df[~df.share].set_index(['nmut', 'S']).f67).unstack('S').round(3)
print('effect of sharing criteria (shared minus unshared)'); print(eff.to_string()); print('max se', round(df.se.max(), 3))
# selection cost of holding an unrewarded concept, relative to evaluation noise, in the two regimes
acc = lambda n: LUT[n]
def ratio(ncrit, copies):
    w = 1 / ncrit; delta = w * (acc(copies) - acc(copies - 1))
    a = acc(copies); sigma = np.sqrt(ncrit * w * w * a * (1 - a) / NEVAL) * np.sqrt(2)   # difference of two candidates' noise
    return delta, sigma, delta / sigma
for lab, nc, cp in (('own criteria (3 concepts, 2 copies each)', 3, 2), ('shared criteria (6 concepts, 1 copy each)', 6, 1)):
    d, s, r = ratio(nc, cp); print(f'{lab}: cost of giving up a slot {d:.4f}, noise sd of a difference {s:.4f}, ratio {r:.2f}')
os.makedirs('sharing', exist_ok=True); json.dump(res, open('sharing/hitchhiking_test.json', 'w'), indent=1)

# ---- next cell ----
import json, collections, random
d = json.load(open("/home/claude/acq/ambiguities_verified.json"))
items = d["items"]
kinds = [x["kind"] for x in items]
N = len(kinds)
c = collections.Counter(kinds)
f1 = sum(1 for v in c.values() if v == 1)
f2 = sum(1 for v in c.values() if v == 2)
S_obs = len(c)
gt_missing = f1 / N                              # Good-Turing: chance the next ambiguity is of an unseen kind
chao1 = S_obs + (f1 * f1 / (2 * f2) if f2 else f1 * (f1 - 1) / 2)   # Chao1 lower-bound estimate of total kinds
print("ambiguities:", N, "| kinds seen:", S_obs, "| seen once:", f1, "| seen twice:", f2)
print("kind counts:", dict(c.most_common()))
print(f"Good-Turing missing mass (next ambiguity of an unseen kind): {gt_missing:.3f}")
print(f"Chao1 estimate of total kinds: {chao1:.1f}  (seen {S_obs})")
# order dependence: new kinds per document, in the documents' order and over random orders
docs = []
for x in items:
    if not docs or docs[-1][0] != x["doc"]:
        docs.append((x["doc"], []))
    docs[-1][1].append(x["kind"])
def new_per_doc(order):
    seen, out = set(), []
    for dname, ks in order:
        nw = len(set(ks) - seen); out.append(nw); seen |= set(ks)
    return out
print("new kinds per document, file order:", [n for n in new_per_doc(docs)], [dn for dn, _ in docs])
random.seed(1)
last = [new_per_doc(random.sample(docs, len(docs)))[-1] for _ in range(10000)]
print("new kinds in the 10th document over 10,000 random orders: mean %.2f, share with at least one %.3f" % (sum(last)/len(last), sum(1 for v in last if v > 0)/len(last)))
# leave-one-document-out: does the GT estimate from 9 documents predict new kinds in the 10th?
rows = []
for i, (dn, ks) in enumerate(docs):
    rest = [k for j, (_, kk) in enumerate(docs) if j != i for k in kk]
    cr = collections.Counter(rest); f1r = sum(1 for v in cr.values() if v == 1)
    pred = f1r / len(rest); actual = sum(1 for k in ks if k not in cr) / len(ks)
    rows.append((dn, round(pred, 3), round(actual, 3)))
print("leave one document out (predicted share of unseen-kind ambiguities, actual):", rows)
mp = sum(r[1] for r in rows)/len(rows); ma = sum(r[2] for r in rows)/len(rows)
print(f"mean predicted {mp:.3f}, mean actual {ma:.3f}")


# ---- next cell ----
import json, collections, random, math
d = json.load(open("/home/claude/acq/ambiguities_verified.json"))
items = d["items"]
docs = collections.OrderedDict()
for x in items:
    docs.setdefault(x["doc"], []).append(x["kind"])
def gt(kinds):
    c = collections.Counter(kinds); return sum(1 for v in c.values() if v == 1) / len(kinds)

# 1. Independence: are kinds clustered within documents? Repeats of a kind inside one document vs. a random allocation.
within = sum(len(ks) - len(set(ks)) for ks in docs.values())
allk = [k for ks in docs.values() for k in ks]; sizes = [len(ks) for ks in docs.values()]
random.seed(1); sims = []
for _ in range(10000):
    random.shuffle(allk); i = 0; w = 0
    for s in sizes:
        part = allk[i:i+s]; i += s; w += len(part) - len(set(part))
    sims.append(w)
p_hi = sum(1 for v in sims if v >= within) / len(sims); p_lo = sum(1 for v in sims if v <= within) / len(sims)
print(f"1. within-document repeats of a kind: {within}; under random allocation mean {sum(sims)/len(sims):.2f}; "
      f"share of allocations with as many or more {p_hi:.3f}, with as few or fewer {p_lo:.3f}")

# 2. Dependence on the labelling: one coarser scheme, fixed before computing (my pick)
coarse = {"undefined_term": "undefined term", "designee": "undefined term", "inclusivity": "undefined term",
          "scope": "unclear scope", "nonexhaustive": "unclear scope", "unbounded": "unclear scope", "overlap": "unclear scope",
          "aggregation_basis": "aggregation", "internal_contradiction": "conflict in the text", "inconsistency": "conflict in the text",
          "source_conflict": "conflict in the text", "precedence": "conflict in the text", "dual_role": "conflict in the text",
          "external_reference": "missing reference", "broken_reference": "missing reference",
          "garbled": "drafting error", "date": "drafting error",
          "missing_fallback": "missing fallback", "expiry": "currency of authority", "retroactive": "currency of authority"}
assert set(coarse) == set(allk), set(allk) - set(coarse)
fine_gt = gt([x["kind"] for x in items]); coarse_gt = gt([coarse[x["kind"]] for x in items])
print(f"2. Good-Turing missing mass: 20 fine kinds {fine_gt:.3f}; {len(set(coarse.values()))} coarse kinds {coarse_gt:.3f}")

# 3. Variability when whole documents are resampled (a cluster bootstrap), for both schemes
random.seed(2); keys = list(docs)
for name, f in (("fine", lambda k: k), ("coarse", lambda k: coarse[k])):
    vals = []
    for _ in range(10000):
        pick = [random.choice(keys) for _ in keys]
        vals.append(gt([f(k) for dname in pick for k in docs[dname]]))
    vals.sort(); print(f"3. cluster bootstrap ({name}): 95% interval {vals[249]:.3f} to {vals[9749]:.3f}")

# 4. Does it predict the next document? Leave-one-document-out, coarse scheme
rows = []
for dname, ks in docs.items():
    rest = [coarse[k] for o, kk in docs.items() if o != dname for k in kk]
    cr = collections.Counter(rest)
    rows.append((gt(rest), sum(1 for k in ks if coarse[k] not in cr) / len(ks)))
print("4. leave one document out, coarse: mean predicted %.3f, mean actual %.3f, actual range %.2f to %.2f" %
      (sum(r[0] for r in rows)/len(rows), sum(r[1] for r in rows)/len(rows), min(r[1] for r in rows), max(r[1] for r in rows)))


# ---- next cell ----

import random, statistics, json, os, time
L, FPL, M = 7, 4, 5          # layers, families per layer, members per family

def world(seed, novel_share=0.25):
    rng = random.Random(seed)
    fams = [(l, i) for l in range(L) for i in range(FPL)]
    pre = {(l, i): ([] if l == 0 else [(l - 1, j) for j in rng.sample(range(FPL), 2)]) for (l, i) in fams}
    novel = {f for f in fams if f[0] >= 2 and rng.random() < novel_share}   # families the assistant cannot represent
    return rng, fams, pre, novel

def run(policy="none", seed=0, remove_at=None, kappa=0.4, rho_acc=0.5, boost_dep=1.0, pA=0.3, H=8, N=10,
        T=40, G=8, q_open=0.02, p_d=0.08, p_abs=0.06, doc_share=0.2):
    rng, fams, pre, novel = world(seed)
    mem_of = {f: [(f, j) for j in range(M)] for f in fams}
    disc = {(f, j) for f in fams if f[0] == 0 for j in range(M)}
    gdisc, gdoc, doc = set(), set(), set()
    agents = [dict(mem=set(rng.sample(sorted(disc), 2)), gen=set()) for _ in range(N)]
    prev = []
    hist = []
    for g in range(G):
        present = policy != "none" and (remove_at is None or g < remove_at)
        sup_out = present and policy in ("outputs", "mix", "open")
        teach = present and policy in ("generators", "mix")
        acq = dict(teacher=0, doc=0, assistant=0, self=0)
        new_disc = 0; novel_new = 0
        for t in range(T):
            pool = agents + prev
            hold = {}
            gcnt = {}
            for a in pool:
                for x in a["mem"]:
                    hold[x] = hold.get(x, 0) + 1
                for f in a["gen"]:
                    gcnt[f] = gcnt.get(f, 0) + 1
            def ind_routes(x):
                f = x[0]
                return hold.get(x, 0) + (x in doc) + gcnt.get(f, 0) + (f in gdoc)
            def usable(x):
                return x in disc and (ind_routes(x) > 0 or (sup_out and x[0] not in novel))
            fam_use = {f: any(usable(x) for x in mem_of[f]) for f in fams}
            cands = [x for f in fams if all(fam_use[p] for p in pre[f]) for x in mem_of[f] if x not in disc]
            if teach:   # the assistant introduces the abstraction of any representable family it has seen
                for f in fams:
                    if f not in novel and any(x in disc for x in mem_of[f]):
                        gdisc.add(f)
            if present and cands and rng.random() < pA:   # the assistant's own discoveries
                cs = [x for x in cands if x[0] not in novel]
                if cs:
                    x = rng.choice(cs); disc.add(x); new_disc += 1
            if policy == "open" and present:
                for x in list(disc):
                    if x[0] not in novel and ind_routes(x) == 0 and rng.random() < q_open:
                        doc.add(x)
            for a in agents:
                def poss(x): return x in a["mem"] or (x[0] in a["gen"] and x in disc)
                def room(free_f=None):
                    if len(a["mem"]) + len(a["gen"]) < H: return True
                    drop = [x for x in a["mem"] if x[0] != free_f]
                    if drop: a["mem"].discard(rng.choice(drop)); return True
                    return False
                if rng.random() < kappa:                      # consolidation
                    if rng.random() < doc_share:              # externalise something held as a reproducible mechanism
                        opts = [x for x in a["mem"] if x not in doc]
                        gopts = [f for f in a["gen"] if f not in gdoc]
                        if gopts and rng.random() < 0.5:
                            if rng.random() < 0.5: gdoc.add(rng.choice(gopts))
                        elif opts and rng.random() < 0.5:
                            doc.add(rng.choice(opts))
                        continue
                    gt = [f for f in gdisc if f not in a["gen"] and (gcnt.get(f, 0) > 0 or f in gdoc or (teach and f not in novel))]
                    if gt:
                        f = max(gt, key=lambda f: (sum(x in disc for x in mem_of[f]), rng.random()))
                        if gcnt.get(f, 0) > 0: p, src = 0.5, "teacher"
                        elif f in gdoc: p, src = 0.4, "doc"
                        else: p, src = 0.5, "assistant"
                        if rng.random() < p:
                            a["mem"] -= set(mem_of[f])
                            if room(f): a["gen"].add(f); acq[src] += 1
                        continue
                    mt = [x for x in disc if not poss(x) and (usable(x) or (teach and x[0] not in novel))]
                    if mt:
                        x = rng.choice(mt); f = x[0]
                        if hold.get(x, 0) > 0: p, src = 0.5, "teacher"
                        elif x in doc or f in gdoc or gcnt.get(f, 0) > 0: p, src = 0.4, "doc"
                        elif teach: p, src = 0.5, "assistant"
                        else: p, src = 0.1, "self"            # reverse-engineering a supplied output
                        if rng.random() < p and room():
                            a["mem"].add(x); acq[src] += 1
                    continue
                # exploration
                if rng.random() < 0.5:                        # look for an abstraction (a family generator)
                    fs = [f for f in fams if f not in gdisc and sum(x in disc for x in mem_of[f]) >= 2]
                    if fs:
                        f = rng.choice(fs)
                        own = sum(poss(x) for x in mem_of[f]) >= 2
                        use = sum(usable(x) for x in mem_of[f]) >= 2
                        p = p_abs if own else (p_abs * rho_acc if use else 0.0)
                        if rng.random() < p:
                            gdisc.add(f); a["mem"] -= set(mem_of[f])
                            if room(f): a["gen"].add(f)
                    continue
                if cands:
                    x = rng.choice(cands)
                    if x in disc: continue
                    f = x[0]
                    p = p_d * (2 if f in a["gen"] else 1) * (boost_dep if any(q in a["gen"] for q in pre[f]) else 1)
                    if rng.random() < p:
                        disc.add(x); new_disc += 1; novel_new += f in novel
                        if room(): a["mem"].add(x)
        # ---- end of generation metrics (current + overlapping previous generation, assistant excluded for 'recon')
        pool = agents + prev
        hold = {}; gcnt = {}
        for a in pool:
            for x in a["mem"]: hold[x] = hold.get(x, 0) + 1
            for f in a["gen"]: gcnt[f] = gcnt.get(f, 0) + 1
        def ind_routes(x):
            return hold.get(x, 0) + (x in doc) + gcnt.get(x[0], 0) + (x[0] in gdoc)
        U = {x for x in disc if ind_routes(x) > 0 or (sup_out and x[0] not in novel)}
        famrec = {}; R = set()
        for f in fams:
            ok = all(famrec[p] for p in pre[f])
            rs = {x for x in mem_of[f] if x in disc and ind_routes(x) > 0} if ok else set()
            R |= rs; famrec[f] = bool(rs)
        depth = max([x[0][0] for x in U], default=-1)
        found = sum(1 for f in fams if f[0] <= 1 for x in mem_of[f] if x in R) / (2 * FPL * M)
        single = {x for x in U if ind_routes(x) + (sup_out and x[0] not in novel) == 1}
        aonly = {x for x in U if ind_routes(x) == 0}
        fragile = {f for f in fams if any(x in U for x in mem_of[f]) and all(x in single for x in mem_of[f] if x in U)}
        anc = {}
        for f in fams:
            s = set()
            for p in pre[f]: s |= {p} | anc[p]
            anc[f] = s
        front = [x for x in U if x[0][0] >= depth - 1]
        constrained = sum(1 for x in front if (anc[x[0]] | {x[0]}) & fragile) / max(1, len(front))
        hist.append(dict(g=g, present=present, disc=len(disc), usable=len(U), recon=len(R), gap=len(U) - len(R),
                         depth=depth, found=round(found, 3), single=len(single), assistant_only=len(aonly),
                         constrained_frontier=round(constrained, 3), new_disc=new_disc, novel_new=novel_new,
                         novel_disc=sum(1 for x in disc if x[0] in novel), gens_known=len(gdisc), gens_novel=len(gdisc & novel),
                         docs=len(doc) + M * len(gdoc), held_units=sum(len(a["mem"]) + len(a["gen"]) for a in agents), **acq))
        # ---- turnover: the oldest generation leaves; what nobody can now provide is forgotten
        nxt_present = policy != "none" and (remove_at is None or g + 1 < remove_at)
        nxt_out = nxt_present and policy in ("outputs", "mix", "open")
        nxt_teach = nxt_present and policy in ("generators", "mix")
        hold = {}; gcnt = {}
        for a in agents:
            for x in a["mem"]: hold[x] = hold.get(x, 0) + 1
            for f in a["gen"]: gcnt[f] = gcnt.get(f, 0) + 1
        for x in list(disc):
            if x[0][0] == 0: continue
            if not (hold.get(x, 0) or x in doc or gcnt.get(x[0], 0) or x[0] in gdoc or (nxt_out and x[0] not in novel)):
                disc.discard(x)
        for f in list(gdisc):
            if not (gcnt.get(f, 0) or f in gdoc or (nxt_teach and f not in novel)):
                gdisc.discard(f)
        prev = agents
        agents = [dict(mem=set(), gen=set()) for _ in range(N)]
    return hist

def summ(seeds=12, **kw):
    hs = [run(seed=s, **kw) for s in range(seeds)]
    keys = [k for k in hs[0][0] if k not in ("g", "present")]
    per_gen = [{k: round(statistics.mean(h[g][k] for h in hs), 2) for k in keys} for g in range(len(hs[0]))]
    return per_gen

t0 = time.time()
r = summ(seeds=3, policy="outputs", remove_at=4)
print(round(time.time() - t0, 1), "s")
for g, row in enumerate(r): print(g, row)


# ---- next cell ----

import inspect, re
src = inspect.getsource(run)
src = src.replace("""        constrained = sum(1 for x in front if (anc[x[0]] | {x[0]}) & fragile) / max(1, len(front))""",
"""        constrained = sum(1 for x in front if (anc[x[0]] | {x[0]}) & fragile) / max(1, len(front))
        a_fams = {f for f in fams if any(x in U for x in mem_of[f]) and all(x in aonly for x in mem_of[f] if x in U)}
        h_fams = {f for f in fams if any(x in U for x in mem_of[f]) and sum(ind_routes(x) for x in mem_of[f] if x in U) == 1}
        via_a = sum(1 for x in front if (anc[x[0]] | {x[0]}) & a_fams) / max(1, len(front))
        via_h = sum(1 for x in front if (anc[x[0]] | {x[0]}) & h_fams) / max(1, len(front))""")
src = src.replace("constrained_frontier=round(constrained, 3),",
                  "constrained_frontier=round(constrained, 3), frontier_via_assistant=round(via_a, 3), frontier_via_one_holder=round(via_h, 3),")
exec(src)
S = 20
out = {}
def go(name, **kw):
    out[name] = dict(kw=kw, gens=summ(seeds=S, **kw))
for pol in ("none", "outputs", "generators", "mix", "open"):
    go(f"A {pol} kept", policy=pol)
    if pol != "none": go(f"A {pol} removed@4", policy=pol, remove_at=4)
for ra in (0.0, 0.5, 1.0):
    for bd in (1.0, 1.5):
        for pol in ("outputs", "generators"):
            go(f"B {pol} rho{ra} boost{bd}", policy=pol, remove_at=4, rho_acc=ra, boost_dep=bd)
for k in (0.1, 0.25, 0.4, 0.55, 0.7):
    for pol in ("none", "outputs", "mix", "open"):
        go(f"C {pol} kappa{k}", policy=pol, kappa=k)
for pa in (0.1, 0.3, 1.0):
    for pol in ("outputs", "generators", "mix"):
        go(f"D {pol} pA{pa}", policy=pol, remove_at=4, pA=pa)
for h in (4, 8, 16):
    for pol in ("none", "outputs"):
        go(f"E {pol} H{h}", policy=pol, H=h)
for pol in ("none", "generators", "outputs"):
    go(f"F {pol} no-abstraction", policy=pol, p_abs=0.0, remove_at=4 if pol != "none" else None)
for pol in ("none", "outputs", "mix", "open"):
    go(f"G {pol} long", policy=pol, G=12)
os.makedirs(os.path.join(os.environ["CS_WORKDIR"], ".cache"), exist_ok=True)
json.dump(out, open("frontier_results.json", "w"), indent=1)
def row(name, g=-1):
    r = out[name]["gens"][g]
    return f"{name:34} disc {r['disc']:6} use {r['usable']:6} recon {r['recon']:6} gap {r['gap']:6} depth {r['depth']:4} found {r['found']:5} aonly {r['assistant_only']:5} viaA {r['frontier_via_assistant']:5} via1 {r['frontier_via_one_holder']:5} novel {r['novel_disc']:5} gN {r['gens_novel']:4} gens {r['gens_known']:5} docs {r['docs']:6}"
for n in out:
    if n[0] in "ABDEF": print(row(n))
print()
for n in out:
    if n[0] == "C": print(row(n))


# ---- next cell ----

L = 12
big = {}
for pol in ("none", "outputs", "generators", "mix", "open"):
    for k in (0.25, 0.4):
        big[f"{pol} k{k}"] = summ(seeds=12, policy=pol, kappa=k, G=10)
    big[f"{pol} k0.4 removed@5"] = summ(seeds=12, policy=pol, kappa=0.4, G=10, remove_at=5) if pol != "none" else None
big = {k: v for k, v in big.items() if v}
json.dump(big, open("frontier_big.json", "w"), indent=1)
for n, gs in big.items():
    created = [r["new_disc"] for r in gs]
    rec = [r["recon"] for r in gs]
    assim = [rec[0]] + [round(rec[i] - rec[i - 1], 1) for i in range(1, len(rec))]
    print(f"{n:24} final disc {gs[-1]['disc']:6} usable {gs[-1]['usable']:6} recon {gs[-1]['recon']:6} depth {gs[-1]['depth']:5} novel {gs[-1]['novel_disc']:5} found {gs[-1]['found']}")
    print("   gap/gen   ", [r["gap"] for r in gs])
    print("   created   ", created)
    print("   assim     ", assim)
L = 7
print()
for n in ("E outputs H4", "A outputs kept", "A none kept"):
    gs = out[n]["gens"]
    print(n, "found", [r["found"] for r in gs], "depth", [r["depth"] for r in gs], "gap", [r["gap"] for r in gs])


# ---- next cell ----

L = 12
sens = {}
for q in (0.0, 0.002, 0.005, 0.02):
    sens[q] = summ(seeds=12, policy="open", kappa=0.4, G=10, q_open=q)
    gs = sens[q]
    print(f"open q_open {q}: disc {gs[-1]['disc']} depth {gs[-1]['depth']} recon {gs[-1]['recon']} gap by gen {[r['gap'] for r in gs]} viaA {gs[-1]['frontier_via_assistant']}")
r5 = summ(seeds=12, policy="open", kappa=0.4, G=10, q_open=0.005, remove_at=5)
print("open q 0.005 removed@5 disc", r5[-1]["disc"], "recon", r5[-1]["recon"])
L = 7
json.dump({str(k): v for k, v in sens.items()}, open("frontier_open_sensitivity.json", "w"), indent=1)


# ---- next cell ----

import random, math, statistics, json, time

C = dict(B=40.0, c_build=2.0, c_create=1.0, m_doc=0.5, c_teach=0.3, c_tr=2.0, c_rev=3.0, c_abs=3.0, c_drill=0.2,
         eps=0.01, delta=0.02, eta=0.1, alive=0.2, f_maint=0.45, f_teach=0.1, f_tr=0.1, lam0=4.0,
         p_abs=0.02, p_meta=0.01, u=0.005, tool_every=25, h_fast=0.02, h_slow=0.002, h_tool=0.01, h_method=0.03, grace=10)

def run(seed=0, T=400, policy=(), abstractions=True, methods=False, gamma=0.0, gamma_c=0.0, cfg=None, record=20):
    P = dict(C); P.update(cfg or {})
    pol = set(policy)               # 'bootstrap', 'drills', 'translate', 'teach'
    rng = random.Random(seed)
    caps, recipes, docs, conc, fams = {}, {}, {}, {}, {}
    nid = [0]
    def new(d):
        nid[0] += 1; d[nid[0]] = None; return nid[0]
    def concept():
        c = new(conc); conc[c] = 1.0; return c
    def doc(vocab):
        d = new(docs); docs[d] = dict(q=1.0, vocab=frozenset(vocab)); return d
    def recipe(cap, inputs, d):
        r = new(recipes); recipes[r] = dict(cap=cap, inputs=frozenset(inputs), doc=d); caps[cap]["recipes"].append(r); return r
    def cap(fam, h, prereqs, kind="cap"):
        c = new(caps)
        caps[c] = dict(fam=fam, h=h, working=True, lost=False, broken_since=None, recipes=[], prereqs=list(prereqs), t=t, kind=kind)
        if fam is not None: fams[fam]["members"].add(c)
        return c
    def alive(v): return conc.get(v, 0) > P["alive"]
    def readable(d): return docs[d]["q"] > 0.5 and all(alive(v) for v in docs[d]["vocab"])
    def use(d):
        for v in docs[d]["vocab"]: conc[v] = min(1.0, conc[v] + P["eta"])
    t = 0
    base_concepts = [concept() for _ in range(4)]
    def newfam():
        f = new(fams); fams[f] = dict(members=set(), abs=None, shared=None); return f
    F0 = [newfam() for _ in range(3)]
    # ground: base capabilities and the first toolchain, buildable from nothing
    base = []
    for i in range(6):
        c = cap(F0[i % 3], P["h_slow"], [], "base"); recipe(c, [], doc(rng.sample(base_concepts, 2))); base.append(c)
    tool = cap(None, P["h_tool"], [], "tool"); recipe(tool, [], doc(rng.sample(base_concepts, 2)))
    tools = [tool]
    method_caps = []
    stats = dict(created=0, lost=0, lost_vocab=0, revived=0, rev_fail=0, translations=0, abstractions=0, methods=0,
                 creation_hist=[], spend_hist=[])
    series = []
    G_last = set()
    def glob():
        G = set(); just = {}
        changed = True
        while changed:
            changed = False
            for c, x in caps.items():
                if c in G or x["lost"]: continue
                for r in x["recipes"]:
                    R = recipes[r]
                    if R["inputs"] <= G and readable(R["doc"]):
                        G.add(c); just[c] = r; changed = True; break
        return G, just
    for t in range(1, T + 1):
        budget = P["B"]; spend = dict(rebuild=0.0, maint=0.0, teach=0.0, tr=0.0, drill=0.0, create=0.0, abs=0.0)
        for v in conc: conc[v] *= (1 - P["delta"])
        for d in docs.values(): d["q"] = max(0.0, d["q"] - P["eps"])
        working = [c for c, x in caps.items() if x["working"] and not x["lost"]]
        # dependents (importance)
        dep = {}
        for c in working:
            for r in caps[c]["recipes"][-1:]:
                for i in recipes[r]["inputs"]:
                    dep[i] = dep.get(i, 0) + 1
        # obsolescence
        for c in working:
            if rng.random() < caps[c]["h"]:
                caps[c]["working"] = False; caps[c]["broken_since"] = t
        # rebuild broken, most depended-on first
        broken = sorted([c for c, x in caps.items() if not x["working"] and not x["lost"]], key=lambda c: -dep.get(c, 0))
        for c in broken:
            x = caps[c]
            if budget < P["c_build"]: break
            ok = None
            for r in reversed(x["recipes"]):
                R = recipes[r]
                if readable(R["doc"]) and all(caps[i]["working"] and not caps[i]["lost"] for i in R["inputs"]):
                    ok = r; break
            if ok is None:
                # try to revive a dead concept from bilingual documents
                dead = set()
                for r in x["recipes"]:
                    R = recipes[r]
                    if docs[R["doc"]]["q"] > 0.5 and all(caps[i]["working"] for i in R["inputs"]):
                        dead |= {v for v in docs[R["doc"]]["vocab"] if not alive(v)}
                if dead and budget >= P["c_rev"]:
                    v = next(iter(dead)); budget -= P["c_rev"]; spend["rebuild"] += P["c_rev"]
                    nbi = sum(1 for d in docs.values() if v in d["vocab"] and d["q"] > 0.5 and any(alive(w) for w in d["vocab"] if w != v))
                    if rng.random() < 1 - math.exp(-0.15 * nbi):
                        conc[v] = 0.5; stats["revived"] += 1
                    else:
                        stats["rev_fail"] += 1
                if t - x["broken_since"] > P["grace"]:
                    x["lost"] = True; stats["lost"] += 1
                    if any(docs[recipes[r]["doc"]]["q"] > 0.5 and not all(alive(v) for v in docs[recipes[r]["doc"]]["vocab"]) for r in x["recipes"]):
                        stats["lost_vocab"] += 1
                continue
            budget -= P["c_build"]; spend["rebuild"] += P["c_build"]
            x["working"] = True; x["broken_since"] = None; use(recipes[ok]["doc"]); docs[recipes[ok]["doc"]]["q"] = 1.0
        working = [c for c, x in caps.items() if x["working"] and not x["lost"]]
        # maintenance of documents
        cap_m = P["f_maint"] * P["B"]
        targets = []
        for c in working:
            rs = caps[c]["recipes"]
            if not rs: continue
            targets.append((dep.get(c, 0) + 1, rs[-1]))
            if "bootstrap" in pol and len(rs) > 1: targets.append((dep.get(c, 0) + 1, rs[0]))
        seen = set()
        for imp, r in sorted(targets, key=lambda z: -z[0]):
            d = recipes[r]["doc"]
            if d in seen: continue
            seen.add(d)
            if spend["maint"] + P["m_doc"] > cap_m or budget < P["m_doc"]: break
            if docs[d]["q"] < 0.95 and docs[d]["q"] > 0.3 and all(alive(v) for v in docs[d]["vocab"]):
                budget -= P["m_doc"]; spend["maint"] += P["m_doc"]; docs[d]["q"] = 1.0; use(d)
        # teaching of the vocabulary that maintained documents need
        if "teach" in pol:
            need = {}
            for d in seen:
                for v in docs[d]["vocab"]:
                    need[v] = need.get(v, 0) + 1
            for v in sorted(need, key=lambda v: conc[v]):
                if conc[v] > 0.5 or spend["teach"] + P["c_teach"] > P["f_teach"] * P["B"] or budget < P["c_teach"]: continue
                if alive(v): conc[v] = min(1.0, conc[v] + 0.2); budget -= P["c_teach"]; spend["teach"] += P["c_teach"]
        # re-expression of documents whose vocabulary is fading
        if "translate" in pol:
            live = sorted([v for v in conc if conc[v] > 0.6], key=lambda v: -v)[:5]
            for d in list(seen):
                if spend["tr"] + P["c_tr"] > P["f_tr"] * P["B"] or budget < P["c_tr"]: break
                if live and any(conc[v] < 0.4 for v in docs[d]["vocab"]) and all(alive(v) for v in docs[d]["vocab"]):
                    docs[d]["vocab"] = frozenset(rng.sample(live, min(2, len(live)))); docs[d]["q"] = 1.0
                    budget -= P["c_tr"]; spend["tr"] += P["c_tr"]; stats["translations"] += 1
        # drills: rebuild a few bootstrap paths from ground, exercising their vocabulary
        if "drills" in pol and t % 10 == 0:
            G, just = glob()
            for c in rng.sample(sorted(G), min(5, len(G))):
                stack = [c]; vis = set()
                while stack and budget >= P["c_drill"]:
                    y = stack.pop()
                    if y in vis or y not in just: continue
                    vis.add(y); r = just[y]; use(recipes[r]["doc"]); budget -= P["c_drill"]; spend["drill"] += P["c_drill"]
                    stack.extend(recipes[r]["inputs"])
        # upgrades: re-made with the current toolchain; the old recipe is dropped unless 'bootstrap'
        cur_tool = tools[-1]
        for c in working:
            if rng.random() < P["u"]:
                x = caps[c]
                ins = ({fams[x["fam"]]["abs"]} if x["fam"] is not None and fams[x["fam"]]["abs"] and x["kind"] == "cap" else set(x["prereqs"])) | {cur_tool}
                live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
                r = recipe(c, ins, doc(rng.sample(live, min(2, len(live)))))
                if "bootstrap" not in pol:
                    x["recipes"] = x["recipes"][-1:]
                else:
                    x["recipes"] = [x["recipes"][0], x["recipes"][-1]]
        if t % P["tool_every"] == 0:
            live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
            nt = cap(None, P["h_tool"], [cur_tool], "tool"); recipe(nt, [cur_tool], doc(rng.sample(live, min(2, len(live))))); tools.append(nt)
        # abstractions (compress knowledge) and methods (compress the generating process)
        nmeth = sum(1 for m in method_caps if caps[m]["working"] and not caps[m]["lost"] and all(alive(v) for v in docs[recipes[caps[m]["recipes"][-1]]["doc"]]["vocab"]))
        if abstractions:
            for f, fd in fams.items():
                wm = [m for m in fd["members"] if caps[m]["working"] and not caps[m]["lost"] and caps[m]["kind"] in ("cap", "base")]
                if fd["abs"] is None and len(wm) >= 4 and budget >= P["c_abs"] and rng.random() < P["p_abs"] * (1 + gamma * nmeth):
                    budget -= P["c_abs"]; spend["abs"] += P["c_abs"]; stats["abstractions"] += 1
                    old_vocab = set()
                    for m in wm: old_vocab |= docs[recipes[caps[m]["recipes"][-1]]["doc"]]["vocab"]
                    a = concept()
                    A = cap(f, P["h_slow"], [], "abs")
                    recipe(A, [tools[-1]], doc(rng.sample(sorted(old_vocab), min(3, len(old_vocab)))))   # the abstraction is defined in the old words
                    fd["abs"] = A; fd["shared"] = doc([a])
                    for m in wm:
                        x = caps[m]
                        r = new(recipes); recipes[r] = dict(cap=m, inputs=frozenset({A, tools[-1]}), doc=fd["shared"])
                        x["recipes"] = ([x["recipes"][0]] if "bootstrap" in pol else []) + [r]
        if methods and rng.random() < P["p_meta"] * (1 + gamma * nmeth):
            live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
            m = cap(None, P["h_method"], [], "method"); recipe(m, [tools[-1]], doc(rng.sample(live, min(2, len(live))))); method_caps.append(m)
            stats["methods"] += 1
        # creation with whatever budget is left
        if t % 5 == 1 or "bootstrap" in pol and t % 5 == 1:
            G_last, _ = glob()
        lam = P["lam0"] * (1 + gamma_c * nmeth)
        made = 0
        pool = sorted([c for c in working if caps[c]["kind"] in ("cap", "base", "abs")])[-50:]
        for _ in range(int(lam) + (rng.random() < lam - int(lam))):
            if len(pool) < 2: break
            f = rng.choice(list(fams)) if rng.random() > 0.15 else newfam()
            fd = fams[f]
            cost = P["c_create"] * (0.5 if fd["abs"] else 1.0)
            if budget < cost: break
            pre = rng.sample(pool, 2)
            ins = ({fd["abs"]} if fd["abs"] else set(pre)) | {tools[-1]}
            if "bootstrap" in pol and not ins <= G_last: continue
            budget -= cost; spend["create"] += cost
            c = cap(f, P["h_fast"] if rng.random() < 0.5 else P["h_slow"], pre)
            if fd["abs"]:
                r = new(recipes); recipes[r] = dict(cap=c, inputs=frozenset(ins), doc=fd["shared"]); caps[c]["recipes"].append(r)
            else:
                live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
                recipe(c, ins, doc(rng.sample(live, min(2, len(live)))))
            made += 1; stats["created"] += 1
        stats["creation_hist"].append(made)
        stats["spend_hist"].append(P["B"] - budget - spend["create"])
        if t % record == 0:
            working = [c for c, x in caps.items() if x["working"] and not x["lost"]]
            G, just = glob()
            loc = set()
            for c in working:
                for r in caps[c]["recipes"]:
                    R = recipes[r]
                    if readable(R["doc"]) and all(caps[i]["working"] and not caps[i]["lost"] for i in R["inputs"]):
                        loc.add(c); break
            W = set(working)
            front = sorted(W, key=lambda c: -caps[c]["t"])[:30]
            floors = []
            for c in front:
                if c not in G: continue
                stack, vis = [c], set()
                while stack:
                    y = stack.pop()
                    if y in vis: continue
                    vis.add(y); stack.extend(recipes[just[y]]["inputs"])
                floors.append(len(vis) * P["c_build"])
            series.append(dict(t=t, working=len(W), local=len(loc & W), glob=len(G & W), hidden_debt=len((loc & W) - G),
                               dark=len(W - loc), lost=stats["lost"], lost_vocab=stats["lost_vocab"],
                               creation_rate=round(statistics.mean(stats["creation_hist"][-record:]), 2),
                               burden=round(statistics.mean(stats["spend_hist"][-record:]), 2),
                               burden_per_cap=round(statistics.mean(stats["spend_hist"][-record:]) / max(1, len(W)), 4),
                               concepts_alive=sum(1 for v in conc if alive(v)), concepts_dead=sum(1 for v in conc if not alive(v)),
                               front_glob=round(len([c for c in front if c in G]) / max(1, len(front)), 3),
                               floor=round(statistics.mean(floors), 1) if floors else None,
                               abstractions=stats["abstractions"], methods_active=nmeth, revived=stats["revived"],
                               rev_fail=stats["rev_fail"], translations=stats["translations"], tools=len(tools)))
    return series

def summ(seeds=8, **kw):
    ss = [run(seed=s, **kw) for s in range(seeds)]
    out = []
    for i in range(len(ss[0])):
        row = {}
        for k in ss[0][i]:
            vals = [s[i][k] for s in ss if s[i][k] is not None]
            row[k] = round(statistics.mean(vals), 2) if vals else None
        out.append(row)
    return out

t0 = time.time()
s = summ(seeds=2)
print(round(time.time() - t0, 1), "s")
for r in s[::4]: print(r)


# ---- next cell ----

import inspect
src = inspect.getsource(run)
src = src.replace('stats = dict(created=0, lost=0,', 'stats = dict(lost_slow=0, lost_fast=0, created=0, lost=0,')
src = src.replace('x["lost"] = True; stats["lost"] += 1',
                  'x["lost"] = True; stats["lost"] += 1; stats["lost_slow" if x["h"] <= P["h_slow"] else "lost_fast"] += 1')
src = src.replace('lost=stats["lost"], lost_vocab=stats["lost_vocab"],',
                  'lost=stats["lost"], lost_vocab=stats["lost_vocab"], lost_slow=stats["lost_slow"], lost_fast=stats["lost_fast"],')
exec(src)
S = 8
res = {}
def go(name, **kw):
    t0 = time.time(); res[name] = dict(kw={k: (list(v) if isinstance(v, (set, tuple)) else v) for k, v in kw.items()}, series=summ(seeds=S, **kw))
    r = res[name]["series"][-1]; m = res[name]["series"][9]
    print(f"{name:34} t200 work {m['working']:7} glob {m['glob']:6} | t400 work {r['working']:7} local {r['local']:7} glob {r['glob']:6} debt {r['hidden_debt']:7} dark {r['dark']:6} lost {r['lost']:6} (slow {r['lost_slow']}, vocab {r['lost_vocab']}) rate {r['creation_rate']:5} burden {r['burden']:5} /cap {r['burden_per_cap']:6} floor {r['floor']} frontG {r['front_glob']} conc {r['concepts_alive']}/{r['concepts_dead']} abs {r['abstractions']} meth {r['methods_active']} rev {r['revived']}/{r['rev_fail']} tr {r['translations']}  [{round(time.time()-t0)}s]", flush=True)
go("baseline", policy=())
go("baseline no-abstraction", policy=(), abstractions=False)
go("bootstrap", policy=("bootstrap",))
go("bootstrap no-abstraction", policy=("bootstrap",), abstractions=False)
go("bootstrap+drills", policy=("bootstrap", "drills"))
go("translate", policy=("translate",))
go("teach", policy=("teach",))
go("full", policy=("bootstrap", "drills", "translate", "teach"))
go("full no-abstraction", policy=("bootstrap", "drills", "translate", "teach"), abstractions=False)
go("baseline meta g0.5", policy=(), methods=True, gamma=0.5)
go("full meta g0.5", policy=("bootstrap", "drills", "translate", "teach"), methods=True, gamma=0.5)
go("baseline process g_c0.5", policy=(), abstractions=False, methods=True, gamma=0.5, gamma_c=0.5)
go("full process g_c0.5", policy=("bootstrap", "drills", "translate", "teach"), abstractions=False, methods=True, gamma=0.5, gamma_c=0.5)
go("full both", policy=("bootstrap", "drills", "translate", "teach"), methods=True, gamma=0.5, gamma_c=0.5)
go("full uniform hazard", policy=("bootstrap", "drills", "translate", "teach"), cfg=dict(h_slow=0.02))
go("full very slow foundations", policy=("bootstrap", "drills", "translate", "teach"), cfg=dict(h_slow=0.0005))
go("full budget 80", policy=("bootstrap", "drills", "translate", "teach"), cfg=dict(B=80.0))
go("baseline budget 80", policy=(), cfg=dict(B=80.0))
json.dump(res, open("regen_debt_results.json", "w"), indent=1)


# ---- next cell ----

voc = {}
for name, pol in (("baseline", ()), ("bootstrap+drills", ("bootstrap", "drills")), ("full", ("bootstrap", "drills", "translate", "teach"))):
    for d in (0.05, 0.08):
        k = f"{name} vocab-decay {d}"
        voc[k] = summ(seeds=8, policy=pol, cfg=dict(delta=d))
        r = voc[k][-1]; m = voc[k][9]
        print(f"{k:34} t200 work {m['working']} glob {m['glob']} | t400 work {r['working']} glob {r['glob']} debt {r['hidden_debt']} dark {r['dark']} lost {r['lost']} lost_vocab {r['lost_vocab']} conc {r['concepts_alive']}/{r['concepts_dead']} rev {r['revived']}/{r['rev_fail']} tr {r['translations']} rate {r['creation_rate']} frontG {r['front_glob']}", flush=True)
res.update(voc)
json.dump(res, open("regen_debt_results.json", "w"), indent=1)
print()
for n in ("baseline", "bootstrap+drills", "full meta g0.5", "full both", "baseline process g_c0.5", "full no-abstraction", "baseline no-abstraction", "full budget 80", "baseline budget 80", "full very slow foundations"):
    s = res[n]["series"]
    print(n)
    print("   working ", [r["working"] for r in s[::2]])
    print("   rate    ", [r["creation_rate"] for r in s[::2]])
    print("   glob    ", [r["glob"] for r in s[::2]])
    print("   debt    ", [r["hidden_debt"] for r in s[::2]])
    print("   floor   ", [r["floor"] for r in s[::2]])
    print("   burden/cap", [r["burden_per_cap"] for r in s[::2]])


# ---- next cell ----

src2 = src.replace('lost=stats["lost"], lost_vocab=stats["lost_vocab"],',
                   'lost=stats["lost"], lost_vocab=stats["lost_vocab"], lost_slow=stats["lost_slow"], lost_fast=stats["lost_fast"],') if 'lost_slow=stats' not in src else src
src2 = src2.replace("""            for d in list(seen):
                if spend["tr"] + P["c_tr"] > P["f_tr"] * P["B"] or budget < P["c_tr"]: break""",
"""            cand = []
            for c in working:
                for r in caps[c]["recipes"]:
                    cand.append((dep.get(c, 0), recipes[r]["doc"]))
            done_tr = set()
            for _, d in sorted(cand, key=lambda z: -z[0]):
                if d in done_tr: continue
                done_tr.add(d)
                if spend["tr"] + P["c_tr"] > P["f_tr"] * P["B"] or budget < P["c_tr"]: break""")
exec(src2)
tr = {}
for name, pol in (("baseline", ()), ("translate", ("translate",)), ("bootstrap", ("bootstrap",)), ("bootstrap+translate", ("bootstrap", "translate")), ("full", ("bootstrap", "drills", "translate", "teach"))):
    k = f"{name} vocab-decay 0.08 tr-fixed"
    tr[k] = summ(seeds=8, policy=pol, cfg=dict(delta=0.08, f_tr=0.2))
    r = tr[k][-1]
    print(f"{k:44} t400 work {r['working']} local {r['local']} glob {r['glob']} debt {r['hidden_debt']} dark {r['dark']} lost {r['lost']} lost_vocab {r['lost_vocab']} conc {r['concepts_alive']}/{r['concepts_dead']} rev {r['revived']}/{r['rev_fail']} tr {r['translations']} rate {r['creation_rate']} burden {r['burden']} frontG {r['front_glob']} floor {r['floor']}", flush=True)
res.update(tr)
json.dump(res, open("regen_debt_results.json", "w"), indent=1)


# ---- next cell ----

rows = []
for n, v in res.items():
    s = v["series"] if isinstance(v, dict) else v
    tail = s[-5:]
    def m(k):
        xs = [r[k] for r in tail if r[k] is not None]
        return round(statistics.mean(xs), 1) if xs else None
    rows.append((n, m("working"), m("glob"), m("hidden_debt"), m("dark"), s[-1]["lost"], m("creation_rate"), m("burden_per_cap"), m("floor"), m("front_glob"), s[-1]["lost_vocab"]))
print(f"{'condition':46}{'work':>8}{'glob':>8}{'debt':>8}{'dark':>8}{'lost':>8}{'rate':>6}{'b/cap':>7}{'floor':>7}{'frontG':>7}{'lostV':>7}")
for r in rows:
    print(f"{r[0]:46}" + "".join(f"{str(x):>8}" if i < 5 else f"{str(x):>7}" for i, x in enumerate(r[1:])))
json.dump(rows, open("regen_debt_tail_means.json", "w"), indent=1)


# ---- next cell ----

open("regen_debt_model.py", "w").write("import random, math, statistics\n\nC = " + repr(C) + "\n\n" + src2 + "\n\n" + inspect.getsource(summ))
print(len(src2))


# ---- next cell ----

import numpy as np, itertools, random, statistics, json, time, math
n = 7
P = np.array(list(itertools.permutations(range(n))), dtype=np.int8)
N = len(P)
code = lambda a: (a.astype(np.int64) * (n ** np.arange(n))).sum(-1)
lut = np.full(n ** n, -1, dtype=np.int32); lut[code(P)] = np.arange(N)
mult = np.empty((N, N), dtype=np.int16)          # mult[a, b] = a then b  (b o a as maps: x -> b[a[x]])
for a in range(N):
    mult[a] = lut[code(P[:, P[a]].T.T if False else P[:, P[a]])] if False else lut[code(P[a][None, :].repeat(N, 0)[np.arange(N)[:, None], :] * 0 + P[np.arange(N)][:, P[a]])] if False else lut[code(P[np.arange(N)][:, P[a]])]
mult = mult.T.copy()                               # mult[a, b]: index of composite word "a b"
ident = int(lut[code(np.arange(n)[None, :])][0])
inv = np.empty(N, dtype=np.int32)
for a in range(N): inv[a] = int(np.where(mult[a] == ident)[0][0])
# sanity: associativity on samples
rr = np.random.default_rng(0)
for _ in range(200):
    a, b, c = rr.integers(0, N, 3)
    assert mult[mult[a, b], c] == mult[a, mult[b, c]]
ground = []
for i in range(n - 1):
    p = np.arange(n); p[i], p[i + 1] = p[i + 1], p[i]; ground.append(int(lut[code(p[None, :])][0]))

def bfs(S):
    S = np.asarray(S, dtype=np.int64); k = len(S)
    dist = np.full(N, -1, np.int32); rank = np.full(N, -1, np.int32); par = np.full(N, -1, np.int32); gu = np.full(N, -1, np.int32)
    dist[ident] = 0; rank[ident] = 0
    frontier = np.array([ident]); r = 1; d = 0
    while frontier.size:
        nb = mult[frontier[:, None], S[None, :]].astype(np.int64).ravel()
        src = np.repeat(frontier, k); gen = np.tile(np.arange(k), frontier.size)
        m = dist[nb] == -1
        nb, src, gen = nb[m], src[m], gen[m]
        if nb.size == 0: break
        _, idx = np.unique(nb, return_index=True); idx = np.sort(idx)
        new = nb[idx]; d += 1
        dist[new] = d; par[new] = src[idx]; gu[new] = gen[idx]; rank[new] = r + np.arange(new.size); r += new.size
        frontier = new
    # search cost: candidates generated until the target is produced = (rank of its parent + 1) * k
    cost = np.full(N, np.inf); ok = dist >= 0
    cost[ok] = (rank[np.where(ok, par, 0)] + 1) * k
    cost[ident] = 0
    return dict(S=list(map(int, S)), dist=dist, cost=cost, par=par, gu=gu, k=k)

def word(B, t):
    w = []
    while t != ident and B["par"][t] >= 0:
        w.append(B["S"][B["gu"][t]]); t = int(B["par"][t])
    return w[::-1]

G0 = bfs(ground)
ground_cost = G0["cost"]; ground_dist = G0["dist"]
print("N", N, "ground diameter", ground_dist.max(), "mean ground search cost", round(float(np.mean(ground_cost)), 1))
t0 = time.time(); _ = bfs(ground + [5, 77, 300]); print("bfs ms", round(1000 * (time.time() - t0), 1))


# ---- next cell ----

GSET = set(ground)
CAP = 15000.0
K = dict(mcoef=20.0, wdoc=50.0, lcoef=200.0, tasks=10, glen=40, gens=8, motif_every=8, noise=0.1)

def make_world(seed, periods):
    rng = random.Random(seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    tasks = []
    for t in range(periods):
        if t and t % K["motif_every"] == 0: motifs.append((t, rng.choice(deep)))
        live = sorted(motifs, key=lambda m: -m[0])
        w = [0.85 ** i for i in range(len(live))]
        row = []
        for _ in range(K["tasks"]):
            if rng.random() < K["noise"]:
                row.append(rng.randrange(N)); continue
            x = ident
            for _ in range(rng.choice((1, 2, 3))):
                x = int(mult[x, rng.choices(live, w)[0][1]])
            row.append(x)
        tasks.append(row)
    return tasks

PROGRAM_OPS = [("prune", (4, 6, 8, 10)), ("bigram", (1, 2, 3)), ("target", (1, 2, 3)), ("swap", (1,)), ("reground", (1, 2, 3, 4))]

def rand_prog(rng):
    return tuple((op, rng.choice(ps)) for op, ps in rng.sample(PROGRAM_OPS, rng.choice((1, 2))))

def mutate(prog, rng):
    p = list(prog)
    r = rng.random()
    if r < 0.4 and p:
        i = rng.randrange(len(p)); op = p[i][0]; ps = dict(PROGRAM_OPS)[op]; p[i] = (op, rng.choice(ps))
    elif r < 0.7 and len(p) < 3:
        op, ps = rng.choice(PROGRAM_OPS); p.insert(rng.randrange(len(p) + 1), (op, rng.choice(ps)))
    elif len(p) > 1:
        p.pop(rng.randrange(len(p)))
    else:
        return rand_prog(rng)
    return tuple(p)

class Lineage:
    def __init__(self, seed, level=4, doc_mode="stack", drop_old=False, n_cand=3, sample=10, review_every=8, fixed_prog=None):
        self.rng = random.Random(seed); self.level = level; self.doc_mode = doc_mode; self.drop_old = drop_old
        self.n_cand, self.sample, self.review_every = n_cand, sample, review_every
        self.fixed_prog = fixed_prog or (("bigram", 2), ("prune", 8))
        self.S = list(ground); self.B = bfs(self.S); self.cache = {}
        self.docs = {}                              # element -> ("g", length) or ("s", word)
        self.usage = {}; self.recent_words = []; self.recent_targets = []; self.recent_costs = []
        self.pool = {}                              # program -> [n, mean reward]
        for _ in range(4): self.pool.setdefault(rand_prog(self.rng), [0, 0.0])
        self.stock = set(); self.log = []; self.pending = None
        self.acc = dict(search=0.0, maint=0.0, evalc=0.0, switch=0.0, learn=0.0, solved=0, tasks=0, adopted=0, failed=0, meta_new=0)
        self.transforms = []
    # ---- documentation and understanding
    def expanded(self, e, seen=None):
        if e in GSET: return 1
        d = self.docs.get(e)
        if d is None: return math.inf
        if d[0] == "g": return d[1]
        seen = seen or set()
        if e in seen: return math.inf
        seen = seen | {e}
        return sum(self.expanded(x, seen) for x in d[1])
    def closure(self, elems):
        out, stack = set(), list(elems)
        while stack:
            e = stack.pop()
            if e in out or e in GSET: continue
            out.add(e); d = self.docs.get(e)
            if d and d[0] == "s": stack.extend(d[1])
        return out
    def doclen(self, e):
        if e in GSET: return 1
        d = self.docs.get(e)
        return 0 if d is None else (d[1] if d[0] == "g" else len(d[1]))
    def stats(self):
        nong = [e for e in self.S if e not in GSET]
        exp = [self.expanded(e) for e in nong]
        grounded = sum(1 for x in exp if x < math.inf)
        return dict(k=len(self.S), nonground=len(nong), grounded_share=round(grounded / len(nong), 3) if nong else 1.0,
                    verify=round(sum(x for x in exp if x < math.inf), 1), learn=sum(self.doclen(e) for e in self.closure(self.S)),
                    rediscover=float(sum(ground_cost[e] for e in nong)))
    # ---- basis evaluation
    def bfs_of(self, S):
        key = tuple(S)
        if key not in self.cache:
            if len(self.cache) > 300: self.cache.clear()
            self.cache[key] = bfs(S)
        return self.cache[key]
    def sample_cost(self, S, sample):
        B = self.bfs_of(S)
        return float(sum(min(B["cost"][t], CAP) for t in sample))
    def propose(self, prog):
        S = list(self.S)
        words = self.recent_words[-40:]
        for op, p in prog:
            if op == "prune":
                S = sorted(S, key=lambda e: (-self.usage.get(e, 0), self.rng.random()))[:max(1, p)]
            elif op == "bigram":
                cnt = {}
                for w in words:
                    for a, b in zip(w, w[1:]):
                        e = int(mult[a, b]); cnt[e] = cnt.get(e, 0) + 1
                for e, _ in sorted(cnt.items(), key=lambda z: -z[1])[:p]:
                    if e not in S and e != ident: S.append(e)
            elif op == "target":
                cnt = {}
                for t in self.recent_targets[-40:]: cnt[t] = cnt.get(t, 0) + 1
                for e, _ in sorted(cnt.items(), key=lambda z: -z[1])[:p]:
                    if e not in S and e != ident: S.append(e)
            elif op == "swap":
                if self.recent_targets and len(S) > 1:
                    lo = min(S, key=lambda e: (self.usage.get(e, 0), self.rng.random()))
                    S[S.index(lo)] = self.rng.choice(self.recent_targets[-40:])
            elif op == "reground":
                keep = sorted([e for e in S if e not in GSET], key=lambda e: -self.usage.get(e, 0))[:p]
                S = list(ground) + keep
        out = []
        for e in S:
            if e not in out and e != ident: out.append(e)
        return out
    def document(self, new_elems, old_B):
        cost = 0.0
        for e in new_elems:
            if e in GSET or e in self.docs: continue
            if self.doc_mode == "reground":
                self.docs[e] = ("g", int(ground_dist[e])); cost += float(ground_cost[e])          # re-derive from ground
            else:
                w = word(old_B, e)
                if old_B["dist"][e] < 0 or not w:
                    self.docs[e] = ("g", int(ground_dist[e])); cost += float(ground_cost[e])
                else:
                    self.docs[e] = ("s", w); cost += K["wdoc"] * len(w)
        return cost
    def review(self):
        sample = self.recent_targets[-self.sample:]
        if len(sample) < 3: return
        cur = self.sample_cost(self.S, sample); self.acc["evalc"] += cur
        cands = []
        if self.level == 2:
            progs = [(("bigram", 1),)]
        elif self.level == 3:
            progs = [self.fixed_prog]
        else:
            progs = []
            if self.rng.random() < 0.3:
                best = max(self.pool, key=lambda p: self.pool[p][1])
                np_ = mutate(best, self.rng)
                if np_ not in self.pool: self.pool[np_] = [0, 0.0]; self.acc["meta_new"] += 1
                progs.append(np_)
            tot = sum(v[0] for v in self.pool.values()) + 1
            ranked = sorted(self.pool, key=lambda p: -(self.pool[p][1] + (1e9 if self.pool[p][0] == 0 else 2000 * math.sqrt(math.log(tot) / self.pool[p][0]))))
            for p in ranked:
                if len(progs) >= self.n_cand: break
                if p not in progs: progs.append(p)
        for prog in progs:
            S2 = self.propose(prog)
            if S2 == self.S: continue
            c2 = self.sample_cost(S2, sample); self.acc["evalc"] += c2
            gain = (cur - c2) / len(sample)
            if self.level == 4:
                v = self.pool[prog]; v[0] += 1; v[1] += (gain - v[1]) / v[0]
            cands.append((gain, prog, S2))
        if not cands: return
        gain, prog, S2 = max(cands, key=lambda z: z[0])
        horizon = self.review_every * K["tasks"]
        new = [e for e in S2 if e not in self.S]
        est_doc = sum((float(ground_cost[e]) if self.doc_mode == "reground" else K["wdoc"] * max(1, self.B["dist"][e])) for e in new if e not in GSET and e not in self.docs)
        dmaint = K["mcoef"] * self.review_every * (sum(int(ground_dist[e]) if self.doc_mode == "reground" else max(1, self.B["dist"][e]) for e in new if e not in GSET) - sum(self.doclen(e) for e in self.S if e not in S2))
        if gain * horizon > est_doc + dmaint and gain > 0:
            before = self.stats()
            self.acc["switch"] += self.document(new, self.B)
            prev_avg = statistics.mean(self.recent_costs[-30:]) if self.recent_costs else None
            self.S = S2; self.B = self.bfs_of(S2); self.acc["adopted"] += 1
            after = self.stats()
            self.transforms.append(dict(gain=gain, d_learn=after["learn"] - before["learn"], d_verify=after["verify"] - before["verify"],
                                        d_rediscover=after["rediscover"] - before["rediscover"], d_k=after["k"] - before["k"],
                                        grounded_after=after["grounded_share"]))
            self.pending = (prog, prev_avg, len(self.recent_costs))
    def settle_pending(self):
        if not self.pending: return
        prog, prev_avg, at = self.pending
        if len(self.recent_costs) - at < 30 or prev_avg is None: return
        realized = prev_avg - statistics.mean(self.recent_costs[at:at + 30])
        if realized < 0: self.acc["failed"] += 1
        if self.level == 4 and prog in self.pool:
            v = self.pool[prog]; v[0] += 1; v[1] += (realized - v[1]) / v[0]
        self.pending = None
    def period(self, t, tasks):
        for x in tasks:
            c = float(self.B["cost"][x]); self.acc["tasks"] += 1
            if c <= CAP:
                self.acc["search"] += c; self.acc["solved"] += 1; self.stock.add(x)
                w = word(self.B, x); self.recent_words.append(w)
                for e in w: self.usage[e] = self.usage.get(e, 0) * 0.98 + 1
            else:
                self.acc["search"] += CAP
            self.recent_targets.append(x); self.recent_costs.append(min(c, CAP))
        self.recent_targets = self.recent_targets[-80:]; self.recent_words = self.recent_words[-80:]
        self.acc["maint"] += K["mcoef"] * sum(self.doclen(e) for e in self.closure(self.S) | set(self.S))
        self.settle_pending()
        if self.level >= 2 and t % self.review_every == 0: self.review()
    def snapshot(self, g):
        a = self.acc; total = a["search"] + a["maint"] + a["evalc"] + a["switch"] + a["learn"]
        s = self.stats()
        row = dict(gen=g, net_rate=round(1e5 * a["solved"] / total, 3) if total else 0, solve_frac=round(a["solved"] / max(1, a["tasks"]), 3),
                   search_per_task=round(a["search"] / max(1, a["tasks"]), 1), overhead_share=round((total - a["search"]) / total, 3) if total else 0,
                   adopted=a["adopted"], failed=a["failed"], meta_new=a["meta_new"], stock=len(self.stock), **s)
        self.log.append(row)
        for k_ in a: a[k_] = 0 if isinstance(a[k_], int) else 0.0
        return row
    def new_generation(self, inherit="all", level=None, n_cand=None, sample=None, review_every=None):
        if inherit == "stock":
            self.S = list(ground); self.B = self.bfs_of(self.S); self.docs = {}; self.pool = {rand_prog(self.rng): [0, 0.0] for _ in range(4)}
        elif inherit == "basis":
            self.pool = {rand_prog(self.rng): [0, 0.0] for _ in range(4)}
        if self.drop_old:
            keep = self.closure(self.S) if False else set(self.S)
            self.docs = {e: d for e, d in self.docs.items() if e in keep}
        if level is not None: self.level = level
        if n_cand is not None: self.n_cand = n_cand
        if sample is not None: self.sample = sample
        if review_every is not None: self.review_every = review_every
        self.acc["learn"] += K["lcoef"] * sum(self.doclen(e) for e in self.closure(self.S))
        self.usage = {e: v * 0.5 for e, v in self.usage.items()}

ORIG = dict(n_cand=12, sample=25, review_every=4)
SUCC = dict(n_cand=3, sample=10, review_every=8)

def lineage_run(seed, original=True, inherit="all", succ_level=4, doc_mode="stack", drop_old=False, orig_level=4, keep_original=False, fixed_prog=None):
    world = make_world(1000 + seed, K["glen"] * K["gens"])
    first = ORIG if original else SUCC
    L = Lineage(seed, level=orig_level if original else succ_level, doc_mode=doc_mode, drop_old=drop_old, fixed_prog=fixed_prog, **first)
    for g in range(K["gens"]):
        if g > 0:
            if keep_original and original:
                L.new_generation(inherit="all", **ORIG)
            else:
                L.new_generation(inherit=inherit if (original and g == 1) else "all", level=succ_level, **SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            L.period(t, world[t])
        L.snapshot(g)
    return L

t0 = time.time()
L = lineage_run(0)
print(round(time.time() - t0, 1), "s")
for r in L.log: print(r)


# ---- next cell ----

def run_cond(seed, name):
    if name.startswith("E"):
        lvl = int(name[1]); doc = "reground" if "reground" in name else "stack"
        return lineage_run(seed, original=False, succ_level=lvl, doc_mode=doc)
    spec = dict(
        R1_stock=dict(inherit="stock", succ_level=4),
        R2_basis_L1=dict(inherit="basis", succ_level=1),
        R3_basis_L3=dict(inherit="basis", succ_level=3),
        R4_all_L4=dict(inherit="all", succ_level=4),
        R5_original_kept=dict(inherit="all", succ_level=4, keep_original=True),
        R4_stack_drop=dict(inherit="all", succ_level=4, drop_old=True),
        R4_reground=dict(inherit="all", succ_level=4, doc_mode="reground"),
        R4_reground_drop=dict(inherit="all", succ_level=4, doc_mode="reground", drop_old=True),
        R0_original_L1=dict(inherit="all", succ_level=1, orig_level=1),
    )[name]
    if name == "R3b_bestprog_fixed":
        pass
    return lineage_run(seed, original=True, **spec)

def run_best_fixed(seed):
    world = make_world(1000 + seed, K["glen"] * K["gens"])
    L = Lineage(seed, level=4, **ORIG)
    for g in range(K["gens"]):
        if g == 1:
            L.fixed_prog = max(L.pool, key=lambda p: L.pool[p][1]); L.new_generation(inherit="all", level=3, **SUCC)
        elif g > 1:
            L.new_generation(inherit="all", level=3, **SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            L.period(t, world[t])
        L.snapshot(g)
    return L

names = ["E1", "E2", "E3", "E4", "E4_reground", "R0_original_L1", "R1_stock", "R2_basis_L1", "R3_basis_L3", "R4_all_L4", "R5_original_kept",
         "R4_stack_drop", "R4_reground", "R4_reground_drop"]
SEEDS = range(12)
out = {}
keys = ["net_rate", "solve_frac", "search_per_task", "overhead_share", "adopted", "failed", "meta_new", "k", "grounded_share", "verify", "learn", "rediscover", "stock"]
for nm in names + ["R3b_bestprog_fixed"]:
    t0 = time.time()
    Ls = [run_best_fixed(s) if nm == "R3b_bestprog_fixed" else run_cond(s, nm) for s in SEEDS]
    gens = [{k_: round(statistics.mean(L.log[g][k_] for L in Ls), 3) for k_ in keys} for g in range(K["gens"])]
    tr = [x for L in Ls for x in L.transforms]
    allthree = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0) / max(1, len(tr))
    all_four = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0 and x["d_verify"] < 0) / max(1, len(tr))
    out[nm] = dict(gens=gens, n_transforms=len(tr), share_reduce_search_learn_regen=round(allthree, 3), share_reduce_all_four=round(all_four, 3),
                   share_increase_k=round(sum(1 for x in tr if x["d_k"] > 0) / max(1, len(tr)), 3))
    late = gens[4:]
    print(f"{nm:20} net g0 {gens[0]['net_rate']:6} g1 {gens[1]['net_rate']:6} late {round(statistics.mean(r['net_rate'] for r in late),2):6} | solve {round(statistics.mean(r['solve_frac'] for r in late),3)} search/task {round(statistics.mean(r['search_per_task'] for r in late)):6} overhead {round(statistics.mean(r['overhead_share'] for r in late),3)} k {gens[-1]['k']:5} grounded {gens[-1]['grounded_share']} verify {gens[-1]['verify']:8} learn {gens[-1]['learn']:6} failed/adopted {round(sum(r['failed'] for r in gens),1)}/{round(sum(r['adopted'] for r in gens),1)} meta_new {round(sum(r['meta_new'] for r in gens[1:]),1)} | all3 {out[nm]['share_reduce_search_learn_regen']} all4 {out[nm]['share_reduce_all_four']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(out, open("foundations_results.json", "w"), indent=1)


# ---- next cell ----

import inspect
_src = inspect.getsource(bfs).replace("cost[ok] = (rank[np.where(ok, par, 0)] + 1) * k",
                                      "pp = np.where(par >= 0, par, 0); cost[ok] = (rank[pp[ok]] + 1) * k")
exec(_src)
assert np.isinf(bfs([ground[0]])["cost"]).sum() == N - 2
out = {}
for nm in names + ["R3b_bestprog_fixed"]:
    t0 = time.time()
    Ls = [run_best_fixed(s) if nm == "R3b_bestprog_fixed" else run_cond(s, nm) for s in SEEDS]
    gens = [{k_: round(statistics.mean(L.log[g][k_] for L in Ls), 3) for k_ in keys} for g in range(K["gens"])]
    tr = [x for L in Ls for x in L.transforms]
    allthree = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0) / max(1, len(tr))
    all_four = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0 and x["d_verify"] < 0) / max(1, len(tr))
    out[nm] = dict(gens=gens, per_seed_late=[statistics.mean(L.log[g]["net_rate"] for g in range(4, 8)) for L in Ls],
                   n_transforms=len(tr), share_reduce_search_learn_regen=round(allthree, 3), share_reduce_all_four=round(all_four, 3),
                   share_increase_k=round(sum(1 for x in tr if x["d_k"] > 0) / max(1, len(tr)), 3))
    late = gens[4:]
    print(f"{nm:20} net g0 {gens[0]['net_rate']:6} g1 {gens[1]['net_rate']:6} late {round(statistics.mean(r['net_rate'] for r in late),2):6} | solve {round(statistics.mean(r['solve_frac'] for r in late),3)} search/task {round(statistics.mean(r['search_per_task'] for r in late)):6} overhead {round(statistics.mean(r['overhead_share'] for r in late),3)} k {gens[-1]['k']:5} grounded {gens[-1]['grounded_share']} verify {gens[-1]['verify']:8} learn {gens[-1]['learn']:6} failed/adopted {round(sum(r['failed'] for r in gens),1)}/{round(sum(r['adopted'] for r in gens),1)} meta_new {round(sum(r['meta_new'] for r in gens[1:]),1)} | all3 {out[nm]['share_reduce_search_learn_regen']} all4 {out[nm]['share_reduce_all_four']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(out, open("foundations_results.json", "w"), indent=1)


# ---- next cell ----

def jacc(a, b):
    a, b = set(a) - GSET, set(b) - GSET
    return len(a & b) / len(a | b) if a | b else 1.0

def exchange_run(seed, mode, every=20):
    world = make_world(1000 + seed, K["glen"] * K["gens"])
    A = Lineage(seed * 7 + 1, level=4, **SUCC); Bl = Lineage(seed * 7 + 2, level=4, **SUCC)
    foreign = {id(A): set(), id(Bl): set()}
    J, cov_a, cov_b, cov_u, xver, fshare = [], [], [], [], [], []
    for g in range(K["gens"]):
        if g > 0:
            A.new_generation(inherit="all", level=4, **SUCC); Bl.new_generation(inherit="all", level=4, **SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            A.period(t, world[t]); Bl.period(t, world[t])
            if mode != "none" and t % every == every - 1:
                for X, Y in ((A, Bl), (Bl, A)):
                    if mode == "element":
                        cand = [e for e in sorted(Y.S, key=lambda e: -Y.usage.get(e, 0)) if e not in GSET and e not in X.S][:1]
                        if cand:
                            e = cand[0]; sample = X.recent_targets[-X.sample:]
                            cur = X.sample_cost(X.S, sample); new = X.sample_cost(X.S + [e], sample); X.acc["evalc"] += cur + new
                            if new < cur:
                                X.acc["switch"] += X.document([e], X.B)          # translated into X's own basis
                                X.S = X.S + [e]; X.B = X.bfs_of(X.S)
                    elif mode == "basis":
                        sample = X.recent_targets[-X.sample:]
                        cur = X.sample_cost(X.S, sample); new = X.sample_cost(Y.S, sample); X.acc["evalc"] += cur + new
                        if new < cur:
                            for e in Y.S:
                                if e not in GSET and e not in X.docs and e in Y.docs:
                                    X.docs[e] = Y.docs[e]; foreign[id(X)].add(e)       # adopted with the partner's documentation
                            X.S = list(Y.S); X.B = X.bfs_of(X.S)
            if t % 10 == 9:
                J.append(jacc(A.S, Bl.S))
                win = [x for row in world[max(0, t - 9):t + 1] for x in row]
                ca = [A.B["cost"][x] <= 2000 for x in win]; cb = [Bl.B["cost"][x] <= 2000 for x in win]
                cov_a.append(statistics.mean(ca)); cov_b.append(statistics.mean(cb)); cov_u.append(statistics.mean(a or b for a, b in zip(ca, cb)))
                ng = [e for e in A.S if e not in GSET]
                xver.append(statistics.mean(Bl.B["cost"][e] <= 5000 for e in ng) if ng else 1.0)
                fshare.append(len([e for e in A.S if e in foreign[id(A)]]) / max(1, len(ng)))
        A.snapshot(g); Bl.snapshot(g)
    late = lambda L: statistics.mean(r["net_rate"] for r in L.log[4:])
    return dict(net=(late(A) + late(Bl)) / 2, jaccard_late=statistics.mean(J[-8:]), cov_single=statistics.mean(cov_a[-8:] + cov_b[-8:]),
                cov_union=statistics.mean(cov_u[-8:]), cross_verify=statistics.mean(xver[-8:]), foreign_share=statistics.mean(fshare[-8:]),
                grounded=(A.log[-1]["grounded_share"] + Bl.log[-1]["grounded_share"]) / 2, verify=(A.log[-1]["verify"] + Bl.log[-1]["verify"]) / 2)

exch = {}
for mode in ("none", "element", "basis"):
    rs = [exchange_run(s, mode) for s in range(12)]
    exch[mode] = {k_: round(statistics.mean(r[k_] for r in rs), 3) for k_ in rs[0]}
    print(mode, exch[mode], flush=True)
json.dump(exch, open("foundations_exchange.json", "w"), indent=1)


# ---- next cell ----

def dist_at(seed, t, samples=40000):
    rng = random.Random(1000 + seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    # replay the motif births exactly as make_world does (same rng draws) up to period t
    for tt in range(t + 1):
        if tt and tt % K["motif_every"] == 0: motifs.append((tt, rng.choice(deep)))
        if tt < t:
            live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
            for _ in range(K["tasks"]):
                if rng.random() < K["noise"]: rng.randrange(N); continue
                for _ in range(rng.choice((1, 2, 3))): rng.choices(live, w)
    live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
    r2 = random.Random(seed * 13 + t)
    cnt = np.zeros(N)
    for _ in range(samples):
        if r2.random() < K["noise"]:
            cnt[r2.randrange(N)] += 1; continue
        x = ident
        for _ in range(r2.choice((1, 2, 3))): x = int(mult[x, r2.choices(live, w)[0][1]])
        cnt[x] += 1
    p = cnt / cnt.sum()
    # the uniform noise component is known exactly: add its mass analytically to smooth the estimate
    p = 0.9 * (cnt - 0) / cnt.sum() + 0.0
    ps = np.sort(p)[::-1]
    guesses = float((ps * np.arange(1, N + 1)).sum())
    H = float(-(p[p > 0] * np.log2(p[p > 0])).sum())
    return guesses, H

# check the replay reproduces make_world's tasks
wtest = make_world(1000, 50)
gb = {}
for g in range(K["gens"]):
    vals = [dist_at(s, g * K["glen"] + K["glen"] // 2, 20000) for s in range(4)]
    gb[g] = dict(min_expected_guesses=round(statistics.mean(v[0] for v in vals), 1), entropy_bits=round(statistics.mean(v[1] for v in vals), 2),
                 massey_bound=round(statistics.mean(2 ** (v[1] - 2) + 1 for v in vals), 1))
    print(g, gb[g], flush=True)
json.dump(gb, open("foundations_guessing_bound.json", "w"), indent=1)


# ---- next cell ----

def dist_at(seed, t, samples=20000):
    rng = random.Random(1000 + seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    for tt in range(t + 1):
        if tt and tt % K["motif_every"] == 0: motifs.append((tt, rng.choice(deep)))
        if tt < t:
            live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
            for _ in range(K["tasks"]):
                if rng.random() < K["noise"]:
                    rng.randrange(N); continue
                for _ in range(rng.choice((1, 2, 3))):
                    rng.choices(live, w)[0]
    live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
    r2 = random.Random(seed * 13 + t)
    cnt = np.zeros(N)
    for _ in range(samples):
        if r2.random() < K["noise"]:
            continue
        x = ident
        for _ in range(r2.choice((1, 2, 3))): x = int(mult[x, r2.choices(live, w)[0][1]])
        cnt[x] += 1
    p = (1 - K["noise"]) * cnt / cnt.sum() + K["noise"] / N          # structured part estimated, uniform noise exact
    ps = np.sort(p)[::-1]
    return float((ps * np.arange(1, N + 1)).sum()), float(-(p * np.log2(p)).sum()), live
# verify the replay matches make_world's motif sequence
w_ = make_world(1000, 41); _, _, live = dist_at(0, 40, 10)
gb = {}
for g in range(K["gens"]):
    vals = [dist_at(s, g * K["glen"] + K["glen"] // 2) for s in range(4)]
    gb[g] = dict(min_expected_guesses=round(statistics.mean(v[0] for v in vals), 1), entropy_bits=round(statistics.mean(v[1] for v in vals), 2),
                 noise_floor_guesses=round(K["noise"] * (N + 1) / 2, 1))
    print(g, gb[g], flush=True)
json.dump(gb, open("foundations_guessing_bound.json", "w"), indent=1)


# ---- next cell ----

def _expanded(self, e, memo=None, onstack=None):
    memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
    if e in GSET: return 1
    if e in memo: return memo[e]
    d = self.docs.get(e)
    if d is None: memo[e] = math.inf; return math.inf
    if d[0] == "g": memo[e] = d[1]; return d[1]
    if e in onstack: return math.inf
    onstack.add(e)
    v = 0
    for x in d[1]:
        v += self.expanded(x, memo, onstack)
        if v == math.inf: break
    onstack.discard(e); memo[e] = v
    return v
def _stats(self):
    nong = [e for e in self.S if e not in GSET]; memo = {}
    exp = [self.expanded(e, memo) for e in nong]
    grounded = sum(1 for x in exp if x < math.inf)
    return dict(k=len(self.S), nonground=len(nong), grounded_share=round(grounded / len(nong), 3) if nong else 1.0,
                verify=round(sum(x for x in exp if x < math.inf), 1), learn=sum(self.doclen(e) for e in self.closure(self.S)),
                rediscover=float(sum(ground_cost[e] for e in nong)))
Lineage.expanded = _expanded; Lineage.stats = _stats

# sanity: same seeds reproduce earlier E4 numbers
chk = statistics.mean(statistics.mean(lineage_run(s, original=False, succ_level=4).log[g]["net_rate"] for g in range(4, 8)) for s in range(12))
print("E4 late net rate recomputed", round(chk, 2), flush=True)

for nm in ["R5_original_kept", "R4_stack_drop", "R4_reground", "R4_reground_drop", "R3b_bestprog_fixed"]:
    t0 = time.time()
    Ls = [run_best_fixed(s) if nm == "R3b_bestprog_fixed" else run_cond(s, nm) for s in SEEDS]
    gens = [{k_: round(statistics.mean(L.log[g][k_] for L in Ls), 3) for k_ in keys} for g in range(K["gens"])]
    tr = [x for L in Ls for x in L.transforms]
    allthree = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0) / max(1, len(tr))
    all_four = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0 and x["d_verify"] < 0) / max(1, len(tr))
    out[nm] = dict(gens=gens, per_seed_late=[statistics.mean(L.log[g]["net_rate"] for g in range(4, 8)) for L in Ls],
                   n_transforms=len(tr), share_reduce_search_learn_regen=round(allthree, 3), share_reduce_all_four=round(all_four, 3),
                   share_increase_k=round(sum(1 for x in tr if x["d_k"] > 0) / max(1, len(tr)), 3))
    late = gens[4:]
    print(f"{nm:20} net g0 {gens[0]['net_rate']:6} g1 {gens[1]['net_rate']:6} late {round(statistics.mean(r['net_rate'] for r in late),2):6} | solve {round(statistics.mean(r['solve_frac'] for r in late),3)} search/task {round(statistics.mean(r['search_per_task'] for r in late)):6} overhead {round(statistics.mean(r['overhead_share'] for r in late),3)} k {gens[-1]['k']:5} grounded {gens[-1]['grounded_share']} verify {gens[-1]['verify']:8} learn {gens[-1]['learn']:6} failed/adopted {round(sum(r['failed'] for r in gens),1)}/{round(sum(r['adopted'] for r in gens),1)} meta_new {round(sum(r['meta_new'] for r in gens[1:]),1)} | all3 {out[nm]['share_reduce_search_learn_regen']} all4 {out[nm]['share_reduce_all_four']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(out, open("foundations_results.json", "w"), indent=1)


# ---- next cell ----

import inspect
_ex = inspect.getsource(exchange_run)
_ex = _ex.replace("cov_a.append(statistics.mean(ca)); cov_b.append(statistics.mean(cb)); cov_u.append(statistics.mean(a or b for a, b in zip(ca, cb)))",
                  "cov_a.append(float(np.mean(ca))); cov_b.append(float(np.mean(cb))); cov_u.append(float(np.mean([bool(a or b) for a, b in zip(ca, cb)])))")
_ex = _ex.replace("xver.append(statistics.mean(Bl.B[\"cost\"][e] <= 5000 for e in ng) if ng else 1.0)",
                  "xver.append(float(np.mean([Bl.B[\"cost\"][e] <= 5000 for e in ng])) if ng else 1.0)")
exec(_ex)
exch = {}
for mode in ("none", "element", "basis"):
    rs = [exchange_run(s, mode) for s in range(12)]
    exch[mode] = {k_: round(float(statistics.mean(r[k_] for r in rs)), 3) for k_ in rs[0]}
    print(mode, exch[mode], flush=True)
json.dump(exch, open("foundations_exchange.json", "w"), indent=1)

def dist_at(seed, t, samples=20000):
    rng = random.Random(1000 + seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    for tt in range(t + 1):
        if tt and tt % K["motif_every"] == 0: motifs.append((tt, rng.choice(deep)))
        if tt < t:
            live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
            for _ in range(K["tasks"]):
                if rng.random() < K["noise"]:
                    rng.randrange(N); continue
                for _ in range(rng.choice((1, 2, 3))):
                    rng.choices(live, w)[0]
    live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
    r2 = random.Random(seed * 13 + t)
    cnt = np.zeros(N)
    for _ in range(samples):
        if r2.random() < K["noise"]: continue
        x = ident
        for _ in range(r2.choice((1, 2, 3))): x = int(mult[x, r2.choices(live, w)[0][1]])
        cnt[x] += 1
    p = (1 - K["noise"]) * cnt / cnt.sum() + K["noise"] / N
    ps = np.sort(p)[::-1]
    return float((ps * np.arange(1, N + 1)).sum()), float(-(p * np.log2(p)).sum())
# check the replay: the first tasks of make_world should be highly probable under dist_at's distribution
gb = {}
for g in range(K["gens"]):
    vals = [dist_at(s, g * K["glen"] + K["glen"] // 2) for s in range(4)]
    gb[g] = dict(min_expected_guesses=round(statistics.mean(v[0] for v in vals), 1), entropy_bits=round(statistics.mean(v[1] for v in vals), 2),
                 massey_lower=round(statistics.mean(2 ** (v[1] - 2) + 1 for v in vals), 1))
    print(g, gb[g], flush=True)
json.dump(gb, open("foundations_guessing_bound.json", "w"), indent=1)


# ---- next cell ----

def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m = statistics.mean(d); s = statistics.stdev(d) / math.sqrt(len(d))
    return round(m, 2), round(m - 2.2 * s, 2), round(m + 2.2 * s, 2), sum(1 for x in d if x > 0)
# 8-generation comparisons (late = gens 4-7), per-seed paired, 12 seeds; interval = mean +/- 2.2 SE (t, 11 df)
base = out["E4"]["per_seed_late"]
for nm in ["R1_stock", "R2_basis_L1", "R3_basis_L3", "R3b_bestprog_fixed", "R4_all_L4", "R5_original_kept", "R4_stack_drop", "R4_reground", "E2", "E1"]:
    print(f"{nm:20} minus E4 late net rate: mean, 95% interval, seeds better", paired(out[nm]["per_seed_late"], base))
K["gens"] = 16
long = {}
for nm, fn in [("E4", lambda s: lineage_run(s, original=False, succ_level=4)), ("E2", lambda s: lineage_run(s, original=False, succ_level=2)),
               ("R2_basis_L1", lambda s: run_cond(s, "R2_basis_L1")), ("R3b_bestprog_fixed", run_best_fixed), ("R4_all_L4", lambda s: run_cond(s, "R4_all_L4"))]:
    Ls = [fn(s) for s in SEEDS]
    traj = [round(statistics.mean(L.log[g]["net_rate"] for L in Ls), 2) for g in range(16)]
    long[nm] = dict(traj=traj, last4=[statistics.mean(L.log[g]["net_rate"] for g in range(12, 16)) for L in Ls],
                    verify_last=round(statistics.mean(L.log[-1]["verify"] for L in Ls), 1), k_last=round(statistics.mean(L.log[-1]["k"] for L in Ls), 1),
                    search_last=round(statistics.mean(L.log[-1]["search_per_task"] for L in Ls), 1))
    print(nm, traj, "verify", long[nm]["verify_last"], "k", long[nm]["k_last"], flush=True)
for nm in long:
    if nm != "E4": print(f"{nm:20} minus E4, generations 12-15", paired(long[nm]["last4"], long["E4"]["last4"]))
K["gens"] = 8
json.dump(long, open("foundations_long.json", "w"), indent=1)


# ---- next cell ----

parts = ["import numpy as np, itertools, random, statistics, json, math\n# Group S7, ground basis = adjacent transpositions; see notebook cells for table construction\n",
         _src, inspect.getsource(word), "GSET = set(ground)\nCAP = 15000.0\nK = " + repr(K) + "\n",
         inspect.getsource(make_world), "PROGRAM_OPS = " + repr(PROGRAM_OPS) + "\n", inspect.getsource(rand_prog), inspect.getsource(mutate),
         inspect.getsource(Lineage), inspect.getsource(_expanded), inspect.getsource(_stats), "Lineage.expanded = _expanded; Lineage.stats = _stats\n",
         "ORIG = " + repr(ORIG) + "\nSUCC = " + repr(SUCC) + "\n", inspect.getsource(lineage_run), inspect.getsource(run_cond), inspect.getsource(run_best_fixed),
         inspect.getsource(jacc), _ex, inspect.getsource(dist_at)]
open("foundations_model.py", "w").write("\n\n".join(parts))
print(sum(len(p) for p in parts))


# ---- next cell ----

import json as _j, os
nb = _j.load(open("notebook.ipynb"))
cells = ["".join(c["source"]) if isinstance(c["source"], list) else c["source"] for c in nb["cells"] if c.get("cell_type") == "code"]
start = max(i for i, s in enumerate(cells) if "itertools.permutations(range(n))" in s)
keep = [s for s in cells[start:] if "foundations_model.py" not in s and "notebook.ipynb" not in s]
open("foundations_model.py", "w").write("# Four-level foundational transformation model: the cells of this analysis, in the order they ran\n\n" + "\n\n# ---- next cell ----\n\n".join(keep))
print(len(keep), "cells,", sum(map(len, keep)), "characters")


# ---- next cell ----

import copy
GW = {e: word(G0, e) for e in range(N)}                      # a ground derivation of every element (shortest)

def prod(w):
    x = ident
    for s in w: x = int(mult[x, s])
    return x
assert all(prod(GW[e]) == e for e in range(0, N, 97))

class Lineage2(Lineage):
    def __init__(self, seed, inherit_mode="full", eps=0.0, audit=False, **kw):
        doc_mode = "reground" if inherit_mode == "reground" else "stack"
        super().__init__(seed, level=4, doc_mode=doc_mode, **kw)
        self.inherit_mode, self.eps, self.audit = inherit_mode, eps, audit
        self.audits = dict(cost=0.0, found=0, repaired=0)
    def document(self, new_elems, old_B):
        cost = 0.0
        for e in new_elems:
            if e in GSET or e in self.docs: continue
            w = word(old_B, e) if self.doc_mode == "stack" and old_B["dist"][e] > 0 else None
            if w:
                self.docs[e] = ("s", list(w)); cost += K["wdoc"] * len(w)
            else:
                self.docs[e] = ("g", list(GW[e])); cost += float(ground_cost[e])
        return cost
    def expanded(self, e, memo=None, onstack=None):
        memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
        if e in GSET: return 1
        if e in memo: return memo[e]
        d = self.docs.get(e)
        if d is None: memo[e] = math.inf; return math.inf
        if d[0] == "g": memo[e] = len(d[1]); return memo[e]
        if e in onstack: return math.inf
        onstack.add(e); v = 0
        for x in d[1]:
            v += self.expanded(x, memo, onstack)
            if v == math.inf: break
        onstack.discard(e); memo[e] = v; return v
    def valid(self, e, memo=None, onstack=None):
        """a derivation chain exists AND, checked step by step, really produces e"""
        memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
        if e in GSET: return True
        if e in memo: return memo[e]
        d = self.docs.get(e)
        if d is None or e in onstack: memo[e] = False; return False
        onstack.add(e)
        ok = (all(s in GSET for s in d[1]) if d[0] == "g" else all(self.valid(x, memo, onstack) for x in d[1])) and prod(d[1]) == e
        onstack.discard(e); memo[e] = ok; return ok
    def doclen(self, e):
        if e in GSET: return 1
        d = self.docs.get(e)
        return 0 if d is None else len(d[1])
    def stats(self):
        nong = [e for e in self.S if e not in GSET]; memo = {}; vm = {}
        exp = [self.expanded(e, memo) for e in nong]
        val = [self.valid(e, vm) for e in nong]
        return dict(k=len(self.S), nonground=len(nong),
                    grounded_share=round(sum(1 for x in exp if x < math.inf) / len(nong), 3) if nong else 1.0,
                    valid_share=round(sum(val) / len(nong), 3) if nong else 1.0,
                    verify=round(sum(x for x in exp if x < math.inf), 1), learn=sum(self.doclen(e) for e in self.closure(self.S)),
                    rediscover=float(sum(ground_cost[e] for e in nong)))
    def new_generation(self, **kw):
        # what crosses the generational boundary
        if self.inherit_mode == "distill":
            self.docs = {}                                             # artifacts only: the basis works, nothing says why
        elif self.inherit_mode in ("compress", "reground"):
            self.docs = {e: d for e, d in self.docs.items() if e in set(self.S)}   # only the current layer's documents
        # copying errors: each symbol of each inherited document may be miscopied
        if self.eps > 0:
            pool = list(GSET | set(self.S))
            for e, (kind, w) in list(self.docs.items()):
                w2 = [(self.rng.choice(pool) if self.rng.random() < self.eps else s) for s in w]
                self.docs[e] = (kind, w2)
        if self.audit:
            vm = {}
            for e in [x for x in self.S if x not in GSET]:
                c = self.expanded(e) if self.expanded(e) < math.inf else 0
                self.audits["cost"] += c; self.acc["learn"] += c
                if not self.valid(e, vm):
                    self.audits["found"] += 1
                    self.docs[e] = ("g", list(GW[e])); self.acc["switch"] += float(ground_cost[e]); self.audits["repaired"] += 1
                    vm = {}
        super().new_generation(inherit="all", level=4, **kw)

REBUILD_PER_SYMBOL = 5.0
def recover(L, world, t0, W, loss):
    cache = L.cache; L.cache = {}
    X = copy.deepcopy(L); L.cache = cache; X.cache = {}
    for k_ in X.acc: X.acc[k_] = 0 if isinstance(X.acc[k_], int) else 0.0
    old = [e for e in X.S if e not in GSET]
    if loss != "none":
        X.S = list(ground)
        keep_docs = loss in ("artifacts", "artifacts+method")
        keep_method = loss in ("artifacts", "artifacts+docs")
        if keep_docs:
            vm = {}
            for e in old:                                              # rebuild from documents, step by step, checking each
                if X.valid(e, vm):
                    X.S.append(e); X.acc["switch"] += REBUILD_PER_SYMBOL * X.expanded(e)
        else:
            X.docs = {}
        if not keep_method:
            X.pool = {rand_prog(X.rng): [0, 0.0] for _ in range(4)}
        X.B = X.bfs_of(X.S)
    rebuilt = len(X.S) - len(ground) if loss != "none" else len(old)
    for t in range(t0, t0 + W): X.period(t, world[t])
    a = X.acc; total = a["search"] + a["maint"] + a["evalc"] + a["switch"] + a["learn"]
    return 1e5 * a["solved"] / total, rebuilt, len(old)

LOSSES = ["none", "artifacts", "artifacts+method", "artifacts+docs", "everything"]
# artifacts: tools lost, documents and method survive; artifacts+method: only documents survive;
# artifacts+docs: only the method survives; everything: back to ground with a fresh method
def regen_run(seed, inherit_mode="full", eps=0.0, audit=False, W=20, gens=8):
    world = make_world(1000 + seed, K["glen"] * gens + W)
    L = Lineage2(seed, inherit_mode=inherit_mode, eps=eps, audit=audit, **SUCC)
    rows = []
    for g in range(gens):
        if g > 0: L.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]): L.period(t, world[t])
        row = L.snapshot(g)
        t0 = (g + 1) * K["glen"]
        for loss in LOSSES:
            r, rb, ol = recover(L, world, t0, W, loss)
            row["rec_" + loss] = round(r, 3)
            if loss == "artifacts": row["rebuilt_share"] = round(rb / ol, 3) if ol else 1.0
        rows.append(row)
    return rows, L

t0 = time.time()
rows, L = regen_run(0)
print(round(time.time() - t0, 1), "s")
for r in rows: print({k_: r[k_] for k_ in ("gen", "net_rate", "k", "valid_share", "verify", "rebuilt_share", "rec_none", "rec_artifacts", "rec_artifacts+method", "rec_artifacts+docs", "rec_everything")})


# ---- next cell ----

src = open("foundations_model.py").read().split("# ---- next cell ----")
base = src[0] + "\n" + src[1].split("t0 = time.time()\nL = lineage_run(0)")[0]
fix = '''
_bsrc = inspect.getsource(bfs) if False else None
'''
open("regen_base.py", "w").write(base)
exec(base)
# apply the two later fixes (search cost on incomplete bases; memoised expansion)
import inspect, math
def bfs(S):
    S = np.asarray(S, dtype=np.int64); k = len(S)
    dist = np.full(N, -1, np.int32); rank = np.full(N, -1, np.int32); par = np.full(N, -1, np.int32); gu = np.full(N, -1, np.int32)
    dist[ident] = 0; rank[ident] = 0
    frontier = np.array([ident]); r = 1; d = 0
    while frontier.size:
        nb = mult[frontier[:, None], S[None, :]].astype(np.int64).ravel()
        src_ = np.repeat(frontier, k); gen = np.tile(np.arange(k), frontier.size)
        m = dist[nb] == -1
        nb, src_, gen = nb[m], src_[m], gen[m]
        if nb.size == 0: break
        _, idx = np.unique(nb, return_index=True); idx = np.sort(idx)
        new = nb[idx]; d += 1
        dist[new] = d; par[new] = src_[idx]; gu[new] = gen[idx]; rank[new] = r + np.arange(new.size); r += new.size
        frontier = new
    cost = np.full(N, np.inf); ok = dist >= 0
    pp = np.where(par >= 0, par, 0); cost[ok] = (rank[pp[ok]] + 1) * k
    cost[ident] = 0
    return dict(S=list(map(int, S)), dist=dist, cost=cost, par=par, gu=gu, k=k)
assert np.isinf(bfs([ground[0]])["cost"]).sum() == N - 2
ORIG = dict(n_cand=12, sample=25, review_every=4); SUCC = dict(n_cand=3, sample=10, review_every=8)
chk = statistics.mean(statistics.mean(lineage_run(s, original=False, succ_level=4).log[g]["net_rate"] for g in range(4, 8)) for s in range(12)) if "lineage_run" in dir() else None
print("E4 late net rate (expected 14.95):", round(chk, 2) if chk else chk)


# ---- next cell ----

import copy
GW = {e: word(G0, e) for e in range(N)}
def prod(w):
    x = ident
    for s in w: x = int(mult[x, s])
    return x
assert all(prod(GW[e]) == e for e in range(0, N, 97))

class Lineage2(Lineage):
    def __init__(self, seed, inherit_mode="full", eps=0.0, audit=False, **kw):
        doc_mode = "reground" if inherit_mode == "reground" else "stack"
        super().__init__(seed, level=4, doc_mode=doc_mode, **kw)
        self.inherit_mode, self.eps, self.audit = inherit_mode, eps, audit
        self.audits = dict(cost=0.0, found=0, repaired=0)
    def document(self, new_elems, old_B):
        cost = 0.0
        for e in new_elems:
            if e in GSET or e in self.docs: continue
            w = word(old_B, e) if self.doc_mode == "stack" and old_B["dist"][e] > 0 else None
            if w:
                self.docs[e] = ("s", list(w)); cost += K["wdoc"] * len(w)
            else:
                self.docs[e] = ("g", list(GW[e])); cost += float(ground_cost[e])
        return cost
    def expanded(self, e, memo=None, onstack=None):
        memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
        if e in GSET: return 1
        if e in memo: return memo[e]
        d = self.docs.get(e)
        if d is None: memo[e] = math.inf; return math.inf
        if d[0] == "g": memo[e] = len(d[1]); return memo[e]
        if e in onstack: return math.inf
        onstack.add(e); v = 0
        for x in d[1]:
            v += self.expanded(x, memo, onstack)
            if v == math.inf: break
        onstack.discard(e); memo[e] = v; return v
    def valid(self, e, memo=None, onstack=None):
        memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
        if e in GSET: return True
        if e in memo: return memo[e]
        d = self.docs.get(e)
        if d is None or e in onstack: memo[e] = False; return False
        onstack.add(e)
        ok = (all(s in GSET for s in d[1]) if d[0] == "g" else all(self.valid(x, memo, onstack) for x in d[1])) and prod(d[1]) == e
        onstack.discard(e); memo[e] = ok; return ok
    def doclen(self, e):
        if e in GSET: return 1
        d = self.docs.get(e)
        return 0 if d is None else len(d[1])
    def stats(self):
        nong = [e for e in self.S if e not in GSET]; memo = {}; vm = {}
        exp = [self.expanded(e, memo) for e in nong]
        val = [self.valid(e, vm) for e in nong]
        return dict(k=len(self.S), nonground=len(nong),
                    grounded_share=round(sum(1 for x in exp if x < math.inf) / len(nong), 3) if nong else 1.0,
                    valid_share=round(sum(val) / len(nong), 3) if nong else 1.0,
                    verify=round(sum(x for x in exp if x < math.inf), 1), learn=sum(self.doclen(e) for e in self.closure(self.S)),
                    rediscover=float(sum(ground_cost[e] for e in nong)))
    def new_generation(self, **kw):
        if self.inherit_mode == "distill":
            self.docs = {}
        elif self.inherit_mode in ("compress", "reground"):
            self.docs = {e: d for e, d in self.docs.items() if e in set(self.S)}
        if self.eps > 0:
            pool = list(GSET | set(self.S))
            for e, (kind, w) in list(self.docs.items()):
                self.docs[e] = (kind, [(self.rng.choice(pool) if self.rng.random() < self.eps else s) for s in w])
        if self.audit:
            memo = {}
            for e in [x for x in self.S if x not in GSET]:
                ex = self.expanded(e, memo)
                c = ex if ex < math.inf else 0
                self.audits["cost"] += c; self.acc["learn"] += c
                if not self.valid(e):
                    self.audits["found"] += 1
                    self.docs[e] = ("g", list(GW[e])); self.acc["switch"] += float(ground_cost[e]); self.audits["repaired"] += 1
                    memo = {}
        super().new_generation(inherit="all", level=4, **kw)

REBUILD_PER_SYMBOL = 5.0
def recover(L, world, t0, W, loss):
    cache = L.cache; L.cache = {}
    X = copy.deepcopy(L); L.cache = cache; X.cache = {}
    for k_ in X.acc: X.acc[k_] = 0 if isinstance(X.acc[k_], int) else 0.0
    old = [e for e in X.S if e not in GSET]
    rebuilt = len(old)
    if loss != "none":
        X.S = list(ground)
        keep_docs = loss in ("artifacts", "artifacts+method")
        keep_method = loss in ("artifacts", "artifacts+docs")
        if keep_docs:
            vm = {}
            for e in old:
                if X.valid(e, vm):
                    X.S.append(e); X.acc["switch"] += REBUILD_PER_SYMBOL * X.expanded(e)
        else:
            X.docs = {}
        if not keep_method:
            X.pool = {rand_prog(X.rng): [0, 0.0] for _ in range(4)}
        X.usage = {}
        X.B = X.bfs_of(X.S)
        rebuilt = len(X.S) - len(ground)
    for t in range(t0, t0 + W): X.period(t, world[t])
    a = X.acc; total = a["search"] + a["maint"] + a["evalc"] + a["switch"] + a["learn"]
    return 1e5 * a["solved"] / total, rebuilt, len(old)

LOSSES = ["none", "artifacts", "artifacts+method", "artifacts+docs", "everything"]
def regen_run(seed, inherit_mode="full", eps=0.0, audit=False, W=20, gens=8):
    world = make_world(1000 + seed, K["glen"] * gens + W)
    L = Lineage2(seed, inherit_mode=inherit_mode, eps=eps, audit=audit, **SUCC)
    rows = []
    for g in range(gens):
        if g > 0: L.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]): L.period(t, world[t])
        row = L.snapshot(g)
        t0 = (g + 1) * K["glen"]
        for loss in LOSSES:
            r, rb, ol = recover(L, world, t0, W, loss)
            row["rec_" + loss] = round(r, 3)
            if loss == "artifacts": row["rebuilt_share"] = round(rb / ol, 3) if ol else 1.0
        row["audit_cost"] = L.audits["cost"]; row["audit_found"] = L.audits["found"]
        rows.append(row)
    return rows, L

t0 = time.time()
rows, L = regen_run(0)
print(round(time.time() - t0, 1), "s")
for r in rows: print({k_: r[k_] for k_ in ("gen", "net_rate", "k", "valid_share", "verify", "rebuilt_share", "rec_none", "rec_artifacts", "rec_artifacts+method", "rec_artifacts+docs", "rec_everything")})


# ---- next cell ----

GENS = 12
conds = []
for mode in ("full", "compress", "distill", "reground"):
    conds.append((mode, 0.0, False))
    conds.append((mode, 0.03, False))
    if mode != "distill": conds.append((mode, 0.03, True))
res = {}
fields = ["net_rate", "k", "valid_share", "grounded_share", "verify", "rebuilt_share", "rec_none", "rec_artifacts", "rec_artifacts+method", "rec_artifacts+docs", "rec_everything", "audit_cost", "overhead_share"]
for mode, eps, audit in conds:
    t0 = time.time()
    runs = [regen_run(s, inherit_mode=mode, eps=eps, audit=audit, gens=GENS)[0] for s in range(12)]
    gens = [{f: round(statistics.mean(r[g][f] for r in runs), 3) for f in fields} for g in range(GENS)]
    name = f"{mode} eps{eps}{' audit' if audit else ''}"
    res[name] = dict(gens=gens, per_seed=[[{f: r[g][f] for f in fields} for g in range(GENS)] for r in runs])
    def late(f): return round(statistics.mean(gens[g][f] for g in range(8, 12)), 2)
    print(f"{name:22} capability {late('net_rate'):6} | after losing artifacts {late('rec_artifacts'):6} artifacts+method {late('rec_artifacts+method'):6} artifacts+docs {late('rec_artifacts+docs'):6} everything {late('rec_everything'):6} | rebuilt {late('rebuilt_share'):5} valid {late('valid_share'):5} verify {late('verify'):9} k {late('k'):5} audit {gens[-1]['audit_cost']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(res, open("regen_intel_results.json", "w"), indent=1)


# ---- next cell ----

def certificates(L):
    """expand every basis element's documentation into a ground word, if the chain is intact"""
    out = {}
    def expand(e, depth=0):
        if e in GSET: return [e]
        d = L.docs.get(e)
        if d is None or depth > 60: return None
        if d[0] == "g": return list(d[1])
        w = []
        for x in d[1]:
            sub = expand(x, depth + 1)
            if sub is None: return None
            w += sub
            if len(w) > 200000: return None
        return w
    for e in L.S:
        if e in GSET: continue
        w = expand(e)
        if w is not None and prod(w) == e: out[e] = w
    return out
# a different ground: star transpositions (0 i)
star = []
for i in range(1, n):
    p = np.arange(n); p[0], p[i] = p[i], p[0]; star.append(int(lut[code(p[None, :])][0]))
SB = bfs(star)
trans = {g: word(SB, g) for g in ground}                       # each old primitive as a word in the new ground
cert_res = {}
for mode in ("full", "reground"):
    agg = dict(n=0, new_ground_valid=0, len_factor=[], reversed_valid=0, involutions=0, minimal=0, reversed_detected=0)
    for s in range(6):
        _, Lf = regen_run(s, inherit_mode=mode, eps=0.0, gens=8)
        C = certificates(Lf)
        for e, w in C.items():
            agg["n"] += 1
            w2 = [x for g in w for x in trans[g]]
            agg["new_ground_valid"] += prod(w2) == e; agg["len_factor"].append(len(w2) / len(w))
            rv = prod(list(reversed(w)))                        # the same word read under the opposite composition convention
            agg["reversed_valid"] += rv == e; agg["involutions"] += int(mult[e, e]) == ident
            agg["reversed_detected"] += rv != e                  # a checker told the claimed element notices the mismatch
            agg["minimal"] += len(w) == ground_dist[e]
    nn = max(1, agg["n"])
    cert_res[mode] = dict(certificates=agg["n"], valid_after_new_ground=round(agg["new_ground_valid"] / nn, 3),
                          mean_length_factor=round(statistics.mean(agg["len_factor"]), 2) if agg["len_factor"] else None,
                          valid_under_reversed_convention=round(agg["reversed_valid"] / nn, 3), involution_share=round(agg["involutions"] / nn, 3),
                          mismatch_detected_if_claim_stated=round(agg["reversed_detected"] / nn, 3), minimal_share=round(agg["minimal"] / nn, 3))
    print(mode, cert_res[mode], flush=True)
json.dump(cert_res, open("regen_intel_certificates.json", "w"), indent=1)


# ---- next cell ----

thr = {}
for mode in ("full", "reground"):
    for eps in (0.002, 0.005, 0.01, 0.02):
        rows_ = []
        for s in range(6):
            rr_, Lf = regen_run(s, inherit_mode=mode, eps=eps, gens=8, W=1)
            vm = {}; memo = {}
            for e in [x for x in Lf.S if x not in GSET]:
                # chain size: number of document symbols read when checking e all the way down
                def symbols(x, seen=None):
                    seen = seen or set()
                    if x in GSET: return 0
                    d = Lf.docs.get(x)
                    if d is None or x in seen: return 0
                    seen = seen | {x}
                    return len(d[1]) + (0 if d[0] == "g" else sum(symbols(y, seen) for y in set(d[1])))
                rows_.append((symbols(e), Lf.valid(e, vm)))
        bins = {}
        for sym, ok in rows_:
            b = 0 if sym <= 20 else 1 if sym <= 60 else 2 if sym <= 200 else 3
            bins.setdefault(b, []).append(ok)
        thr[f"{mode} eps{eps}"] = {["<=20", "21-60", "61-200", ">200"][b]: (round(float(np.mean(v)), 3), len(v)) for b, v in sorted(bins.items())}
        print(mode, eps, thr[f"{mode} eps{eps}"], "overall valid", round(float(np.mean([ok for _, ok in rows_])), 3) if rows_ else None, flush=True)
json.dump(thr, open("regen_intel_threshold.json", "w"), indent=1)


# ---- next cell ----

def ci(xs):
    m = statistics.mean(xs); s = statistics.stdev(xs) / math.sqrt(len(xs)); return round(m, 2), round(m - 2.2 * s, 2), round(m + 2.2 * s, 2)
def per_seed(name, f, gens):
    return [statistics.mean(ps[g][f] for g in gens) for ps in res[name]["per_seed"]]
early, late = range(0, 4), range(8, 12)
summary = {}
for name in res:
    cap_e, cap_l = per_seed(name, "net_rate", early), per_seed(name, "net_rate", late)
    rec_l = per_seed(name, "rec_artifacts", late); none_l = per_seed(name, "rec_none", late)
    meth = [a - b for a, b in zip(per_seed(name, "rec_artifacts+docs", late), per_seed(name, "rec_everything", late))]
    meth_e = [a - b for a, b in zip(per_seed(name, "rec_artifacts+docs", early), per_seed(name, "rec_everything", early))]
    docs_ = [a - b for a, b in zip(per_seed(name, "rec_artifacts+method", late), per_seed(name, "rec_everything", late))]
    docs_e = [a - b for a, b in zip(per_seed(name, "rec_artifacts+method", early), per_seed(name, "rec_everything", early))]
    ratio_e = [r / c for r, c in zip(per_seed(name, "rec_artifacts", early), per_seed(name, "rec_none", early))]
    ratio_l = [r / c for r, c in zip(rec_l, none_l)]
    summary[name] = dict(capability_early=ci(cap_e), capability_late=ci(cap_l), capability_growth=ci([b - a for a, b in zip(cap_e, cap_l)]),
                         regenerable_ratio_early=ci(ratio_e), regenerable_ratio_late=ci(ratio_l),
                         method_only_minus_fresh_early=ci(meth_e), method_only_minus_fresh_late=ci(meth),
                         docs_only_minus_fresh_early=ci(docs_e), docs_only_minus_fresh_late=ci(docs_))
    print(name, summary[name], flush=True)
base = "full eps0.0"
for name in res:
    if name == base: continue
    d = [a - b for a, b in zip(per_seed(name, "net_rate", late), per_seed(base, "net_rate", late))]
    d2 = [a - b for a, b in zip(per_seed(name, "rec_artifacts", late), per_seed(base, "rec_artifacts", late))]
    summary[name]["capability_minus_full"] = ci(d); summary[name]["after_loss_minus_full"] = ci(d2)
    print(f"{name:24} capability minus full {ci(d)}   after artifact loss minus full {ci(d2)}")
json.dump(summary, open("regen_intel_summary.json", "w"), indent=1)


# ---- next cell ----

nb = json.load(open("notebook.ipynb"))
cells = ["".join(c["source"]) if isinstance(c["source"], list) else c["source"] for c in nb["cells"] if c.get("cell_type") == "code"]
start = max(i for i, s in enumerate(cells) if "Rebuild the base" in s or "regen_base.py" in s and "exec(base)" in s)
keep = [s for s in cells[start:] if "regen_intel_model.py" not in s]
open("regen_intel_model.py", "w").write("# Accumulated versus regenerable intelligence: needs regen_base.py (written by the first cell below)\n\n" + "\n\n# ---- next cell ----\n\n".join(keep))
print(len(keep), "cells")


# ---- next cell ----

import numpy as np, itertools, random, statistics, json, time, math, copy, inspect
base_src = open("regen_base.py").read()
exec(base_src)                       # defines S7 objects and the Lineage machinery (functions read globals at call time)
FACT = [math.factorial(i) for i in range(13)]

class Mult:
    """mult[a, b] = index of the permutation P[a][P[b]], vectorised; indices in itertools (lexicographic) order"""
    def __init__(self, P): self.P = P; self.n = P.shape[1]
    def rank(self, Q):
        Q = np.asarray(Q); n = self.n; r = np.zeros(Q.shape[:-1], dtype=np.int64)
        for i in range(n):
            smaller = (Q[..., i + 1:] < Q[..., i:i + 1]).sum(-1)
            r += smaller * FACT[n - 1 - i]
        return r
    def __getitem__(self, ab):
        a, b = ab
        A = self.P[np.asarray(a)]; Bp = self.P[np.asarray(b)]
        A, Bp = np.broadcast_arrays(A, Bp)
        out = self.rank(np.take_along_axis(A, Bp.astype(np.int64), axis=-1))
        return out if out.ndim else int(out)

def setup(nn):
    global n, P, N, mult, ident, ground, GSET, G0, ground_cost, ground_dist, GW, CAP
    n = nn
    P = np.array(list(itertools.permutations(range(n))), dtype=np.int8); N = len(P)
    M = Mult(P)
    if n <= 7:
        tab = np.empty((N, N), dtype=np.int32)
        for a in range(N): tab[a] = M[np.full(N, a), np.arange(N)]
        mult = tab
    else:
        mult = M
    ident = 0
    ground = []
    for i in range(n - 1):
        p = np.arange(n); p[i], p[i + 1] = p[i + 1], p[i]; ground.append(int(M.rank(p)))
    GSET = set(ground)
    G0 = bfs(ground); ground_cost = G0["cost"]; ground_dist = G0["dist"]
    GW = {e: word(G0, e) for e in range(N)}
    CAP = 15000.0 * N / 5040
    return dict(n=n, N=N, diameter=int(ground_dist.max()), mean_ground_cost=round(float(np.mean(ground_cost)), 1))

def make_world(seed, periods):
    rng = random.Random(seed)
    thr = round(0.38 * int(ground_dist.max()))
    deep = [e for e in range(N) if ground_dist[e] >= thr]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    tasks = []
    for t in range(periods):
        if t and t % K["motif_every"] == 0: motifs.append((t, rng.choice(deep)))
        live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
        row = []
        for _ in range(K["tasks"]):
            if rng.random() < K["noise"]:
                row.append(rng.randrange(N)); continue
            x = ident
            for _ in range(rng.choice((1, 2, 3))): x = int(mult[x, rng.choices(live, w)[0][1]])
            row.append(x)
        tasks.append(row)
    return tasks

def bfs(S):
    S = np.asarray(S, dtype=np.int64); k = len(S)
    dist = np.full(N, -1, np.int32); rank = np.full(N, -1, np.int32); par = np.full(N, -1, np.int32); gu = np.full(N, -1, np.int32)
    dist[ident] = 0; rank[ident] = 0
    frontier = np.array([ident]); r = 1; d = 0
    while frontier.size:
        nb = np.asarray(mult[frontier[:, None], S[None, :]]).astype(np.int64).ravel()
        src_ = np.repeat(frontier, k); gen = np.tile(np.arange(k), frontier.size)
        m = dist[nb] == -1
        nb, src_, gen = nb[m], src_[m], gen[m]
        if nb.size == 0: break
        _, idx = np.unique(nb, return_index=True); idx = np.sort(idx)
        new = nb[idx]; d += 1
        dist[new] = d; par[new] = src_[idx]; gu[new] = gen[idx]; rank[new] = r + np.arange(new.size); r += new.size
        frontier = new
    cost = np.full(N, np.inf); ok = dist >= 0
    pp = np.where(par >= 0, par, 0); cost[ok] = (rank[pp[ok]] + 1) * k
    cost[ident] = 0
    return dict(S=list(map(int, S)), dist=dist, cost=cost, par=par, gu=gu, k=k)

ORIG = dict(n_cand=12, sample=25, review_every=4); SUCC = dict(n_cand=3, sample=10, review_every=8)
print(setup(7))
chk = statistics.mean(statistics.mean(lineage_run(s, original=False, succ_level=4).log[g]["net_rate"] for g in range(4, 8)) for s in range(12))
print("E4 late net rate with the generalised group (expected 14.95):", round(chk, 2))
M8 = Mult(np.array(list(itertools.permutations(range(8))), dtype=np.int8))
a, b, c = 1234, 30000, 777
assert M8[M8[a, b], c] == M8[a, M8[b, c]]


# ---- next cell ----

seg = open("regen_intel_model.py").read().split("# ---- next cell ----")
exec(seg[1].split("t0 = time.time()\nrows, L = regen_run(0)")[0])     # Lineage2, recover, regen_run, prod, GW
def bubble_word(t):
    """read the target and construct a ground word for it: bubble sort with adjacent swaps; counts comparisons and swaps"""
    p = list(P[t]); comps = swaps = 0; w = []
    for i in range(n):
        for j in range(n - 1 - i):
            comps += 1
            if p[j] > p[j + 1]:
                p[j], p[j + 1] = p[j + 1], p[j]; swaps += 1; w.append(ground[j])
    return w[::-1], comps, swaps
ok = 0; cs = []; sw = []
for t in range(N):
    w, c, s = bubble_word(t)
    ok += prod(w) == t or prod(w[::-1]) == t
    cs.append(c); sw.append(s)
orient = sum(prod(bubble_word(t)[0]) == t for t in range(N))
world = make_world(1000, 320); stream = [x for row in world for x in row]
blind = [min(G0["cost"][x], CAP) for x in stream]
audit = dict(
    elements=N, constructive_words_correct=orient,
    constructive_comparisons_max=max(cs), constructive_swaps_mean=round(statistics.mean(sw), 2), constructive_swaps_max=max(sw),
    swaps_equal_shortest=sum(1 for t in range(N) if bubble_word(t)[2] == ground_dist[t]) / N,
    blind_bfs_cost_uniform_mean=round(float(np.mean(G0["cost"])), 1),
    blind_bfs_cost_task_stream_mean=round(statistics.mean(blind), 1),
)
print(audit)
json.dump(audit, open("guessing_audit.json", "w"), indent=1)


# ---- next cell ----

seg = open("regen_intel_model.py").read().split("# ---- next cell ----")
print(len(seg)); 
for i, s in enumerate(seg): print(i, repr(s[:120]))


# ---- next cell ----

exec(seg[2].split("t0 = time.time()\nrows, L = regen_run(0)")[0])
def bubble_word(t):
    p = list(P[t]); comps = swaps = 0; w = []
    for i in range(n):
        for j in range(n - 1 - i):
            comps += 1
            if p[j] > p[j + 1]:
                p[j], p[j + 1] = p[j + 1], p[j]; swaps += 1; w.append(ground[j])
    return w, comps, swaps
def oriented(t):
    w, c, s = bubble_word(t)
    for cand in (w, w[::-1]):
        if prod(cand) == t: return cand, c, s
    return None, c, s
res_o = [oriented(t) for t in range(N)]
world = make_world(1000, 320); stream = [x for row in world for x in row]
audit = dict(
    elements=N, constructive_words_correct=sum(1 for r in res_o if r[0] is not None),
    constructive_comparisons_max=max(r[1] for r in res_o), constructive_swaps_mean=round(statistics.mean(r[2] for r in res_o), 2),
    constructive_swaps_max=max(r[2] for r in res_o), constructive_word_is_shortest=round(sum(1 for t, r in enumerate(res_o) if r[2] == ground_dist[t]) / N, 3),
    blind_bfs_candidates_uniform_mean=round(float(np.mean(G0["cost"])), 1),
    blind_bfs_candidates_task_stream_mean=round(statistics.mean(min(G0["cost"][x], CAP) for x in stream), 1))
print(audit)
json.dump(audit, open("guessing_audit.json", "w"), indent=1)


# ---- next cell ----

def multi_run(seed, M, mode, eps=0.02, every=20, gens=8):
    world = make_world(1000 + seed, K["glen"] * gens)
    Ls = [Lineage2(seed * 101 + i, inherit_mode="full", eps=eps, **SUCC) for i in range(M)]
    origin = [dict() for _ in range(M)]          # element -> index of the lineage whose documentation it carries
    trans = []                                    # (translation cost, ground rediscovery cost, adoption cost of partner framework)
    for g in range(gens):
        if g > 0:
            for L in Ls: L.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            for L in Ls: L.period(t, world[t])
            if M > 1 and mode != "none" and t % every == every - 1:
                for i, X in enumerate(Ls):
                    j = (i + 1 + (t // every) % (M - 1)) % M             # rotate partners
                    Y = Ls[j]; sample = X.recent_targets[-X.sample:]
                    if mode == "element":
                        cand = [e for e in sorted(Y.S, key=lambda e: -Y.usage.get(e, 0)) if e not in GSET and e not in X.S][:1]
                        if cand:
                            e = cand[0]; cur = X.sample_cost(X.S, sample); new = X.sample_cost(X.S + [e], sample); X.acc["evalc"] += cur + new
                            adopt_cost = K["lcoef"] * sum(Y.doclen(z) for z in Y.closure(Y.S))
                            trans.append((float(X.B["cost"][e]), float(ground_cost[e]), adopt_cost))
                            if new < cur:
                                X.acc["switch"] += X.document([e], X.B); X.S = X.S + [e]; X.B = X.bfs_of(X.S)
                    elif mode == "basis":
                        cur = X.sample_cost(X.S, sample); new = X.sample_cost(Y.S, sample); X.acc["evalc"] += cur + new
                        if new < cur:
                            for e in Y.S:
                                if e not in GSET and e in Y.docs:
                                    X.docs[e] = Y.docs[e]; origin[i][e] = origin[j].get(e, j)
                            X.S = list(Y.S); X.B = X.bfs_of(X.S)
        for L in Ls: L.snapshot(g)
    # ---------- collective measures on the final state
    win = [x for row in world[-40:] for x in row]
    cheap = [[float(L.B["cost"][x]) <= 2000 for x in win] for L in Ls]
    cov_single = statistics.mean(float(np.mean(c)) for c in cheap)
    cov_union = float(np.mean([any(c[k] for c in cheap) for k in range(len(win))]))
    jac = [jacc(Ls[a].S, Ls[b].S) for a in range(M) for b in range(a + 1, M)] or [1.0]
    # ---------- verification of every lineage's foundations
    V = dict(n=0, self_cost=0.0, cross_genuine_cost=0.0, cross_trusting_cost=0.0, trusting_false=0, vouch_accept=0, vouch_false=0,
             vouch_false_shared=0, self_invalid=0, cross_cheaper=0)
    valid_cache = [dict() for _ in range(M)]
    def is_valid(i, e): return Ls[i].valid(e, valid_cache[i])
    def self_cost(i, e):
        L = Ls[i]
        if e in GSET: return 0.0
        return float(L.expanded(e)) if is_valid(i, e) else float(ground_cost[e])
    for i, X in enumerate(Ls):
        grounded_partner_elems = set()
        for e in [x for x in X.S if x not in GSET]:
            V["n"] += 1; sc = self_cost(i, e); V["self_cost"] += sc; V["self_invalid"] += not is_valid(i, e)
            best = None
            for j, Y in enumerate(Ls):
                if j == i or Y.B["cost"][e] > CAP: continue
                w = word(Y.B, e); used = [z for z in set(w) if z not in GSET]
                extra = sum(self_cost(j, z) for z in used if (j, z) not in grounded_partner_elems)
                c_gen = float(Y.B["cost"][e]) + extra; c_tr = float(Y.B["cost"][e])
                false_tr = any(not is_valid(j, z) for z in used)
                if best is None or c_gen < best[0]: best = (c_gen, c_tr, false_tr, j, used)
            if best is not None:
                V["cross_genuine_cost"] += best[0]; V["cross_trusting_cost"] += best[1]; V["trusting_false"] += best[2]
                V["cross_cheaper"] += best[0] < sc
                for z in best[4]: grounded_partner_elems.add((best[3], z))
            else:
                V["cross_genuine_cost"] += sc; V["cross_trusting_cost"] += sc
            vouchers = [j for j, Y in enumerate(Ls) if j != i and e in Y.S]
            if vouchers:
                V["vouch_accept"] += 1
                if not is_valid(i, e):
                    if all(not is_valid(j, e) for j in vouchers):
                        V["vouch_false"] += 1
                        if any(origin[j].get(e) == i or origin[i].get(e) == j or (origin[i].get(e) is not None and origin[i].get(e) == origin[j].get(e)) for j in vouchers):
                            V["vouch_false_shared"] += 1
    nn = max(1, V["n"])
    late_net = statistics.mean(statistics.mean(L.log[g]["net_rate"] for g in range(4, gens)) for L in Ls)
    return dict(net=late_net, jaccard=statistics.mean(jac), cov_single=cov_single, cov_union=cov_union,
                self_cost_per_elem=V["self_cost"] / nn, cross_genuine_per_elem=V["cross_genuine_cost"] / nn, cross_trusting_per_elem=V["cross_trusting_cost"] / nn,
                cross_cheaper_share=V["cross_cheaper"] / nn, self_invalid_share=V["self_invalid"] / nn,
                trusting_false_share=V["trusting_false"] / nn, vouch_accept_share=V["vouch_accept"] / nn,
                vouch_false_share=V["vouch_false"] / nn, vouch_false_shared_share=V["vouch_false_shared"] / max(1, V["vouch_false"]),
                trans=trans)

out_multi = {}
for M in (1, 2, 3, 4, 6):
    for mode in (("none",) if M == 1 else ("none", "element", "basis")):
        t0 = time.time()
        rs = [multi_run(s, M, mode) for s in range(8)]
        keys_ = [k_ for k_ in rs[0] if k_ != "trans"]
        row = {k_: round(float(statistics.mean(r[k_] for r in rs)), 3) for k_ in keys_}
        tr = [x for r in rs for x in r["trans"]]
        if tr:
            row["translation_cost_mean"] = round(statistics.mean(x[0] for x in tr), 1)
            row["ground_rediscovery_mean"] = round(statistics.mean(x[1] for x in tr), 1)
            row["adopt_framework_cost_mean"] = round(statistics.mean(x[2] for x in tr), 1)
            row["translation_cheaper_than_rediscovery"] = round(sum(1 for x in tr if x[0] < x[1]) / len(tr), 3)
            row["translation_cheaper_than_adoption"] = round(sum(1 for x in tr if x[0] < x[2]) / len(tr), 3)
        row["per_seed_net"] = [round(r["net"], 3) for r in rs]; row["per_seed_cov_union"] = [round(r["cov_union"], 3) for r in rs]
        out_multi[f"M{M} {mode}"] = row
        print(f"M{M} {mode}", {k_: v for k_, v in row.items() if not k_.startswith("per_seed")}, f"[{round(time.time()-t0)}s]", flush=True)
json.dump(out_multi, open("collective_results.json", "w"), indent=1)


# ---- next cell ----

def jacc(a, b):
    a, b = set(a) - GSET, set(b) - GSET
    return len(a & b) / len(a | b) if a | b else 1.0
out_multi = {}
for M in (1, 2, 3, 4, 6):
    for mode in (("none",) if M == 1 else ("none", "element", "basis")):
        t0 = time.time()
        rs = [multi_run(s, M, mode) for s in range(8)]
        keys_ = [k_ for k_ in rs[0] if k_ != "trans"]
        row = {k_: round(float(statistics.mean(r[k_] for r in rs)), 3) for k_ in keys_}
        tr = [x for r in rs for x in r["trans"]]
        if tr:
            row["translation_cost_mean"] = round(statistics.mean(x[0] for x in tr), 1)
            row["ground_rediscovery_mean"] = round(statistics.mean(x[1] for x in tr), 1)
            row["adopt_framework_cost_mean"] = round(statistics.mean(x[2] for x in tr), 1)
            row["translation_cheaper_than_rediscovery"] = round(sum(1 for x in tr if x[0] < x[1]) / len(tr), 3)
            row["translation_cheaper_than_adoption"] = round(sum(1 for x in tr if x[0] < x[2]) / len(tr), 3)
        row["per_seed_net"] = [round(r["net"], 3) for r in rs]; row["per_seed_cov_union"] = [round(r["cov_union"], 3) for r in rs]
        row["per_seed_cross"] = [round(r["cross_genuine_per_elem"], 1) for r in rs]; row["per_seed_self"] = [round(r["self_cost_per_elem"], 1) for r in rs]
        out_multi[f"M{M} {mode}"] = row
        print(f"M{M} {mode}", {k_: v for k_, v in row.items() if not k_.startswith("per_seed")}, f"[{round(time.time()-t0)}s]", flush=True)
json.dump(out_multi, open("collective_results.json", "w"), indent=1)


# ---- next cell ----

def dict_run(seed, x_mode="full", extra_gens=2, gens=8):
    world = make_world(1000 + seed, K["glen"] * (gens + extra_gens))
    X = Lineage2(seed * 31 + 1, inherit_mode=x_mode, **SUCC); Y = Lineage2(seed * 31 + 2, inherit_mode="full", **SUCC)
    for g in range(gens):
        if g > 0: X.new_generation(**SUCC); Y.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]): X.period(t, world[t]); Y.period(t, world[t])
    archive = [e for e in Y.docs if e not in GSET]                   # everything Y ever documented
    ybasis = [e for e in Y.S if e not in GSET]
    # (b) dictionary: each of Y's current foundations as a word in X's basis, built once
    dict_cost = sum(float(X.B["cost"][y]) for y in ybasis)
    D = {y: word(X.B, y) for y in ybasis}
    for gsym in GSET: D[gsym] = [gsym]
    xbasis_at_build = set(X.S)
    def to_ybasis(e, depth=0):
        """unfold Y's documentation of e until only Y's current foundations or ground symbols remain"""
        if e in GSET or e in D: return [e]
        d = Y.docs.get(e)
        if d is None or depth > 40: return None
        out = []
        for z in d[1]:
            sub = to_ybasis(z, depth + 1)
            if sub is None: return None
            out += sub
            if len(out) > 5000: return None
        return out
    direct = [float(X.B["cost"][e]) for e in archive]                 # (a) re-derive each archived element in X's basis
    tr_ok, tr_len = 0, []
    for e in archive:
        yw = to_ybasis(e)
        if yw is None: continue
        xw = [s for z in yw for s in D[z]]
        if prod(xw) == e: tr_ok += 1; tr_len.append(len(xw))
    adopt = K["lcoef"] * sum(Y.doclen(z) for z in Y.closure(Y.S))     # (c) learn Y's whole framework
    # Y is removed. X keeps transforming for extra generations; is the old dictionary still usable?
    for g in range(gens, gens + extra_gens):
        X.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]): X.period(t, world[t])
    vm = {}
    dict_syms = {s for w in D.values() for s in w if s not in GSET}
    still = sum(1 for s in dict_syms if X.valid(s, vm)) / max(1, len(dict_syms))
    return dict(archive=len(archive), y_foundations=len(ybasis), dict_build=dict_cost, direct_total=sum(min(c, CAP) for c in direct),
                direct_unreachable=sum(1 for c in direct if c > CAP), translated_share=tr_ok / max(1, len(archive)),
                translate_total=dict_cost + sum(tr_len), adopt_total=adopt, dict_symbols_still_grounded=still)
dres = {}
for xm in ("full", "compress"):
    rs = [dict_run(s, x_mode=xm) for s in range(8)]
    dres[xm] = {k_: round(float(statistics.mean(r[k_] for r in rs)), 3) for k_ in rs[0]}
    print(xm, dres[xm], flush=True)
json.dump(dres, open("translation_dictionary.json", "w"), indent=1)


# ---- next cell ----

depth = {}
for nn in (5, 6, 7, 8):
    info = setup(nn)
    t0 = time.time()
    seeds_ = range(6)
    row = dict(info)
    for lvl in (1, 2, 4):
        Ls_ = [lineage_run(s, original=False, succ_level=lvl) for s in seeds_]
        row[f"L{lvl}_late_net"] = round(statistics.mean(statistics.mean(L.log[g]["net_rate"] for g in range(4, 8)) for L in Ls_), 3)
        row[f"L{lvl}_search_per_task"] = round(statistics.mean(statistics.mean(L.log[g]["search_per_task"] for g in range(4, 8)) for L in Ls_), 1)
        row[f"L{lvl}_per_seed"] = [round(statistics.mean(L.log[g]["net_rate"] for g in range(4, 8)), 3) for L in Ls_]
    row["L4_over_L1"] = round(row["L4_late_net"] / row["L1_late_net"], 2)
    row["L4_over_L2"] = round(row["L4_late_net"] / row["L2_late_net"], 2)
    # target-reading construction: bubble sort reads the target, at most n(n-1)/2 comparisons and swaps
    row["constructive_ops_max"] = nn * (nn - 1)
    row["L4_search_over_constructive"] = round(row["L4_search_per_task"] / (nn * (nn - 1)), 1)
    depth[nn] = row
    print(nn, {k_: v for k_, v in row.items() if "per_seed" not in k_}, f"[{round(time.time()-t0)}s]", flush=True)
json.dump(depth, open("depth_sweep.json", "w"), indent=1)
setup(7)


# ---- next cell ----

_mr = inspect.getsource(multi_run) if False else None
def multi_run_mode(seed, M, mode, eps, inherit):
    # same as multi_run but with a chosen inheritance mode for every lineage
    global Lineage2
    orig_init = Lineage2.__init__
    def init(self, seed_, inherit_mode="full", eps=0.0, audit=False, **kw):
        orig_init(self, seed_, inherit_mode=inherit, eps=eps, audit=audit, **kw)
    Lineage2.__init__ = init
    try:
        return multi_run(seed, M, mode, eps=eps)
    finally:
        Lineage2.__init__ = orig_init
var = {}
for inherit, eps in (("full", 0.0), ("reground", 0.0), ("reground", 0.02)):
    for M in (2, 3, 4):
        for mode in ("none", "element", "basis"):
            rs = [multi_run_mode(s, M, mode, eps, inherit) for s in range(8)]
            keys_ = [k_ for k_ in rs[0] if k_ != "trans"]
            row = {k_: round(float(statistics.mean(r[k_] for r in rs)), 3) for k_ in keys_}
            var[f"{inherit} eps{eps} M{M} {mode}"] = row
            print(f"{inherit} eps{eps} M{M} {mode}", {k_: row[k_] for k_ in ("net", "jaccard", "cov_union", "self_cost_per_elem", "cross_genuine_per_elem", "cross_trusting_per_elem", "cross_cheaper_share", "self_invalid_share", "trusting_false_share", "vouch_false_share", "vouch_false_shared_share")}, flush=True)
json.dump(var, open("collective_variants.json", "w"), indent=1)


# ---- next cell ----

print("SUCC", SUCC)
cr = json.load(open("collective_results.json"))
import math
p = cr["M1 none"]["cov_single"]
for M in (1,2,3,4,6):
    obs = cr[f"M{M} none"]["cov_union"]; ind = 1-(1-p)**M
    # effective number of independent lineages: solve 1-(1-p)^m = obs
    meff = math.log(1-obs)/math.log(1-p)
    print(M, "observed", obs, "if independent", round(ind,3), "effective independent lineages", round(meff,2), "marginal per lineage", )
for M in (2,3,4,6):
    print(M, "genuine cross / self", round(cr[f"M{M} none"]["cross_genuine_per_elem"]/cr[f"M{M} none"]["self_cost_per_elem"],3),
          "per-seed cross<self share", sum(a<b for a,b in zip(cr[f"M{M} none"]["per_seed_cross"], cr[f"M{M} none"]["per_seed_self"])), "/8")


# ---- next cell ----

def ground_check_cost(L, zs, vm):
    """grounding a set of documented elements once, children first: each valid doc costs its word length
    (multiplications given its parts are already checked); an invalid doc is re-derived from the ground"""
    tot, bad = 0.0, 0
    for z in zs:
        if z in GSET: continue
        if L.valid(z, vm): tot += len(L.docs[z][1])
        else: tot += ground_cost[z]; bad += 1
    return tot, bad

def sym_run(seed, M, inherit, eps, gens=8, m=40):
    world = make_world(1000 + seed, K["glen"] * gens)
    Ls = [Lineage2(seed * 31 + i + 1, inherit_mode=inherit, eps=eps, **SUCC) for i in range(M)]
    for g in range(gens):
        for L in Ls:
            if g > 0: L.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            for L in Ls: L.period(t, world[t])
    rng_ = np.random.default_rng(seed)
    out = []
    for ai, A in enumerate(Ls):
        claims = [e for e in A.docs if e not in GSET]
        if not claims: continue
        E = list(rng_.choice(claims, size=min(m, len(claims)), replace=False))
        vmA = {}
        truth = {e: A.valid(e, vmA) for e in E}
        # self, amortized: check the closure of the claims once
        cl = A.closure(set(E))
        self_tot, self_bad = ground_check_cost(A, cl, vmA)
        # self, unamortized (each claim expanded to the ground separately), as in the earlier runs
        self_unam = sum((len(A.expanded(e)) if truth[e] else ground_cost[e]) for e in E)
        best = None
        for bi, B in enumerate(Ls):
            if bi == ai: continue
            vmB = {}
            per = [float(B.B["cost"][e]) + len(word(B.B, e)) for e in E]
            used = {s for e in E for s in word(B.B, e) if s not in GSET}
            gam, gbad = ground_check_cost(B, B.closure(used), vmB)
            tot = sum(per) + gam
            if best is None or tot < best[0]: best = (tot, gam, sum(per))
        out.append(dict(self_amortized=self_tot, self_unamortized=self_unam, best_partner=best[0] if best else np.nan,
                        partner_grounding=best[1] if best else np.nan, claims_invalid=1 - np.mean(list(truth.values()))))
    return out
sym = {}
for inherit, eps in (("full", 0.0), ("full", 0.02), ("reground", 0.0), ("reground", 0.02)):
    for M in (2, 3, 4, 6):
        rows = [r for s in range(6) for r in sym_run(s, M, inherit, eps)]
        d = {k_: round(float(np.nanmean([r[k_] for r in rows])), 1) for k_ in rows[0]}
        d["partner_cheaper_than_self_amortized"] = round(float(np.mean([r["best_partner"] < r["self_amortized"] for r in rows])), 3)
        d["partner_cheaper_than_self_unamortized"] = round(float(np.mean([r["best_partner"] < r["self_unamortized"] for r in rows])), 3)
        sym[f"{inherit} eps{eps} M{M}"] = d
        print(f"{inherit} eps{eps} M{M}", d, flush=True)
json.dump(sym, open("verification_symmetric.json", "w"), indent=1)


# ---- next cell ----

import inspect
print(inspect.signature(Lineage2.expanded)); print(inspect.getsource(Lineage2.expanded)[:600])


# ---- next cell ----

_L = Lineage2(1, inherit_mode="full", eps=0.0, **SUCC); print(type(_L.expanded(GW[0] if isinstance(GW, list) else 1)))
import types
src = '''
def _unam(A, E, truth): return sum((float(A.expanded(e)) if truth[e] else ground_cost[e]) for e in E)
'''
exec(src)
_orig_sym = sym_run
def sym_run(seed, M, inherit, eps, gens=8, m=40):
    world = make_world(1000 + seed, K["glen"] * gens)
    Ls = [Lineage2(seed * 31 + i + 1, inherit_mode=inherit, eps=eps, **SUCC) for i in range(M)]
    for g in range(gens):
        for L in Ls:
            if g > 0: L.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            for L in Ls: L.period(t, world[t])
    rng_ = np.random.default_rng(seed); out = []
    for ai, A in enumerate(Ls):
        claims = [e for e in A.docs if e not in GSET]
        if not claims: continue
        E = [int(x) for x in rng_.choice(claims, size=min(m, len(claims)), replace=False)]
        vmA = {}; truth = {e: A.valid(e, vmA) for e in E}
        self_tot, _ = ground_check_cost(A, A.closure(set(E)), vmA)
        self_unam = _unam(A, E, truth)
        best = None
        for bi, B in enumerate(Ls):
            if bi == ai: continue
            vmB = {}
            per = [float(B.B["cost"][e]) + len(word(B.B, e)) for e in E]
            used = {s for e in E for s in word(B.B, e) if s not in GSET}
            gam, _ = ground_check_cost(B, B.closure(used), vmB)
            tot = sum(per) + gam
            if best is None or tot < best[0]: best = (tot, gam)
        out.append(dict(self_amortized=self_tot, self_unamortized=self_unam, best_partner=best[0], partner_grounding=best[1],
                        claims_invalid=1 - float(np.mean(list(truth.values())))))
    return out
sym = {}
for inherit, eps in (("full", 0.0), ("full", 0.02), ("reground", 0.0), ("reground", 0.02)):
    for M in (2, 3, 4, 6):
        rows = [r for s in range(6) for r in sym_run(s, M, inherit, eps)]
        d = {k_: round(float(np.nanmean([r[k_] for r in rows])), 1) for k_ in rows[0]}
        d["claims_invalid"] = round(float(np.mean([r["claims_invalid"] for r in rows])), 3)
        d["partner_cheaper_than_self_amortized"] = round(float(np.mean([r["best_partner"] < r["self_amortized"] for r in rows])), 3)
        d["partner_cheaper_than_self_unamortized"] = round(float(np.mean([r["best_partner"] < r["self_unamortized"] for r in rows])), 3)
        sym[f"{inherit} eps{eps} M{M}"] = d
        print(f"{inherit} eps{eps} M{M}", d, flush=True)
json.dump(sym, open("verification_symmetric.json", "w"), indent=1)
