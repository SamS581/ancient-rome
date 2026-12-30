"""Original periodic point-tool microheight, no captured historic marks."""
import numpy as np,math,json,hashlib
from PIL import Image
from pathlib import Path
rng=np.random.default_rng(291820);N=1536;extent=1.2; mpp=extent/N
a=np.ones((N,N),dtype=np.float32)
# Short irregular grouped depressions, periodized at edges. Depth is
# normalized; physical 2.5mm scale bounded in candidate material.
for k in range(1800):
 x,y=rng.uniform(0,N,2);length=rng.uniform(.004,.012)/mpp;wide=rng.uniform(.0018,.0044)/mpp
 angle=rng.normal(.25,.45);c,s=math.cos(angle),math.sin(angle);rad=math.ceil(length+wide)+2
 ix=np.arange(math.floor(x)-rad,math.floor(x)+rad+1);iy=np.arange(math.floor(y)-rad,math.floor(y)+rad+1)
 xx,yy=np.meshgrid(ix-x,iy-y);u=(xx*c+yy*s)/(length*.5);v=(-xx*s+yy*c)/(wide*.5)
 r=np.sqrt(u*u+v*v);d=np.maximum(0,1-r);d=d*d*rng.uniform(.35,.85)
 idx=np.ix_(iy%N,ix%N);a[idx]=np.minimum(a[idx],1-d)
p=Path('assets/cp29-material/point-chisel-height.png');Image.fromarray(np.round(a*65535).astype(np.uint16)).save(p)
f={'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'dimensions':[N,N],'meter_extent':extent,'texel_m':mpp,'strokes':1800,'length_inferred_m':[.004,.012],'width_inferred_m':[.0018,.0044],'depth_inferred_shader_max_m':.0025,'coverage_nonflat':float((a<1).mean()),'min_normalized_height':float(a.min()),'seed':291820,'license':'original generated asset, not source photo','periodic_wrap':True,'historical_exact_measurement':False}
p.with_name('manifest.json').write_text(json.dumps(f,indent=2));print(json.dumps(f,indent=2))
