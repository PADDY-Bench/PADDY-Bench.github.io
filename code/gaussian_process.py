"""Definitions for the Gaussian process over (district, year). Loaded by incremental_and_history.py.
Covariance = shared calendar term + regional term that persists over time + noise. Hyperparameters: marginal likelihood on training rows only.
The covariance and the primary split (held-out districts) were fixed before any result of the model was computed."""
s=open('code/embedding_checks.py').read();import sys;sys.argv=['x','boro2017','/dev/null'];exec(s[:s.index('# 1. held-out districts')])
from scipy.optimize import minimize
from scipy.linalg import cho_factor,cho_solve
names_=P.groupby('d').first().index
def place(X): # time-invariant description of a district: average over years after the yearly average is removed
    q=yc_(X).reshape(D,T,-1).mean(1);q=(q-q.mean(0))/(q.std(0)+1e-9);U,s_,_=np.linalg.svd(q,full_matrices=False);Zp=U*s_;d2=((Zp[:,None]-Zp[None])**2).sum(-1);return np.sqrt(d2/np.median(d2[d2>0]))
g=json.load(open('data/adm2.geojson'));
cen={rep.get(f['properties']['shapeName'],f['properties']['shapeName']):f['geometry'] for f in g['features']}
def cent(ge):
    r=ge['coordinates'] if ge['type']=='Polygon' else max(ge['coordinates'],key=lambda p:len(p[0]));a=np.array(r[0])[:,:2];return a.mean(0)
xy=np.array([cent(cen[n]) for n in names_]);xy=xy*[np.cos(np.radians(24)),1]*np.array(111.);dg=np.sqrt(((xy[:,None]-xy[None])**2).sum(-1));dg=dg/np.median(dg[dg>0])
TE=pd.read_csv('data/tessera_district.csv');TE['d']=TE.district.replace(rep);tc=[c for c in TE if c[0]=='A' and c[1:].isdigit()];TE=P[['d','y']].merge(TE.rename(columns={'year':'yy'}),left_on=['d','y'],right_on=['d','yy'],how='left')[tc].values
SIM={'geo':[dg],'aef':[place(A)],'ndvi':[place(NW)],'geo+aef':[dg,place(A)]}
if np.isfinite(TE).all(): SIM['tessera']=[place(TE)]
dt=np.abs(yrs[:,None]-yrs[None]).astype(float)
def K(th,sims,a,b,level):
    e=np.exp(th);i,j=di[a][:,None],di[b][None];ta,tb=ti[a][:,None],ti[b][None];q=dt[ta,tb]
    k=e[0]*np.exp(-q/e[1])                                   # calendar term, shared by all districts
    r=0
    for m,dm_ in enumerate(sims): r=r+e[4+2*m]*np.exp(-dm_[i,j]/e[5+2*m])
    k=k+r*np.exp(-q/e[2])                                    # regional term, persistent over time
    if level: k=k+25*(i==j)+.01*((ta-3.5)*(tb-3.5))*(i==j)+.05*((ta-3.5)*(tb-3.5))
    return k,e[3]
def gp(sims,tr,te,yv,level):
    it,ie=np.where(tr)[0],np.where(te)[0];mu=yv[it].mean() if level else 0;r=yv[it]-mu
    def nll(th):
        k,n=K(th,sims,it,it,level)
        try: c=cho_factor(k+(n+1e-8)*np.eye(len(it)),lower=True)
        except Exception: return 1e6
        return .5*r@cho_solve(c,r)+np.log(np.diag(c[0])).sum()+.5*(((th-t0)/2.)**2).sum()  # weak prior keeps the fit stable
    v=ytil.var();t0=np.log(np.array([v/3,5,3,v/3]+[v/3/len(sims),.5]*len(sims)))
    th=minimize(nll,t0,method='L-BFGS-B',options=dict(maxiter=40)).x
    k,n=K(th,sims,it,it,level);ks,_=K(th,sims,ie,it,level);return mu+ks@np.linalg.solve(k+(n+1e-8)*np.eye(len(it)),r),th
def dcv(sims):
    p=np.zeros(len(Y));
    for k in range(10):
        te=np.isin(di,np.where(fold==k)[0]);p[te]=gp(sims,~te,te,ytil,False)[0]
    return p
def ycv(sims,f):
    p=np.full(len(Y),np.nan)
    for t in yrs:
        if f and t<f: continue
        te=y==t;p[te]=gp(sims,(y<t) if f else ~te,te,Y,True)[0]
    return p
