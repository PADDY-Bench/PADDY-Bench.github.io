"""TESSERA v1.1 annual embeddings at fixed Boro patches (32x32 px, 320 m): manual sharded-zarr range reads."""
import numpy as np,pandas as pd,requests,sys,time,json,threading
from numcodecs import Blosc
from concurrent.futures import ThreadPoolExecutor
B='https://data.source.coop/tessera/tessera/zarr/v1.1-dclimate';bl=Blosc();loc=threading.local();NY=int(sys.argv[1]) if len(sys.argv)>1 else 9;LIM=int(sys.argv[2]) if len(sys.argv)>2 else None
def get(u,rg):
    if not hasattr(loc,'s'): loc.s=requests.Session()
    for k in range(10):
        try:
            r=loc.s.get(u,headers={'Range':rg,'User-Agent':'research-client'},timeout=(15,60))
            if r.status_code==404: return None
            if r.status_code in(200,206): return r.content
            e=r.status_code
        except Exception as x: e=x
        time.sleep(min(2*k+1,20))
    raise RuntimeError(f'{u} {e}')
ix={};lk={};gl=threading.Lock()
def index(u):
    with gl: l=lk.setdefault(u,threading.Lock())
    with l:
        if u not in ix:
            q=get(u,'bytes=-262148');ix[u]=None if q is None else np.frombuffer(q[:-4],'<u8').reshape(128,128,2)
    return ix[u]
meta={z:{a:json.loads(get(f'{B}/utm{z}/{a}','bytes=0-')) for a in('zarr.json',)} for z in(45,46)}
T={z:meta[z]['zarr.json']['attributes']['spatial:transform'] for z in meta};print(T)
def tarr(z): return np.frombuffer(bl.decode(get(f'{B}/utm{z}/time/c/0','bytes=0-')),'<i4')
for z in(45,46): print(z,'time',tarr(z),json.loads(get(f'{B}/utm{z}/time/zarr.json','bytes=0-')).get('attributes'))
def chunk(z,a,t,r,c):
    sr,sc=r//4096,c//4096;u=f'{B}/utm{z}/{a}/c/{t}/0/{sr}/{sc}' if a=='embeddings' else f'{B}/utm{z}/{a}/c/{t}/{sr}/{sc}'
    i=index(u)
    if i is None: return None
    o,n=i[(r%4096)//32,(c%4096)//32]
    if o==2**64-1: return None
    q=bl.decode(get(u,f'bytes={o}-{o+n-1}'))
    return np.frombuffer(q,'i1').reshape(128,32,32) if a=='embeddings' else np.frombuffer(q,'<f4').reshape(32,32)
p=pd.read_csv('data/tessera_points.csv');p['pid']=np.arange(len(p))
if LIM: p=p.groupby('district').head(LIM).head(40)
jobs=[(x.pid,x.zone,int((T[x.zone][5]-x.n)/10),int((x.e-T[x.zone][2])/10),t) for x in p.itertuples() for t in range(NY)]
out={};done=[0];t0=time.time()
def run(j):
    pid,z,r,c,t=j;s=chunk(z,'scales',t,r,c);v=None;n=0
    if s is not None:
        e=chunk(z,'embeddings',t,r,c);ok=np.isfinite(s)&(s>0)
        if e is not None and ok.any(): v=(e[:,ok]*s[ok]).mean(1);n=int(ok.sum())
    out[pid,t]=(v,n);done[0]+=1
    if done[0]%1000==0: print(f'PROGRESS {done[0]}/{len(jobs)} {time.time()-t0:.0f}s',flush=True)
with ThreadPoolExecutor(24) as ex: list(ex.map(run,jobs))
import os;os.makedirs('data',exist_ok=True)
good=[q for q in p.pid if all(out[q,t][1]>=512 for t in range(NY))];print('patches valid in every year',len(good),'of',len(p))
d=p.set_index('pid').district;rows=[]
for nm,g in d.loc[good].groupby(d.loc[good]):
    for t in range(NY): rows.append(dict(district=nm,year=2017+t,mask='boro2017',npix=len(g),**{f'A{b:03d}':x for b,x in enumerate(np.mean([out[q,t][0] for q in g.index],0))}))
pd.DataFrame(rows).to_csv('data/tessera_district.csv',index=False);print('rows',len(rows),'min patches',min(r['npix'] for r in rows),'DONE')
