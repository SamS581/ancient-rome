from pathlib import Path
from PIL import Image,ImageOps
import json,hashlib
ROOT=Path(__file__).parent/'assets/cp48-material'
# Crop one real modern tile interior, exclude source joints; no claim historical visual.
BOX=(327,468,590,685)
m={'source':'https://polyhaven.com/a/marble_01','author':'Rob Tuytel','license':'CC0-1.0','source_width_m':1.5,'original_resolution':[1024,1024],'crop_px_xyxy':BOX,'maps':{},'physical_repeat_m':[2*(BOX[2]-BOX[0])*1.5/1024,2*(BOX[3]-BOX[1])*1.5/1024],'source_modern_grout_excluded':True}
for typ,colorspace in [('diff','sRGB'),('rough','Non-Color')]:
 p=ROOT/f'marble-{typ}-original.jpg';im=Image.open(p);assert im.size==(1024,1024)
 tile=im.crop(BOX).convert('RGB' if typ=='diff' else 'L');w,h=tile.size
 out=Image.new(tile.mode,(2*w,2*h));out.paste(tile,(0,0));out.paste(ImageOps.mirror(tile),(w,0));out.paste(ImageOps.flip(tile),(0,h));out.paste(ImageOps.mirror(ImageOps.flip(tile)),(w,h))
 target=ROOT/f'marble-{typ}-crop.png';out.save(target)
 m['maps'][typ]={'source_url':f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/marble_01/marble_01_{typ}_1k.jpg','original_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'crop_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'crop_resolution':list(out.size),'color_space':colorspace}
(ROOT/'manifest.json').write_text(json.dumps(m,indent=2));print(m)
