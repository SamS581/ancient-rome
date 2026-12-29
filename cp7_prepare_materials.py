"""Reproducible CC0 cut-stone analogue map derivation. No modern block outlines,
mortar, painted marks or joint patterns enter the reconstructed masonry.
The paired crops are mirrored to avoid hard seams; source texels retain
their approximate source scale. Color is deliberately moderated in shader.
"""
from pathlib import Path
from PIL import Image,ImageOps
import hashlib,json
ROOT=Path(__file__).resolve().parent
SRC=ROOT/"assets/cp7-source"
OUT=ROOT/"assets/cp7-material"
OUT.mkdir(exist_ok=True)
DEC={
 "white_sandstone_blocks_02":{
 "maker":"Rob Tuytel / Poly Haven","source":"https://polyhaven.com/a/white_sandstone_blocks_02","width_m":2.,
 "crops":[(660,57,1010,143),(835,225,1140,307),(580,634,881,740),(1260,856,1520,949)],
 "maps":{"Diffuse":"color","Bump":"height","Rough":"rough"},"prefix":"dressed",
 },
 "stone_floor":{
 "maker":"Dimitrios Savva / Poly Haven","source":"https://polyhaven.com/a/stone_floor","width_m":1.8,
 "crops":[(194,63,277,143),(1228,180,1310,250),(738,405,814,484),(150,628,220,703)],
 "maps":{"Diffuse":"color","Displacement":"height","Rough":"rough"},"prefix":"walk",
 }}
def mirror(im):
 w,h=im.size; canvas=Image.new(im.mode,(w*2,h*2))
 canvas.paste(im,(0,0));canvas.paste(ImageOps.mirror(im),(w,0))
 canvas.paste(ImageOps.flip(im),(0,h));canvas.paste(ImageOps.flip(ImageOps.mirror(im)),(w,h))
 assert canvas.getpixel((0,0))==canvas.getpixel((2*w-1,2*h-1))
 return canvas
manifest={"license":"CC0-1.0","license_url":"https://polyhaven.com/license","historical_material_measured":False,
 "caveat":"Modern generic surface analogues. Crops were manually constrained to individual unmarked stone interiors. Ancient travertine grain, paving material color, wear and quarry composition are not measurements. No source mortar alignments are applied.",
 "sources":{},"derived":{}}
for sid,spec in DEC.items():
 meta=json.loads((SRC/(sid+".json")).read_text())
 manifest["sources"][sid]={"maker":spec["maker"],"source":spec["source"],"nominal_width_m":spec["width_m"],"maps":meta}
 for ix,box in enumerate(spec["crops"]):
  for k,purpose in spec["maps"].items():
   p=SRC/(sid+"-"+k.lower()+".jpg");raw=p.read_bytes()
   assert hashlib.sha256(raw).hexdigest()==meta[k]["sha256"]
   im=Image.open(p).convert("RGB" if k=="Diffuse" else "L")
   assert im.size==(2048,2048)
   crop=mirror(im.crop(box))
   name=spec["prefix"]+str(ix)+"-"+purpose+(".jpg" if purpose=="color" else ".png")
   f=OUT/name
   if purpose=="color":crop.save(f,quality=95,subsampling=0)
   else:crop.save(f,optimize=True)
   manifest["derived"][name]={"source":sid,"map":k,"crop_xyxy":box,"mirrored_dimensions":crop.size,
    "meter_extent_xy":[crop.width*spec["width_m"]/2048,crop.height*spec["width_m"]/2048],
    "color_space":"sRGB" if purpose=="color" else "Non-Color","sha256":hashlib.sha256(f.read_bytes()).hexdigest()}
(ROOT/"assets/cp7-materials.json").write_text(json.dumps(manifest,indent=2))
print(len(manifest["derived"]),"derived tiles, bytes:",sum((OUT/q).stat().st_size for q in manifest["derived"]))
