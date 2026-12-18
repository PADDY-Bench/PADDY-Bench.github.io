"""Does the shared time trend also explain embedding-based yield skill? AlphaEarth vs NDVI vs calendar, 61 districts 2017-2024."""
exec(open('code/panel_lib.py').read())
import sys
from sklearn.svm import SVR
from sklearn.metrics import accuracy_score
from sklearn.linear_model import LogisticRegression
MASKE=sys.argv[1] if len(sys.argv)>1 else 'boro2017';OUT=sys.argv[2] if len(sys.argv)>2 else f'results/checks_alphaearth_{MASKE}.json';SRC=sys.argv[3] if len(sys.argv)>3 else 'data/alphaearth_district.csv'
rep={'Barisal':'Barishal','Bogra':'Bogura','Brahamanbaria':'Brahmanbaria','Chittagong':'Chattogram','Comilla':'Cumilla','Jessore':'Jashore','Jhalokati':'Jhalakathi','Maulvibazar':'Moulvibazar','Nawabganj':'Chapainawabganj'}
E=pd.read_csv(SRC);E=E[E['mask']==MASKE].copy();E['d']=E.district.replace(rep);E['y']=E.year
AC=[c for c in E if c[0]=='A' and c[1:].isdigit()]
P=pd.read_csv('results/panel_61districts.csv');WIN=sorted([c for c in P if c[0]=='d' and c[1:].lstrip('+-').isdigit()],key=lambda c:int(c[1:]))
nd=[f'{v}_{MASKE}' for v in MET]
P=P.merge(E[['d','y','npix']+AC].rename(columns={'npix':'np_e'}),on=['d','y'],how='inner')
L=E[['d','y']+AC].copy();L['y']+=1;P=P.merge(L.rename(columns={c:'L'+c for c in AC}),on=['d','y'],how='left').sort_values(['d','y']).reset_index(drop=True)
LC=['L'+c for c in AC];yrs=np.array(sorted(P.y.unique()));D,T=P.d.nunique(),len(yrs);assert len(P)==D*T,(len(P),D,T)
print(MASKE,'n',len(P),D,T,'min pixels',P.np_e.min())
d,y,Y=P.d.values,P.y.values,P.yld.values;G=dm(d);Yr=dm(y);di=G.argmax(1);ti=Yr.argmax(1)
AL=np.logspace(-3,4,22)
def ridge(Xt,yt,g,Xs):
    """standardised ridge, penalty chosen by grouped CV inside the training set"""
    m,s=Xt.mean(0),Xt.std(0)+1e-12;Xt,Xs=(Xt-m)/s,(Xs-m)/s;mu=yt.mean();yc=yt-mu;u=np.unique(g);f=np.searchsorted(u,g)%min(len(u),8)
    err=np.zeros(len(AL))
    for k in np.unique(f):
        a,b=f!=k,f==k;U,q,V=np.linalg.svd(Xt[a],full_matrices=False);c=U.T@(yc[a]-yc[a].mean());W=Xt[b]@V.T
        for j,l in enumerate(AL): err[j]+=((yc[b]-yc[a].mean()-W@(q/(q*q+l*len(U)/10)*c))**2).sum()
    l=AL[err.argmin()];U,q,V=np.linalg.svd(Xt,full_matrices=False);return mu+Xs@(V.T@(q/(q*q+l*len(U)/10)*(U.T@yc)))
w_=lambda a:a-(G@(G.T@a/T))                      # within-district deviation (all years)
yc_=lambda a:a-(Yr@(Yr.T@a/D))                   # remove the yearly average over districts
ytil=w_(Y)
rngf=np.random.default_rng(1);fold=rngf.permutation(D)%10
def dist_cv(X,cal=False,yv=None,perm=None):
    """held-out districts: the test years are present in training. cal adds the training districts' yearly mean."""
    yv=ytil if yv is None else yv;p=np.zeros(len(Y))
    for k in range(10):
        te=np.isin(di,np.where(fold==k)[0]);tr=~te;r=yv[tr].copy();b=np.zeros(te.sum())
        if cal:
            mu=np.array([yv[tr&(ti==t)].mean() for t in range(T)]);r=r-mu[ti[tr]];b=mu[ti[te]]
        p[te]=b+(ridge(X[tr],r,di[tr],X[te]) if X is not None else 0)
    return p
def year_cv(X,fwd=None):
    """held-out years: baseline is district mean plus linear trend; X models its residual"""
    p=np.full(len(Y),np.nan)
    for t in yrs:
        if fwd and t<fwd: continue
        te=y==t;tr=(y<t) if fwd else ~te
        B=np.hstack([G,(y-2020.)[:,None]]);c=np.linalg.lstsq(B[tr],Y[tr],rcond=None)[0];b=B@c
        if X is None: p[te]=b[te];continue
        Z=X-(G@((G[tr].T@X[tr])/G[tr].sum(0)[:,None]));H=np.hstack([G,(y-2020.)[:,None]])
        # remove the trend from the features as well, so the model sees departures from trend
        q=np.linalg.lstsq(H[tr],X[tr],rcond=None)[0];Z=X-H@q
        p[te]=b[te]+ridge(Z[tr],(Y-b)[tr],y[tr],Z[te])
    return p
W=rng.multinomial(D,np.ones(D)/D,4000)
def score(p,ref,tgt):
    ok=np.isfinite(p);f=lambda q:np.array([((tgt-q)[ok&(di==i)]**2).sum() for i in range(D)]);n=ok.sum()/D;a,b=f(p),f(ref)
    s0=np.array([(ytil[ok&(di==i)]**2).sum() for i in range(D)]);q=np.sqrt(W@a/(D*n))-np.sqrt(W@b/(D*n))
    return dict(rmse=float(np.sqrt(a.sum()/ok.sum())),diff=float(np.sqrt(a.sum()/ok.sum())-np.sqrt(b.sum()/ok.sum())),lo=float(np.quantile(q,.025)),hi=float(np.quantile(q,.975)),r2w=float(1-a.sum()/s0.sum()))
A=P[AC].values;N=P[nd].values;NW=P[WIN].values;R={'n':len(P),'districts':D,'years':[int(t) for t in yrs]}
Aw,Nw=w_(A),w_(N);Aj,Nj=yc_(Aw),yc_(Nw);NWw=w_(NW);NWj=yc_(NWw)
# 1. held-out districts
z=np.zeros(len(Y));cal=dist_cv(None,True);pr={'zero':z,'calendar':cal,'ndvi':dist_cv(Nw),'ndvi12':dist_cv(NWw),'aef':dist_cv(Aw),'ndvi_yc':dist_cv(Nj),'ndvi12_yc':dist_cv(NWj),'aef_yc':dist_cv(Aj),'cal+ndvi':dist_cv(Nj,True),'cal+ndvi12':dist_cv(NWj,True),'cal+aef':dist_cv(Aj,True)}
R['district_cv']={k:score(v,cal,ytil) for k,v in pr.items()}
# yield anomalies (two-way demeaned): skill that is neither place nor calendar
yj=yc_(ytil);R['anomaly_r']={};R['anomaly_r2']={}
for k,X in {'ndvi':Nj,'ndvi12':NWj,'aef':Aj}.items():
    q=yc_(dist_cv(X,False,yj));R['anomaly_r'][k]=float(np.corrcoef(q,yj)[0,1]);R['anomaly_r2'][k]=float(1-((yj-q)**2).sum()/(yj**2).sum())
# 2. held-out years / forward
for nm,f in(('year_cv',None),('forward',2020)):
    b=year_cv(None,f);q={'trend':b,'ndvi':year_cv(N,f),'ndvi12':year_cv(NW,f),'aef':year_cv(A,f),'ndvi_yc':year_cv(yc_(N),f),'ndvi12_yc':year_cv(yc_(NW),f),'aef_yc':year_cv(yc_(A),f)}
    R[nm]={k:score(v,b,Y) for k,v in q.items()};R[nm+'_by_year']={k:{int(t):float(np.sqrt(((Y-v)[y==t]**2).mean())) for t in yrs if np.isfinite(v[y==t]).all()} for k,v in q.items()}
# lagged embedding: the only annual embedding that exists before harvest
ok=P[LC].notna().all(axis=1).values
# 3. the embedding index under the paper's panel models + decomposition
Q=P[['d','y','yld']].copy()
for k in('ndvi','ndvi12','aef'): Q['idx_'+k]=pr[k]
R['index']={k:panel(Q,'idx_'+k) for k in('ndvi','ndvi12','aef')}
def decomp(p):  # covariance of within-district yield with prediction split exactly into common-year and district-specific
    pw=w_(p);c=Yr@(Yr.T@pw/D);return dict(total=float(pw@ytil),common=float(c@ytil),share=float((c@ytil)/(pw@ytil)))
R['cov_share']={k:decomp(pr[k]) for k in('ndvi','ndvi12','aef')}
# 4. placebo: give each district another district's complete series
def pl(X,n=200):
    X3=X.reshape(D,T,-1);o=dist_cv(X);f=lambda p:1-((ytil-p)**2).sum()/(ytil**2).sum();s=[]
    for _ in range(n):
        s.append(f(dist_cv(X3[rng.permutation(D)].reshape(D*T,-1))))
    s=np.array(s);return dict(r2w=float(f(o)),placebo=float(s.mean()),lo=float(np.quantile(s,.025)),hi=float(np.quantile(s,.975)),p=float((1+(s>=f(o)).sum())/(n+1)))
R['placebo']={'ndvi':pl(Nw),'ndvi12':pl(NWw),'aef':pl(Aw)}
# 5. can the representation name the year of a district it has never seen?
def yearacc(X):
    p=np.zeros(len(Y),int)
    for k in range(10):
        te=np.isin(di,np.where(fold==k)[0]);M=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000)).fit(X[~te],ti[~te]);p[te]=M.predict(X[te])
    return float((p==ti).mean())
R['year_acc']={'ndvi':yearacc(Nw),'ndvi12':yearacc(NWw),'aef':yearacc(Aw),'chance':1/T}
# 6. variance of the within-district features that is common to all districts
R['common_var']={k:float(1-(yc_(v)**2).sum()/(v**2).sum()) for k,v in {'ndvi_mean':Nw[:,[1]],'ndvi12':NWw,'aef':Aw,'yield':ytil[:,None]}.items()}
# 7. pooled protocol used in yield-mapping studies: levels, so place is also rewarded
def pooled(X,g):
    p=np.zeros(len(Y));
    for k in np.unique(g):
        te=g==k;p[te]=ridge(X[~te],Y[~te],g[~te],X[te])
    return float(1-((Y-p)**2).sum()/((Y-Y.mean())**2).sum())
R['pooled_r2']={'aef_by_year':pooled(A,y),'ndvi12_by_year':pooled(NW,y),'aef_by_district':pooled(A,fold[di]),'ndvi12_by_district':pooled(NW,fold[di]),'baseline_by_year':float(1-((Y-year_cv(None))**2).sum()/((Y-Y.mean())**2).sum())}
json.dump(R,open(OUT,'w'),indent=1)
for k in('district_cv','year_cv','forward'):
    print('\n',k);[print(f'  {a:12s}',{b:round(c,4) for b,c in v.items()}) for a,v in R[k].items()]
for k in('anomaly_r','anomaly_r2','cov_share','placebo','year_acc','common_var','pooled_r2'): print(k,json.dumps(R[k],default=float))
for k,v in R['index'].items(): print(k,{a:(round(v[a]['b'],4),round(v[a]['p_wild'],4)) for a in('fe','fe_trend','twfe','fd')},'share',round(v['share_slope_common'],3))
