"""Matched visual test defined from CP1 BEFORE CP2 rendering.
Seven fixed interior patches are in the visibly sky-filled CP1 third-order
arcade. This is a descriptive rendered occlusion proxy, not source-photo
matching or a claim of historically validated lighting.
"""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw
from statistics import mean

# Image-space corner coordinates, chosen on CP1 wide-context actual raw PNG.
# Sample centers x229..455 avoid the jamb/keystone. No selection from CP2.
PATCHES=[(cx-3,137,cx+4,146) for cx in [229,263,301,340,379,417,455]]
P=argparse.ArgumentParser()
P.add_argument("--before",type=Path,required=True)
P.add_argument("--after",type=Path,required=True)
P.add_argument("--before-audit",type=Path,required=True)
P.add_argument("--after-audit",type=Path,required=True)
P.add_argument("--out",type=Path,required=True)
a=P.parse_args()
im=[Image.open(x).convert('RGB') for x in (a.before,a.after)]
assert all(x.size==(640,480) for x in im)
aud=[json.loads(x.read_text()) for x in (a.before_audit,a.after_audit)]
view=[next(v for v in x['camera_views'] if v['name']=='wide-context') for x in aud]
assert view[0]==view[1],view
for k in ['view','resolution','samples','denoised','exposure','sun_energy','world_strength']:
 assert aud[0]['render'][k]==aud[1]['render'][k],k
assert aud[1]['variant']=='cp2' and aud[1]['actual_blender_upper_gallery_backing_hits']==80
data=[]
for p in PATCHES:
 rgb=[]
 for x in im:
  rows=list(x.crop(p).getdata());rgb.append([mean(t[i] for t in rows)/255 for i in range(3)])
 luma=[sum(c*w for c,w in zip(row,[.2126,.7152,.0722])) for row in rgb]
 data.append({"box":p,"before_encoded_rgb":rgb[0],"after_encoded_rgb":rgb[1],"before_encoded_luma":luma[0],"after_encoded_luma":luma[1]})
prior=mean(q['before_encoded_luma'] for q in data)
after=mean(q['after_encoded_luma'] for q in data)
out={"view":view[0],"fixed_boxes":data,"mean_before_encoded_luma":prior,"mean_after_encoded_luma":after,"mean_reduction":prior-after,"fractional_reduction":(prior-after)/prior,
 "matched_render_settings":aud[1]['render'],"limits":"Fixed samples of rendered arcade brightness only. Lower brightness plus geometry ray tests support reduced visible sky; does not establish exact ancient architecture, physical radiometry or realism."}
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'cp2-occlusion-comparison.json').write_text(json.dumps(out,indent=2)+'\n')
sheet=Image.new('RGB',(1280,514),(24,26,28));d=ImageDraw.Draw(sheet)
for i,x in enumerate(im):
 sheet.paste(x,(i*640,34));d.text((i*640+12,9),['CP1 actual render','CP2 actual, same eye-height pose and exposure'][i],fill=(238,238,238))
sheet.save(a.out/'cp2-comparison.jpg',quality=91,optimize=True)
print(json.dumps(out,indent=2))
