"""Reproduce bundled CC0 material maps from official ambientCG archives.
Archives come from the URLs in assets/materials.json; pin verifies exact bytes.
No automatic network downloads. Only selected JPG image members are read.
"""
import hashlib, json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
ROOT=Path(__file__).resolve().parent
spec={
 "travertine001":{
  "asset":"Travertine001","url":"https://ambientcg.com/get?file=Travertine001_1K-JPG.zip",
  "license":"CC0-1.0","archive_sha256":"a5362ed94bc017fd232a986f1e4cc47c91037590b4cd5b0154b6719e619cf5fc",
  "meters_per_repeat":1.2,"maps":{"Color":"stone-color.jpg"},
  "source_page":"https://ambientcg.com/view?id=Travertine001",
 },
 "travertine005":{
  "asset":"Travertine005","url":"https://ambientcg.com/get?file=Travertine005_1K-JPG.zip",
  "license":"CC0-1.0","archive_sha256":"cf10df1546e7b6b24d677a68a262b3b78bf7b2548bc2c6e34a534b65004a7462",
  "meters_per_repeat":1.2,"maps":{"Displacement":"stone-pores.png","Roughness":"stone-roughness.png"},
  "source_page":"https://ambientcg.com/view?id=Travertine005",
 }
}
out=ROOT/'assets'/'material'
out.mkdir(parents=True,exist_ok=True)
for folder,data in spec.items():
 archive=ROOT/'assets'/folder/'source.zip'
 assert hashlib.sha256(archive.read_bytes()).hexdigest()==data['archive_sha256']
 data["derived"]={}
 with ZipFile(archive) as z:
  for maptype,name in data['maps'].items():
   member=data['asset']+'_1K-JPG_'+maptype+'.jpg'
   info=z.getinfo(member)
   assert 0<info.file_size<5_000_000
   raw=z.read(info)
   image=Image.open(BytesIO(raw));assert image.size==(1024,1024)
   target=out/name
   if name.endswith('.jpg'):image.convert('RGB').save(target,quality=91,optimize=True,subsampling=0)
   else:image.convert('L').save(target,optimize=True)
   data['derived'][name]={"source_member":member,"source_sha256":hashlib.sha256(raw).hexdigest(),"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"bytes":target.stat().st_size,"dimensions":[1024,1024],"color_space":"sRGB" if maptype=="Color" else "data"}
(ROOT/'assets'/'materials.json').write_text(json.dumps({"note":"Generic procedural CC0 assets, not site photographs or measured Roman stone. CP2 blends pale color lightly and uses a separate rough pitted height map, with plausible matte roughness remapped; not a measured material.","license_page":"https://docs.ambientcg.com/license/","sources":spec},indent=2)+"\n")
print("Generated verified source-derived maps",list(out.glob('*')))
