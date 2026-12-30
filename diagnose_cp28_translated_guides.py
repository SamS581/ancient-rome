"""Inspect untouched EXR guides after failed strict albedo range check.
No render, no filtering, no clipping, no image modification.
"""
import bpy,numpy as np,hashlib,json,sys
from pathlib import Path
d=Path(sys.argv[sys.argv.index('--')+1])
q={}
for label in ('raw-linear','albedo-linear','normal-linear'):
 p=d/(label+'-0001.exr');im=bpy.data.images.load(str(p.resolve()),check_existing=False)
 w,h=im.size;orig=im.colorspace_settings.name;im.colorspace_settings.name='Non-Color'
 data=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(data)
 v=data.reshape(h,w,4)[:,:,:3];finite=np.isfinite(v).all()
 a={'exr_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'original_colorspace':orig,'sampled_as':'Non-Color','dimensions':[w,h],'finite':bool(finite),'min':float(v.min()),'max':float(v.max())}
 if label=='albedo-linear':
  bad=(v>1.05).any(2); yy,xx=np.nonzero(bad);a.update({'pixels_over_1_05':len(xx),'fraction':len(xx)/(w*h),'top_left_bbox':[int(xx.min()),int(h-1-yy.max()),int(xx.max()),int(h-1-yy.min())],'invalid_max_per_channel':v[bad].max(0).tolist(),'minimum_inside_guide':float(v.min())})
  maxloc=np.unravel_index(v.argmax(),v.shape);a['max_pixel_top_left_rgb']=[int(maxloc[1]),int(h-1-maxloc[0]),int(maxloc[2])]
  a['strict_gate_passed']=bool(v.min()>=-.01 and v.max()<=1.05)
 q[label]=a
(d/'failed-guide-exr-diagnosis.json').write_text(json.dumps(q,indent=2))
print(json.dumps(q,indent=2))
