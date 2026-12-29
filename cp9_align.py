"""Calculate approximate local reference from current mapped site fence geometry.
No ancient footprint or elevations measured; ODbL attribution explicit.
"""
import numpy as np
from scipy.optimize import least_squares
import json,math,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
def source(id):
 p=P/'reference/cp9-osm'/f'{id}.json'
 if not p.is_file():
  saved=json.loads((P/'proof/cp9-site-anchor.json').read_text())
  s=next(x for x in saved['sources'] if x['osm_relation']==id)
  return np.array(s['point_lon_lat']),s
 d=json.loads(p.read_text())
 ns={e['id']:[e['lon'],e['lat']] for e in d['elements'] if e['type']=='node'}
 r=next(e for e in d['elements'] if e['type']=='relation' and e['id']==id)
 ways={e['id']:e['nodes'] for e in d['elements'] if e['type']=='way'}
 # Only coordinate subset, not other OSM tags/metadata, to reproduce fit.
 pts=np.array(list(ns.values()))
 return pts,{'osm_relation':id,'relation_version':r['version'],'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
  'point_lon_lat':pts.tolist(),'member_ways':list(ways),'source_url':f'https://www.openstreetmap.org/relation/{id}'}
a,sa=source(1834818);b,sb=source(1894844)
center=a.mean(0);scale=np.array([111320*math.cos(math.radians(center[1])),111132])
xy=(a-center)*scale
def err(p):
 q=xy-p[:2];c,s=math.cos(p[4]),math.sin(p[4]);u=c*q[:,0]+s*q[:,1];v=-s*q[:,0]+c*q[:,1]
 return (np.hypot(u/p[2],v/p[3])-1)*min(p[2:4])
fit=least_squares(err,[0,0,105,85,-.35],loss='soft_l1',f_scale=4,max_nfev=150).x
origin=center+fit[:2]/scale;phi=fit[4]
def local(pts):
 q=(np.array(pts)-origin)*scale;u=np.array([math.cos(phi),math.sin(phi)]);v=np.array([-math.sin(phi),math.cos(phi)])
 return np.column_stack((q@u,q@v))
L=local(b)
dare=local([[12.494990252959,41.889996043894]])[0]
access=local([[12.495008,41.890324]])[0]
# Fitted current fence north edge apparent angle; actual ancient walls
# and arena orientation not measured from this.
x0,y0=L[np.argmin(L[:,0])];x1,y1=L[np.argmax(L[:,1])]
a0=L[np.argmax(L[:,1])];a1=L[np.argmin(L[:,0])]
res={'license':'ODbL-1.0','credit':'© OpenStreetMap contributors','license_url':'https://www.openstreetmap.org/copyright',
 'sources':[sa,sb],'warning':'Current site fence mapping only; no ancient geometry precision. Fence fit is not a survey of the monument. Geographic position anchors a bounded approximation.',
 'fence_fit_center_lon_lat':origin.tolist(),'fence_fit_major_minor_m':fit[2:4].tolist(),
 'axis_angle_ccw_from_east_deg':float(math.degrees(phi)),'fence_median_abs_residual_m':float(np.median(abs(err(fit)))),
 'fence_max_residual_m':float(max(abs(err(fit)))),'mapped_ludus_northern_site_boundary_local_m':L.tolist(),
 'dare_coordinate_local_m':dare.tolist(),'dare_precision_m':2000,'dare_source':'https://imperium.ahlfeldt.se/places/23975.html',
 'municipal_tourism_northern_access_point_local_m':access.tolist(),'tourism_source':'https://www.turismoroma.it/it/luoghi/il-ludus-magnus',
 'chosen_ludus_center_m':[213.,37.5],'chosen_outer_width_depth_m':[94.,82.],
 'chosen_rotation_deg':4.,'historical_accuracy':'Approximate modern site anchoring and source-informed first-century massing only.'}
assert 165<L[:,0].min()<170 and 250<L[:,0].max()<258 and 76<L[:,1].max()<82
(P/'proof/cp9-site-anchor.json').write_text(json.dumps(res,indent=2));print({k:v for k,v in res.items() if k not in ('sources','mapped_ludus_northern_site_boundary_local_m')})
