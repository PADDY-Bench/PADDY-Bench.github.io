"""Slopes without flagged districts, single years, single districts or small Boro areas (64 districts)."""
exec(open('code/panel_lib.py').read())
A=pd.read_csv('results/panel_64districts.csv');w=pd.read_csv('data/yield_weather64.csv');w=w[w.crop=='Boro'];w['y']=w.year_end;w['d']=w.district
A=A.merge(w[['d','y','qa_any','qa_yld25','area_ha']],on=['d','y']);O={}
f=lambda d,v:{s:tuple(round(panel(d,v)[s][q],4) for q in('b','p_wild')) for s in('fe','twfe','fd')}
bad=A[A.qa_any>0].d.unique();print('flagged districts',bad, int(A.qa_any.sum()))
for k in('cropland','boro2017','hybrid'):
    v='mean_'+k;O[k]={'all':f(A,v),'no_flagged_districts':f(A[~A.d.isin(bad)],v),'no_2017_2023':f(A[~A.y.isin([2017,2023])],v),'no_2024':f(A[A.y<2024],v)}
    big=A.groupby('d').area_ha.mean();O[k]['large_area_half']=f(A[A.d.isin(big[big>big.median()].index)],v)
    b=[panel(A[A.d!=d],v,False)['twfe']['b'] for d in A.d.unique()];O[k]['twfe_drop_one_range']=(round(min(b),4),round(max(b),4));b=[panel(A[A.y!=y],v,False)['twfe']['b'] for y in A.y.unique()];O[k]['twfe_drop_year_range']=(round(min(b),4),round(max(b),4))
json.dump(O,open('results/ndvi_robustness.json','w'),indent=1);print(json.dumps(O,indent=0))
