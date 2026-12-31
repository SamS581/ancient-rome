"""Frozen source-relative geometric visibility checks (no native renderer).
Actual expected ray identity/coordinate recorded independently before Blender.
"""
from cp62_column_detail import *
import json
CAM62={'wing-detail-eye':((56.,20.,1.65),(64.,20.,6.3))}
BODY62=[]
for x in (55.7,56.,56.3):
 BODY62.append({'label':f'CP62 eye pad support {x}','origin':(x,20.,1.65),'direction':(0,0,-1),'expected_name':'packed_earth','expected_z':0.,'dist':2.,'miss':False})
for z in (1.15,1.65):
 for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0)):
  BODY62.append({'label':f'CP62 eye body clear {z}/{d}','origin':(56.,20.,z),'direction':d,'expected_name':None,'expected_z':None,'dist':.36,'miss':True})
def define():
 probes=[]
 def ray(label,o,d,n,dist):probes.append({'label':label,'origin':o,'direction':d,'expected_name':n,'dist':dist})
 for y in AXES61:
  # Lower blade centered on front radial azimuth (local pi/2), original
  # leaf geometry reconstructed in closed 3D shell, expected first hit.
  ray(f'CP62 round lower acanthus {y}',(FRONT-1.25,y,CAPROOT+.055+.49*.5),(1,0,0),'cp61_white_capital_leaf',.9)
  ang=3*math.pi/8;d=(math.sin(ang),-math.cos(ang),0);o=(FRONT-1.25*math.sin(ang),y+1.25*math.cos(ang),CAPROOT+.32+.52*.5)
  ray(f'CP62 round upper acanthus {y}',o,d,'cp61_white_capital_leaf',.9)
  t=.54;ang=-math.pi/2+math.tau*1.02*t;r=.11*(1-t)+.021*t
  u=.145+r*math.cos(ang);z=.82+r*math.sin(ang);rad=.58+.057*t;az=math.pi/4
  # Point from frozen centerline of exposed round carved helix, source-local
  # tangential offset held fixed; ray along radial approach.
  o=(FRONT-(rad+.6)*math.sin(az)-u*math.cos(az),y+(rad+.6)*math.cos(az)-u*math.sin(az),CAPROOT+z)
  ray(f'CP62 round exposed helix {y}',o,(math.sin(az),-math.cos(az),0),'cp62_white_capital_helix',.9)
  t=.55;ang=-math.pi/2+math.tau*1.05*t;rad=.13*(1-t)+.023*t
  yy=y+.27+rad*math.cos(ang);z=.81+rad*math.sin(ang)
  ray(f'CP62 flat exposed helix {y}',(FRONT+11.,yy,CAPROOT+z),(1,0,0),'cp62_white_flat_cap_helix',1.3)
  ray(f'CP62 flat relief {y}',(FRONT+11.,y,CAPROOT+.035+.49*.5),(1,0,0),'cp62_white_flat_cap_leaf',1.3)
  ray(f'CP62 flat abacus envelope {y}',(FRONT+11.,y,TOP-.03),(1,0,0),'cp61_flat_pilaster_cap',1.3)
  ray(f'CP62 veneer reveal {y}',(FRONT+11.,y+.49,PLATFORM+2.),(1,0,0),'cp62_white_pilaster_reveal',1.3)
 for a,b in zip(AXES61,AXES61[1:]):
  y=(a+b)/2
  ray(f'CP62 neutral upper veneer {y}',(FRONT+11.,y,PLATFORM+7.95),(1,0,0),'cp62_white_upper_veneer',1.3)
 return probes
def run():
 import numpy as np
 p=extend_detail(extend_rearwing(Pacis()))
 candidates={n:b for n,b in p.mesh.items() if n.startswith('cp62_') or n in ('cp61_white_capital_leaf','cp61_white_capital_core','cp61_white_abacus','cp61_flat_pilaster_cap','cp61_flat_pilaster_white','cp61_rear_tuff_wall','cp61_rear_panel_white','cp61_rear_panel_yellow')}
 sets={}
 for n,b in candidates.items():
  tri=np.asarray([[b.v[f[0]],b.v[f[i]],b.v[f[i+1]]] for f in b.f for i in range(1,len(f)-1)],dtype=float)
  sets[n]=tri
 results=[]
 for q in define():
  o=np.array(q['origin']);d=np.array(q['direction']);best=(float('inf'),None)
  for n,tri in sets.items():
   e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0];h=np.cross(d,e2);a=np.einsum('ij,ij->i',e1,h);good=np.abs(a)>1e-11;inv=np.zeros(a.shape);inv[good]=1/a[good]
   s=o-tri[:,0];u=inv*np.einsum('ij,ij->i',s,h);vvec=np.cross(s,e1);v=inv*np.dot(vvec,d);t=inv*np.einsum('ij,ij->i',e2,vvec)
   mask=good & (u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>1e-8)&(t<=q['dist'])
   if np.any(mask):
    tt=float(np.min(t[mask]))
    if tt<best[0]:best=(tt,n)
  got=best[1];point=(o+best[0]*d).tolist() if got else None
  results.append(dict(q,predicted_name=got,predicted_point=point,predicted_distance=best[0] if got else None,passed=got==q['expected_name']))
 x={'source_model':'exact procedural geometry ray-triangle first hit on source-bounded candidate subsets, not native BVH; all expected identities frozen before actual','camera':CAM62,'body':BODY62,'surface_probes':results,'passed':sum(r['passed'] for r in results),'total':len(results)}
 print(json.dumps(x,indent=2))
 assert x['passed']==x['total'],[(r['label'],r['expected_name'],r['predicted_name']) for r in results if not r['passed']]
if __name__=='__main__':run()
