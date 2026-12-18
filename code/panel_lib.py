"""Panel regressions with clustered standard errors and wild cluster bootstrap, slope decomposition, exchange test, cross-validation."""
import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,glob,json
from scipy import stats
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import RandomForestRegressor,HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
rng=np.random.default_rng(2027);B=9999;R={}
MET=['peak','mean','integ'];MASK=['none','cropland','boro2017','hybrid']
def dm(x): return pd.get_dummies(x).values.astype(float)
def fit(y,z,C,g,boot=True):
    Q=np.linalg.qr(C)[0] if C.shape[1] else np.zeros((len(y),0))
    s=np.linalg.svd(C,compute_uv=False);r=int((s>1e-8*s[0]).sum())
    if r<C.shape[1]: U,s_,_=np.linalg.svd(C,full_matrices=False);Q=U[:,:r]
    M=lambda a:a-Q@(Q.T@a)
    zt=M(z);yt=M(y);zz=zt@zt;G=dm(g);n=G.shape[1]
    b=zt@yt/zz;e=yt-zt*b
    # cluster-nested district effects are not counted in the dof correction (matches xtreg, fe)
    k=r+1-(getattr(fit,'nest',0));c=n/(n-1)*(len(y)-1)/(len(y)-k)
    se=np.sqrt(c*((G.T@(zt*e))**2).sum())/zz;t=b/se;p=2*stats.t.sf(abs(t),n-1)
    o=dict(b=b,se=se,p=p,n=len(y))
    o['r2w']=None
    if boot:
        W=rng.choice(np.array([-1.5**.5,-1,-.5**.5,.5**.5,1,1.5**.5]),(n,B));Y=M((G@W)*yt[:,None]);bb=zt@Y/zz
        E=Y-zt[:,None]*bb;ss=np.sqrt(c*((G.T@(zt[:,None]*E))**2).sum(0))/zz
        o['p_wild']=float((abs(bb/ss)>=abs(t)).mean())
    return {k:(float(v) if v is not None else None) for k,v in o.items()}
def panel(d,v,boot=True,extra=None):
    d=d.sort_values(['d','y']).copy();d['z']=(d[v]-d[v].mean())/d[v].std();y=d.yld.values;z=d.z.values;g=d.d.values;D=dm(g);Y=dm(d.y)[:,1:];nd=D.shape[1]
    X=[] if extra is None else [((d[extra]-d[extra].mean())/d[extra].std()).values]
    o={};fit.nest=0;o['pooled']=fit(y,z,np.ones((len(y),1)),g,boot);fit.nest=nd-1
    o['fe']=fit(y,z,np.hstack([D]+X),g,boot);o['fe_trend']=fit(y,z,np.hstack([D,(d.y.values-2020.)[:,None]]+X),g,boot);o['twfe']=fit(y,z,np.hstack([D,Y]+X),g,boot)
    q=d.groupby('d')[['yld','z']].diff();k=q.yld.notna().values;fit.nest=0
    o['fd']=fit(q.yld[k].values,q.z[k].values,dm(d.y[k]),g[k],boot)
    # exact decomposition of the FE slope into common-year and district-specific parts
    zi=z-D@(D.T@z/D.sum(0));yr=dm(d.y);zc=yr@(yr.T@zi/yr.sum(0));w=(zc@zc)/(zi@zi)
    yi=y-D@(D.T@y/D.sum(0));o['common_share_var']=float(w);o['b_common']=float(zc@yi/(zc@zc));o['share_slope_common']=float(w*o['b_common']/o['fe']['b'])
    return o
def placebo(d,v,n=2000):
    d=d.sort_values(['d','y']);A=d.pivot(index='d',columns='y',values=v);Yv=d.pivot(index='d',columns='y',values='yld').values
    a=((A-A.values.mean())/d[v].std()).values;a=a-a.mean(1,keepdims=True);Yd=Yv-Yv.mean(1,keepdims=True)
    f=lambda a:(a*Yd).sum()/(a**2).sum();o=f(a);s=np.array([f(a[rng.permutation(len(a))]) for _ in range(n)])
    return dict(b=float(o),placebo_mean=float(s.mean()),lo=float(np.quantile(s,.025)),hi=float(np.quantile(s,.975)),p=float((s>=o).mean()))
def ols_pred(d,feats,tr,te):
    cols=[dm(d.d),(d.y.values-2020.)[:,None]]
    for f in feats: m,s=d[f][tr].mean(),d[f][tr].std();cols.append(((d[f]-m)/s).values[:,None])
    X=np.hstack(cols);return X[te]@np.linalg.lstsq(X[tr],d.yld.values[tr],rcond=None)[0]
def ml_pred(d,feats,tr,te,m):
    mu=d[tr].groupby('d').yld.mean();base=d.d.map(mu).values;cols=[(d.y.values-2020.)]
    for f in feats: a=d[f].values;am=d.d.map(d[tr].groupby('d')[f].mean()).values;cols+=[a-am,a]
    cols.append(base);X=np.c_[tuple(cols)];t=d.yld.values-base
    M={'ridge':lambda:make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,30))),'rf':lambda:RandomForestRegressor(400,min_samples_leaf=4,max_features=.5,random_state=0,n_jobs=2),'gbm':lambda:HistGradientBoostingRegressor(max_iter=150,learning_rate=.05,max_leaf_nodes=8,min_samples_leaf=10,random_state=0)}[m]()
    M.fit(X[tr],t[tr]);return base[te]+M.predict(X[te])
def cv(d,sets,first=None,models=('ols',),base='base'):
    d=d.sort_values(['d','y']).reset_index(drop=True);yrs=sorted(d.y.unique());out={}
    for m in models:
        sq={}
        for nm,fe in sets.items():
            s=np.full(len(d),np.nan)
            for yr in yrs:
                if first and yr<first: continue
                te=(d.y==yr).values;tr=(d.y<yr).values if first else ~te
                p=ols_pred(d,fe,tr,te) if m=='ols' else ml_pred(d,fe,tr,te,m);s[te]=(d.yld.values[te]-p)**2
            sq[nm]=s
        ok=~np.isnan(sq[base]);G=dm(d.d[ok]);c=G.sum(0);n=G.shape[1];W=rng.multinomial(n,np.ones(n)/n,4000)
        rm=lambda s:np.sqrt((W@(G.T@s[ok]))/(W@c))
        for nm,s in sq.items():
            df=rm(s)-rm(sq[base]);out[f'{m}|{nm}']=dict(rmse=float(np.sqrt(s[ok].mean())),diff=float(np.sqrt(s[ok].mean())-np.sqrt(sq[base][ok].mean())),lo=float(np.quantile(df,.025)),hi=float(np.quantile(df,.975)),by_year={int(y):float(np.sqrt(s[(d.y==y).values].mean())) for y in yrs if not(first and y<first)})
    return out
