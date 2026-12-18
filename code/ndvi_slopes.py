"""NDVI and Boro yield: slopes, decomposition, exchange test, dates and weather models.
usage: python code/ndvi_slopes.py [MIN]   MIN = smallest number of masked pixels: 1 -> all 64 districts, 100 -> the 61 districts used for prediction"""
import sys
exec(open('code/panel_lib.py').read())
# ---------- 64-district MODIS panel ----------
MIN=int(sys.argv[1]) if len(sys.argv)>1 else 1;TAG='64' if MIN<=1 else '61'
f=[x for x in sorted(glob.glob('data/modis_part_*.csv')) if '2025' not in x]
if f:
    m=pd.concat([pd.read_csv(x) for x in f]).drop_duplicates(['district','year','mask']).reset_index(drop=True)
    for a_,b_ in(('d-029','d-028'),('d-013','d-012')): m[b_]=m[b_].fillna(m[a_]);m=m.drop(columns=a_)
    m['d']=m.district.replace({'Barisal':'Barishal','Bogra':'Bogura','Brahamanbaria':'Brahmanbaria','Chittagong':'Chattogram','Comilla':'Cumilla','Jessore':'Jashore','Jhalokati':'Jhalakathi','Maulvibazar':'Moulvibazar','Nawabganj':'Chapainawabganj'});m['y']=m.year
    dc=sorted([c for c in m if c.startswith('d') and c[1:].lstrip('+-').isdigit()],key=lambda c:int(c[1:]));R['missing_comps']={}
    for yr,ix in m.groupby('y').groups.items():
        for j,c in enumerate(dc):
            if m.loc[ix,c].isna().all():
                assert 0<j<len(dc)-1,(yr,c);R['missing_comps'][int(yr)]=c
                m.loc[ix,c]=(m.loc[ix,dc[j-1]]+m.loc[ix,dc[j+1]])/2
        m.loc[ix,'mean']=m.loc[ix,dc].mean(axis=1)
    print(R['missing_comps']);print(m.pivot_table(index='y',columns='mask',values='npix',aggfunc='sum'))
    w=pd.read_csv('data/yield_weather64.csv');w=w[w.crop=='Boro'].copy();w['d']=w.district;w['y']=w.year_end;w['yld']=w.yield_t_ha
    WX=['era_temp_mean_c','era_temp_min_mean_c','era_temp_max_mean_c','chirps_rain_total_mm','chirps_heavy20_days','era_rh_mean_pct','era_sm_0_28_mean']
    w=w[['d','y','yld']+WX];assert w.d.isin(m.d).all(),set(w.d)-set(m.d)
    mm=m[m['mask'].isin(MASK)&m.y.le(2024)];low=mm.groupby('d').npix.min();keep=low[low>=MIN].index;R['n_kept']=len(keep);R['dropped']=sorted(low[low<MIN].index)
    R['mask_pix']={k:int(v) for k,v in mm[mm.d.isin(keep)].groupby('mask').npix.mean().items()}
    P={k:w[w.d.isin(keep)].merge(mm[mm['mask']==k],on=['d','y']) for k in MASK};print({k:len(v) for k,v in P.items()})
    R['desc64']=P['hybrid'][['yld']+MET].describe().to_dict();R['yr64']=P['hybrid'].groupby('y')[['yld']+MET].mean().to_dict()
    R['m64']={k:{v:panel(P[k],v) for v in MET} for k in MASK}
    R['m64_placebo']={k:{v:placebo(P[k],v) for v in MET} for k in MASK}
    W_=P['hybrid'].copy();wins=[c for c in W_ if c.startswith('d') and c[1:].lstrip('+-').isdigit()];wins=sorted(wins,key=lambda c:int(c[1:]))
    R['windows']={c:panel(W_,c) for c in wins if W_[c].notna().all()}
    A=P['hybrid'].copy()
    for k in MASK:
        A=A.merge(P[k][['d','y']+MET].rename(columns={v:f'{v}_{k}' for v in MET}),on=['d','y'])
    sets={'base':[],**{f'{v}_{k}':[f'{v}_{k}'] for k in MASK for v in MET}}
    R['loyo64']=cv(A,sets);R['fwd64']=cv(A,sets,first=2020)
    ws={'base':[],'ndvi':[v+'_hybrid' for v in ('peak','mean')],'weather':WX,'both':WX+[v+'_hybrid' for v in ('peak','mean')]}
    R['wx_loyo']=cv(A,ws,models=('ols','ridge','rf','gbm'));R['wx_fwd']=cv(A,ws,first=2020,models=('ols','ridge','rf','gbm'))
    inc={k:ws[k] for k in('weather','both')};R['inc_loyo']=cv(A,inc,models=('ols','ridge','rf','gbm'),base='weather');R['inc_fwd']=cv(A,inc,first=2020,models=('ols','ridge','rf','gbm'),base='weather')
    A.to_csv(f'results/panel_{TAG}districts.csv',index=False);json.dump(R,open(f'results/ndvi_slopes_{TAG}.json','w'),indent=1)
