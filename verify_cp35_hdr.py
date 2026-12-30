"""Fixed CP32 translated-camera actual CP35 quality checks."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from PIL import Image,ImageFilter
p=argparse.ArgumentParser();p.add_argument('--dir',required=True);p.add_argument('--baseline',required=True);a=p.parse_args();d=Path(a.dir)
q=json.loads((d/'guide-export-audit.json').read_text());w,h=q['width'],q['height'];assert not q['surface_classification']['valid'], 'HDR-only fallback is for strict guide refusal';assert q['surface_classification']['invalid_after_mask']>0
def read(path):
    with path.open('rb') as f:
        assert f.readline().strip()==b'PF';assert tuple(map(int,f.readline().split()))==(w,h);scale=float(f.readline());assert scale<0
        r=np.frombuffer(f.read(),dtype='<f4').reshape(h,w,3)*abs(scale)
    assert np.isfinite(r).all();return r
for x in list(q['original_files'].values())+list(q['files'].values()):
    assert hashlib.sha256((d/x['pfm_name']).read_bytes()).hexdigest()==x['pfm_sha256']
    read(d/x['pfm_name'])
mask=np.load(d/'no-surface-mask.npy');assert hashlib.sha256((d/'no-surface-mask.npy').read_bytes()).hexdigest()==q['mask_sha256']
for k in ('albedo','normal'):
    orig=read(d/(k+'-original.pfm'));surface=read(d/(k+'-linear.pfm'))
    assert np.array_equal(surface[~mask],orig[~mask]) and (surface[mask]==0).all()
raw=read(d/'raw-linear.pfm');den=read(d/'oidn-filtered.pfm');assert np.count_nonzero(raw!=den)>0
names={'raw8':Path(a.baseline),'raw16':d/'claud31-translated.png','raw16_roundtrip':d/'raw-roundtrip.png','filtered16':d/'oidn-display.png'}
ims={k:Image.open(x).convert('RGB') for k,x in names.items()};assert all(i.size==(w,h) for i in ims.values())
diff=np.abs(np.asarray(ims['raw16'],float)-np.asarray(ims['raw16_roundtrip'],float))
def luma(im):return np.asarray(im,dtype=float).dot([.2126,.7152,.0722])/255
rois={'brick':(90,185,125,245),'stone':(281,180,299,238),'shadow':(163,183,205,232),'pavement':(321,436,389,471)}
edges={'left_jamb':(122,185,165,242),'right_jamb':(210,185,249,242)}
def residual(im,b):
    x=im.crop(b);return float(np.abs(luma(x)-luma(x.filter(ImageFilter.GaussianBlur(1.2)))).mean())
def edge(im,b):
    x=luma(im.filter(ImageFilter.GaussianBlur(1.3)).crop(b));g=np.diff(x.mean(axis=0));i=int(np.argmax(abs(g)));return {'x':b[0]+i+.5,'magnitude':float(abs(g[i]))}
r={'same_agx_roundtrip_mae':float(diff.mean()),'same_agx_roundtrip_max':float(diff.max()),'same_agx_pass':bool(diff.mean()<=.5 and diff.max()<=3),'mask_pixels':int(mask.sum()),'only_masked_guides_changed':True,'filter_mode':'official OIDN HDR-only, no albedo/normal guides supplied','guided_filter_refused':True,'raw_hdr_unchanged':True,'filter_changed_channels':int(np.count_nonzero(raw!=den)),'filter_linear_mae':float(np.abs(raw-den).mean()),'fixed_noise_proxy':{k:{n:residual(v,b) for n,b in rois.items()} for k,v in ims.items()},'fixed_edge':{k:{n:edge(v,b) for n,b in edges.items()} for k,v in ims.items()},'no_photo_accuracy_or_detail_restoration_claim':True}
r['edge_translation_px']={n:abs(r['fixed_edge']['raw16_roundtrip'][n]['x']-r['fixed_edge']['filtered16'][n]['x']) for n in edges}
r['edge_ratio']={n:r['fixed_edge']['filtered16'][n]['magnitude']/max(1e-12,r['fixed_edge']['raw16_roundtrip'][n]['magnitude']) for n in edges}
r['predeclared_edge_gate']=all(r['edge_translation_px'][n]<=2 and .75<=r['edge_ratio'][n]<=1.3 for n in edges)
(d/'cp35-verification.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
