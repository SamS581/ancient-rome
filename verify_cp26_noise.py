"""Analyze actual fixed-camera CP16 sampling and native denoise proof.
These are image-space variance/edge-preservation diagnostics, not
ground truth photographic accuracy or measured historical appearance.
No enhancement or reconstructed image produced here.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
P=argparse.ArgumentParser()
P.add_argument('--baseline',default='proof/cp16-candidate/annular-north-eye.png')
P.add_argument('--raw',required=True);P.add_argument('--denoised',required=True)
P.add_argument('--out',required=True)
A=P.parse_args()
paths={k:Path(v) for k,v in [('archived_8sample_raw',A.baseline),('new_16sample_raw',A.raw),('native_denoised_same_16sample_render',A.denoised)]}
im={k:Image.open(p).convert('RGB') for k,p in paths.items()}
assert all(v.size==(640,480) for v in im.values()),{k:v.size for k,v in im.items()}
# Frozen approximate broad surface patches chosen in the actual prior
# raw, avoiding known strong architectural silhouette lines.
ROIS={'floor_patch':(220,425,315,470),'ceiling_patch':(220,55,285,87),'shadow_stone_patch':(12,227,64,285)}
EDGES={'right_bright_pier_dark_boundary':(430,220,475,330),'same_pier_open_side':(355,220,408,330)}
def luma(v):
 return np.asarray(v,dtype=float).dot(np.array([.2126,.7152,.0722]))/255.
def hp(v,box):
 x0,y0,x1,y1=box
 # High-frequency residual includes actual texture; not pure photon
 # noise. Same exact patches across independently sampled images.
 c=luma(v.crop(box));sm=luma(v.crop(box).filter(ImageFilter.GaussianBlur(radius=1.2)))
 return {'mean_absolute_highpass':float(np.mean(np.abs(c-sm))),'rms_highpass':float(np.sqrt(np.mean((c-sm)**2))),'mean_luma':float(c.mean())}
def edge(v,box):
 c=luma(v.filter(ImageFilter.GaussianBlur(radius=1.3)).crop(box))
 grad=np.diff(c.mean(axis=0));ix=int(np.argmax(np.abs(grad)))
 return {'edge_x_px':float(box[0]+ix+.5),'gradient_magnitude':float(abs(grad[ix]))}
q={'method':'fixed-camera actual native compositor denoise; image-space proxy only','resolution':[640,480],
   'source_hashes':{k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()},
   'predeclared_flat_patch_boxes':ROIS,'predeclared_vertical_edge_boxes':EDGES,
   'surface_highpass_proxy':{m:{k:hp(v,x) for k,x in ROIS.items()} for m,v in im.items()},
   'edge_statistics':{m:{k:edge(v,x) for k,x in EDGES.items()} for m,v in im.items()},
   'no_photo_accuracy_claim':True,'new_geometry_claim':False}
for k in EDGES:
 a=q['edge_statistics']['new_16sample_raw'][k];b=q['edge_statistics']['native_denoised_same_16sample_render'][k]
 q.setdefault('same_render_edge_difference',{})[k]={'position_delta_px':abs(a['edge_x_px']-b['edge_x_px']),'gradient_ratio':b['gradient_magnitude']/max(a['gradient_magnitude'],1e-12)}
Path(A.out).write_text(json.dumps(q,indent=2))
print(json.dumps(q,indent=2))
