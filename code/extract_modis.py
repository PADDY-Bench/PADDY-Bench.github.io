"""MOD13Q1 (16-day, 250 m) NDVI metrics per district under five masks, from Microsoft Planetary Computer.
usage: python code/extract_modis.py 2016,2017   -> data/modis_part_2016.csv (one file per call, named after the first year)"""
import warnings;warnings.filterwarnings('ignore')
import numpy as np,rasterio,json,sys,time,urllib.request,threading,pandas as pd
from rasterio.warp import reproject,Resampling,transform_geom
from rasterio.windows import from_bounds,Window
from rasterio.features import rasterize
from concurrent.futures import ThreadPoolExecutor
years=[int(y) for y in sys.argv[1].split(',')] if len(sys.argv)>1 else list(range(2016,2026))
API='https://planetarycomputer.microsoft.com/api'
def js(u,d=None):
    for k in range(8):
        try:
            r=urllib.request.Request(u,data=json.dumps(d).encode() if d else None,headers={'Content-Type':'application/json','User-Agent':'research-client'})
            return json.load(urllib.request.urlopen(r,timeout=60))
        except Exception as e: err=e;time.sleep(2*k+1)
    raise err
tok={}
lock=threading.Lock()
def sign(h,c):
    with lock:
        if c not in tok or time.time()-tok[c][1]>1500: tok[c]=(js(f'{API}/sas/v1/sign?href='+h)['href'].split('?',1)[1],time.time())
    return h+'?'+tok[c][0]
def search(c,bbox,dt=None):
    q={'collections':[c],'bbox':bbox,'limit':500}
    if dt:q['datetime']=dt
    r=js(f'{API}/stac/v1/search',q);f=r['features']
    while True:
        n=[l for l in r.get('links',[]) if l['rel']=='next']
        if not n or not r['features']: break
        r=js(n[0]['href'],n[0].get('body'));f+=r['features']
    return f
BB=[88.0,20.6,92.7,26.65]
items=[]
for y in years:
    items+=search('modis-13Q1-061',BB,f'{y-1}-12-01/{y}-06-05')
sel={}
for it in items:
    i=it['id'];
    if not i.startswith('MOD13Q1'):continue
    p=i.split('.');d=p[1][1:];t=p[2]
    if t not in('h25v06','h26v06'):continue
    Y,D=int(d[:4]),int(d[4:])
    hy=Y+1 if D>=337 else Y
    if hy in years and (D>=337 or D<=145): sel[(hy,(D if D<337 else D-365-(Y%4==0)),t)]=it
print('items',len(sel),flush=True)
# output grid: mosaic of both tiles clipped
with rasterio.open(sign(next(v for k,v in sel.items() if k[2]=='h25v06')['assets']['250m_16_days_NDVI']['href'],'modis-13Q1-061')) as r:
    crs=r.crs;T0=r.transform;px=T0.a
from rasterio.warp import transform_bounds
l,b,rr,t=transform_bounds('EPSG:4326',crs,*BB)
c0=int((l-T0.c)/px);r0=int((T0.f-t)/px);W=int((rr-l)/px)+2;H=int((t-b)/px)+2
r0=max(r0,0);TR=rasterio.Affine(px,0,T0.c+c0*px,0,-px,T0.f-r0*px)
print('grid',H,W,flush=True)
g=json.load(open('data/adm2.geojson'));names=[f['properties']['shapeName'] for f in g['features']]
Z=rasterize([(transform_geom('EPSG:4326',crs,f['geometry']),i+1) for i,f in enumerate(g['features'])],out_shape=(H,W),transform=TR,dtype='int16')
def frac(src,fn):
    with rasterio.open(src) as s:
        k=4;a=s.read(1,out_shape=(s.height//k,s.width//k),resampling=Resampling.nearest);tr=s.transform*rasterio.Affine.scale(s.width/(s.width//k),s.height/(s.height//k))
        out=np.zeros((H,W),'float32');w=fn(a,s.nodata).astype('float32')
        reproject(w,out,src_transform=tr,src_crs=s.crs,dst_transform=TR,dst_crs=crs,resampling=Resampling.average)
    return out
import os
if os.path.exists('data/masks.npz'):
    q=np.load('data/masks.npz');boro,crop=q['boro'],q['crop']
else:
    with rasterio.open('data/boro2017.tif') as s:
        z=s.read(1,window=Window(20000,20000,2000,2000));print('boro vals',np.unique(z,return_counts=True),flush=True)
    boro=frac('data/boro2017.tif',lambda a,n:(a==100))
    crop=np.zeros((H,W),'float32')
    for it in search('esa-worldcover',BB):
        if '2021' not in it['id']: continue
        with rasterio.open(sign(it['assets']['map']['href'],'esa-worldcover')) as s:
            k=8;a=s.read(1,out_shape=(s.height//k,s.width//k),resampling=Resampling.nearest);tr=s.transform*rasterio.Affine.scale(k)
            o=np.full((H,W),np.nan,'float32');reproject((a==40).astype('float32'),o,src_transform=tr,src_crs=s.crs,dst_transform=TR,dst_crs=crs,resampling=Resampling.average,dst_nodata=np.nan,src_nodata=None)
            crop=np.fmax(crop,np.nan_to_num(o))
    print('crop frac',crop[Z>0].mean(),'boro frac',boro[Z>0].mean(),flush=True)
    boro,crop=boro>.5,crop>.5;np.savez_compressed('data/masks.npz',boro=boro,crop=crop)  # share of Boro / cropland above one half
if len(sys.argv)>2: sys.exit()
idx=Z>0;NP=int(idx.sum())
def read(it,a,tile):
    for k in range(6):
        try:
            with rasterio.open(sign(it['assets'][a]['href'],'modis-13Q1-061')) as s:
                off=round((s.transform.c-TR.c)/px);ro=round((TR.f-s.transform.f)/-px) # row of grid top in tile = r0
                cs=max(0,-off);ce=min(s.width,W-off);re=min(s.height,r0+H)
                d=s.read(1,window=Window(cs,r0,ce-cs,re-r0));return off+cs,d
        except Exception as e: err=e;time.sleep(3*k+1)
    raise err
B={'ndvi':'250m_16_days_NDVI','evi':'250m_16_days_EVI','nir':'250m_16_days_NIR_reflectance','mir':'250m_16_days_MIR_reflectance','qa':'250m_16_days_pixel_reliability'}
rows=[];met=[];done=0
for y in years:
    ds=sorted({k[1] for k in sel if k[0]==y});st={b:np.full((len(ds),NP),np.nan,'float32') for b in B}
    def job(a):
        i,d,t,b=a
        if (y,d,t) not in sel: return
        o,x=read(sel[(y,d,t)],B[b],t);x=x.astype('float32')
        x[x<(-2000 if b in('ndvi','evi') else 0)]=np.nan
        full=np.full((H,W),np.nan,'float32');full[:x.shape[0],o:o+x.shape[1]]=x*(1 if b=='qa' else 1e-4)
        v=full[idx];ok=np.isfinite(v);st[b][i,ok]=v[ok]
    with ThreadPoolExecutor(12) as ex:list(ex.map(job,[(i,d,t,b) for i,d in enumerate(ds) for t in('h25v06','h26v06') for b in B]))
    bad=~(st['qa']<=1)
    for b in('ndvi','evi','nir','mir'): st[b][bad]=np.nan
    D=np.array(ds,float);pass
    def fill(a):
        n=np.isfinite(a).sum(0)
        s=pd.DataFrame(a,index=D).interpolate(method='index',limit_direction='both',axis=0).values;s[:,n<8]=np.nan;return s
    N=fill(st['ndvi']);E=fill(st['evi']);L=fill((st['nir']-st['mir'])/(st['nir']+st['mir']))
    # Xiao-type rule: flooding signal up to ~DOY 81, then EVI reaches >=50% of its seasonal max within following 4 composites
    fl=(L+0.05>=E)|(L+0.05>=N);emax=np.nanmax(E,0);ph=np.zeros(N.shape[1],bool)
    for i,d in enumerate(ds):
        if d<=81 and i+1<len(ds):
            fut=np.nanmax(E[i+1:i+5],0);ph|=fl[i]&(E[i]<0.5*emax+1e-6)&(fut>=0.5*emax)&(emax>=0.35)
    z=Z[idx];bf=boro[idx];cf=crop[idx];ok=np.isfinite(N).all(0)
    masks={'none':ok,'cropland':ok&(cf>.5),'boro2017':ok&(bf>.5),'hybrid':ok&(bf>.5)&ph,'pheno':ok&(cf>.5)&ph}
    pk=np.nanmax(N,0);mn=np.nanmean(N,0);ig=np.trapz(N,D,axis=0) if hasattr(np,'trapz') else np.trapezoid(N,D,axis=0)
    for m,k in masks.items():
        c=np.bincount(z[k],minlength=len(names)+1)
        f=lambda v:np.bincount(z[k],weights=v[k],minlength=len(names)+1)/np.maximum(c,1)
        P,M,I=f(pk),f(mn),f(ig);C=[f(N[i]) for i in range(len(ds))]
        for j,nm in enumerate(names,1): met.append(dict(district=nm,year=y,mask=m,npix=int(c[j]),peak=P[j],mean=M[j],integ=I[j],**{f'd{d:+04d}':C[i][j] for i,d in enumerate(ds)}))
    done+=1;print(f'PROGRESS {done}/{len(years)} year {y} comps {len(ds)} good {np.isfinite(st["ndvi"]).mean():.3f} hybrid/boro {masks["hybrid"].sum()/max(1,masks["boro2017"].sum()):.3f}',flush=True)
    pd.DataFrame(met).to_csv(f'data/modis_part_{years[0]}.csv',index=False)
