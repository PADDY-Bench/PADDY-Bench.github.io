"""AlphaEarth annual embeddings -> district means under each mask (160 m overview, no imagery kept)."""
import os,json,time,threading,numpy as np,pandas as pd,rasterio
from rasterio.warp import transform,transform_geom,transform_bounds
from rasterio.features import rasterize
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='60',GDAL_HTTP_CONNECTTIMEOUT='15',GDAL_HTTP_LOW_SPEED_TIME='20',GDAL_HTTP_LOW_SPEED_LIMIT='1000')
CA=os.environ.get('AEF_CACHE','/tmp/aef_cache');os.makedirs(CA,exist_ok=True)
BB=[88.0,20.6,92.7,26.65];CRS=rasterio.crs.CRS.from_proj4('+proj=sinu +lon_0=0 +x_0=0 +y_0=0 +R=6371007.181 +units=m +no_defs')
px=926.625433055833/4
# same grid as extract_modis.py: tile origin of h25v06 in the MODIS sinusoidal grid
ox,oy=-20015109.354+25*1111950.5196667,10007554.677-6*1111950.5196667
q=np.load('data/masks.npz');boro,crop=q['boro'],q['crop'];H,W=boro.shape
l,b,r,t=transform_bounds('EPSG:4326',CRS,*BB);c0=int((l-ox)/px);r0=max(int((oy-t)/px),0)
TR=rasterio.Affine(px,0,ox+c0*px,0,-px,oy-r0*px);print('grid offset',c0,r0,H,W,flush=True)
g=json.load(open('data/adm2.geojson'));names=[f['properties']['shapeName'] for f in g['features']]
Z=rasterize([(transform_geom('EPSG:4326',CRS,f['geometry']),i+1) for i,f in enumerate(g['features'])],out_shape=(H,W),transform=TR,dtype='int16')
print('boro share inside districts',boro[Z>0].mean(),'outside',boro[Z==0].mean(),flush=True)
M=['none','cropland','boro2017'];n=len(names)+1
d=pd.read_csv('data/alphaearth_tiles.csv');yrs=sorted(d.year.unique())
Sm={(y,m):np.zeros((n,64)) for y in yrs for m in M};C={(y,m):np.zeros(n) for y in yrs for m in M};L=threading.Lock();k=[0];fail=[];val={}
def job(x):
    """one tile -> per-mask district sums, cached so that a rerun resumes"""
    fn=f"{CA}/{x.year}_{x.utm_zone}_{x.path.split('/')[-1]}.npz"
    if not os.path.exists(fn):
        u='/vsicurl/'+x.path.replace('s3://us-west-2.opendata.source.coop/','https://data.source.coop/')
        for a in range(12):
            try:
                with rasterio.open(u,overview_level=3) as s: v=s.read();T=s.transform;c=s.crs
                break
            except Exception as e: err=e;time.sleep(min(3*a+1,20))
        else: fail.append((x.path,str(err)));return
        h,w=v.shape[1:];jj,ii=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5);X=T.c+T.a*jj;Yy=T.f+T.e*ii
        ok=(v[0]!=-128);vl=ok.mean();lon=np.array(transform(c,'EPSG:4326',X.ravel(),Yy.ravel())[0]).reshape(h,w)
        ok&=(lon<90) if x.utm_zone=='45N' else (lon>=90)
        sx,sy=transform(c,CRS,X[ok],Yy[ok]);co=np.floor((np.array(sx)-TR.c)/px).astype(int);ro=np.floor((TR.f-np.array(sy))/px).astype(int)
        e=v[:,ok].astype('float32').T;e=(e/127.5)**2*np.sign(e);i=(co>=0)&(co<W)&(ro>=0)&(ro<H);co,ro,e=co[i],ro[i],e[i];z=Z[ro,co]
        S={'none':z>0,'cropland':(z>0)&(crop[ro,co]>.5),'boro2017':(z>0)&(boro[ro,co]>.5)};o={'valid':vl}
        for m,s in S.items():
            o['c_'+m]=np.bincount(z[s],minlength=n);q=np.zeros((n,64))
            for j in np.unique(z[s]): q[j]=e[s][z[s]==j].sum(0)
            o['s_'+m]=q
        np.savez(fn+'.tmp.npz',**o);os.replace(fn+'.tmp.npz',fn)
    o=np.load(fn)
    with L:
        val[x.path]=float(o['valid'])
        for m in M: C[x.year,m]+=o['c_'+m];Sm[x.year,m]+=o['s_'+m]
        k[0]+=1
        if k[0]%33==0: print(f'PROGRESS {k[0]}/{len(d)}',flush=True)
with ThreadPoolExecutor(10) as ex: list(ex.map(job,d.itertuples()))
print('failed',fail,flush=True)
o=[dict(district=nm,year=y,mask=m,npix=int(C[y,m][j]),**{f'A{b:02d}':Sm[y,m][j,b]/max(C[y,m][j],1) for b in range(64)}) for y in yrs for m in M for j,nm in enumerate(names,1)]
d['valid']=d.path.map(val);d.to_csv('data/alphaearth_tile_valid.csv',index=False)
pd.DataFrame(o).to_csv('data/alphaearth_district.csv',index=False)
p=pd.DataFrame(o).pivot_table(index='year',columns='mask',values='npix',aggfunc='sum');print(p)
