"""Verify actual guide export, OIDN output and consistent display conversion."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
p=argparse.ArgumentParser();p.add_argument('--dir',required=True);a=p.parse_args();d=Path(a.dir)
q=json.load(open(d/'guide-export-audit.json'));w,h=q['width'],q['height']
def read_pfm(p):
 with p.open('rb') as f:
  assert f.readline().strip()==b'PF';ww,hh=map(int,f.readline().split());scale=float(f.readline());assert (ww,hh)==(w,h) and scale<0
  arr=np.frombuffer(f.read(),dtype='<f4').reshape(h,w,3)*abs(scale)
 assert np.isfinite(arr).all();return arr
assert q['guides_actual_linear']
for label,k in q['files'].items():
 f=d/k['pfm_name'];assert hashlib.sha256(f.read_bytes()).hexdigest()==k['pfm_sha256'];read_pfm(f)
raw=read_pfm(d/'raw-linear.pfm');den=read_pfm(d/'oidn-filtered.pfm');changed=int(np.count_nonzero(raw!=den))
assert changed>0,'native filter no-op'
files={k:d/v for k,v in [('actual_raw','annular-north-eye.png'),('roundtrip_same_linear_raw','raw-roundtrip.png'),('actual_oidn_display','oidn-display.png')]}
ims={k:Image.open(v).convert('RGB') for k,v in files.items()};assert all(p.size==(w,h) for p in ims.values())
ar={k:np.asarray(v,dtype=float) for k,v in ims.items()}
delta=np.abs(ar['actual_raw']-ar['roundtrip_same_linear_raw']);mean=float(delta.mean());peak=float(delta.max())
# Small integer tolerance for independent Blender PNG dithering; if this
# fails, do not conflate the roundtrip display with original actual PNG.
r={'actual_linear_changed_channels':changed,'actual_linear_float_mae':float(np.abs(raw-den).mean()),'native_filter_output_finite':True,'same_agx_raw_roundtrip_mae_8bit':mean,'same_agx_raw_roundtrip_max_8bit':peak,'agx_equivalence_gate':mean<=.5 and peak<=3,'predeclared_tolerance':'0.5 mean channel code and 3 max code, 8-bit','resolution':[w,h],'guide_exports':q,'png_sha256':{k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in files.items()},'filtered_pfm_sha256':hashlib.sha256((d/'oidn-filtered.pfm').read_bytes()).hexdigest(),'no_new_geometry_detail_claim':True}
# Same predeclared CP26 flat-region high-frequency proxies and edge
# position/contrast. Compare raw roundtrip and filtered under identical
# color conversion, irrespective of original PNG gate.
rois={'floor_patch':(220,425,315,470),'ceiling_patch':(220,55,285,87),'shadow_stone_patch':(12,227,64,285)}
edges={'right_bright_pier_dark_boundary':(430,220,475,330),'same_pier_open_side':(355,220,408,330)}
def luma(v):return np.asarray(v,dtype=float).dot(np.array([.2126,.7152,.0722]))/255.
def residual(v,b):
 x=v.crop(b);return float(np.abs(luma(x)-luma(x.filter(ImageFilter.GaussianBlur(1.2)))).mean())
def edge(v,b):
 x=luma(v.filter(ImageFilter.GaussianBlur(1.3)).crop(b));g=np.diff(x.mean(axis=0));ix=int(np.argmax(np.abs(g)));return {'x':float(b[0]+ix+.5),'magnitude':float(abs(g[ix]))}
r['same_conversion_highpass_proxy']={k:{n:residual(v,b) for n,b in rois.items()} for k,v in ims.items()}
r['same_conversion_edge_stats']={k:{n:edge(v,b) for n,b in edges.items()} for k,v in ims.items()}
r['no_photo_accuracy_claim']=True
(d/'oidn-verification.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='guide_exports'},indent=2))
