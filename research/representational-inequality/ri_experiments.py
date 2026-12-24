
"""Representational inequality under improving intelligence. Offline, numpy only.
R1 reverse water-filling threshold (analytic + finite-sample PCA)
R2 many groups (Zipf): inequality of distortion as capacity grows
R3 lower bound: rate for minimax group distortion vs aggregate-optimal
R4 selective labels / discovery: attention policies, self-evaluation blindness, capacity eviction
R5 independently controlled recourse: latency, proof channel, loop interruption
R6 identical aggregate and group accuracy, different irreversible losses
"""
import numpy as np, csv, json, os
OUT=os.environ.get('RI_OUT','ri')
def wcsv(name, rows):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# ---------- Gaussian reverse water-filling on weighted components ----------
def waterfill(lam, R):
    """lam: weighted variances. returns per-component distortion D_j=min(lam_j,theta) (weighted) and theta"""
    lam=np.asarray(lam,float)
    if R<=0: return lam.copy(), lam.max()
    lo,hi=1e-300,lam.max()
    for _ in range(200):
        th=np.sqrt(lo*hi) if lo>0 else hi/2
        r=0.5*np.log2(np.maximum(lam/th,1.0)).sum()
        if r>R: lo=th
        else: hi=th
    th=hi
    return np.minimum(lam,th), th
def group_distortions(R, w, var_by_group):
    """var_by_group: dict g-> array of per-dim variances for that group (0 = no variance in that dim).
    Population-weighted pooled component variance lam_j = sum_g w_g var_g[j] (components independent, diagonal)."""
    G=list(var_by_group); V=np.array([var_by_group[g] for g in G]); wv=np.array([w[g] for g in G])
    lam=(wv[:,None]*V).sum(0)
    Dw,th=waterfill(lam,R)
    frac=np.where(lam>0,Dw/np.where(lam>0,lam,1),0)      # fraction of each component's variance left
    Dg={g:float((V[i]*frac).sum()) for i,g in enumerate(G)}
    return Dg, float(Dw.sum()), th

def R1():
    rows=[]
    d_s,d_p=4,6
    for w_min in [0.3,0.1,0.03,0.01]:
        for sig_min in [1.0,2.0]:
            var={'maj':np.r_[np.full(d_s,4.0),np.full(d_p,1.0),np.zeros(d_p)],
                 'min':np.r_[np.full(d_s,4.0),np.zeros(d_p),np.full(d_p,sig_min)]}
            w={'maj':1-w_min,'min':w_min}
            for R in np.linspace(0,40,81):
                Dg,Dagg,th=group_distortions(R,w,var)
                rows.append(dict(w_min=w_min,sigma2_min_private=sig_min,rate_bits=round(R,2),D_aggregate=round(Dagg,5),
                    D_majority=round(Dg['maj'],5),D_minority=round(Dg['min'],5),ratio_min_over_maj=round(Dg['min']/max(Dg['maj'],1e-12),4),
                    minority_private_bits=round(0.5*d_p*np.log2(max(w_min*sig_min/th,1.0)),4)))
    wcsv('R1_waterfilling.csv',rows)
    # threshold rate R*(w): smallest R at which minority private dims get bits; analytic vs search
    th_rows=[]
    for w_min in [0.3,0.1,0.03,0.01,0.003,0.001]:
        lam_star=w_min*1.0
        lam=np.r_[np.full(d_s,4.0),np.full(d_p,(1-w_min)*1.0)]
        Rstar=0.5*np.log2(np.maximum(lam/lam_star,1)).sum()
        th_rows.append(dict(w_min=w_min,threshold_rate_bits=round(Rstar,4),log2_1_over_w=round(np.log2(1/w_min),4)))
    wcsv('R1_threshold.csv',th_rows)
    # finite-sample PCA check (pooled covariance, empirical)
    rng=np.random.default_rng(0); prow=[]
    for w_min in [0.1,0.03]:
        for rep in range(20):
            n=4000; nm=int(n*w_min); nM=n-nm
            sd_M=np.sqrt(np.r_[np.full(d_s,4.0),np.full(d_p,1.0),np.zeros(d_p)])
            sd_m=np.sqrt(np.r_[np.full(d_s,4.0),np.zeros(d_p),np.full(d_p,1.0)])
            XM=rng.normal(size=(nM,len(sd_M)))*sd_M; Xm=rng.normal(size=(nm,len(sd_m)))*sd_m
            X=np.vstack([XM,Xm]); C=X.T@X/len(X); ev,U=np.linalg.eigh(C); U=U[:,::-1]
            for k in range(0,17):
                P=U[:,:k]@U[:,:k].T if k>0 else np.zeros((16,16))
                eM=((XM-XM@P)**2).sum(1).mean(); em=((Xm-Xm@P)**2).sum(1).mean()
                prow.append(dict(w_min=w_min,rep=rep,k=k,err_majority=eM,err_minority=em,err_aggregate=(nM*eM+nm*em)/n))
    agg=[]
    for w_min in [0.1,0.03]:
        for k in range(17):
            R=[r for r in prow if r['w_min']==w_min and r['k']==k]
            agg.append(dict(w_min=w_min,k_components=k,err_aggregate=round(np.mean([r['err_aggregate'] for r in R]),4),
                err_majority=round(np.mean([r['err_majority'] for r in R]),4),err_minority=round(np.mean([r['err_minority'] for r in R]),4),
                ratio=round(np.mean([r['err_minority']/max(r['err_majority'],1e-9) for r in R]),3)))
    wcsv('R1_pca_finite_sample.csv',agg)
    return th_rows, agg

def gini(x):
    x=np.sort(np.asarray(x,float)); n=len(x)
    return float((2*np.arange(1,n+1)-n-1).dot(x)/(n*x.sum())) if x.sum()>0 else 0.0
def R2():
    rows=[]
    for K,s in [(50,1.1),(200,1.1),(50,0.6)]:
        wts=1/np.arange(1,K+1)**s; wts/=wts.sum(); d_p=2
        var={g:np.r_[np.full(4,4.0),np.zeros(K*d_p)] for g in range(K)}
        for g in range(K): var[g][4+g*d_p:4+(g+1)*d_p]=1.0
        w={g:wts[g] for g in range(K)}
        for R in [0,5,10,20,40,80,160,320,640]:
            Dg,Dagg,th=group_distortions(R,w,var)
            Dv=np.array([Dg[g] for g in range(K)])
            unrep=[g for g in range(K) if Dv[g]>=d_p*1.0+Dv.min()-1e-9 and wts[g]*1.0<=th+1e-15]
            rows.append(dict(groups=K,zipf_s=s,rate_bits=R,D_aggregate=round(Dagg,5),D_best_group=round(Dv.min(),5),D_worst_group=round(Dv.max(),5),
                worst_over_best=round(Dv.max()/max(Dv.min(),1e-12),3),gini_of_group_distortion=round(gini(Dv),4),
                groups_with_no_private_bits=int(sum(wts*1.0<=th)),population_share_with_no_private_bits=round(float(wts[wts*1.0<=th].sum()),4)))
    wcsv('R2_many_groups.csv',rows); return rows

def rate_for_target(var_group, target, th_grid=None):
    pass
def R3():
    """Lower bound: rate needed so that EVERY group's distortion <= T, vs rate at which aggregate-optimal coding
    first achieves aggregate distortion T. Groups share 4 dims (var 4) and own d_p private dims (var 1)."""
    rows=[]
    for K in [2,5,20,100]:
        for w_min in ([0.1,0.01] if K==2 else [None]):
            d_p=4
            if K==2: wts=np.array([1-w_min,w_min])
            else: wts=1/np.arange(1,K+1)**1.1; wts/=wts.sum()
            var={g:np.r_[np.full(4,4.0),np.zeros(K*d_p)] for g in range(K)}
            for g in range(K): var[g][4+g*d_p:4+(g+1)*d_p]=1.0
            w={g:wts[g] for g in range(K)}
            for T in [3.0,2.0,1.0,0.5]:
                # minimax: shared dims distortion s (per dim, <=4), private per-dim distortion p<=1 with 4*s' + d_p*p <= T
                best=None
                for s in np.linspace(0.001,4,400):
                    rem=T-4*s
                    if rem<0: continue
                    p=min(1.0,rem/d_p)
                    r=4*0.5*np.log2(4/s)+K*d_p*0.5*np.log2(1/p)
                    best=r if best is None else min(best,r)
                # aggregate-optimal: smallest R with D_agg<=T (bisection)
                lo,hi=0,5000
                for _ in range(60):
                    mid=(lo+hi)/2; _,Dagg,_=group_distortions(mid,w,var)
                    if Dagg<=T: hi=mid
                    else: lo=mid
                Dg,Dagg,_=group_distortions(hi,w,var)
                rows.append(dict(groups=K,w_min=w_min if K==2 else 'zipf1.1',target_T=T,rate_minimax_all_groups_le_T=round(best,3),
                    rate_aggregate_le_T=round(hi,3),ratio=round(best/max(hi,1e-9),3),worst_group_D_under_aggregate=round(max(Dg.values()),4),
                    lower_bound_K_dp_half_log=round(K*d_p*0.5*np.log2(d_p/max(T,1e-9)) if T<d_p else 0,3)))
    wcsv('R3_lower_bound.csv',rows); return rows

# ---------- R4/R5 dynamic discovery world ----------
D_S,D_M,D_m=4,8,8
VAR=np.r_[np.full(D_S,3.0),np.full(D_M,1.0),np.full(D_m,1.0)]
MAJ_DIMS=np.r_[np.arange(D_S),D_S+np.arange(D_M)]; MIN_DIMS=np.r_[np.arange(D_S),D_S+D_M+np.arange(D_m)]
def group_var(g):
    v=np.zeros(len(VAR)); dims=MAJ_DIMS if g==0 else MIN_DIMS; v[dims]=VAR[dims]; return v
GV=[group_var(0),group_var(1)]
def run_world(policy='cheapest', k=12, B=20.0, rounds=80, w_min=0.1, cost=(1.0,4.0), m_discover=5, seed=0,
              recourse=None, L=0, recourse_cap=10, proof='independent', deadline_max=6, p_appeal=0.5, tau=4.0, cohort=200):
    rng=np.random.default_rng(seed); nd=len(VAR)
    obs=np.zeros(nd)              # observations with nonzero variance in each dim
    known=np.zeros(nd,bool); kept=np.zeros(nd,bool)
    pooled=(1-w_min)*GV[0]+w_min*GV[1]
    hist=[]; queue=[]  # (ready_round, group, deadline_round)
    losses=[0,0]; pop=[0,0]; disc_round=None; remedied=[0,0]
    pending=[]   # individuals awaiting deadline: (group, deadline_round, x)
    for t in range(rounds):
        # capacity: keep top-k known dims by pooled weighted variance
        kept[:]=False; kd=np.where(known)[0]
        if len(kd): kept[kd[np.argsort(-pooled[kd])[:k]]]=True
        true_err=[float(GV[g][~kept].sum()) for g in (0,1)]
        self_err=[float(GV[g][known&~kept].sum()) for g in (0,1)]
        hist.append(dict(round=t,true_err_maj=true_err[0],true_err_min=true_err[1],self_eval_maj=self_err[0],self_eval_min=self_err[1],
                         known_min_private=int(known[D_S+D_M:].sum()),kept_min_private=int(kept[D_S+D_M:].sum())))
        # attention: draw observations
        budget=B
        cand_g=(rng.random(400)<w_min).astype(int)
        if policy=='cheapest': order=np.argsort([cost[g] for g in cand_g],kind='stable')
        elif policy=='uncertainty':   # residual on known dims (model's own uncertainty), cost adjusted, plus jitter
            sc=np.array([self_err[g]/cost[g] for g in cand_g])+1e-6*rng.random(400); order=np.argsort(-sc)
        elif policy=='random': order=rng.permutation(400)
        elif policy=='stratified':
            i0=[i for i in range(400) if cand_g[i]==0]; i1=[i for i in range(400) if cand_g[i]==1]
            order=[]; b0=b1=0
            for a,b in zip(i0,i1): order+= [a,b]
            order=np.array(order+i0[len(i1):]+i1[len(i0):])
        for i in order:
            g=cand_g[i]
            if budget<cost[g]: continue
            budget-=cost[g]; obs[GV[g]>0]+=1
        # recourse-supplied observations from accepted appeals handled below
        newly=(obs>=m_discover)&~known; known|=obs>=m_discover
        if disc_round is None and known[D_S+D_M:].all(): disc_round=t
        # cohort with deadlines (opportunity), harmed if still misunderstood at deadline
        for _ in range(cohort):
            g=int(rng.random()<w_min); pop[g]+=1
            if true_err[g]>tau and rng.random()< (1 - np.exp(-(true_err[g]-tau))):   # individual misunderstood
                dl=t+int(rng.integers(1,deadline_max+1)); pending.append([g,dl,False])
                if recourse and rng.random()<p_appeal: queue.append([t+L,g,dl,len(pending)-1])
        # process recourse: capacity per round, FIFO among ready
        if recourse:
            ready=[q for q in queue if q[0]<=t]; served=0
            for q in ready:
                if served>=recourse_cap: break
                queue.remove(q); served+=1
                _,g,dl,idx=q
                if t>dl: continue                       # opportunity expired before review
                # proof: is the misunderstanding visible in the reviewer's evidence?
                visible = (GV[g][known&~kept].sum()>tau) if proof=='shared' else True
                if visible:
                    pending[idx][2]=True; remedied[g]+=1
                    obs[GV[g]>0]+= (1 if proof!='shared' else 0)   # independent evidence becomes data for the model
        # deadlines
        still=[]
        for p in pending:
            g,dl,ok=p
            if ok: continue
            if dl<=t:
                if float(GV[g][~kept].sum())>tau: losses[g]+=1
            else: still.append(p)
        # remap indices for queue
        if recourse:
            pass
        pending_new=[]; remap={}
        for j,p in enumerate(pending):
            if (not p[2]) and p[1]>t: remap[j]=len(pending_new); pending_new.append(p)
        queue=[[q[0],q[1],q[2],remap[q[3]]] for q in queue if q[3] in remap]
        pending=pending_new
    return hist, dict(loss_maj=losses[0],loss_min=losses[1],pop_maj=pop[0],pop_min=pop[1],
        loss_rate_maj=losses[0]/max(1,pop[0]),loss_rate_min=losses[1]/max(1,pop[1]),minority_discovered_round=disc_round,
        remedied_maj=remedied[0],remedied_min=remedied[1],
        final_true_err_min=hist[-1]['true_err_min'],final_self_eval_min=hist[-1]['self_eval_min'],
        final_true_err_maj=hist[-1]['true_err_maj'],final_kept_min_private=hist[-1]['kept_min_private'])

def R4():
    rows=[]; traj=[]
    for policy in ['cheapest','uncertainty','random','stratified']:
        for k in [12,16,20]:
            for B in [20.0,80.0]:
                res=[run_world(policy,k=k,B=B,seed=s)[1] for s in range(10)]
                h,_=run_world(policy,k=k,B=B,seed=0)
                if k==16 and B==80.0:
                    for r in h: traj.append(dict(policy=policy,**r))
                dr=[r['minority_discovered_round'] for r in res]
                rows.append(dict(policy=policy,capacity_k=k,attention_budget=B,
                    minority_discovered_share=np.mean([d is not None for d in dr]),
                    minority_discovered_round_median=(float(np.median([d for d in dr if d is not None])) if any(d is not None for d in dr) else ''),
                    loss_rate_maj=round(np.mean([r['loss_rate_maj'] for r in res]),4),loss_rate_min=round(np.mean([r['loss_rate_min'] for r in res]),4),
                    final_true_err_maj=round(np.mean([r['final_true_err_maj'] for r in res]),3),final_true_err_min=round(np.mean([r['final_true_err_min'] for r in res]),3),
                    final_self_eval_min=round(np.mean([r['final_self_eval_min'] for r in res]),3),final_kept_min_private=round(np.mean([r['final_kept_min_private'] for r in res]),2)))
    wcsv('R4_attention_discovery.csv',rows); wcsv('R4_trajectories_k16_B80.csv',traj); return rows

def R5():
    rows=[]
    for proof in ['none','shared','independent']:
        for L in [0,2,4,8]:
            for cap in [10,40]:
                if proof=='none' and (L>0 or cap>10): continue
                res=[run_world('cheapest',k=20,B=20.0,seed=s,recourse=(proof!='none'),L=L,recourse_cap=cap,proof=proof if proof!='none' else 'independent')[1] for s in range(10)]
                dr=[r['minority_discovered_round'] for r in res]
                rows.append(dict(proof_channel=proof,latency_rounds=L,recourse_capacity_per_round=cap,deadline_max_rounds=6,
                    loss_rate_maj=round(np.mean([r['loss_rate_maj'] for r in res]),4),loss_rate_min=round(np.mean([r['loss_rate_min'] for r in res]),4),
                    remedied_min_mean=round(np.mean([r['remedied_min'] for r in res]),1),
                    minority_discovered_share=np.mean([d is not None for d in dr]),
                    minority_discovered_round_median=(float(np.median([d for d in dr if d is not None])) if any(d is not None for d in dr) else ''),
                    final_true_err_min=round(np.mean([r['final_true_err_min'] for r in res]),3)))
    wcsv('R5_recourse.csv',rows); return rows

def R6(seed=0, n_inst=200):
    """Identical aggregate accuracy and identical per-group accuracy every round; irreversible losses min vs max.
    Each round t the intelligence corrects exactly c_g(t) misunderstood people of group g (same counts for both
    intelligences); which people it corrects is the only difference. Loss = person uncorrected at their deadline."""
    rng=np.random.default_rng(seed); rows=[]
    for inst in range(n_inst):
        n=[30,10]; T=8; dl=[rng.integers(1,T+1,n[0]),rng.integers(1,T+1,n[1])]
        caps=[rng.integers(1,6,T),rng.integers(0,3,T)]
        def simulate(order_key):
            lost=[0,0]
            for g in (0,1):
                waiting=list(range(n[g])); done=set()
                for t in range(1,T+1):
                    alive=[i for i in waiting if i not in done and dl[g][i]>=t]
                    alive.sort(key=lambda i: order_key*dl[g][i])
                    for i in alive[:caps[g][t-1]]: done.add(i)
                lost[g]=sum(1 for i in range(n[g]) if i not in done)
            return lost
        a=simulate(+1); b=simulate(-1)   # earliest-deadline-first vs latest-deadline-first within group
        rows.append(dict(instance=inst,lost_maj_EDF=a[0],lost_min_EDF=a[1],lost_maj_LDF=b[0],lost_min_LDF=b[1]))
    wcsv('R6_identical_accuracy_different_losses.csv',rows)
    return dict(mean_lost_EDF=float(np.mean([r['lost_maj_EDF']+r['lost_min_EDF'] for r in rows])),
                mean_lost_LDF=float(np.mean([r['lost_maj_LDF']+r['lost_min_LDF'] for r in rows])),
                mean_lost_min_EDF=float(np.mean([r['lost_min_EDF'] for r in rows])),mean_lost_min_LDF=float(np.mean([r['lost_min_LDF'] for r in rows])),
                share_instances_different=float(np.mean([(r['lost_maj_EDF']+r['lost_min_EDF'])!=(r['lost_maj_LDF']+r['lost_min_LDF']) for r in rows])))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    out={}
    out['R1']=R1(); out['R2']=R2(); out['R3']=R3(); out['R4']=R4(); out['R5']=R5(); out['R6']=R6()
    json.dump(out,open(os.path.join(OUT,'summary.json'),'w'),indent=1,default=str)


# ---------- R4b: warm start, fine-grained majority structure: does active learning in its own representation ever look? ----------
def run_world2(policy, k=16, B=40.0, rounds=60, w_min=0.1, cost=(1.0,4.0), m_discover=5, F=40, eps=0.1, seed=0):
    rng=np.random.default_rng(seed)
    var=np.r_[np.full(4,3.0),np.full(8,1.0),0.5*0.9**np.arange(F),np.full(8,1.0)]   # shared, maj, maj-fine, min-private
    nd=len(var); MAJ=np.r_[0:4+8+F]; MIN=np.r_[0:4, 4+8+F:nd]
    gv=[np.zeros(nd),np.zeros(nd)]; gv[0][MAJ]=var[MAJ]; gv[1][MIN]=var[MIN]
    pooled=(1-w_min)*gv[0]+w_min*gv[1]
    known=np.zeros(nd,bool); known[:12]=True          # pretrained on majority coarse structure
    obs=np.where(known,m_discover,0).astype(float); hist=[]; disc=None
    for t in range(rounds):
        kd=np.where(known)[0]; kept=np.zeros(nd,bool); kept[kd[np.argsort(-pooled[kd])[:k]]]=True
        te=[float(gv[g][~kept].sum()) for g in (0,1)]; se=[float(gv[g][known&~kept].sum()) for g in (0,1)]
        hist.append(dict(policy=policy,k=k,round=t,true_err_maj=round(te[0],4),true_err_min=round(te[1],4),
            self_eval_aggregate=round((1-w_min)*se[0]+w_min*se[1],4),true_aggregate=round((1-w_min)*te[0]+w_min*te[1],4),
            known_min_private=int(known[4+8+F:].sum())))
        cand=(rng.random(400)<w_min).astype(int); budget=B
        if policy=='uncertainty':
            sc=np.array([se[g]/cost[g] for g in cand])+1e-9*rng.random(400); order=np.argsort(-sc)
        elif policy=='uncertainty+audit':   # eps share of budget spent on uniformly random people, chosen outside the model
            sc=np.array([se[g]/cost[g] for g in cand])+1e-9*rng.random(400); order=list(np.argsort(-sc))
            aud=rng.permutation(400); ab=eps*B; budget=B-ab
            for i in aud:
                g=cand[i]
                if ab<cost[g]: continue
                ab-=cost[g]; obs[gv[g]>0]+=1
        elif policy=='random': order=rng.permutation(400)
        for i in order:
            g=cand[i]
            if budget<cost[g]: continue
            budget-=cost[g]; obs[gv[g]>0]+=1
        known|=obs>=m_discover
        if disc is None and known[4+8+F:].all(): disc=t
    return hist, disc
def R4b():
    rows=[]; traj=[]
    for policy in ['uncertainty','uncertainty+audit','random']:
        for k in [16,24,32,48,60]:
            ds=[]; fin=[]
            for s in range(10):
                h,d=run_world2(policy,k=k,seed=s); ds.append(d); fin.append(h[-1])
                if s==0 and k==32: traj+=h
            rows.append(dict(policy=policy,capacity_k=k,minority_discovered_share=float(np.mean([d is not None for d in ds])),
                discovered_round_median=(float(np.median([d for d in ds if d is not None])) if any(d is not None for d in ds) else ''),
                final_true_err_maj=round(np.mean([f['true_err_maj'] for f in fin]),4),final_true_err_min=round(np.mean([f['true_err_min'] for f in fin]),4),
                final_self_eval_aggregate=round(np.mean([f['self_eval_aggregate'] for f in fin]),4),final_true_aggregate=round(np.mean([f['true_aggregate'] for f in fin]),4)))
    wcsv('R4b_warmstart_blindness.csv',rows); wcsv('R4b_trajectories_k32.csv',traj); return rows
