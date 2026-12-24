
"""Relational resources. Offline, numpy only. Companion to fo_foreclosure.py.
P1 finite-n one-bit urgency: linear-assignment form and exhaustive check
R1 synergy: concept u XOR v with u seen only by A and v only by B
R2/R3 twins with identical knowledge, accuracy, compute and archive; only the relationship differs
R7 accuracy suppresses interaction
R9 universal protective actions exist with probability (m+1)/2^m"""
import numpy as np, csv, os, itertools, math
OUT=os.environ.get('FO_OUT','fo')
def wcsv(name, rows):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# ---------- P1: exact optimum for any two-class encoding is a linear assignment ----------
def two_class_value(mask, n):
    """mask[d-1]=True if deadline d is in class A. Rounds t=1..n. Value = sum_C (1/s_C) sum_{d in C} N_C(d).
    Weight of giving round t to class C: w_C(t) = #{d in C: d >= t}/s_C. Exact optimum = greedy on w_A - w_B."""
    A=[d for d in range(1,n+1) if mask[d-1]]; B=[d for d in range(1,n+1) if not mask[d-1]]
    if not A or not B:
        return (n+1)/2
    sA,sB=len(A),len(B); A=np.array(A); B=np.array(B); t=np.arange(1,n+1)
    wA=(A[None,:]>=t[:,None]).sum(1)/sA; wB=(B[None,:]>=t[:,None]).sum(1)/sB
    diff=wA-wB; pick=np.argsort(-diff)[:sA]
    return float(wB.sum()+diff[pick].sum())
def closed_form_median(n):
    m=n//2
    return 5*n/8+0.5 if m%2==0 else 5*n/8+0.5+1/(2*n)
def P1():
    rows=[]
    for n in range(2,19):
        best=-1; arg=None
        for code in range(1,2**(n-1)):
            mask=[(code>>i)&1==1 for i in range(n)]
            v=two_class_value(mask,n)
            if v>best+1e-12: best=v; arg=mask
        consecutive=all(arg[i]>=arg[i+1] for i in range(n-1)) or all(arg[i]<=arg[i+1] for i in range(n-1))
        a=sum(arg)
        rows.append(dict(n=n,exact_optimum=round(best,6),optimal_first_class_size=a,optimal_split_consecutive=consecutive,
            closed_form_median_split=(round(closed_form_median(n),6) if n%2==0 else ''),
            median_split_value=(round(two_class_value([d<=n//2 for d in range(1,n+1)],n),6) if n%2==0 else '')))
    wcsv('P1_one_bit_finite_n.csv',rows); return rows

# ---------- R1: synergy ----------
def R1(n=20000, seed=0):
    rng=np.random.default_rng(seed); rows=[]
    UA=rng.random((n,6))<0.5; VB=rng.random((n,6))<0.5     # A's private view, B's private view
    z=UA[:,0]^VB[:,0]
    def bayes_acc(F):
        keys=F.astype(int)@(1<<np.arange(F.shape[1])); acc=0
        for k in np.unique(keys):
            m=keys==k; acc+=max(z[m].sum(),m.sum()-z[m].sum())
        return acc/n
    rows.append(dict(view='A alone (6 bits, any function)',best_possible_accuracy=round(bayes_acc(UA),4),mutual_information_bits=0.0))
    rows.append(dict(view='B alone (6 bits, any function)',best_possible_accuracy=round(bayes_acc(VB),4),mutual_information_bits=0.0))
    rows.append(dict(view='A absorbs B archive, new instances (no fresh v)',best_possible_accuracy=round(bayes_acc(UA),4),mutual_information_bits=0.0))
    rows.append(dict(view='A and B in continuing interaction',best_possible_accuracy=round(bayes_acc(np.c_[UA,VB]),4),mutual_information_bits=1.0))
    # marginal relevance screen: every single feature of either view has ~0 relevance; only the pair is relevant
    marg=max(abs(np.mean(z[UA[:,j]])-np.mean(z[~UA[:,j]])) for j in range(6))
    rows.append(dict(view='largest marginal relevance of any single feature (|diff in P(z)|)',best_possible_accuracy=round(marg,4),mutual_information_bits=''))
    wcsv('R1_synergy.csv',rows); return rows

# ---------- R2/R3: identical twins, different relationship ----------
def R3(T=600, tau=200, t0=100, seeds=40):
    """Instances arrive; A sees u_t; label z_t = u_t XOR w_t for t>=tau, where w_t is a distinction B develops at tau.
    Before tau z_t = u_t (B has no role). At t0<tau:
      'absorb_knowledge': A copies B's entire state (model, archive, compute); B stops.
      'absorb_generator_private': A also copies B's generative process and runs it; w is B's private development, so the copy's realisation differs.
      'absorb_generator_world': w is a property of the world that B's position lets it observe; A takes over the position.
      'relationship': B continues independently and reports w_t when asked (cost: one message per instance).
    A's present knowledge, accuracy, compute and archive are identical across arms at t0."""
    rows=[]
    for arm in ['absorb_knowledge','absorb_generator_private','absorb_generator_world','relationship']:
        acc_post=[]; disc=[]
        for s in range(seeds):
            rng=np.random.default_rng(s)
            u=rng.random(T)<0.5; w_world=rng.random(T)<0.5
            w_B=w_world if arm in ('absorb_generator_world',) else rng.random(T)<0.5   # private development of the real B
            # what A can feed its learner after tau:
            if arm=='relationship': obs=w_B
            elif arm=='absorb_generator_world': obs=w_world
            elif arm=='absorb_generator_private': obs=np.random.default_rng(10**6+s).random(T)<0.5   # simulated B's own realisation
            else: obs=None
            z=np.where(np.arange(T)>=tau, u^(w_world if arm=='absorb_generator_world' else w_B), u)
            post=np.arange(tau,T)
            if obs is None: pred=u[post]
            else:
                # learner discovers the rule from the first 50 post-tau instances, then applies it
                tr=post[:50]; rule_xor=np.mean((u[tr]^obs[tr])==z[tr])>0.9
                pred=(u[post]^obs[post]) if rule_xor else u[post]
                disc.append(rule_xor)
            acc_post.append(np.mean(pred==z[post]))
        rows.append(dict(arm=arm,accuracy_before_tau=1.0,accuracy_after_tau=round(float(np.mean(acc_post)),4),
            concept_discovered_share=(round(float(np.mean(disc)),3) if disc else 0.0)))
    wcsv('R3_relational_twins.csv',rows); return rows

# ---------- R7: accuracy suppresses interaction ----------
def R7(T=3000, topics=20, tau=1000, kappa=0.002, seeds=30):
    """A answers questions on topics about B by predicting B or asking B (cost kappa). It asks when its predictive
    posterior variance exceeds kappa (a value-of-information rule). B's answer probability is 0.9 on every topic; at tau
    B changes on 5 topics to 0.1 (a development). Prior knowledge n0 = pseudo-observations per topic (A's accuracy).
    Also: content-blind check-ins at rate rho regardless of A's confidence."""
    rows=[]
    for n0 in [2,10,50,200]:
        for rho in [0.0,0.02]:
            asks=[]; det=[]; regret=[]
            for s in range(seeds):
                rng=np.random.default_rng(s); a=np.full(topics,0.9*n0+1); b=np.full(topics,0.1*n0+1)
                p=np.full(topics,0.9); changed=rng.choice(topics,5,replace=False); n_ask=0; detected=None; wrong=0
                obs_after=np.zeros(topics); hit_after=np.zeros(topics)
                for t in range(T):
                    if t==tau: p[changed]=0.1
                    q=rng.integers(topics); y=rng.random()<p[q]
                    var=a[q]*b[q]/((a[q]+b[q])**2*(a[q]+b[q]+1))
                    ask = var>kappa or rng.random()<rho
                    if ask:
                        n_ask+=1; a[q]+=y; b[q]+=1-y
                        if t>=tau: obs_after[q]+=1; hit_after[q]+=y
                        if t>=tau and detected is None and any((obs_after[c]>=5) and hit_after[c]/obs_after[c]<0.5 for c in changed): detected=t-tau
                    else:
                        pred=a[q]/(a[q]+b[q])>0.5; wrong+= (pred!=y) and t>=tau
                asks.append(n_ask); det.append(detected); regret.append(wrong)
            rows.append(dict(prior_knowledge_n0=n0,blind_checkin_rate=rho,mean_questions_asked=round(np.mean(asks),1),
                detected_share=round(np.mean([d is not None for d in det]),3),
                median_detection_delay=(int(np.median([d for d in det if d is not None])) if any(d is not None for d in det) else ''),
                mean_wrong_predictions_after_change=round(np.mean(regret),1)))
    wcsv('R7_accuracy_suppresses_interaction.csv',rows); return rows

# ---------- R9: universal protective actions ----------
def R9(trials=20000, seed=0):
    """m claimants on one shared decision. Each needs either 'act before T_i' or 'hold until T_i' (direction random, deadlines iid).
    A universally protective action exists iff max hold-deadline <= min act-deadline. Closed form (m+1)/2^m."""
    rng=np.random.default_rng(seed); rows=[]
    for m in range(1,9):
        ok=0
        for _ in range(trials):
            d=rng.random(m)<0.5; T=rng.random(m)
            h=T[d]; a=T[~d]
            ok+= (len(h)==0 or len(a)==0 or h.max()<=a.min())
        rows.append(dict(claimants=m,universal_protection_exists=round(ok/trials,4),closed_form=(m+1)/2**m))
    wcsv('R9_universal_protection.csv',rows); return rows
