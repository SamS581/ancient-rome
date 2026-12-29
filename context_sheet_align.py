"""Light cartographic registration of Lanciani sheets 29/30 to CP3 local frame.

Map images are public-domain historical atlases, not archaeological survey
or exact Flavian occupation/grade. This aligns cartographic ink, then uses
independently dated landmarks as cautious approximate anchors.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares

SHA={
 "crop":"0e8fe0afb00d02fba050773dc88303d51494ec92a13f5f6762ea3d26cb091cb9",
 "29":"77809cb8b79115cc5f36f2d2c51ab62d170bcd2b340fc81fed7e135354653a60",
 "30":"f79db283609c47e0a701cd3c971fe0d00a0c07e444d7259b5ce9d524ad8101a3"}
SOURCE={
 "crop":"https://commons.wikimedia.org/wiki/File:Lanciani_1893%E2%80%931901_%E2%80%93_Foro_Romano,_Colosseo.jpg",
 "29":"https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Tavola_29.jpg",
 "30":"https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Tavola_30.jpg"}

def load(path,key):
 if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA[key]:raise ValueError("Unpinned map raster "+key)
 return np.asarray(Image.open(path).convert("L"),dtype=np.float32)/255.

def forward(p,xy):
 tx,ty,k,phi=p;c=math.cos(phi);s=math.sin(phi)
 return np.column_stack([tx+k*(xy[:,0]*c-xy[:,1]*s),ty+k*(xy[:,0]*s+xy[:,1]*c)])

def inverse(p,xy):
 tx,ty,k,phi=p;c=math.cos(phi);s=math.sin(phi);xy=np.asarray(xy)
 d=(xy-np.array([tx,ty]))/k
 return np.column_stack([d[:,0]*c+d[:,1]*s,-d[:,0]*s+d[:,1]*c])

def fit(crop,sheet):
 rng=np.random.default_rng(291906)
 # Broadly spaced grid, with moderate ink variance; disjoint sets selected
 # before solving. Algebraic residual is image contrast, not map accuracy.
 yy,xx=np.meshgrid(np.arange(24,crop.shape[0]-24,13),np.arange(24,crop.shape[1]-24,13),indexing="ij")
 xy=np.column_stack((xx.ravel(),yy.ravel()))
 blur=gaussian_filter(crop,2.2)
 # Include ink and near edges, discard featureless blank paper.
 g=np.abs(gaussian_filter(crop,1.)-gaussian_filter(crop,4.))
 eligible=xy[g[xy[:,1],xy[:,0]]>.018]
 perm=rng.permutation(len(eligible));train=eligible[perm[:min(1700,len(perm)//2)]]
 reserve=eligible[perm[min(1700,len(perm)//2):min(3400,len(perm))]]
 bounds=([2100,550,.85,-.015],[2260,690,.96,.015])
 p=np.array([2186.,620.,.90,0.])
 # Two successive levels of blurred contrasts. Difference normalized by
 # local mean large-scale lighting, to account for distinct scan/reprint.
 for sigma in (8.,4.,2.):
   cr=gaussian_filter(crop,sigma)-gaussian_filter(crop,24.)
   sh=gaussian_filter(sheet,sigma*.90)-gaussian_filter(sheet,24*.90)
   vals=cr[train[:,1],train[:,0]]
   def err(p,xy,target):
      q=forward(p,xy);return map_coordinates(sh,[q[:,1],q[:,0]],order=1,mode="nearest")-target
   fit=least_squares(err,p,args=(train,vals),loss="soft_l1",f_scale=.05,bounds=bounds,max_nfev=70,
                    diff_step=[1e-5,1e-5,1e-4,.001],x_scale=[25,25,.02,.01])
   p=fit.x
 # Reserve brightness contrast statistics independently.
 q=forward(p,reserve);a=cr[reserve[:,1],reserve[:,0]]
 b=map_coordinates(sh,[q[:,1],q[:,0]],order=1,mode="nearest")
 return p,{"train_points":len(train),"reserved_points":len(reserve),
           "reserved_normalized_contrast_correlation":float(np.corrcoef(a,b)[0,1]),
           "reserved_mean_abs_contrast_error":float(np.mean(np.abs(a-b)))}

def border_pair(image,x0,y0,y1):
 # Detect a nearly vertical ink edge in narrow known plan border corridor.
 # Sample rows spaced along border; linear robust fit estimates endpoints.
 picks=[]
 for y in range(y0+30,y1-30,13):
    row=image[y,x0-12:x0+12]
    i=int(np.argmin(row))
    if row[i]<.65:picks.append((y,x0-12+i))
 p=np.array(picks)
 assert len(p)>70,len(p)
 m,b=np.polyfit(p[:,0],p[:,1],1)
 for _ in range(4):
    resid=p[:,1]-(m*p[:,0]+b);keep=np.abs(resid-np.median(resid))<3.5
    m,b=np.polyfit(p[keep,0],p[keep,1],1)
 return np.array([[m*y0+b,y0],[m*y1+b,y1]]),len(p)

def seam_map(a,b):
 # Similarity maps two adjacent sheet edge endpoints. Shared atlas edge
 # is an assumption validated subsequently on independent blue amphitheatre
 # trace. No true geodetic orientation is inferred from this.
 va=a[1]-a[0];vb=b[1]-b[0]
 k=float(np.linalg.norm(va)/np.linalg.norm(vb))
 phi=math.atan2(va[1],va[0])-math.atan2(vb[1],vb[0])
 q=forward([0,0,k,phi],b[:1])[0]
 return np.array([*(a[0]-q),k,phi])

def canon_xy(anchor,coords):
 u=np.asarray(coords)-np.array(anchor["center_px"]);phi=anchor["angle_clockwise_from_raster_x_rad"];k=anchor["pixels_per_m"]
 return np.column_stack([(u[:,0]*np.cos(phi)+u[:,1]*np.sin(phi))/k,
                         (u[:,0]*np.sin(phi)-u[:,1]*np.cos(phi))/k])

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument("--reference",type=Path,default=Path("reference"))
 parser.add_argument("--anchor",type=Path,default=Path("proof/context-anchor-candidate.json"))
 parser.add_argument("--out",type=Path,required=True)
 args=parser.parse_args()
 files={"crop":args.reference/"lanciani-forum-colosseum.jpg",
        "29":args.reference/"lanciani-sheets/tavola-29.jpg",
        "30":args.reference/"lanciani-sheets/tavola-30.jpg"}
 cr,s29,s30=(load(files[k],k) for k in ("crop","29","30"))
 p,metrics=fit(cr,s29)
 edge29,n29=border_pair(s29,3677,158,2445)
 edge30,n30=border_pair(s30,214,169,2458)
 seam=seam_map(edge29,edge30)
 anchor=json.loads(args.anchor.read_text())
 def map30(pixels):return canon_xy(anchor,inverse(p,forward(seam,np.asarray(pixels))))
 # Independent outer eastern black stroke: unlike the surviving western
 # perimeter, the reconstructed eastern outline in this sheet is drawn
 # predominantly in black. The manual points below were selected on a
 # crop without showing the fitted ellipse. Snap within ±5 source pixels
 # to the rightmost dark ink, excluding the sheet border and later labels.
 # Crop: x200:480,y930:1650 resized 1.5x, anchor picks in display pixels.
 manual=[(91,200),(149,260),(199,320),(240,380),(268,440),(292,500),
         (303,560),(307,620),(299,680),(286,740),(260,800),(220,860),
         (174,920),(102,980)]
 trace=[]
 for px,py in manual:
    x0=round(200+px/1.5);y=round(930+py/1.5)
    x=np.where(s30[y,x0-6:x0+7]<.50)[0]+x0-6
    if len(x):trace.append([int(x.max()),int(y)])
 assert len(trace)>=10,len(trace)
 xy=map30(trace);radial=(np.sqrt((xy[:,0]/94.5)**2+(xy[:,1]/78.)**2)-1)*85.
 report={"source_sha256":SHA,"sources":SOURCE,"selected":False,
          "crop_to_29_similarity":p.tolist(),"crop_to_29_fit":metrics,
          "29_right_border":edge29.tolist(),"30_left_border":edge30.tolist(),
          "border_sample_counts":[n29,n30],"30_to_29_similarity":seam.tolist(),
          "manual_east_black_trace_crop_picks":manual,"independent_east_trace_pixels":trace,"independent_east_trace_local_m":xy.tolist(),
          "independent_east_trace_median_nominal_shape_error_m":float(np.median(np.abs(radial))),
          "independent_east_trace_max_nominal_shape_error_m":float(np.max(np.abs(radial))),
          "warning":"Atlas image registration and ideal-ellipse consistency only; no geodetic accuracy or ancient grade/phase proof."}
 args.out.write_text(json.dumps(report,indent=2)+"\n")
 print(json.dumps(report,indent=2))
if __name__=="__main__":main()
