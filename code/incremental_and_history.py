"""Calendar + satellite models, yield-history baselines, year directions, constrained exchanges and Gaussian process.
Writes results/incremental_and_history.json. Every statistic that uses yield is fitted on training rows only, except the district mean that defines the deviation target."""
import sys
s=open('code/gaussian_process.py').read();exec(s)
from concurrent.futures import ProcessPoolExecutor
F={'ndvi':N,'ndvi12':NW,'tessera':TE,'aef':A};Fw={k:w_(v) for k,v in F.items()};yj=yc_(ytil);V={}
DIV={'Barishal':'Barguna Barishal Bhola Jhalakathi Patuakhali Pirojpur','Chattogram':"Brahmanbaria Chandpur Chattogram Cumilla Cox's_Bazar Feni Lakshmipur Noakhali",'Dhaka':'Dhaka Faridpur Gazipur Gopalganj Kishoreganj Madaripur Manikganj Munshiganj Narayanganj Narsingdi Rajbari Shariatpur Tangail','Khulna':'Bagerhat Chuadanga Jashore Jhenaidah Khulna Kushtia Magura Meherpur Narail Satkhira','Mymensingh':'Jamalpur Mymensingh Netrakona Netrokona Sherpur','Rajshahi':'Bogura Joypurhat Naogaon Natore Chapainawabganj Pabna Rajshahi Sirajganj','Rangpur':'Dinajpur Gaibandha Kurigram Lalmonirhat Nilphamari Panchagarh Rangpur Thakurgaon','Sylhet':'Habiganj Moulvibazar Sunamganj Sylhet'}
d2v={x.replace('_',' '):k for k,v in DIV.items() for x in v.split()};div=np.array([d2v[n] for n in names_]);dv=np.unique(div,return_inverse=True)[1]
print('divisions',dict(zip(*np.unique(div,return_counts=True))))
WY=rng.multinomial(T,np.ones(T)/T,4000)
def sc(p,ref,tgt):
    o=score(p,ref,tgt);ok=np.isfinite(p)&np.isfinite(ref);yy=np.unique(ti[ok]);a=np.array([((tgt-p)[ti==t]**2).sum() for t in yy]);b=np.array([((tgt-ref)[ti==t]**2).sum() for t in yy])
    w=rng.multinomial(len(yy),np.ones(len(yy))/len(yy),4000);n=D*len(yy);q=np.sqrt(w@a/n)-np.sqrt(w@b/n)
    A_=np.array([((tgt-p)[ok&(di==i)]**2).sum() for i in range(D)]);B_=np.array([((tgt-ref)[ok&(di==i)]**2).sum() for i in range(D)]);sk=1-(W@A_)/(W@B_)
    o.update(ylo=float(np.quantile(q,.025)),yhi=float(np.quantile(q,.975)),skill=float(1-a.sum()/b.sum()),slo=float(np.quantile(sk,.025)),shi=float(np.quantile(sk,.975)),mae=float(np.abs(tgt-p)[ok].mean()),by_year={int(yrs[t]):float(np.sqrt(((tgt-p)[ti==t]**2).mean())) for t in yy},better_years=int((a<b).sum()),n_years=len(yy));return o
def pca(Xt,Xs,k):
    m,s_=Xt.mean(0),Xt.std(0)+1e-12;Xt,Xs=(Xt-m)/s_,(Xs-m)/s_;U,q,Vt=np.linalg.svd(Xt-Xt.mean(0),full_matrices=False);return Xt@Vt[:k].T,Xs@Vt[:k].T
def dcv2(X,cal=False,yv=None,fl=None,k=None,sub=None):
    """held-out districts (or divisions); yearly means of yield AND features come from the training districts only"""
    yv=ytil if yv is None else yv;fl=fold if fl is None else fl;p=np.zeros(len(Y))
    for f in np.unique(fl):
        te=np.isin(di,np.where(fl==f)[0]);tr=~te;r=yv[tr].copy();b=np.zeros(te.sum())
        if cal: mu=np.array([r[ti[tr]==t].mean() for t in range(T)]);r=r-mu[ti[tr]];b=mu[ti[te]]
        if X is None: p[te]=b;continue
        Xt,Xs=X[tr],X[te]
        if cal: m=np.array([Xt[ti[tr]==t].mean(0) for t in range(T)]);Xt=Xt-m[ti[tr]];Xs=Xs-m[ti[te]]
        if sub:
            sd=Xt.std(0)+1e-12;mm=Xt.mean(0);Xt,Xs=(Xt-mm)/sd,(Xs-mm)/sd;m=np.array([Xt[ti[tr]==t].mean(0) for t in range(T)]);U,q,Vt=np.linalg.svd(m-m.mean(0),full_matrices=False);Q=Vt[:T-1].T;Pt,Ps=Xt@Q,Xs@Q
            Xt,Xs=(Pt,Ps) if sub=='year' else (Xt-Pt@Q.T,Xs-Ps@Q.T)
        if k: Xt,Xs=pca(Xt,Xs,k)
        p[te]=b+ridge(Xt,r,di[tr],Xs)
    return p
def ycv2(X,fwd=None,k=None):
    p=np.full(len(Y),np.nan);H=np.hstack([G,(y-2020.)[:,None]])
    for t in yrs:
        if fwd and t<fwd: continue
        te=y==t;tr=(y<t) if fwd else ~te;b=H@np.linalg.lstsq(H[tr],Y[tr],rcond=None)[0];Z=X-H@np.linalg.lstsq(H[tr],X[tr],rcond=None)[0];a,c=Z[tr],Z[te]
        if k: a,c=pca(a,c,k)
        p[te]=b[te]+ridge(a,(Y-b)[tr],y[tr],c)
    return p
# 1 incremental skill, districts and whole divisions held out
for nm,fl in(('district',fold),('division',dv)):
    c=dcv2(None,True,fl=fl);V[nm]={'calendar':sc(c,c,ytil)}
    for k,X in Fw.items(): V[nm][k]=sc(dcv2(X,fl=fl),c,ytil);V[nm]['cal+'+k]=sc(dcv2(X,True,fl=fl),c,ytil)
cal=dcv2(None,True)
# anomaly target
V['anomaly']={}
for k,X in Fw.items():
    q=yc_(dcv2(yc_(X),False,yj));z=np.zeros(len(Y));o=sc(q,z,yj);o['r']=float(np.corrcoef(q,yj)[0,1]);V['anomaly'][k]=o
# 2 simple temporal baselines
YM=Y.reshape(D,T)
def tb(kind,f):
    p=np.full(len(Y),np.nan)
    for j,t in enumerate(yrs):
        if f and t<f: continue
        te=y==t;tr=np.arange(T)<j if f else np.arange(T)!=j;av=np.where(tr)[0]
        if kind=='district mean': v=YM[:,tr].mean(1)
        elif kind=='nearest year(s)':
            n=[q for q in(j-1,j+1) if q in av];v=YM[:,n].mean(1)
        elif kind=='three nearest years': n=av[np.argsort(np.abs(av-j),kind='stable')[:3]];v=YM[:,n].mean(1)
        elif kind=='district trend': v=np.array([np.polyval(np.polyfit(yrs[tr]-2020.,YM[i,tr],1),t-2020.) for i in range(D)])
        elif kind=='AR(1) residual':
            H=np.hstack([G,(y-2020.)[:,None]]);m=tr[ti];b=H@np.linalg.lstsq(H[m],Y[m],rcond=None)[0];e=(Y-b).reshape(D,T);pr_=[q for q in av if q+1 in av];rho=float((e[:,pr_]*e[:,[q+1 for q in pr_]]).sum()/(e[:,pr_]**2).sum());n=[q for q in(j-1,j+1) if q in av]
            v=b.reshape(D,T)[:,j]+(rho*e[:,n[0]] if len(n)==1 else rho/(1+rho**2)*(e[:,n[0]]+e[:,n[1]]))
        p[te]=v
    return p
refs={}
for nm,f in(('year',None),('forward',2020)):
    b=year_cv(None,f);refs[nm]=b;V['time_'+nm]={'trend':sc(b,b,Y)}
    for k in('district mean','nearest year(s)','three nearest years','district trend','AR(1) residual'): V['time_'+nm][k]=sc(tb(k,f),b,Y)
    for k,X in F.items(): V['time_'+nm]['trend+'+k]=sc(ycv2(X,f),b,Y)
# 3 PCA dimension
V['pca']={}
for k in('tessera','aef'):
    for q in(2,4,8,16,32): V['pca'][f'{k}|{q}']=dict(district=sc(dcv2(Fw[k],k=q),cal,ytil),inc=sc(dcv2(Fw[k],True,k=q),cal,ytil),year=sc(ycv2(F[k],None,q),refs['year'],Y),forward=sc(ycv2(F[k],2020,q),refs['forward'],Y))
# 4 year-subspace removal
def yacc(X,sub=None):
    p=np.zeros(len(Y),int)
    for k in range(10):
        te=np.isin(di,np.where(fold==k)[0]);a,c=X[~te],X[te];m,q=a.mean(0),a.std(0)+1e-12;a,c=(a-m)/q,(c-m)/q
        if sub:
            M=np.array([a[ti[~te]==t].mean(0) for t in range(T)]);Q=np.linalg.svd(M-M.mean(0),full_matrices=False)[2][:T-1].T
            a,c=(a@Q,c@Q) if sub=='year' else (a-a@Q@Q.T,c-c@Q@Q.T)
        p[te]=LogisticRegression(C=1,max_iter=2000).fit(a,ti[~te]).predict(c)
    return float((p==ti).mean())
V['subspace']={}
for k in('ndvi12','tessera','aef'):
    for q in(None,'year','rest'): V['subspace'][f'{k}|{q or "all"}']=dict(r2=sc(dcv2(Fw[k],sub=q),cal,ytil)['r2w'],acc=yacc(Fw[k],q))
# 5 constrained exchanges
def perm(kind):
    if kind=='random': return rng.permutation(D)
    if kind=='division':
        q=np.arange(D)
        for v in np.unique(dv): i=np.where(dv==v)[0];q[i]=i[rng.permutation(len(i))]
        return q
    o=np.argsort(dg+np.eye(D)*1e9,1);return np.array([rng.choice(o[i,:5] if kind=='near' else o[i,D//2:D-1]) for i in range(D)])
def ex(a):
    k,kind,n,seed=a;global rng;rng=np.random.default_rng(seed);X3=Fw[k].reshape(D,T,-1);f=lambda p:1-((ytil-p)**2).sum()/(ytil**2).sum();o=f(dcv2(Fw[k]));s=[]
    for _ in range(n):
        if kind=='years': Z=np.stack([X3[i][rng.permutation(T)] for i in range(D)])
        else: Z=X3[perm(kind)]
        s.append(f(dcv2(Z.reshape(D*T,-1))))
    s=np.array(s);return k,kind,dict(own=float(o),mean=float(s.mean()),lo=float(np.quantile(s,.025)),hi=float(np.quantile(s,.975)),p=float((1+(s>=o).sum())/(n+1)))
# 6 GP: training-year distances, own-history only, and time-varying satellite input
def place2(X,tr):
    q=yc_(X).reshape(D,T,-1)[:,tr].mean(1);q=(q-q.mean(0))/(q.std(0)+1e-9);U,s_,_=np.linalg.svd(q,full_matrices=False);Zp=U*s_;d2=((Zp[:,None]-Zp[None])**2).sum(-1);return np.sqrt(d2/np.median(d2[d2>0]))
def gp2(sims,tr,te,yv,level,Z=None):
    it,ie=np.where(tr)[0],np.where(te)[0];mu=yv[it].mean() if level else 0;r=yv[it]-mu;nb=4+2*len(sims)
    if Z is not None:
        sd=Z[it].std(0)+1e-12;Zn=(Z-Z[it].mean(0))/sd;LL=Zn@Zn.T/Z.shape[1]
    def KK(th,a,b):
        k,n=K(th[:nb],sims,a,b,level);return (k+np.exp(th[nb])*LL[np.ix_(a,b)] if Z is not None else k),n
    v=ytil.var();t0=np.log(np.array([v/3,5,3,v/3]+[v/3/max(1,len(sims)),.5]*len(sims)+([v/10] if Z is not None else [])))
    def nll(th):
        k,n=KK(th,it,it)
        try: c=cho_factor(k+(n+1e-8)*np.eye(len(it)),lower=True)
        except Exception: return 1e6
        return .5*r@cho_solve(c,r)+np.log(np.diag(c[0])).sum()+.5*(((th-t0)/2.)**2).sum()
    th=minimize(nll,t0,method='L-BFGS-B',options=dict(maxiter=40)).x;k,n=KK(th,it,it);k=k+(n+1e-8)*np.eye(len(it));ks,_=KK(th,ie,it);m=mu+ks@np.linalg.solve(k,r)
    kk,_=KK(th,ie,ie);var=np.diag(kk)-(ks*np.linalg.solve(k,ks.T).T).sum(1)+n;return m,np.sqrt(var)
OWN=np.where(np.eye(D)>0,0.,1e6)
def gjob(a):
    split,nm=a;p=np.full(len(Y),np.nan);sdv=p.copy();H=np.hstack([G,(y-2020.)[:,None]])
    its=[(None,k) for k in range(10)] if split=='district' else [(t,None) for t in yrs if split=='year' or t>=2020]
    for t,k in its:
        te=np.isin(di,np.where(fold==k)[0]) if split=='district' else y==t;tr=~te if split!='forward' else y<t;tm=np.isin(np.arange(T),np.unique(ti[tr]));Z=None;src=nm.replace('geo+x:','')
        if nm=='own history': sims=[OWN]
        elif nm=='none': sims=[]
        elif nm=='geo': sims=[dg]
        elif nm.startswith('geo+x:'):
            sims=[dg];X=F[src];Z=yc_(Fw[src]) if split=='district' else X-H@np.linalg.lstsq(H[tr],X[tr],rcond=None)[0]
        else: sims=[place2(F[nm],tm)]
        p[te],sdv[te]=gp2(sims,tr,te,ytil if split=='district' else Y,split!='district',Z)
    return split,nm,p,sdv
if __name__=='__main__':
    json.dump(V,open('results/incremental_and_history.json','w'),indent=1)
    show=lambda k,o:print(f'  {k:22s}',{a:(round(b,4) if isinstance(b,float) else b) for a,b in o.items() if a not in('by_year',)},flush=True)
    for g_ in V:
        print('\n'+g_)
        for k,o in V[g_].items():
            if g_=='pca': print(' ',k,{a:(round(q['rmse'],4),round(q['diff'],4),round(q['lo'],4),round(q['hi'],4)) for a,q in o.items()})
            else: show(k,o)
    V['gp']={};P2={}
    with ProcessPoolExecutor(6) as e:
        for split,nm,p,sdv in e.map(gjob,[(a,b) for a in('district','year','forward') for b in('none','own history','geo','ndvi12','tessera','aef','geo+x:ndvi12','geo+x:tessera','geo+x:aef')]):
            tgt=ytil if split=='district' else Y;ref=cal if split=='district' else refs[split];o=sc(p,ref,tgt);ok=np.isfinite(p);o['cover95']=float((np.abs(tgt-p)[ok]<1.96*sdv[ok]).mean());V['gp'][f'{split}|{nm}']=o;P2[f'{split}|{nm}']=p
            if nm!='none' and split!='district': V['gp'][f'{split}|{nm}']['vs_nearest']={a:b for a,b in sc(p,tb('nearest year(s)',None if split=='year' else 2020),Y).items() if a in('rmse','diff','lo','hi','ylo','yhi')}
            show(f'{split}|{nm}',o)
        for split in('district','year','forward'):
            for x in('ndvi12','tessera','aef'): V['gp'][f'{split}|{x} over geo']=sc(P2[f'{split}|geo+x:{x}'],P2[f'{split}|geo'],ytil if split=='district' else Y);show(f'{split}|{x} over geo',V['gp'][f'{split}|{x} over geo'])
        V['exchange']={}
        for k,kind,o in e.map(ex,[(k,q,200,i) for i,(k,q) in enumerate([(k,q) for k in('ndvi12','tessera','aef') for q in('random','near','far','division','years')])]): V['exchange'][f'{k}|{q}' if False else f'{k}|{kind}']=o;show(f'{k}|{kind}',o)
    json.dump(V,open('results/incremental_and_history.json','w'),indent=1);np.savez('results/gp_predictions.npz',**P2)
