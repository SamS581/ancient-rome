"""CP63 optional representative shallow suspended timber coffers.
Tucci proposed coffered OR smooth wood; Herculaneum AD79 source analogue,
not exact Templum Pacis wood/ornament/colors. Preserve all CP61/62 geometry.
"""
from cp61_rear_wing import A,B,AXES61,FRONT,VREAR,TOP,transform,wing_geometry
from geometry import Batch
from collections import defaultdict
import math,json
WIDTH=.075
DEPTH=.060
NCROSS=21;NLONG=9
# clear overhang within old physical eaves: rear masonry inner extents
# VREAR+.14+.98=-11.03; front=-.98. Symmetric around actual vault apex.
VMIN=VREAR/2-4.865;VMAX=VREAR/2+4.865
VSTEP=(VMAX-VMIN)/NCROSS
VS=tuple(VMIN+i*VSTEP for i in range(NCROSS+1))
# Old physical tie beams +/-0.10m. Cross rails max .0375m half-width,
# use .14m clear center offset (2.5mm min true clearance).
YR=.14
FACETS=tuple(VREAR+i*(-VREAR)/28 for i in range(29))
def source_top(v):
 i=min(27,max(0,int((v-VREAR)/(-VREAR)*28)))
 a,b=FACETS[i:i+2];za=TOP+1.35+1.48*math.sin(math.pi*i/28);zb=TOP+1.35+1.48*math.sin(math.pi*(i+1)/28)
 return za+(zb-za)*(v-a)/(b-a)
def ys_for(a,b):
 y0,y1=a+YR,b-YR
 return tuple(y0+i*(y1-y0)/NLONG for i in range(NLONG+1))
def profile():
 w=WIDTH/2
 return [(-w,0),(w,0),(w,-.018),(.62*w,-.037),(.62*w,-DEPTH),(-.62*w,-DEPTH),(-.62*w,-.037),(-w,-.018)]
def cross_rail(out,y,contacts):
 # Along local v: exact physical piecewise vault facet breaks, one closed
 # continuous rail, constant profile. No co-planar duplicate end faces.
 v0,v1=VMIN-WIDTH/2,VMAX+WIDTH/2
 knots=[v0]+[v for v in FACETS if v0<v<v1]+[v1]
 section=profile();m=len(section);pts=[];fs=[]
 for v in knots:
  for dy,dz in section:
   q=(y+dy,v,source_top(v)+dz);pts.append(q)
   if dz==0:contacts.append(q)
 for j in range(len(knots)-1):
  for k in range(m):
   n=(k+1)%m;a=j*m;fs.append((a+k,a+n,a+m+n,a+m+k))
 fs.extend([tuple(reversed(range(m))),tuple(range(len(pts)-m,len(pts)))])
 out.indexed(pts,fs)
def long_rail(out,v,y0,y1,contacts):
 # along local y, endpoints abut physical cross-rail shoulder, never
 # overlapping. Add exact facet breaks to each width/depth profile edge.
 section=profile();ring=[]
 for (u0,d0),(u1,d1) in zip(section,section[1:]+section[:1]):
  ring.append((v+u0,d0))
  if u0!=u1:
   mids=[q for q in FACETS if min(v+u0,v+u1)<q<max(v+u0,v+u1)]
   for q in sorted(mids,reverse=u1<u0):
    d=d0+(d1-d0)*((q-v-u0)/(u1-u0));ring.append((q,d))
 m=len(ring);pts=[];fs=[]
 for y in (y0,y1):
  for q,dz in ring:
   p=(y,q,source_top(q)+dz);pts.append(p)
   if abs(dz)<1e-10:contacts.append(p)
 for k in range(m):
  n=(k+1)%m;fs.append((k,k+m,n+m,n))
 fs.extend([tuple(range(m)),tuple(reversed(range(m,len(pts))))])
 out.indexed(pts,fs)
def geometry63():
 mesh=defaultdict(Batch);contacts=[];rail_counts={'cross':0,'long':0};cells=0;bounds=[]
 assert VMIN-WIDTH/2 > VREAR+.14+.98 and VMAX+WIDTH/2 < -.98
 assert YR-WIDTH/2>.10
 for a,b in zip(AXES61,AXES61[1:]):
  YS=ys_for(a,b);bounds.append((a,b,YS[0],YS[-1]))
  for y in YS:
   cross_rail(mesh['cp63_wood_crossgrain'],y,contacts);rail_counts['cross']+=1
  for v in VS:
   for y0,y1 in zip(YS,YS[1:]):
    assert y1-y0>WIDTH
    long_rail(mesh['cp63_wood_longgrain'],v,y0+WIDTH/2,y1-WIDTH/2,contacts);rail_counts['long']+=1
  cells+=NCROSS*NLONG
 # Independently infer actual original facet surface from existing source
 # ceiling mesh instead of comparing our own source_top function alone.
 old=wing_geometry().mesh['wood_ceiling']
 old_plane=sorted({(q[1],q[2]) for i,q in enumerate(old.v) if i%8<4})
 assert len(old_plane)==29
 def old_z(v):
  for (a,z0),(b,z1) in zip(old_plane,old_plane[1:]):
   if a-1e-10<=v<=b+1e-10:return z0+(z1-z0)*(v-a)/(b-a)
  raise ValueError(v)
 maxres=max(abs(q[2]-old_z(q[1])) for q in contacts)
 assert maxres<1e-10
 # Exact source prior center rays fall in physical open coffer backs:
 # central cell on the apex / half-interaxis, not on an arbitrary seam.
 for a,b in zip(AXES61,AXES61[1:]):
  y=(a+b)/2;v=VREAR/2
  assert min(abs(y-q) for q in ys_for(a,b))>WIDTH/2 and min(abs(v-q) for q in VS)>WIDTH/2
 # Each rail closed component and top support plane bounded, no duplicated
 # interior rail volume (long rails end precisely at cross top shoulders).
 world={}
 for n,m in mesh.items():
  w=Batch();w.indexed([transform(q) for q in m.v],m.f);world[n]=w
 counts={n:b.stats() for n,b in world.items()}
 audit={'scope':'Optional neutral wood coffer interpretation, alternative smooth ceiling preserved; Herculaneum source analog only, no known exact Flavian ceiling pattern/color','source_analog_m':[.49,.43,.08],'frame_width_m':WIDTH,'frame_depth_m':DEPTH,'modeled_complete_bays':len(bounds),'module_width_projection_m':VSTEP,'module_along_wing_m':(4-2*YR)/NLONG,'visible_interior_projection_m2':len(bounds)*(4-2*YR)*(VMAX-VMIN),'rail_extent_v_m':[VMIN-WIDTH/2,VMAX+WIDTH/2],'actual_old_rear_masonry_clearance_m':VMIN-WIDTH/2-(VREAR+.14+.98),'actual_old_front_masonry_clearance_m':-.98-(VMAX+WIDTH/2),'old_tie_beam_clearance_m':YR-WIDTH/2-.10,'old_vault_contact_vertex_count':len(contacts),'max_old_source_plane_residual_m':maxres,'rail_counts':rail_counts,'cells':cells,'mesh_stats':counts,'bay_bounds':bounds}
 return world,audit
if __name__=='__main__':
 print(json.dumps(geometry63()[1],indent=2))
