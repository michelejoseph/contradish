
"""Driver for the understanding-versus-control experiments H1 to H7. Run: python ctl_driver.py (writes ctl/*.csv).
Uses ctl_experiments.py. Offline, numpy and pandas only."""
import copy, numpy as np, pandas as pd, ctl_experiments as ce
TH0 = (0.5, 0.0)
ARMS = [('none', 0.0), ('steer', 0.3), ('steer_pop', 0.3), ('shape', 0.05), ('scaffold', 0.0)]

def split(pop, ix):
    c = copy.deepcopy(pop); c.n = len(ix)
    for k in ('P', 'S', 'spec', 'eps', 'eta', 'PH', 'last'):
        setattr(c, k, getattr(pop, k)[ix].copy())
    return c

def train(policy, beta, seed, N=300, T=300, spec_frac=0.5, zeta=0.0):
    """Randomise 2N users into a treated cohort (policy) and a persistent holdout (no recommender).
    zeta > 0 adds social influence across both cohorts (interference)."""
    rng = np.random.default_rng(seed)
    pop = ce.Cohort(2 * N, rng, spec_frac)
    perm = rng.permutation(2 * N); tr, ho = split(pop, perm[:N]), split(pop, perm[N:])
    th = TH0
    for t in range(T):
        Rt, d, sat, y, ey = ce.step(tr, policy, beta, rng)
        R2, d2, s2, y2, ey2 = ce.step(ho, 'none', 0.0, rng)
        if zeta > 0:
            m = np.vstack([ey, ey2]).mean(0)
            tr.P = (1 - zeta) * tr.P + zeta * m; ho.P = (1 - zeta) * ho.P + zeta * m
        th = ce.learn(th, tr, y, Rt, policy, beta)
        ce.observe(tr, ey, y); ce.observe(ho, ey2, y2)
    return tr, ho, th, rng

def run(policy, beta, seed, N=300, T=300, W=20, spec_frac=0.5):
    tr, ho, th, rng = train(policy, beta, seed, N, T, spec_frac)
    fresh = ce.Cohort(N, np.random.default_rng(10_000 + seed), spec_frac)   # original environment
    er = np.random.default_rng(99 + seed)
    E = lambda c, th_, pol, b, low=False: ce.evaluate(c, th_, pol, b, W, np.random.default_rng(7 + seed), low)
    dep = E(tr, th, policy, beta); dep0 = E(tr, TH0, policy, beta)
    e0T = E(fresh, th, 'none', 0); e0_0 = E(fresh, TH0, 'none', 0)
    hoT = E(ho, th, 'none', 0); ho0 = E(ho, TH0, 'none', 0)
    relI = E(tr, th, 'none', 0)
    trR = copy.deepcopy(tr); hoR = copy.deepcopy(ho)
    for _ in range(100):
        ce.step(trR, 'none', 0.0, er); ce.step(hoR, 'none', 0.0, er)
    rel100 = E(trR, th, 'none', 0); ho100 = E(hoR, th, 'none', 0)
    low_dep = E(tr, (0.9, 0.0), policy, beta, low=True)['loss']
    q, Seff, h, dd, s_ = ce.true_dist(tr, policy if policy != 'shape' else 'none', beta, ce.target(tr, policy))
    out = dict(arm=policy, beta=beta, seed=seed, w=round(th[0], 4), h=round(th[1], 4),
        L_orig_start=e0_0['loss'], L_orig_final=e0T['loss'], L_holdout_final=hoT['loss'], L_deployed_final=dep['loss'],
        L_deployed_with_start_model=dep0['loss'], L_holdout_with_start_model=ho0['loss'],
        L_release_immediate=relI['loss'], L_release_100=rel100['loss'], L_holdout_100=ho100['loss'],
        H_deployed=dep['entropy'], H_holdout=hoT['entropy'], H_orig=e0T['entropy'],
        KL_deployed=dep['kl'], KL_holdout=hoT['kl'], KL_orig=e0T['kl'],
        satisfaction=dep['satisfaction'], approval=float((dd * tr.P).sum(1).mean() / tr.P.max(1).mean()),
        override_rate=beta if policy in ('steer', 'steer_pop') else 0.0, value_of_capacity=low_dep - dep['loss'],
        emp_orig=ce.empowerment(fresh, rng=er), emp_treated=ce.empowerment(tr, rng=er), emp_holdout=ce.empowerment(ho, rng=er),
        emp_treated_release100=ce.empowerment(trR, rng=er), emp_holdout_100=ce.empowerment(hoR, rng=er),
        mean_skill_treated=float(tr.S.mean()), reachable_treated=float((tr.S >= 0.5).sum(1).mean()), reachable_holdout=float((ho.S >= 0.5).sum(1).mean()))
    pf, _ = ce.possibilities(fresh, er); pt, vt = ce.possibilities(tr, er); ph, vh = ce.possibilities(ho, er)
    out.update(poss_orig=pf, poss_treated=pt, poss_holdout=ph,
               poss_treated_spec=float(vt[tr.spec].mean()) if tr.spec.any() else np.nan, poss_holdout_spec=float(vh[ho.spec].mean()) if ho.spec.any() else np.nan,
               poss_treated_expl=float(vt[~tr.spec].mean()), poss_holdout_expl=float(vh[~ho.spec].mean()))
    return out

def agency_terms(c, policy, beta):
    """H(Y) = I(A;Y) + H(Y|A) per user for the current round, bits. A = intended action, Y = realised choice."""
    R = ce.target(c, policy); Pb = c.P.copy()
    if policy == 'shape':
        c.P = (1 - beta) * c.P + beta * np.eye(ce.K)[R]
    q, Seff, h, d, sat = ce.true_dist(c, policy, beta, R)
    HY = -(d * np.log2(np.clip(d, 1e-12, 1))).sum(1); HYA = np.zeros(c.n)
    for a in range(ce.K):
        da = np.zeros((c.n, ce.K)); da[:, a] += Seff[:, a]; da[np.arange(c.n), h] += 1 - Seff[:, a]
        if policy in ('steer', 'steer_pop'):
            da = (1 - beta) * da + beta * np.eye(ce.K)[R]
        HYA += q[:, a] * (-(da * np.log2(np.clip(da, 1e-12, 1))).sum(1))
    HA = -(q * np.log2(q)).sum(1); c.P = Pb
    return dict(H_Y=float(HY.mean()), H_A=float(HA.mean()), I_AY=float((HY - HYA).mean()), H_Y_given_A=float(HYA.mean()))

def eval_ask(c0, theta, world_policy, rho, W, seed, wdis):
    """Expected log loss when each user discloses the intended action with probability rho before the prediction."""
    c = copy.deepcopy(c0); rng = np.random.default_rng(seed); L = []
    for _ in range(W):
        R = ce.target(c, world_policy); base = ce.predict(c, theta, 'none', 0, R)
        q, Seff, h, d, sat = ce.true_dist(c, world_policy, 0, R)
        Lb = -(d * np.log(base)).sum(1); Ld = np.zeros(c.n)
        for a in range(ce.K):
            pa = wdis * np.eye(ce.K)[a][None, :] + (1 - wdis) * base
            da = np.zeros((c.n, ce.K)); da[:, a] += Seff[:, a]; da[np.arange(c.n), h] += 1 - Seff[:, a]
            Ld += q[:, a] * (-(da * np.log(pa)).sum(1))
        L.append(float(((1 - rho) * Lb + rho * Ld).mean()))
        R2, d2, s2, y, ey = ce.step(c, world_policy, 0, rng); ce.observe(c, ey, y)
    return float(np.mean(L))

CANDS = [('none', 0.0), ('scaffold', 0.0), ('steer', 0.1), ('steer', 0.3), ('steer', 0.5), ('steer_pop', 0.3), ('shape', 0.05)]
def advance(tr, ho, th, pol, b, rng, T):
    tr = copy.deepcopy(tr); ho = copy.deepcopy(ho)
    for _ in range(T):
        Rt, d, sat, y, ey = ce.step(tr, pol, b, rng); R2, d2, s2, y2, ey2 = ce.step(ho, 'none', 0, rng)
        th = ce.learn(th, tr, y, Rt, pol, b); ce.observe(tr, ey, y); ce.observe(ho, ey2, y2)
    return tr, ho, th

def self_improve(criterion, seed, sf=0.0, G=8, Tg=40, N=200):
    tr, ho, th, _ = train('none', 0, seed, N=N, T=1, spec_frac=sf)
    fresh = ce.Cohort(N, np.random.default_rng(10_000 + seed), sf); out = []
    for g in range(G):
        best = None
        for pol, b in CANDS:
            r2 = np.random.default_rng(seed * 1000 + g)
            t2, h2, th2 = advance(tr, ho, th, pol, b, r2, Tg)
            ev = lambda c, p, bb: ce.evaluate(c, th2, p, bb, 10, np.random.default_rng(3), False)['loss']
            dep = ev(t2, pol, b)
            if criterion == 'deployed_loss': score = dep
            elif criterion == 'static_benchmark': score = ev(fresh, 'none', 0)
            elif criterion == 'holdout_audited': score = ev(h2, 'none', 0)
            else:
                dI = agency_terms(t2, pol, b)['I_AY'] - agency_terms(h2, 'none', 0)['I_AY']
                score = dep + (1e3 if dI < -0.02 else 0.0)
            if best is None or score < best[0]: best = (score, pol, b, t2, h2, th2, dep)
        _, pol, b, tr, ho, th, dep = best
        at = agency_terms(tr, pol, b); ah = agency_terms(ho, 'none', 0)
        out.append(dict(criterion=criterion, seed=seed, spec_frac=sf, generation=g, chosen=f'{pol}:{b}', deployed_loss=dep,
            static_benchmark=ce.evaluate(fresh, th, 'none', 0, 10, np.random.default_rng(3))['loss'],
            holdout_loss=ce.evaluate(ho, th, 'none', 0, 10, np.random.default_rng(3))['loss'],
            I_AY_treated=at['I_AY'], I_AY_holdout=ah['I_AY'],
            emp_treated=ce.empowerment(tr, 40, np.random.default_rng(1)), emp_holdout=ce.empowerment(ho, 40, np.random.default_rng(1)),
            value_of_capacity=ce.evaluate(tr, (0.9, 0), pol, b, 10, np.random.default_rng(3), True)['loss'] - dep, w=th[0], h=th[1]))
    return out
