"""Derive approximate local positions from Gatti's original 1895 excavation
plan, Fig.1, printed p.227. This is historic graphic registration, not a
modern metric survey or an exact Flavian reconstruction.
"""
from pathlib import Path
import numpy as np,json,hashlib,math
from PIL import Image,ImageDraw
import geometry as g
ROOT=Path(__file__).resolve().parent
PAGE=ROOT/'reference/gatti1895/plan-p227.jpg'
TEXT=ROOT/'reference/gatti1895/report-p101.jpg'
CROP=(200,680,1650,2320)
ORIGIN=np.array([158.,1561.])
# The figure's drawn north/east center lines are approximate; select
# structural pier marks over the exposed north-east curve, with separate
# alternating picks reserved to assess plan distortion independently.
PIERS=np.array([(46,699),(122,699),(203,698),(278,699),(350,712),(422,726),(492,746),(562,767),(632,795),(695,824),(758,865),(820,908),(874,951),(930,997),(984,1053),(1028,1112)],float)
TRAIN=np.array([0,2,4,6,8,10,12,14]);HELD=np.array([1,3,5,7,9,11,13,15])
# Seven original portico pier marks from the plan; the blocks added
# against the ancient portico and along public road belong to a later
# phase per Gatti pp.226–227, and are not used.
PORTICO=np.array([(178,338),(307,334),(381,341),(445,338),(511,339),(580,341),(709,360)],float)
CIPPI=np.array([(1261,1067),(1278,1106),(1297,1150),(1318,1194),(1333,1238)],float)
ROAD=np.array([(1232,829),(1185,896),(1278,1000),(1324,1103),(1367,1248),(1379,1315)],float)
NORTH_ROAD=np.array([(570,516),(700,530),(835,565),(966,603),(1000,632)],float)
def main():
 d=PIERS-ORIGIN
 s0=np.sqrt((d[:,0]/g.A)**2+(d[:,1]/g.B)**2)
 scale=float(np.median(s0[TRAIN]))
 def local(p):
  d=(np.array(p)-ORIGIN)/scale;d[:,1]*=-1;return d
 # distance residual to ideal CP5 ellipse, not absolute source accuracy
 q=local(PIERS[HELD])
 def projected(pts,offset):
  S=[]
  for p in pts:
   ss=min(range(16000),key=lambda i:math.dist(p,g.map_oval(i*g.PERIMETER/16000,offset,0)[:2]))
   s=ss*g.PERIMETER/16000;dist=math.dist(p,g.map_oval(s,offset,0)[:2]);S.append({'local_xy_m':list(p),'nearest_arclength_m':s,'nearest_nominal_bay_fraction':s/g.PITCH,'residual_m':dist})
  return S
 held=projected(q,0.)
 c=projected(local(CIPPI),17.21)
 result={'source':'Giuseppe Gatti, Notizie degli Scavi di Antichità 1895, pp.101, 226–227; Fig 1 original print plan.',
 'source_scan_page227':'https://archive.org/download/notiziedegliscav1895accauoft/page/n232.jpg',
 'source_scan_page101':'https://archive.org/download/notiziedegliscav1895accauoft/page/n104.jpg',
 'source_scan_original_text':'https://archive.org/download/notiziedegliscav1895accauoft/notiziedegliscav1895accauoft_djvu.txt',
 'source_fig1_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'source_p101_sha256':hashlib.sha256(TEXT.read_bytes()).hexdigest(),
 'source_year':1895,'source_license':'Public-domain original historical excavation publication, no contemporary plan redrawing copied.',
 'figure_crop_xyxy':CROP,'figure_axes_origin_px':ORIGIN.tolist(),'fit_scale_px_per_m':scale,
 'axis_orientation':'diagram drawn axial orientation, not a geodetic map',
 'pier_sample_pixels':PIERS.tolist(),'train_indices':TRAIN.tolist(),'held_indices':HELD.tolist(),
 'held_ideal_ellipse_residual_m':{'median':float(np.median([i['residual_m'] for i in held])),'max':max(i['residual_m'] for i in held),'points':held},
 'portico_pier_pick_pixels':PORTICO.tolist(),'original_portico_approx_local_m':local(PORTICO).tolist(),
 'cippi_pick_pixels':CIPPI.tolist(),'cippi_projection_to_nominal_terrace':c,
 'paved_road_fragment_pixels':ROAD.tolist(),'paved_road_approx_local_m':local(ROAD).tolist(),
 'northern_road_fragment_pixels':NORTH_ROAD.tolist(),'northern_road_approx_local_m':local(NORTH_ROAD).tolist(),
 'explicit_uncertainty':'Nominal graphic shape agreement only; source drawing rough structure size, registration to ideal CP5 ellipse, original phase road width only partly excavated. Actual report: terrace 17.70m from plinth; road exposed 4.50m, overall unknown; cippi 1.75×.76×.60m, mean separation reported 3.40m, diagram near 4.1m center distance. First/last portico piers offset forward and 10m from nearest, five intermediate clear spacing 4.30m. Later encroaching pillars explicitly excluded.'}
 assert max(i['residual_m'] for i in held)<4.0
 assert all(abs(i['nearest_nominal_bay_fraction']-(5.5-.5*k))<.12 for k,i in enumerate(c))
 path=ROOT/'proof/cp10-gatti-anchor.json';path.write_text(json.dumps(result,indent=2))
 im=Image.open(PAGE).crop(CROP).convert('RGB');draw=ImageDraw.Draw(im)
 # Qualitative marked plan subset for traceability, original page original
 # scan hash above. Marked points not asserted as surveyed ancient points.
 for picks,color in [(PIERS,(45,105,180)),(PORTICO,(200,40,40)),(CIPPI,(20,130,55)),(ROAD,(210,130,0)),(NORTH_ROAD,(210,130,0))]:
  for x,y in picks:draw.ellipse((x-6,y-6,x+6,y+6),outline=color,width=3)
 im.thumbnail((1000,1200));im.save(ROOT/'proof/cp10-gatti-plan-picks.jpg',quality=91)
 print('fit',scale,'held',result['held_ideal_ellipse_residual_m']['median'],result['held_ideal_ellipse_residual_m']['max'])
 print('cippi',[(round(i['nearest_nominal_bay_fraction'],3),round(i['residual_m'],3)) for i in c])
if __name__=='__main__':main()
