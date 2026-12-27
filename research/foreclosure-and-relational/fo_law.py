
"""Generality of the inverse-population law. Offline, numpy only.
Claim tested: under aggregate-optimal allocation of representational resource, a group's distortion scales as w^-alpha
with alpha = D'(R)^2 / (D(R) D''(R)) (curvature index of its distortion-resource curve). alpha=1 only for log-linear curves."""
import numpy as np, csv, os
OUT=os.environ.get('FO_OUT','fo')
def wcsv(name, rows):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def lloyd_single(d, N, n=30000, iters=60, seed=0):
    """MSE per dimension of an N-point Lloyd quantizer for a standard d-dim Gaussian."""
    rng=np.random.default_rng(seed); X=rng.normal(size=(n,d))
    C=X[rng.choice(n,N,replace=False)].copy()
    for _ in range(iters):
        d2=((X[:,None,:]-C[None,:,:])**2).sum(-1); a=d2.argmin(1)
        for k in range(N):
            m=a==k
            if m.any(): C[k]=X[m].mean(0)
            else: C[k]=X[rng.integers(n)]
    d2=((X[:,None,:]-C[None,:,:])**2).sum(-1)
    return float(d2.min(1).mean()/d)
def L1_vq():
    """Two well-separated clusters (majority, minority) share a K-point codebook. Since clusters are separated,
    the optimal codebook splits into N_maj + N_min = K; we find the split exactly from measured single-cluster curves."""
    rows=[]
    for d in [1,2,4]:
        Ns=list(range(1,129))
        curve={N:lloyd_single(d,N,n=8000 if d<4 else 12000,iters=40,seed=N) for N in Ns}
        for K in [64,128]:
            for wmin in [0.3,0.1,0.03,0.01]:
                best=min(((1-wmin)*curve[K-m]+wmin*curve[m],m) for m in range(1,K))
                m=best[1]
                rows.append(dict(dim=d,codebook_K=K,w_min=wmin,codewords_min=m,codewords_maj=K-m,
                    D_min=round(curve[m],6),D_maj=round(curve[K-m],6),ratio=round(curve[m]/curve[K-m],4),
                    predicted_alpha=round(2/(d+2),4)))
    # fit alpha per (d,K): log ratio vs log(w_maj/w_min)
    fits=[]
    for d in [1,2,4]:
        for K in [64,128]:
            R=[r for r in rows if r['dim']==d and r['codebook_K']==K]
            xs=np.log([(1-r['w_min'])/r['w_min'] for r in R]); ys=np.log([r['ratio'] for r in R])
            a=np.polyfit(xs,ys,1)[0]
            fits.append(dict(dim=d,codebook_K=K,fitted_alpha=round(a,4),predicted_alpha_2_over_d_plus_2=round(2/(d+2),4),rate_currency_alpha=1.0))
    wcsv('L1_vq_codewords.csv',rows); wcsv('L1_vq_alpha_fit.csv',fits); return fits

def allocate(curves, w, total, grid=4000):
    """minimise sum_g w_g D_g(R_g) s.t. sum R_g = total, two groups, exact grid search"""
    Rs=np.linspace(1e-6,total-1e-6,grid)
    vals=[w[0]*curves[0](total-r)+w[1]*curves[1](r) for r in Rs]
    r=Rs[int(np.argmin(vals))]; return curves[0](total-r), curves[1](r)
def L2_curvature():
    rows=[]
    families={
      'exponential (bits, Gaussian MSE)': (lambda R: 2**(-2*R), 1.0),
      'exponential slower (p=1)':        (lambda R: 2**(-1*R), 1.0),
      'power law q=1 (codewords d=2, samples)': (lambda R: (1+R)**-1.0, 0.5),
      'power law q=0.5':                 (lambda R: (1+R)**-0.5, 1/3),
      'power law q=2 (codewords d=1)':   (lambda R: (1+R)**-2.0, 2/3),
      'super-exponential exp(-R^2/50)':  (lambda R: np.exp(-R**2/50), None)}
    for name,(D,pred) in families.items():
        for total in [20.0,60.0]:
            pts=[]
            for wmin in [0.3,0.1,0.03,0.01]:
                Dm,Dn=allocate([D,D],[1-wmin,wmin],total)
                pts.append((np.log((1-wmin)/wmin),np.log(Dn/Dm)))
            a=np.polyfit([p[0] for p in pts],[p[1] for p in pts],1)[0]
            rows.append(dict(curve=name,total_resource=total,fitted_alpha=round(a,4),predicted_alpha=('' if pred is None else round(pred,4))))
    wcsv('L2_curvature_index.csv',rows); return rows

def L3_shared():
    """Linear transform coding of a two-group Gaussian mixture under the test-channel model. The minority's
    distinctive direction overlaps a majority-private direction by angle theta (theta=90deg: disjoint)."""
    rows=[]
    for theta_deg in [90,60,30,10,0]:
        th=np.radians(theta_deg)
        for wmin in [0.3,0.1,0.03,0.01]:
            SM=np.diag([1,1,1,1,1.0,0.0]); v=np.array([0,0,0,0,np.cos(th),np.sin(th)])
            Sm=np.diag([1,1,1,1,0.0,0.0])+np.outer(v,v)
            S=(1-wmin)*SM+wmin*Sm; lam,U=np.linalg.eigh(S)
            def gd(R):
                lo,hi=1e-12,lam.max()
                for _ in range(200):
                    t=np.sqrt(lo*hi); r=0.5*np.log2(np.maximum(lam/t,1)).sum()
                    lo,hi=(t,hi) if r>R else (lo,t)
                frac=np.where(lam>1e-12,np.minimum(lam,hi)/np.maximum(lam,1e-12),0)
                return [float(sum(frac[j]*U[:,j]@Sg@U[:,j] for j in range(6))) for Sg in (SM,Sm)]
            Dm,Dn=gd(80.0)
            rows.append(dict(overlap_angle_deg=theta_deg,w_min=wmin,high_rate_ratio=round(Dn/Dm,4)))
    fits=[]
    for theta_deg in [90,60,30,10,0]:
        R=[r for r in rows if r['overlap_angle_deg']==theta_deg]
        a=np.polyfit(np.log([(1-r['w_min'])/r['w_min'] for r in R]),np.log([r['high_rate_ratio'] for r in R]),1)[0]
        fits.append(dict(overlap_angle_deg=theta_deg,fitted_alpha=round(a,4)))
    wcsv('L3_shared_directions.csv',rows); wcsv('L3_shared_alpha.csv',fits); return fits

def L4_objectives():
    """Objective sum_g w_g D_g^s (s=1 aggregate; s->inf approaches minimax) with exponential curves: alpha=1/s."""
    rows=[]
    D=lambda R: 2**(-2*R)
    for s in [1,2,4,8]:
        pts=[]
        for wmin in [0.3,0.1,0.03,0.01]:
            Rs=np.linspace(1e-6,40,20000)
            vals=(1-wmin)*D(40-Rs)**s+wmin*D(Rs)**s
            r=Rs[np.argmin(vals)]; pts.append((np.log((1-wmin)/wmin),np.log(D(r)/D(40-r))))
        a=np.polyfit([p[0] for p in pts],[p[1] for p in pts],1)[0]
        rows.append(dict(objective_exponent_s=s,fitted_alpha=round(a,4),predicted_alpha=round(1/s,4)))
    rows.append(dict(objective_exponent_s='minimax',fitted_alpha=0.0,predicted_alpha=0.0))
    wcsv('L4_objectives.csv',rows); return rows
