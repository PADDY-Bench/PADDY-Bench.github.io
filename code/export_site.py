"""Write static/js/data.js (numbers, district series and simplified boundaries for the web page) from data/ and results/."""
import json, numpy as np, pandas as pd
V=json.load(open('results/incremental_and_history.json'));S=json.load(open('results/ndvi_slopes_64.json'));E=json.load(open('results/checks_alphaearth_boro2017.json'));T=json.load(open('results/checks_tessera_boro2017.json'));X=json.load(open('results/nonlinear_and_planted.json'))['models']
rep={'Barisal':'Barishal','Bogra':'Bogura','Brahamanbaria':'Brahmanbaria','Chittagong':'Chattogram','Comilla':'Cumilla','Jessore':'Jashore','Jhalokati':'Jhalakathi','Maulvibazar':'Moulvibazar','Nawabganj':'Chapainawabganj'}
n=pd.read_csv('data/ndvi_modis_64districts_2016_2025.csv');n['d']=n.District.replace(rep)
y=pd.read_csv('data/yield_weather64.csv');y=y[y.crop=='Boro']
def thin(p,tol=.012):
    p=np.array(p)[:,:2]
    def f(a,b):
        if b<=a+1: return []
        q=p[a+1:b];u=p[b]-p[a];L=np.hypot(*u)+1e-12;h=np.abs(u[0]*(q[:,1]-p[a,1])-u[1]*(q[:,0]-p[a,0]))/L if L>1e-9 else np.hypot(*(q-p[a]).T);k=h.argmax()
        return f(a,a+1+k)+[a+1+k]+f(a+1+k,b) if h[k]>tol else []
    m=len(p)//2;i=[0]+f(0,m)+[m]+f(m,len(p)-1)+[len(p)-1];return p[i]
kx=np.cos(np.radians(23.7));x0,y1,sc=88.0,26.65,100
def path(g):
    P=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'];o=''
    for q in P:
        r=thin(q[0])
        if len(r)<4: continue
        o+='M'+'L'.join(f'{(a-x0)*kx*sc:.1f},{(y1-b)*sc:.1f}' for a,b in r)+'Z'
    return o
import sys;sys.setrecursionlimit(20000)
D=[]
for f in json.load(open('data/adm2.geojson'))['features']:
    d=rep.get(f['properties']['shapeName'],f['properties']['shapeName']);a=y[y.district==d].sort_values('year_end');assert len(a)==9,d
    s={m:[round(v,4) for v in n[(n.d==d)&(n.Mask==m)].sort_values('Year').Mean_NDVI] for m in('cropland','boro2017')};assert len(s['cropland'])==10
    D.append(dict(n=d,p=path(f['geometry']),y=[round(v,3) for v in a.yield_t_ha],v=s['cropland'],b=s['boro2017']))
r=lambda o:[round(o['rmse'],4),round(o['diff'],4),round(o['lo'],4),round(o['hi'],4)]
K=[('ndvi12','NDVI (12 dates)',E['placebo']['ndvi12'],E['district_cv']['ndvi12_yc']),('tessera','TESSERA',T['placebo']['aef'],T['district_cv']['aef_yc']),('aef','AlphaEarth',E['placebo']['aef'],E['district_cv']['aef_yc'])]
out=dict(districts=D,years=list(range(2016,2026)),
 checks={k:dict(label=l,own=V['district'][k]['r2w'],cal=V['district']['calendar']['r2w'],swap=p['placebo'],yc=c['r2w'],plus=V['district']['cal+'+k]['r2w'],acc=V['subspace'][k+'|all']['acc'],sub=[V['subspace'][f'{k}|{q}']['r2'] for q in('all','year','rest')]) for k,l,p,c in K},
 slopes={m:{e:[S['m64'][m]['mean'][e]['b'],S['m64'][m]['mean'][e]['se']] for e in('fe','fe_trend','twfe')} for m in('none','cropland','boro2017','hybrid')},
 errors=dict(district=[['Calendar + NDVI (12 dates)','s']+r(V['district']['cal+ndvi12']),['Calendar + TESSERA','s']+r(V['district']['cal+tessera']),['Calendar + AlphaEarth','s']+r(V['district']['cal+aef']),['Calendar + AlphaEarth, random forest','s']+r(X['rf|cal+aef']),['Gaussian process (geography)','h']+r(V['gp']['district|geo'])],
  **{n_:[['Trend + NDVI (12 dates)','s']+r(V[t]['trend+ndvi12']),['Trend + TESSERA','s']+r(V[t]['trend+tessera']),['Trend + AlphaEarth','s']+r(V[t]['trend+aef']),['Adjacent seasons (average)' if g=='year' else 'Previous season','h']+r(V[t]['nearest year(s)']),['Gaussian process (geography)','h']+r(V['gp'][g+'|geo']),['Gaussian process + AlphaEarth','g']+r(V['gp'][g+'|geo+x:aef'])] for n_,t,g in(('year','time_year','year'),('forward','time_forward','forward'))}),
 base=dict(district=V['district']['calendar']['rmse'],year=V['time_year']['trend']['rmse'],forward=V['time_forward']['trend']['rmse']))
open('static/js/data.js','w').write('window.PD='+json.dumps(out,separators=(',',':'))+';\n');import os;print(os.path.getsize('static/js/data.js')//1024,'KB')
