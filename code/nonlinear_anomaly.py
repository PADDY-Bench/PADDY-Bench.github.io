"""Is the residual skill of nonlinear models on year-centred embeddings district-specific, or the year recovered another way?"""
s=open('code/nonlinear_and_planted.py').read();exec(s[:s.index("cal=dist_cv(None,True)")])
yj=yc_(ytil);o={};tot=(ytil**2).sum();cv_=tot-(yj**2).sum()
for kd in('rf','svr'):
    for nm,X in(('ndvi12_yc',NWj),('aef_yc',Aj)):
        p=ncv(X,kd);pw=w_(p);c=Yr@(Yr.T@pw/D);a=yc_(ncv(X,kd,False,yj))
        e0=np.array([(yj[di==i]**2).sum()-((yj-a)[di==i]**2).sum() for i in range(D)]);bs=(W@e0)/(yj**2).sum()
        o[f'{kd}|{nm}']=dict(common_share=float((c@ytil)/(pw@ytil)),r_yearmean=float(np.corrcoef(Yr.T@p/D,Yr.T@ytil/D)[0,1]),anom_r2=float(1-((yj-a)**2).sum()/(yj**2).sum()),lo=float(np.quantile(bs,.025)),hi=float(np.quantile(bs,.975)),anom_r=float(np.corrcoef(yj,a)[0,1]))
        print(kd,nm,{k:round(v,3) for k,v in o[f'{kd}|{nm}'].items()})
for nm,X in(('ndvi12_yc',NWj),('aef_yc',Aj)):
    p=np.zeros(len(Y),int)
    for k in range(10):
        te=np.isin(di,np.where(fold==k)[0]);M=__import__('sklearn.ensemble',fromlist=['x']).RandomForestClassifier(400,random_state=0,n_jobs=4).fit(X[~te],ti[~te]);p[te]=M.predict(X[te])
    o['yearacc_rf|'+nm]=float((p==ti).mean());print('year accuracy from year-centred features, RF',nm,o['yearacc_rf|'+nm])
json.dump(o,open('results/nonlinear_anomaly.json','w'),indent=1)
