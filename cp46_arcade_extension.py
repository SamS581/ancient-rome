"""Bounded source-direction continuation of Neronian aqueduct and adjacent road.
Historical recorded pier marks supply directions, not exact Flavian spans.
Prior CP45 geometry is retained byte-for-byte. Terrain/road grade inferred.
"""
from math import hypot,sqrt,sin,cos,atan2,pi
from collections import defaultdict
from geometry import Batch
import cp40_gate as q
import cp42_context as base
import cp45_basoli as paving
import cp46_seam as seam
# Manual source coordinates on original plate crop (250,520,1000,1070) x2.
# P0-P2 approximately correspond to existing modeled CP42 modules.
MARKS=((1186,869),(1100,822),(1020,777),(918,718),(802,617),(744,561),(688,506),(620,447),(547,378),(476,320),(394,249),(304,188))
# Old avenue centerline of same archival plan, generally preserves ancient
# Clivus according to Colini/Digital Augustan Rome, not exact ancient curb.
ROAD_PICKS=((1124,892),(1000,822),(901,770),(814,733),(718,685),(620,640),(516,600),(412,554),(310,510))
REF=base.unit(MARKS[2][0]-MARKS[1][0],MARKS[2][1]-MARKS[1][1]);NORTH=(-REF[1],REF[0])
THETA=atan2(base.DIR[-1][0],base.DIR[-1][1])
def direction(a,b):
 v=base.unit(b[0]-a[0],b[1]-a[1]);dx=v[0]*NORTH[0]+v[1]*NORTH[1];dy=v[0]*REF[0]+v[1]*REF[1]
 t=THETA+atan2(dx,dy);return (sin(t),cos(t))
# Use bounded source marks P3-P7, not every atlas-marked pier. Because
# extant arches incorporate later work, spacing remains generic old module.
P=[base.P[-1]];D=[]
for i,(a,b) in enumerate(zip(MARKS[2:7],MARKS[3:8])):
 u=direction(a,b);n=9.95 if i==0 else 10.05
 D.append(u);P.append((P[-1][0]+n*u[0],P[-1][1]+n*u[1]))
P=tuple(P);D=tuple(D)
CUT=base.END;END=74.0;OLD_ROAD_POINT=base.road_point
C0=base.center(CUT);S0=(C0-base.center(CUT-.01))/.01
RD=direction(ROAD_PICKS[3],ROAD_PICKS[-1]);S1=RD[0]/RD[1]
def center(s):
 if s<=CUT:return base.center(s)
 t=s-CUT
 if t<8:
  a=t/8;return C0+S0*t+(S1-S0)*8*(a**3-.5*a**4)
 return C0+(S0+S1)*4+S1*(t-8)
def tangent(s):
 if s<=CUT:return S0
 t=min(1,(s-CUT)/8);return S0+(S1-S0)*base.smooth(t)
def road_point(u,s,z):
 if s<=CUT:return OLD_ROAD_POINT(u,s,z)
 d=tangent(s);k=sqrt(1+d*d)
 return (center(s)+u/k,s-u*d/k,base.grade(s)+z)
def terrain(batch,rows):
 # Bounded illustrative terrain contact. Match all old y=39.2m
 # elevations on common transverse x stations; no ancient DEM claim.
 xs=(-36,-30,-24,-18,-12,-9,-6,-3,0,3,6,12,21,30,36)
 pts=[]
 for lower in (True,False):
  for s in rows:
   for x in xs:
    dist=abs(x-center(s));h=-.035+min(.16,max(0,dist-3)*.018)*base.smooth((s-base.CUT)/5)
    pts.append((x,s,base.grade(s)+h-(.37 if lower else 0.)))
 n=len(xs);N=n*len(rows);f=[]
 for j in range(len(rows)-1):
  for i in range(n-1):
   a=j*n+i;b=a+n;f.extend([(a,b,b+1,a+1),(N+a,N+a+1,N+b+1,N+b)])
  a=j*n;b=a+n;f.extend([(a,N+a,N+b,b),(a+n-1,b+n-1,N+b+n-1,N+a+n-1)])
 for i in range(n-1):
  a=i;b=N-n+i;f.extend([(a,a+1,N+a+1,N+a),(b,N+b,N+b+1,b+1)])
 batch.indexed(pts,f)
def build(meshes,audit):
 old={k:base.exact_mesh_sha(v) for k,v in meshes.items()}
 # Exact existing source continuous-masonry generator on new independent
 # modules, no re-generation or change to original meshes. Temporary
 # parameters restored even when failure.
 b=base.Builder();old_p,old_d=base.P,base.DIR
 try:
  base.P=P;base.DIR=D;b.extend_arcade()
 finally:base.P=old_p;base.DIR=old_d
 new={'cp46_'+k.removeprefix('cp42_'):v for k,v in b.b.items()}
 rows=base.row_slices(CUT,END,.40)
 new['cp46_earth']=Batch();terrain(new['cp46_earth'],rows)
 oldrp=base.road_point
 try:
  base.road_point=road_point
  new['cp46_road_bedding']=Batch();base.slab(new['cp46_road_bedding'],rows,-2.30,2.30,-.008,-.07)
  new['cp46_trav_2']=Batch()
  for a,z in ((-2.47,-2.3),(2.3,2.47)):base.slab(new['cp46_trav_2'],rows,a,z,.035,-.08)
 finally:base.road_point=oldrp
 seam_meshes,join,seam_audit=seam.make(meshes,C0,CUT,S0,base.grade,road_point)
 old0,old1,oldfunc=paving.S0,paving.S1,paving.road_point
 try:
  paving.S0=join;paving.S1=END;paving.road_point=road_point
  m,road_audit=paving.build_surface()
 finally:paving.S0=old0;paving.S1=old1;paving.road_point=oldfunc
 # Independently prove projected overlap absent between old pavement and
 # seam + regular new first row, and seam vs that row.
 old_tri=[];seam_tri=[];regular_tri=[]
 for k in ('road_0','road_1','road_2','road_3'):
  old_tri+=seam.triangles(meshes[k],C0,CUT,S0,CUT-1.6)
  seam_tri+=seam.triangles(seam_meshes[k],C0,CUT,S0,CUT-1.6)
  regular_tri += [t for t in seam.triangles(m[k],C0,CUT,S0,CUT-1.6)
                  if min(s for u,s in t)<join+.5]
 overlap_old_regular=sum(seam.overlap_area(a,b) for a in old_tri for b in regular_tri)
 overlap_seam_regular=sum(seam.overlap_area(a,b) for a in seam_tri for b in regular_tri)
 assert overlap_old_regular<1e-8 and overlap_seam_regular<1e-8
 seam_audit.update(old_regular_projected_overlap_m2=overlap_old_regular,seam_regular_projected_overlap_m2=overlap_seam_regular)
 for k in m:m[k].indexed(seam_meshes[k].v,seam_meshes[k].f)
 new.update({'cp46_'+k:v for k,v in m.items()})
 assert not(set(meshes)&set(new));meshes.update(new)
 assert {k:base.exact_mesh_sha(meshes[k]) for k in old}==old
 audit['cp46']={'source_crop_pixels':list(MARKS),'source_road_picks':list(ROAD_PICKS),
  'inferred_pier_locations_m':P,'inferred_directions':D,'road_cut_m':CUT,'road_end_m':END,
  'old_road_center_m':C0,'old_road_slope':S0,'new_source_relative_road_slope':S1,
  'new_road_end_center_m':center(END),'source_relative_direction_only':True,
  'generic_early_module_not_exact_flavian_arches':True,'historical_georef_claim':False,
  'actual_connected_route_claim':False,'all_prior_mesh_sha256':old,'counts':dict(b.count),'new_paving':road_audit,'physical_seam':seam_audit}
 return meshes,audit
def probes():
 for s in (CUT+.10,42,44,46,48,50,52,54,56,58,60,62,64,66,68,70,72,73.6):
  for u in (-1.7,-.9,0,.9,1.7):
   x,y,z=road_point(u,s,paving.surface(u,s));yield ('support',x,y,z,u,s)
  for u in (-1.4,0,1.4):
   x,y,z=road_point(u,s,1.10);yield ('body',x,y,z,u,s)
 for i,(o,axis) in enumerate(zip(P,D)):
  a=1.05 if i==0 else 1.15;c=a+7.75/2
  yield ('crown',o[0]+c*axis[0],o[1]+c*axis[1],q.AQ_CROWN,i,0)
 for i,(x,y) in enumerate(P[1:]):
  yield ('pier_top',x,y,q.AQ_TOP,i,0)
  yield ('pier_contact',x,y,base.grade(y)+.20,i,0)

def seam_probes():
 for s in (38.60,38.90,39.20,39.50,39.90,40.60):
  for u in (-2.15,-1.7,-1.1,-.55,0,.55,1.1,1.7,2.15):
   x,y,z=road_point(u,s,paving.surface(u,s));yield (x,y,z,u,s)
# Original failing identities are retained as legacy false and independently
# verified from actual previous physical mesh triangles (not renderer result).
# Expected top z from old pure triangle intersection, no new intersection.
OLD_SEAM_EXPECTED=((.9,39.3,'dol40_road_3',-.48284557952948026),
                   (1.7,39.3,'dol40_road_3',-.4913019776553754))
