"""PD Lanciani retrospective alignment, not geodetic accuracy."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from PIL import Image,ImageDraw
from context_anchor_fit import residual
ROOT=Path(__file__).resolve().parent/'assets/cp30-source'
files={
 'lanciani-colosseum-1893.jpg':('e37b3cc4cbc095ea8618b9a0ba2c73db944edd279d1395ee4b967a2a898abb35','73c2f3656926f5faa303993e05e7573e8eabeb77','https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Colosseum.jpg'),
 'lanciani-caelian-1901.jpg':('452e490e2c8887ae81cdc3ed7c77768fdaa038c86e51cb6b11140be143c2b66b','bf57df7243df516dfb8888609ebd0aee3832aa55','https://commons.wikimedia.org/wiki/File:Forma_Urbis_Romae_Lanciani-36-UL.jpg'),
 'lanciani-caelian-35UR.jpg':('c5b76bfd62817ce03eca2db00f9e2f8ce32747a87c2779d156d94166d2f36a8f','467e74524d6c0349e12683c8aef318e69415884e','https://commons.wikimedia.org/wiki/File:Forma_Urbis_Romae_Lanciani-35-UR.jpg')}
for name,(sha,sha1,url) in files.items():
 p=ROOT/name;data=p.read_bytes();assert hashlib.sha256(data).hexdigest()==sha and hashlib.sha1(data).hexdigest()==sha1
P=np.array([[790,603],[830,580],[870,557],[910,547],[990,544],[1030,553],[1070,563],[1113,580],[1157,605],[1204,640],[1234,681],[1260,726],[1276,773],[1278,827],[1269,868],[1246,911],[1214,952],[1169,985],[1125,1008],[1070,1031],[1030,1030],[990,1031],[950,1021],[910,1010],[830,965],[790,928],[757,887],[730,837],[715,787],[711,746],[721,696],[750,647]],float)
fit=least_squares(residual,[997,788,3,.35],args=(P[::2],),loss='soft_l1',f_scale=3);assert fit.success
cx,cy,k,phi=fit.x
def xy(p):
 q=np.array(p)-[cx,cy];return np.array([(q[0]*np.cos(phi)+q[1]*np.sin(phi))/k,(q[0]*np.sin(phi)-q[1]*np.cos(phi))/k])
def inv(p):
 x,y=p;return (float(cx+k*(x*np.cos(phi)+y*np.sin(phi))),float(cy+k*(x*np.sin(phi)-y*np.cos(phi))))
def stats(t):
 e=np.abs(residual(fit.x,t));return {'count':len(e),'median_px':float(np.median(e)),'max_px':float(np.max(e)),'median_nominal_m':float(np.median(e)/k)}
# North outer wall and east direction from visible cartographic ink only.
NE=np.array([1304,1204],float);N=np.array([[1304,1204],[1214,1241],[1180,1255],[1145,1270],[1080,1297],[1010,1326],[940,1356],[885,1379]],float)
# Fit line through the near corner, preserve source approximate ink picks.
d=np.linalg.svd(N-NE)[2][0];d=d*(1 if d[0]<0 else -1)
corner=xy(NE);u=xy(NE+d)-corner;u/=np.linalg.norm(u);v=np.array([-u[1],u[0]])
# v must point to source east-side niches further south from anchor.
epts=np.array([[1325,1250],[1346,1305],[1374,1374],[1401,1444],[1425,1508]])
assert np.dot(xy(epts[-1])-corner,v)>0
# Source nominal 200m width/180m depth from antiquarian/archaeological
# dimensions. Untraced southwest/southeast corners only approximated.
W,D=200.,180.;corners=[corner,corner+W*u,corner+W*u+D*v,corner+D*v]
north_err=np.abs((np.array([xy(p) for p in N])-corner)@v)
east_err=np.abs((np.array([xy(p) for p in epts])-corner)@u)
# Original source also shows attached north room bands approximate visible
# chain, digitize 18 room-center plan positions; dimensions illustrative.
room_px=[[1291,1233],[1271,1241],[1250,1249],[1230,1258],[1209,1266],[1189,1275],[1168,1283],[1147,1292],[1127,1300],[1106,1309],[1086,1317],[1065,1326],[1044,1334],[1024,1343],[1003,1351],[982,1360],[962,1368],[941,1377]]
rooms=[float(np.dot(xy(p)-corner,u)) for p in room_px]
# Actual visually traced near east wall alternating recess center-like positions.
niche_px=[[1323,1293],[1347,1362],[1370,1428],[1396,1489],[1425,1560]]
niches=[{'center_depth_m':float(np.dot(xy(p)-corner,v)),'form':'round' if i%2==0 else 'rect','source_pick_px':p} for i,p in enumerate(niche_px)]
source_old=json.load(open(Path(__file__).resolve().parent/'proof/context-anchor-candidate.json'))
meta=xy([610,811]);oldmeta=np.array(source_old['landmarks']['Meta Sudans']['estimated_local_m'])
q={'source_files':{n:{'sha256':a,'publisher_sha1':b,'source':c,'license':'Public Domain Mark; historical atlas, not ancient survey'} for n,(a,b,c) in files.items()},
   'fit_center_px':[cx,cy],'scale_px_per_nominal_m':k,'angle_rad':phi,'training_trace_px':P[::2].tolist(),'reserved_trace_px':P[1::2].tolist(),'train':stats(P[::2]),'reserve':stats(P[1::2]),'meta_sudans_crosscheck_old_m':oldmeta.tolist(),'meta_sudans_this_m':meta.tolist(),'meta_sudans_cartographic_disagreement_m':float(np.linalg.norm(meta-oldmeta)),'old_fountain_not_moved':True,
   'source_ne_corner_px':NE.tolist(),'source_north_trace_picks_px':N.tolist(),'source_east_trace_px':epts.tolist(),'north_line_median_nominal_m':float(np.median(north_err)),'east_line_median_nominal_m':float(np.median(east_err)),
   'approx_ne_corner_m':corner.tolist(),'toward_west_unit':u.tolist(),'toward_south_unit':v.tolist(),'literature_width_depth_m':[W,D],'approx_corners_m':[p.tolist() for p in corners],
   'north_room_picks_px':room_px,'north_room_approx_width_axis_centres_m':rooms,'east_near_niche_picks':niches,
   'top_grade':'Claudianum platform near 50m ASL; ancient piazza ~23m ASL. Model upper +26.57m relative to zero at 23.43m, toe +11.57m, approximate source 15m high exposed walls. Inferred surrounding grade, no survey.',
   'upper_temple_orientation_disputed':'Sapienza and Roma north, Stanford west; excluded temple upper building.',
   'absolute_accuracy_claim':False,'mixed_period_map_only_traced_selected_evidenced_structures':True}
out=Path('proof/cp30-candidate');out.mkdir(exist_ok=True);(out/'anchor.json').write_text(json.dumps(q,indent=2))
im=Image.open(ROOT/'lanciani-colosseum-1893.jpg').convert('RGB');dr=ImageDraw.Draw(im)
for idx,p in enumerate(P):dr.ellipse((p[0]-3,p[1]-3,p[0]+3,p[1]+3), fill=(220,25,10) if idx%2 else (30,150,40))
dr.line([tuple(p) for p in N],fill=(120,30,210),width=4);dr.line([tuple(p) for p in epts],fill=(0,120,220),width=4)
for p in room_px+niche_px:dr.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),outline=(240,40,20),width=2)
dr.line([inv(p) for p in corners+[corners[0]]],fill=(220,30,160),width=3)
im.thumbnail((1200,900));im.save(out/'anchor-marked.jpg',quality=91)
print(json.dumps({k:q[k] for k in ('reserve','meta_sudans_cartographic_disagreement_m','approx_ne_corner_m','toward_west_unit','toward_south_unit','approx_corners_m','north_line_median_nominal_m','east_line_median_nominal_m','north_room_approx_width_axis_centres_m','east_near_niche_picks')},indent=2))
