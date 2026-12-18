"""Draw 60 fixed Boro points per district (seed 2027) -> data/tessera_points.csv"""
import os,sys,json,numpy as np,pandas as pd
src=open('code/extract_alphaearth.py').read();src=src[:src.index("M=['none'")];src=src.replace("os.makedirs(CA,exist_ok=True)","pass")
exec(src)
from rasterio.warp import transform
rng=np.random.default_rng(2027);o=[]
for j,nm in enumerate(names,1):
    r_,c_=np.where((Z==j)&(boro>.5))
    if len(r_)<100: continue
    k=rng.permutation(len(r_))[:60];X=TR.c+(c_[k]+.5)*px;Y=TR.f-(r_[k]+.5)*px;lo,la=transform(CRS,'EPSG:4326',X,Y)
    for a,b in zip(lo,la):
        z=45 if a<90 else 46;e,n=transform('EPSG:4326',f'EPSG:{32600+z}',[a],[b]);o.append((nm,z,a,b,e[0],n[0]))
p=pd.DataFrame(o,columns=['district','zone','lon','lat','e','n']);p.to_csv('data/tessera_points.csv',index=False);print(len(p),p.district.nunique())
