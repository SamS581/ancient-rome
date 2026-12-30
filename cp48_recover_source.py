"""Recover source plate patch correspondence after workspace reset.
Original local composite was not persisted; CP48 frozen annotated crop is.
Re-identify source plate pixels; no claim exact original collage bytes.
"""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.signal import fftconvolve
import json,hashlib
R=Path(__file__).parent;S=R/'assets/cp48-source'
anno=Image.open(S/'plan-picks.png').convert('L').resize((270,660),Image.Resampling.LANCZOS)
plates={'30-preview-crop':Image.open(S/'lanciani30-east-crop.png').convert('L'),'36UL-crop':Image.open(S/'lanciani36-east-crop.png').convert('L')}
# Use source plan corners/letter-free background areas with clear linework.
patches=[(150,35,250,115),(110,105,240,192),(125,230,255,315),(80,330,210,415),(145,440,258,510),(174,555,254,645)]
def match(im,tpl):
 # Reduced NCC, then full resolution local refinement around candidate.
 a=np.asarray(im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS),dtype=np.float32)
 t=np.asarray(tpl.resize((tpl.width//2,tpl.height//2),Image.Resampling.LANCZOS),dtype=np.float32)
 t-=t.mean();var=(t*t).sum();cross=fftconvolve(a,t[::-1,::-1],mode='valid')
 ones=np.ones(t.shape,np.float32);sa=fftconvolve(a,ones,mode='valid');saa=fftconvolve(a*a,ones,mode='valid')
 ncc=cross/np.sqrt(np.maximum((saa-sa*sa/t.size)*var,1e-8));j,i=np.unravel_index(np.argmax(ncc),ncc.shape)
 x0=2*i;y0=2*j;roi=im.crop((max(0,x0-12),max(0,y0-12),min(im.width,x0+tpl.width+14),min(im.height,y0+tpl.height+14)))
 f=np.asarray(roi,np.float32);g=np.asarray(tpl,np.float32);g-=g.mean();var=(g*g).sum()
 c=fftconvolve(f,g[::-1,::-1],mode='valid');one=np.ones(g.shape,np.float32)
 a=fftconvolve(f,one,mode='valid');b=fftconvolve(f*f,one,mode='valid');cc=c/np.sqrt(np.maximum((b-a*a/g.size)*var,1e-8))
 j,i=np.unravel_index(np.argmax(cc),cc.shape)
 return float(cc[j,i]),int(max(0,x0-12)+i),int(max(0,y0-12)+j)
out=[]
for box in patches:
 tpl=anno.crop(box)
 res=[]
 for k,im in plates.items():
  if box[1]<520 and k!='30-preview-crop':continue
  if box[1]>=520 and k!='36UL-crop':continue
  # Different archive scans; previous local stitch not persisted.
  for scale in ((.95,1.,1.05,1.1,1.15,1.2,1.25,1.3) if k=='30-preview-crop' else (.9,.95,1.,1.05,1.1,1.15)):
   tt=tpl.resize((round(tpl.width*scale),round(tpl.height*scale)),Image.Resampling.LANCZOS)
   nc,x,y=match(im,tt);res.append((nc,k,scale,x,y))
 best=max(res)
 out.append(dict(annotated_crop_half_px=box,normalized_cross_correlation=best[0],source_plate=best[1],source_scale=best[2],source_top_left_px=list(best[3:])))
 print(out[-1],flush=True)
(S/'source-recovery-correspondence.json').write_text(json.dumps({'recovered_correspondences':out,'source_crops_sha256':{k:hashlib.sha256((S/('lanciani30-east-crop.png' if k=='30-preview-crop' else 'lanciani36-east-crop.png')).read_bytes()).hexdigest() for k in plates},'original_exact_composite_not_recovered':True,'note':'Frozen picked coordinates and annotated crop unchanged. Matching of archival plate texture is source restoration diagnostic, not ancient scale validation.'},indent=2))
