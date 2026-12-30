"""Original relief field, using source-relative layout, not a photograph texture."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.ndimage import distance_transform_edt
import hashlib,zlib,json
ASSET=Path(__file__).parent/'assets/cp47-source'
X0,Z0=-.94,7.257
PIX=.001
W,H=1880,550
# Ficoroni p30 print: manually observed relative start/end and top coordinates.
# COS is shared to the right between first and second lines; glyph metrics inferred.
RECORDS=(
 ("P. CORNELIVS P. F DOLABELLA",208,647,438,458),
 ("C IVNIVS C F SILANVS FLAMEN",208,647,466,486),
 ("MARTIALIS",267,417,494,514),
 ("EX S C",346,461,521,541),
 ("FACIVNDVM CVRAVERVNT",208,585,549,569),
 ("IDEMQVE PROBAVERVNT",236,591,576,596),
 ("COS",660,715,451,471),
)
SOURCE_SCALE=.0030
SOURCE_CENTER_X=461.5
UPPER_Z=7.768
def main():
 out=Image.new("L",(W,H));font=ImageFont.truetype(str(ASSET/'Cinzel.ttf'),120)
 rects=[]
 for txt,x1,x2,y1,y2 in RECORDS:
  bbox=font.getbbox(txt)
  raw=Image.new('L',(bbox[2]-bbox[0],bbox[3]-bbox[1]))
  ImageDraw.Draw(raw).text((-bbox[0],-bbox[1]),txt,font=font,fill=255)
  lx=(x1-SOURCE_CENTER_X)*SOURCE_SCALE; rx=(x2-SOURCE_CENTER_X)*SOURCE_SCALE
  top=UPPER_Z-(y1-438)*SOURCE_SCALE;bottom=UPPER_Z-(y2-438)*SOURCE_SCALE
  i0=round((lx-X0)/PIX);i1=round((rx-X0)/PIX)
  j0=round((Z0+H*PIX-top)/PIX);j1=round((Z0+H*PIX-bottom)/PIX)
  assert 0<=i0<i1<=W and 0<=j0<j1<=H
  out.paste(raw.resize((i1-i0,j1-j0),Image.Resampling.LANCZOS),(i0,j0))
  rects.append(dict(text=txt,source_print_xyxy=[x1,y1,x2,y2],local_bounds_xz=[lx,bottom,rx,top],pixels_xyxy=[i0,j0,i1,j1]))
 inside=np.asarray(out)>127
 dist=distance_transform_edt(inside)*PIX
 # Inferred V-cut roughly 1:1 slope, 6mm cap; no painted letters.
 depth=(np.minimum(.006,dist*.92)/.006*255+.5).astype(np.uint8)
 (ASSET/'incised-depth.u8.zlib').write_bytes(zlib.compress(depth.tobytes(),9))
 Image.fromarray(depth).save(ASSET/'incised-depth-preview.png')
 print(json.dumps({'source_scale_m_per_print_pixel':SOURCE_SCALE,'relative_layout_only':True,'source_letter_height_m_inferred':.060,'max_cut_m':.006,'origin_xz':[X0,Z0],'pixel_m':PIX,'shape_hw':[H,W],'records':rects,'positive_pixels':int(np.count_nonzero(depth)), 'depth_sha256':hashlib.sha256(depth.tobytes()).hexdigest()},indent=2))
if __name__=='__main__':main()
