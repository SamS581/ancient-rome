"""Derive exact source photograph distributions and stationary fine-scale grain.
No raw archaeological motif/ruin crack or measured albedo/normal claim.
"""
from pathlib import Path
import math,hashlib,json
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parent/'assets/cp58'
CROPS={
'livius-numidian-source.jpg':[(410,45,500,115),(50,42,115,100),(277,123,343,165)],
'traiano-marble-source.jpg':[(1535,1210,1735,1330),(90,1000,235,1170),(1250,690,1380,800)],
'livius-cipollino-source.jpg':[(25,30,175,130),(410,20,560,180),(385,250,575,365)],
'geodil722-source.jpg':[(510,680,2140,1500)],
'geodil509-source.jpg':[(650,420,1500,970)],
}
SOURCE={
'livius-numidian-source.jpg':{'source':'https://www.livius.org/site/assets/files/47051/numidian_yellow_marbles.jpg','license':'CC0 1.0 (Jona Lendering)','reference':'Palatine museum Numidian object, rough faces; hue/structure only; no cracks copied','sha1':'ce7657b4c2fb35a63891c0ef28d0bd323c3f0478'},
'traiano-marble-source.jpg':{'source':'https://upload.wikimedia.org/wikipedia/commons/3/30/MarmiForoTraianoRoma.jpg','license':'PD author worldwide (MM)','reference':'later 106-112 CE Trajan Forum exposed yellow stone; hue comparator only; exclude paving motif, cracks, modern weathering','sha1':'0dedd214c0e6f302fc238f67e9f1f49dad38073a'},
'livius-cipollino-source.jpg':{'source':'https://www.livius.org/site/assets/files/47044/cipollino_ephesus_terrace_houses.jpg','license':'CC0 1.0 (Jona Lendering)','reference':'Ephesus Roman marble, folded green colors; no exact site phase, crack or pattern transplanted','sha1':'d310b980fe914d68315e699638c21db5f5dc55ba'},
'geodil722-source.jpg':{'source':'https://geodil.dperkins.org/i/722.jpg','license':'CC0 1.0, Darla Sondrol; reviewed Wikimedia 2026-08-18','reference':'UND mineralogy #610 polished 11cm cipolino specimen; measured crop scale range','sha1':'f95e48c830542f927c30d599c42c7ed94d6be031'},
'geodil509-source.jpg':{'source':'https://geodil.dperkins.org/i/509.jpg','license':'CC0 1.0, Nessa Eull; reviewed Wikimedia 2026-08-18','reference':'Ward #176 Georgia USA 99% calcite 8.5cm specimen; analogue micrograin only, not Carrara or old surface reflectance','sha1':'9653459711be44b5dbbba0a76dc4adce45bdacec'},
}
def srgb_linear(x):
 x=np.array(x,float);return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def digest(p):
 b=p.read_bytes();return {'bytes':len(b),'sha1':hashlib.sha1(b).hexdigest(),'sha256':hashlib.sha256(b).hexdigest()}
def sample():
 stats={}
 for name,boxes in CROPS.items():
  p=base/name;im=Image.open(p).convert('RGB');all=[];per=[]
  h=digest(p);assert h['sha1']==SOURCE[name]['sha1'],name
  for b in boxes:
   x=np.asarray(im.crop(b),float)/255
   g=np.max(abs(np.gradient(x,axis=0))+abs(np.gradient(x,axis=1)),axis=2)
   y=(x*np.array([.2126,.7152,.0722])).sum(2)
   # Robustly exclude high-gradient/outlier values: not de-lighting or calibrated photometry.
   mask=(g<np.quantile(g,.8))&(y>np.quantile(y,.15))&(y<np.quantile(y,.95))
   if 'traiano' in name or 'numidian' in name:mask&=(x[...,0]>x[...,2]+.035)&(x[...,1]>x[...,2]+.015)
   q=x[mask];all.append(q);per.append({'crop':b,'qualified_pixels':len(q),'srgb_q20_50_80':np.quantile(q,[.2,.5,.8],axis=0).tolist()})
  X=np.vstack(all)
  stats[name]={**SOURCE[name],**h,'size_px':im.size,'crops':per,'qualified_pixels':len(X),'srgb_q20_50_80':np.quantile(X,[.2,.5,.8],axis=0).tolist()}
 return stats
def grain(name,nout,seed,extent_m):
 im=Image.open(base/name).convert('RGB');b=CROPS[name][0];x=np.asarray(im.crop(b).resize((512,512),Image.Resampling.LANCZOS),float)/255
 # Fine-scale stationary source spectrum, no specimen silhouette, label,
 # crack or exact motif transferred. Blur removes broader source illumination.
 y=srgb_linear(x)@np.array([.2126,.7152,.0722])
 F=np.fft.fft2(y);u=np.fft.fftfreq(512);k2=u[:,None]**2+u[None,:]**2
 resid=np.fft.ifft2(F*(1-np.exp(-2*math.pi**2*4.5**2*k2))).real
 amp=np.abs(np.fft.fft2(resid));R=np.random.default_rng(seed);random=np.fft.fft2(R.normal(size=(512,512)))
 phase=random/np.maximum(abs(random),1e-15);z=np.fft.ifft2(amp*phase).real
 # Preserve spectral autocorrelation but bound contrast; one periodic random
 # phase tile, no copied physical shadow. Material influence remains modest.
 scale=max(np.quantile(abs(z),.97),1e-8);z=np.tanh(z/scale)
 val=np.round(np.clip(.5+.47*z,0,1)*255).astype(np.uint8)
 p=base/nout;Image.fromarray(val,'L').save(p)
 return {'source':name,'extent_m_inferred_from_specimen_crop':extent_m,'source_crop':b,'seed':seed,'random_phase_spectrum':True,'statistical_scale':float(scale),**digest(p)}
def run():
 stats=sample()
 a=np.array(stats['livius-numidian-source.jpg']['srgb_q20_50_80']);b=np.array(stats['traiano-marble-source.jpg']['srgb_q20_50_80'])
 # Comparable sRGB photographs not calibrated; an explicitly illustrative
 # 50:50 stone-family palette. Source color variations, not ancient values.
 g=(a+b)*.5
 ci=np.array(stats['livius-cipollino-source.jpg']['srgb_q20_50_80'])
 palette={'giallo_srgb':g.tolist(),'giallo_linear':srgb_linear(g).tolist(),'cipollino_srgb':ci.tolist(),'cipollino_linear':srgb_linear(ci).tolist(),'giallo_pale_vein_linear':srgb_linear(np.minimum(g[2]+[.07,.13,.12],.98)).tolist(),'giallo_ferruginous_vein_linear':srgb_linear(np.clip(g[0]*[.77,.62,.49],0,1)).tolist()}
 materials={'cipollino-grain.png':grain('geodil722-source.jpg','cipollino-grain.png',580722,.074),'white-grain.png':grain('geodil509-source.jpg','white-grain.png',580509,.042)}
 data={'sources':stats,'palette':palette,'grains':materials,'limitations':'uncalibrated source photographic colors, selected patch chromatic distribution, real source grain statistics but random-phase synthesized tile, approximate non-original mineral specimen scale, no actual ancient texture/normal/roughness or weathering claim'}
 (base/'manifest.json').write_text(json.dumps(data,indent=2)+'\n')
 return data
if __name__=='__main__':
 d=run();print(json.dumps({'palette':d['palette'],'grains':d['grains'],'source_count':len(d['sources']),'qualified_pixels':sum(s['qualified_pixels'] for s in d['sources'].values())},indent=2))
