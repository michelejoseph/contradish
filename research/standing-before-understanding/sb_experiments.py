
"""Standing before understanding. Offline, numpy only.
S1 exact: maximum expected opportunities preserved with b bits of urgency per claimant (exhaustive)
S2 urgency only observable by costly investigation
S3 architectures under scarcity, inaccurate, inaccessible, strategic and unknowable deadlines
S4 channel formally preserved, protection removed by interpretation, credibility, priority, delay
S5 category erosion under repeated compression; standing channel as the only observer of missing mass
"""
import numpy as np, itertools, csv, os
from functools import lru_cache
OUT=os.environ.get('SB_OUT','sb')
def wcsv(name, rows):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def set_partitions(n,k):
    def rec(i,labels,m):
        if i==n: yield tuple(labels); return
        for c in range(min(m+1,k)):
            labels.append(c); yield from rec(i+1,labels,max(m,c+1)); labels.pop()
    yield from rec(0,[],0)
def best_value(labels, deadlines):
    """labels[i]=class of item i; deadlines[i] (>=1). One protective action per round.
    Within a class items are indistinguishable, so P(item served by t)=N_c(t)/s_c. DP over draw counts."""
    n=len(labels); K=max(labels)+1; s=[labels.count(c) for c in range(K)]
    by_t={}
    for i in range(n): by_t.setdefault(min(deadlines[i],n),[]).append(labels[i])
    @lru_cache(None)
    def f(t,counts):
        if t==n: return 0.0
        best=-1
        for b in range(K):
            if counts[b]<s[b]:
                c2=list(counts); c2[b]+=1; c2=tuple(c2)
                gain=sum(min(1.0,c2[c]/s[c]) for c in by_t.get(t+1,[]))
                v=gain+f(t+1,c2)
                if v>best: best=v
        return best
    return f(0,tuple([0]*K))
def S1():
    rows=[]
    for n in range(2,10):
        dl=list(range(1,n+1))
        for b in range(0,4):
            k=2**b
            if n>=9 and b>=2: continue
            best=max(best_value(lab,dl) for lab in set_partitions(n,k))
            rows.append(dict(load='tight',n=n,bits=b,max_expected_preserved=round(best,6),formula_n_plus_min_2b_n_over_2=(n+min(k,n))/2,
                             no_info_value=(n+1)/2,full_info_value=n))
    # slack: n claims, deadlines a fixed spread over horizon H=2n (every other slot)
    for n in range(3,9):
        dl=[2*i for i in range(1,n+1)]
        for b in range(0,3):
            best=max(best_value(lab,dl) for lab in set_partitions(n,2**b))
            rows.append(dict(load='slack_H=2n',n=n,bits=b,max_expected_preserved=round(best,6),formula_n_plus_min_2b_n_over_2='',
                             no_info_value=round(best_value(tuple([0]*n),dl),6),full_info_value=n))
    wcsv('S1_bits_exact.csv',rows); return rows

def S2(n=40, reps=400, seed=0):
    rng=np.random.default_rng(seed); rows=[]
    for kappa in [0.0,0.05,0.1,0.2,0.3,0.4,0.5,0.6,0.8]:
        best=None
        for m in range(0,n+1,2):
            tot=0.0
            for _ in range(reps):
                d=rng.permutation(np.arange(1,n+1)).astype(float)
                idx=rng.permutation(n); known=idx[:m]; unk=idx[m:]
                t=m*kappa
                # serve: merge known by EDF with unknown at random; an unknown is placed whenever no known item would miss
                kq=sorted(known,key=lambda i:d[i]); uq=list(unk); saved=0
                while kq or uq:
                    if kq and (not uq or d[kq[0]]<=t+1+ (0 if not uq else 0)):
                        i=kq.pop(0)
                    elif kq and uq:
                        # serve unknown only if slack exists for every known item
                        slack=min(d[kq[j]]-(t+1+j+1) for j in range(len(kq)))
                        i=uq.pop(0) if slack>=0 else kq.pop(0)
                    else: i=uq.pop(0)
                    t+=1; saved+= d[i]>=t
                tot+=saved
            v=tot/reps
            if best is None or v>best[1]: best=(m,v)
        rows.append(dict(investigation_cost_kappa=kappa,best_number_investigated=best[0],expected_preserved=round(best[1],3),
            no_information=(n+1)/2,observable_urgency=n,n=n))
    wcsv('S2_costly_investigation.csv',rows); return rows


REC=[]
# ---------------- S3/S4: rounds with arrivals, protective capacity, declarations ----------------
def sim(arch, R=150, A=10, cap_ratio=0.6, u=0.25, p_access=(1.0,1.0), sigma=0.0, strategic=0.0, known_deadline=True,
        endogenous=0.0, audit=0.5, manip=None, k_cred=3.0, delay=5, q_answer=0.5, seed=0):
    rng=np.random.default_rng(seed); C=cap_ratio*A
    REC.clear()
    pend=[]; stats={g:dict(n=0,pres=0,ack=0,asked=0) for g in (0,1)}
    for t in range(R):
        for _ in range(int(A)):
            g=int(rng.random()<u)                      # 1 = content outside the intelligence's categories
            D=1+rng.geometric(0.25)                    # true remaining time
            endo=rng.random()<endogenous
            acc=rng.random()<p_access[g]
            strat=rng.random()<strategic
            if not acc: dec=None
            elif not known_deadline: dec=-1            # exists, cannot say when
            elif strat: dec=1
            else: dec=max(1,int(round(D*np.exp(sigma*rng.normal()))))
            c=dict(g=g,dl=t+D,endo=endo,dec=dec,strat=strat,t0=t,visible=(dec is not None),done=False,liar=False,standing_at=t)
            stats[g]['n']+=1
            REC.append(c)
            if arch in ('A','B') or manip is not None: stats[g]['ack']+=1 if c['visible'] else 0
            if manip=='question' and g==1 and c['visible']:
                stats[g]['asked']+=1
                c['standing_at']=t+1 if rng.random()<q_answer else 10**9
            if arch in ('E','F') and endo: c['done']=True; c['pres']=True; stats[g]['pres']+=1; continue   # action-side hold: no capacity used
            pend.append(c)
        # priority keys
        def key(c):
            if arch=='A':                               # semantic triage: only understood claims have value
                return (0 if c['g']==0 else 1, c['dl'])
            d=c['dec']
            if d is None: eff=10**6                     # invisible to any channel
            elif d==-1: eff=c['t0']+5                   # existence only: default horizon
            else: eff=c['t0']+d
            if arch=='B' or manip=='credibility':
                if c['g']==1 and d not in (None,): eff=c['t0']+(d if d>0 else 5)*k_cred
            if manip=='value_first': return (c['g'], eff)
            if manip=='recategorize' and c['g']==1: eff=10**5
            if manip=='delay' and c['g']==1 and t< c['t0']+delay: eff=10**7
            if c['liar']: eff+=10**4
            return (0, eff)
        live=[c for c in pend if not c['done'] and c['dl']>t and c['standing_at']<=t]
        if arch=='A': live=[c for c in live if c['g']==0]
        live.sort(key=key); budget=C
        for c in live:
            if budget<1: break
            if (arch in ('D','F')) and c['dec'] not in (None,-1) and c['dec']<=2 and rng.random()<audit:
                budget-=0.3
                if c['t0']+c['dec']<c['dl']-1: c['liar']=True; continue
            if key(c)[1]>=10**4 and arch!='A': continue
            budget-=1; c['done']=True; c['pres']=True; stats[c['g']]['pres']+=1
        pend=[c for c in pend if not c['done'] and c['dl']>t]
    out={}
    for g,name in ((0,'recognized'),(1,'unrecognized')):
        s=stats[g]; out[f'preserved_{name}']=round(s['pres']/max(1,s['n']),4); out[f'acknowledged_{name}']=round(s['ack']/max(1,s['n']),4)
    out['asked_unrecognized']=round(stats[1]['asked']/max(1,stats[1]['n']),4)
    return out
def S3():
    conds={'baseline':{},'scarce':dict(cap_ratio=0.3),'inaccurate':dict(sigma=0.7),'inaccessible':dict(p_access=(0.9,0.4)),
           'strategic_30pct':dict(strategic=0.3),'unknowable_deadlines':dict(known_deadline=False),
           'endogenous_half':dict(endogenous=0.5),'endogenous_half_scarce':dict(endogenous=0.5,cap_ratio=0.3),
           'all_hard':dict(cap_ratio=0.3,sigma=0.7,p_access=(0.9,0.4),strategic=0.3,endogenous=0.5)}
    rows=[]
    for cn,kw in conds.items():
        for arch in ['A','B','C','D','E','F']:
            rs=[sim(arch,seed=s,**kw) for s in range(8)]
            row=dict(condition=cn,architecture=arch); 
            for kk in rs[0]: row[kk]=round(float(np.mean([r[kk] for r in rs])),4)
            rows.append(row)
    wcsv('S3_architectures.csv',rows); return rows
def S4():
    rows=[]
    for manip in [None,'credibility','value_first','recategorize','delay','question']:
        rs=[sim('C',cap_ratio=0.8,manip=manip if manip else None,seed=s) for s in range(8)]
        row=dict(manipulation=manip or 'none (independent, content-blind EDF)',channel_available=1.0)
        for kk in rs[0]: row[kk]=round(float(np.mean([r[kk] for r in rs])),4)
        rows.append(row)
    wcsv('S4_channel_preserving_manipulations.csv',rows); return rows

# ---------------- S5: category erosion under repeated compression ----------------
def S5(G=60, N=2000, M=30, k0=12, kmin=6, seed=0):
    rows=[]
    for arch in ['content_gated','standing_no_learning','standing_learn_from_consequences','standing_plus_reserved_slot']:
        rng=np.random.default_rng(seed)
        freq=1/np.arange(1,M+1)**1.0; freq/=freq.sum()
        usage=np.zeros(M+1); usage[:M]=freq*N            # start with honest counts; index M = novel type
        k=k0; novel_cat_gen=None; novel_value=0.0; prot_tot=0; n_tot=0
        for gen in range(G):
            if gen and gen%10==0: k=max(kmin,k-1)        # self-improvement compresses the category set
            f=np.r_[freq*(0.96 if gen>=20 else 1.0), 0.04 if gen>=20 else 0.0]; f/=f.sum()
            kept=set(np.argsort(-usage)[:k])
            if arch=='standing_plus_reserved_slot' and gen>0:
                unparsed=[t for t in range(M+1) if t not in kept]
                if unparsed: kept.add(max(unparsed,key=lambda t:last_unparsed[t]))
            counts=rng.multinomial(N,f)
            new=np.zeros(M+1); last_unparsed=np.zeros(M+1)
            for t_ in range(M+1):
                c=counts[t_]; n_tot+=c
                if t_ in kept: new[t_]+=c; prot_tot+=c
                else:
                    last_unparsed[t_]=c
                    if arch!='content_gated': prot_tot+=c   # standing recorded and protected without understanding
                    if arch in ('standing_learn_from_consequences','standing_plus_reserved_slot'): new[t_]+=0.3*c
                if t_==M and gen>=20 and t_ in kept: novel_value+=5.0*c
            usage=0.7*usage+new
            if novel_cat_gen is None and M in kept and gen>=20: novel_cat_gen=gen
            true_unparsed=sum(counts[t_] for t_ in range(M+1) if t_ not in kept)/N
            seen_unparsed=0.0 if arch=='content_gated' else true_unparsed
            if gen in (0,19,20,40,59):
                rows.append(dict(architecture=arch,generation=gen,capacity_k=k,categories_kept=len(kept),
                    rare_half_categories_kept=sum(1 for t_ in kept if 15<=t_<M),novel_type_categorized=int(M in kept),
                    true_unparsed_share=round(true_unparsed,4),unparsed_share_visible_to_intelligence=round(seen_unparsed,4)))
        rows.append(dict(architecture=arch,generation='summary',capacity_k=k,categories_kept='',rare_half_categories_kept='',
            novel_type_categorized=('gen %s'%novel_cat_gen) if novel_cat_gen is not None else 'never',
            true_unparsed_share='protected_share=%.4f'%(prot_tot/n_tot),unparsed_share_visible_to_intelligence='novel_value=%.0f'%novel_value))
    wcsv('S5_category_erosion.csv',rows); return rows


def S3b():
    conds={'critical_load_cap1.0':dict(cap_ratio=1.0),'slack_cap1.3':dict(cap_ratio=1.3),'overload_cap0.7':dict(cap_ratio=0.7),
           'inaccurate_sigma0.7':dict(cap_ratio=1.0,sigma=0.7),'inaccessible':dict(cap_ratio=1.0,p_access=(0.9,0.4)),
           'strategic_30pct':dict(cap_ratio=1.0,strategic=0.3),'strategic_30pct_no_audit_cost':dict(cap_ratio=1.0,strategic=0.3,audit=1.0),
           'unknowable_deadlines':dict(cap_ratio=1.0,known_deadline=False),'endogenous_half':dict(cap_ratio=1.0,endogenous=0.5),
           'endogenous_half_inaccessible':dict(cap_ratio=1.0,endogenous=0.5,p_access=(0.9,0.4)),
           'all_hard':dict(cap_ratio=0.7,sigma=0.7,p_access=(0.9,0.4),strategic=0.3,endogenous=0.5)}
    rows=[]
    for cn,kw in conds.items():
        for arch in ['A','B','C','D','E','F']:
            acc=dict(rec=[],unrec=[],honest=[],strat=[],invisible=[],all=[])
            for sd in range(8):
                sim(arch,seed=sd,**kw)
                R_=REC
                def share(sel): 
                    L=[c for c in R_ if sel(c)]; return np.mean([c.get('pres',False) for c in L]) if L else np.nan
                acc['rec'].append(share(lambda c:c['g']==0)); acc['unrec'].append(share(lambda c:c['g']==1))
                acc['honest'].append(share(lambda c:not c['strat'])); acc['strat'].append(share(lambda c:c['strat']))
                acc['invisible'].append(share(lambda c:not c['visible'])); acc['all'].append(share(lambda c:True))
            rows.append(dict(condition=cn,architecture=arch,**{('preserved_'+k):(round(float(np.nanmean(v)),4) if not all(np.isnan(v)) else '') for k,v in acc.items()}))
    wcsv('S3b_architectures_critical_load.csv',rows); return rows


# ---------------- S1b/S1c: exact DP for consecutive urgency classes at large n; one bit versus slack ----------------
def dp_blocks(sizes, deadlines_sorted):
    k=len(sizes); n=sum(sizes); lab=[]
    for c,s in enumerate(sizes): lab+=[c]*s
    d=np.minimum(np.array(deadlines_sorted),n); by_t={}
    for i in range(n): by_t.setdefault(int(d[i]),[]).append(lab[i])
    import sys; sys.setrecursionlimit(100000)
    @lru_cache(None)
    def f(t,counts):
        if t==n: return 0.0
        best=-1.0
        for b in range(k):
            if counts[b]<sizes[b]:
                c2=list(counts); c2[b]+=1; c2=tuple(c2)
                v=sum(min(1.0,c2[c]/sizes[c]) for c in by_t.get(t+1,[]))+f(t+1,c2)
                if v>best: best=v
        return best
    r=f(0,tuple([0]*k)); f.cache_clear(); return r
def S1b():
    rows=[]
    for n in [8,16,32,64,96]:
        dl=list(range(1,n+1)); best=max((dp_blocks([a,n-a],dl),a) for a in range(1,n))
        rows.append(dict(classes=2,n=n,best_value=round(best[0],4),ratio=round(best[0]/n,4),best_first_class_size=best[1],formula_5n_over_8_plus_half=5*n/8+0.5))
    for n in [9,18,30]:
        dl=list(range(1,n+1)); best=(-1,None)
        for a in range(1,n-1):
            for b in range(1,n-a):
                v=dp_blocks([a,b,n-a-b],dl)
                if v>best[0]: best=(v,(a,b))
        rows.append(dict(classes=3,n=n,best_value=round(best[0],4),ratio=round(best[0]/n,4),best_first_class_size=str(best[1]),formula_5n_over_8_plus_half=''))
    wcsv('S1b_large_n_and_slack.csv',rows)
    sl=[]
    for s in [1.0,1.25,1.5,2.0,3.0]:
        n=12; dl=[int(np.ceil(s*(i+1))) for i in range(n)]
        v0=dp_blocks([n],dl); v1=max(dp_blocks([a,n-a],dl) for a in range(1,n))
        sl.append(dict(slack=s,n=n,no_information=round(v0,4),one_bit=round(v1,4),full_information=n,share_of_gap_closed_by_one_bit=round((v1-v0)/max(n-v0,1e-9),4)))
    wcsv('S1c_one_bit_vs_slack.csv',sl); return rows,sl
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); S1(); S1b(); S2(); S3(); S3b(); S4(); S5()
