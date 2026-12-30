"""Digitize public-domain Lanciani source plan, not an ancient survey."""
from pathlib import Path
import json,hashlib,math
from PIL import Image,ImageDraw
ROOT=Path(__file__).parent
SRC=ROOT/'assets/cp46-source/nymphaeum-plan.png'
if not SRC.is_file():
 # The original local stitched image was not persisted before cloud reset.
 # Frozen annotated projection and picks are durable and their source plate
 # correspondence was independently restored. Do not fabricate the lost file.
 old=json.loads((ROOT/'proof/cp48-candidate/source-plan-relative-picks.json').read_text())
 assert (ROOT/'assets/cp48-source/plan-picks.png').is_file()
 assert (ROOT/'assets/cp48-source/source-recovery-correspondence.json').is_file()
 print('Frozen source picks preserved; missing original composite not rewritten.',len(old['major_niches']))
 raise SystemExit(0)
im=Image.open(SRC);assert im.size==(800,945)
crop=im.crop((195,170,465,830)).resize((540,1320))
# Manually digitized from 2x source crop (original footprint remains unchanged).
# Approximate facade ends used only to normalize Moormann's published 167m
# width. End uncertainty, linework widths and sheet junction limit precision.
E0=(12,17);E1=(506,1298)
LEN=math.dist(E0,E1);SCALE=LEN/167.
t=((E1[0]-E0[0])/LEN,(E1[1]-E0[1])/LEN)
n=(t[1],-t[0])
def uv(p):
 d=(p[0]-E0[0],p[1]-E0[1]);return (sum(x*y for x,y in zip(d,t))/SCALE,sum(x*y for x,y in zip(d,n))/SCALE)
picks=[
 ("north_round","semi",(76,184),(105,261),(49,232)),
 ("north_rectangular","rect",(137,349),(163,422),(111,390)),
 ("north_inner_round","semi",(207,516),(237,595),(174,557)),
 ("center","rect_apse",(274,690),(313,804),(229,750)),
 ("south_inner_round","semi",(345,874),(378,956),(317,922)),
 ("south_rectangular","rect",(412,1045),(439,1123),(369,1085)),
 ("south_round","semi",(471,1208),(503,1294),(443,1250)),
]
niches=[]
for name,shape,a,b,c in picks:
 u,v=uv(a);w,z=uv(b);r,s=uv(c)
 niches.append(dict(name=name,shape=shape,mouth_ends_source_px=[a,b],rear_source_px=c,center_m=(u+w)/2,width_m=w-u,back_depth_m=(v+z)/2-s,
                     mouth_fit_normal_residual_m=[v,z],source_only=True))
zero=niches[3]['center_m']
for a in niches:a['center_relative_to_central_m']=a['center_m']-zero
# Five small scallops appear in most intervals; four in the shorter center-south
# run. The reconstructed counts are a bounded visual reading, not survey count.
gaps=[5,5,5,4,5,5]
result={'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'source_path':str(SRC.relative_to(ROOT)),'source_crop_px':[195,170,465,830],'source_magnification':2,'approx_endpoints_px':[E0,E1],
 'scholarly_facade_approx_width_m':167.,'scholarly_facade_height_lower_bound_m':11.,'scale_px_per_m':SCALE,'course_from_source_relative_only':True,'geodetic_claim':False,'field_survey_claim':False,
 'approx_axis_t':t,'approx_normal_n':n,'major_niches':niches,'minor_gap_counts_visual_reading':gaps,
 'uncertainty':'Scale normalized to reported width; cartographic normalized relative picks, not metric survey. Source endpoints approximate, source seam near y1045; no precision claim. Ancient grade, height details, marble finish and water state unspecified.',
 'phase':'Neronian with Vespasian modifications; 95–96 CE dry visual hypothesis, hydraulic operation not established at exact date.'}
(ROOT/'proof/cp48-candidate/source-plan-relative-picks.json').write_text(json.dumps(result,indent=2))
d=ImageDraw.Draw(crop);d.line([E0,E1],fill=(230,45,40),width=2)
for a in niches:
 p,q=a['mouth_ends_source_px'];c=a['rear_source_px'];d.line([p,q],fill=(20,140,235),width=3);d.line([((p[0]+q[0])/2,(p[1]+q[1])/2),c],fill=(20,150,70),width=2)
 for x,y in [p,q,c]:d.ellipse((x-4,y-4,x+4,y+4),fill=(255,210,40),outline='black')
 d.text((max(4,p[0]-120),p[1]-12),a['name'],fill=(0,0,0),stroke_width=1,stroke_fill=(255,255,255))
crop.save(ROOT/'assets/cp48-source/plan-picks.png')
print([(a['name'],round(a['center_relative_to_central_m'],1),round(a['width_m'],1),round(a['back_depth_m'],1)) for a in niches],SCALE)
