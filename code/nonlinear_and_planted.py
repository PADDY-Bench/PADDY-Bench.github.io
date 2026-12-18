"""Nonlinear learners and a positive control for the embedding experiment ."""
src=open('code/embedding_checks.py').read();exec(src[:src.index('# 1. held-out districts')])
from sklearn.model_selection import GridSearchCV,GroupKFold
X0={};out={'models':{},'power':{}}
def ncv(X,kind,cal=False,yv=None):
    yv=ytil if yv is None else yv;p=np.zeros(len(Y))
    for k in range(10):
        te=np.isin(di,np.where(fold==k)[0]);tr=~te;b=np.zeros(te.sum());r=yv[tr].copy()
        if cal: mu=np.array([yv[tr&(ti==t)].mean() for t in range(T)]);r=r-mu[ti[tr]];b=mu[ti[te]]
        if kind=='svr': M=GridSearchCV(make_pipeline(StandardScaler(),SVR(epsilon=.02)),{'svr__C':[.01,.1,1,10],'svr__gamma':['scale',.001,.0001]},cv=GroupKFold(5),scoring='neg_mean_squared_error',n_jobs=4).fit(X[tr],r,groups=di[tr])
        else: M=RandomForestRegressor(400,min_samples_leaf=4,max_features=.33,random_state=0,n_jobs=4).fit(X[tr],r)
        p[te]=b+M.predict(X[te])
    return p
cal=dist_cv(None,True)
for kd in('svr','rf'):
    for nm,X,c in(('ndvi12',NWw,0),('aef',Aw,0),('aef_yc',Aj,0),('cal+aef',Aj,1)): out['models'][f'{kd}|{nm}']=score(ncv(X,kd,bool(c)),cal,ytil)
# positive control: plant a district-specific signal that lies in the embedding and ask whether the test finds it
yj=yc_(ytil);sd=yj.std();U,q,V=np.linalg.svd(Aj,full_matrices=False);rg=np.random.default_rng(5)
for sh in(0,.05,.1,.2,.4):
    g=[]
    for s in range(100):
        w=rg.standard_normal(10);f=U[:,:10]@(w*q[:10]);f=f/f.std();nz=yj.reshape(D,T)[rg.permutation(D)].reshape(-1)   # real anomalies, shuffled between districts
        t_=np.sqrt(1-sh)*nz+np.sqrt(sh)*sd*f;p=yc_(dist_cv(Aj,False,t_));e0=np.array([(t_[di==i]**2).sum()-((t_-p)[di==i]**2).sum() for i in range(D)])
        g.append((1-((t_-p)**2).sum()/(t_**2).sum(),np.quantile(rg.multinomial(D,np.ones(D)/D,500)@e0,.025)>0))
    g=np.array(g);out['power'][str(sh)]=dict(r2=float(g[:,0].mean()),detect=float(g[:,1].mean()))
json.dump(out,open('results/nonlinear_and_planted.json','w'),indent=1)
for k,v in out['models'].items(): print(k,{a:round(b,4) for a,b in v.items()})
print(json.dumps(out['power']))
