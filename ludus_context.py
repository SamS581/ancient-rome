"""Optional late-Flavian Ludus Magnus neighbourhood hypothesis in local metres.

Sources establish Domitianic site/plan, rectangular two-storey perimeter
rooms, travertine colonnades, central elliptical arena, corner fountains,
and Via Labicana. Present ruins largely include Trajanic alterations.
This is a first coherent exterior massing, not surveyed elevation or
archaeological assertion of individual windows, roofs, street grades.
"""
import math,json,random
from pathlib import Path
from collections import defaultdict
import geometry as g
import context_scene as c
HERE=Path(__file__).resolve().parent
ANCHOR=json.loads((HERE/'proof/cp9-site-anchor.json').read_text())
CX,CY=ANCHOR['chosen_ludus_center_m']
W,D=[x*.5 for x in ANCHOR['chosen_outer_width_depth_m']]
a=math.radians(ANCHOR['chosen_rotation_deg']);U=(math.cos(a),math.sin(a));V=(-math.sin(a),math.cos(a))
BASE=-.48
ARENA_A=62.15/2;ARENA_B=41.45/2
ROOM_DEPTH=6.1;PORTICO_OUT=(W-ROOM_DEPTH,D-ROOM_DEPTH)
def xy(u,v):return (CX+U[0]*u+V[0]*v,CY+U[1]*u+V[1]*v)
def xyz(u,v,z):return (*xy(u,v),z)
def uv(x,y):q=(x-CX,y-CY);return (c.dot(q,U),c.dot(q,V))
def width(p):return math.hypot(*p)

class Build:
 def __init__(self,batches=None):
  self.mesh=batches if batches is not None else defaultdict(g.Batch);self.rng=random.Random(9596);self.count=defaultdict(int)
 def solid(self,pts,faces,mat):self.mesh[mat].indexed(pts,faces)
 def box(self,u0,u1,v0,v1,z0,z1,mat):
  assert u0<u1 and v0<v1 and z0<z1,(u0,u1,v0,v1,z0,z1)
  lower=[xyz(u0,v0,z0),xyz(u1,v0,z0),xyz(u1,v1,z0),xyz(u0,v1,z0)]
  upper=[(x,y,z1) for x,y,_ in lower]
  self.solid(lower+upper,[(3,2,1,0),(4,5,6,7),*( (i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))],mat)
 def frame(self,side):
  if side=='south':return lambda s,t:(s,-D+t),W
  if side=='north':return lambda s,t:(-s,D-t),W
  if side=='west':return lambda s,t:(-W+t,-s),D
  return lambda s,t:(W-t,s),D
 def facebox(self,side,s0,s1,t0,t1,z0,z1,mat):
  f,_=self.frame(side);p=[f(s,t) for s,t in [(s0,t0),(s1,t1)]]
  self.box(min(q[0] for q in p),max(q[0] for q in p),min(q[1] for q in p),max(q[1] for q in p),z0,z1,mat)
 def extrude_face(self,side,profile,t0,t1,mat):
  f,_=self.frame(side);k=len(profile)
  r0=[xyz(*f(s,t0),z) for s,z in profile];r1=[xyz(*f(s,t1),z) for s,z in profile]
  self.solid(r0+r1,[tuple(reversed(range(k))),tuple(range(k,2*k)),*((i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k))],mat)
 def arch(self,side,s0,r,spring,roof,t0,t1,band=True):
  # Arch ring actual closed curved voussoir segments, wall infill
  # above. Gate position west inferred, north source supported.
  rr=r+.34
  for i in range(18):
   a=i*math.pi/18;b=(i+1)*math.pi/18
   poly=[(s0+r*math.cos(a),spring+r*math.sin(a)),(s0+rr*math.cos(a),spring+rr*math.sin(a)),(s0+rr*math.cos(b),spring+rr*math.sin(b)),(s0+r*math.cos(b),spring+r*math.sin(b))]
   self.extrude_face(side,poly,t0-.04,t1,'ludus_arch_stone' if band else 'ludus_brick')
   p0=(s0+rr*math.cos(a),spring+rr*math.sin(a));p1=(s0+rr*math.cos(b),spring+rr*math.sin(b))
   self.extrude_face(side,[p0,(p0[0],roof),(p1[0],roof),p1],t0,t1,'ludus_plaster_1')
  self.count['physical_arch_segments']+=18
 def column(self,u,v,z0,z1,r,mat='ludus_travertine'):
  # Source supports Doric-like travertine courtyard columns; profiles,
  # diameters and band heights are interpretations.
  self.box(u-r*1.27,u+r*1.27,v-r*1.27,v+r*1.27,z0,z0+.20,mat)
  start=z0+.20;end=z1-.24
  profile=[(start,r*.96),(start+.06,r),(start+.18,r*.90),(end-.20,r*.78),(end-.13,r*.85),(end,r*1.02)]
  n=16;vr=[]
  for z,rad in profile:vr.extend(xyz(u+rad*math.cos(i*math.tau/n),v+rad*math.sin(i*math.tau/n),z) for i in range(n))
  fs=[tuple(reversed(range(n))),tuple(range(len(vr)-n,len(vr)))]
  for j in range(len(profile)-1):
   fs.extend((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n))
  self.solid(vr,fs,mat)
  self.box(u-r*1.25,u+r*1.25,v-r*1.25,v+r*1.25,end,z1,mat)
  self.count['physical_portico_columns']+=1
 def frontage(self):
  z0=BASE;top=BASE+8.25;mid=BASE+4.45
  for side in ('south','north','east','west'):
   f,half=self.frame(side);gate=side in ('west','north');gater=1.35 if side=='north' else 2.30;spring=BASE+(2.40 if side=='north' else 1.80);roof=mid+.18
   # Broad two-storey room volumes anchored by 14 excavated northern
   # cells. Exact phase façade window rhythm and overall height unknown.
   n=14 if side in ('south','north') else 12
   cuts=[-half+.15+2*(half-.15)*j/n for j in range(n+1)]
   for j,(s0,s1) in enumerate(zip(cuts,cuts[1:])):
    material='ludus_plaster_'+str(self.rng.randrange(3))
    # Lower portion separately made as actual stone-footed wall.
    intervals=[(s0,s1)] if not gate else [(s0,min(-gater-.34,s1)),(max(gater+.34,s0),s1)]
    for a,b in intervals:
     if b-a<=.035:continue
     self.facebox(side,a,b,.0,.70,BASE,mid,material)
     self.facebox(side,a,b,-.13,.70,BASE-.08,BASE+.45,'ludus_stone_base')
     self.facebox(side,a,b,-.075,.72,BASE+.45,BASE+.57,'ludus_travertine')
     # Low brick base weathering accent, inferred construction treatment.
     self.facebox(side,a,b,-.035,.06,BASE+.57,BASE+.88,'ludus_brick')
    c0=(s0+s1)*.5;ww=.48;lo=mid+1.32;hi=mid+2.45
    # Narrow recessed openings as physical wall gaps, not repeated black
    # rectangles. Interpretations of two-storey barracks/service rooms.
    self.facebox(side,s0,s1,.0,.70,mid,lo,material)
    self.facebox(side,s0,s1,.0,.70,hi,top,material)
    self.facebox(side,s0,c0-ww,.0,.70,lo,hi,material)
    self.facebox(side,c0+ww,s1,.0,.70,lo,hi,material)
    self.facebox(side,c0-ww-.10,c0+ww+.10,-.11,.75,lo-.10,lo+.035,'ludus_travertine')
    self.facebox(side,c0-ww-.10,c0+ww+.10,-.06,.73,hi-.035,hi+.10,'ludus_brick')
    # Back wall inside room leaves real recess; no modern glass.
    self.facebox(side,c0-ww,c0+ww,1.28,1.40,lo,hi,'ludus_room_dark')
    # Restrained real wall articulation at room divisions: inferred
    # pilaster-like shallow brick reveals and upper plaster frames, not a
    # measured ancient elevation or a copied modern facade.
    if j and (not gate or abs(s0)>gater+.60):
     self.facebox(side,s0-.16,s0+.16,-.11,.04,BASE+.88,mid-.08,'ludus_brick')
     self.facebox(side,s0-.13,s0+.13,-.075,.04,mid+.25,top-.22,'ludus_plaster_2')
     self.count['inferred_shallow_wall_reveals']+=1
    self.count['inferred_exterior_recessed_openings']+=1
   if gate:
    self.facebox(side,-gater-.34,-gater,0.,.82,BASE,spring,'ludus_arch_stone')
    self.facebox(side,gater,gater+.34,0.,.82,BASE,spring,'ludus_arch_stone')
    self.arch(side,0,gater,spring,roof,0.,.82)
    self.count['source_supported_gate_locations']+=1 if side=='north' else 0
    self.count['inferred_west_gate_locations']+=1 if side=='west' else 0
   # Raised actual horizontal profiles, stone foundation plinth, building
   # material trim; no inscription or invented decor.
   for lo,hi,t in [(mid-.07,mid+.10,-.18),(mid+.10,mid+.23,-.08),(top-.25,top-.08,-.27),(top-.08,top+.05,-.37)]:
    self.facebox(side,-half,half,t,.74,lo,hi,'ludus_travertine')
   # Perimeter courtyard rooms, partition walls and inner entrance bays;
   # the room dimensions are schematic approximations to ~20m² excavated.
   for j,(s0,s1) in enumerate(zip(cuts,cuts[1:])):
    center=(s0+s1)/2;door=.66
    if gate and abs(center)<2.9:continue
    self.facebox(side,s0+.15,s0+.38,.65,ROOM_DEPTH,BASE,top-.2,'ludus_brick')
    self.facebox(side,s0,s1,ROOM_DEPTH-.30,ROOM_DEPTH,BASE+2.48,mid,'ludus_plaster_1')
    self.facebox(side,s0,center-door,ROOM_DEPTH-.30,ROOM_DEPTH,BASE,BASE+2.48,'ludus_plaster_2')
    self.facebox(side,center+door,s1,ROOM_DEPTH-.30,ROOM_DEPTH,BASE,BASE+2.48,'ludus_plaster_2')
    self.facebox(side,s0,s1,.70,ROOM_DEPTH,mid-.23,mid,'ludus_stone_base')
    self.facebox(side,s0,s1,ROOM_DEPTH-.30,ROOM_DEPTH,mid,top-.12,'ludus_plaster_1')
    self.count['inferred_perimeter_room_cells']+=1
  self.roofs(top)
 def roofs(self,z):
  # Two-slope terracotta roof bands are a period-compatible interpretation;
  # exact first-century roof pitches and tile quantities unknown.
  for side in ('south','north','east','west'):
   f,half=self.frame(side);depth=ROOM_DEPTH+4.2;ridge=depth*.5;rise=2.0
   self.extrude_face(side,[(-half-.28,z),(half+.28,z),(half+.28,z+.16),(-half-.28,z+.16)],-.35,.10,'ludus_terracotta')
   # actual pitched planes and fascia; each section has the same continuous
   # profile, not texture-plane silhouettes.
   for t0,t1,z0,z1 in [(-.30,ridge,z,z+rise),(ridge,depth+.18,z+rise,z+.12)]:
    for i in range(2):
     zz=(-.10 if i else 0.)
     verts=[xyz(*f(s,t),h+zz) for s,t,h in [(-half-.20,t0,z0),(half+.20,t0,z0),(half+.20,t1,z1),(-half-.20,t1,z1)]]
     if i==0:pts=verts
     else:self.solid(pts+verts,[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],'ludus_terracotta')
   # Visible eaves have modeled imbrex-like rounded cap rows, with
   # fine joints the rest handled in physically shaded material.
   for i in range(max(20,round(2*half/.38))):
    s=-half+(i+.5)*2*half/max(20,round(2*half/.38))
    profile=[(s-.075,z+.015),(s-.045,z+.10),(s,z+.126),(s+.045,z+.10),(s+.075,z+.015)]
    self.extrude_face(side,profile,-.34,.18,'ludus_tile_edge')
    self.count['inferred_roof_edge_tiles']+=1
 def courtyard(self):
  x,y=PORTICO_OUT;inset=4.1;z=BASE
  # Continuous surrounding paved portico with source-compatible two stories.
  for side in ('south','north','east','west'):
   f,half=self.frame(side);half-=ROOM_DEPTH+.15
   self.facebox(side,-half,half,ROOM_DEPTH,ROOM_DEPTH+inset,z-.08,z+.10,'ludus_stone_base')
   for i in range(1,round(2*half/4.5)):
    s=-half+i*2*half/round(2*half/4.5)
    # Keep inferred gates and passage lines clear.
    if side in ('north','west') and abs(s)<2.5:continue
    u,v=f(s,ROOM_DEPTH+inset-.43)
    self.column(u,v,z+.12,z+4.10,.34)
    self.column(u,v,z+4.35,z+7.45,.28)
   self.facebox(side,-half,half,ROOM_DEPTH,ROOM_DEPTH+inset,z+4.10,z+4.35,'ludus_travertine')
   self.facebox(side,-half,half,ROOM_DEPTH+inset-.85,ROOM_DEPTH+inset,z+4.35,z+4.92,'ludus_stone_base')
   self.facebox(side,-half,half,ROOM_DEPTH,ROOM_DEPTH+inset,z+7.45,z+7.63,'ludus_travertine')
  # Four source-supported triangular corner fountains, form inferred.
  for i in (-1,1):
   for j in (-1,1):
    p0=(i*(x-4.8),j*(y-4.8));pts=[p0,(p0[0]-i*3.4,p0[1]),(p0[0],p0[1]-j*3.4)]
    low=[xyz(*p,z+.14) for p in pts];high=[xyz(*p,z+.46) for p in pts];self.solid(low+high,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'ludus_travertine')
    mid=(sum(p[0] for p in pts)/3,sum(p[1] for p in pts)/3);inner=[(mid[0]+.78*(p[0]-mid[0]),mid[1]+.78*(p[1]-mid[1])) for p in pts]
    self.solid([xyz(*p,z+.49) for p in inner],[(0,1,2)],'ludus_water')
    self.count['source_supported_corner_fountain_hypotheses']+=1
  self.arena()
 def arena(self):
  # Dimensional arena 62.15x41.45 m literature, reused first-century
  # floor per PArCo. Surrounding stepped cavea and grade inferred;
  # do not directly copy the later Trajanic portico-height elevation.
  z=BASE+.022
  n=112;vr=[xyz(ARENA_A*math.cos(i*math.tau/n),ARENA_B*math.sin(i*math.tau/n),z) for i in range(n)]
  self.solid(vr,[tuple(range(n))],'ludus_arena_sand')
  for j in range(8):
   ia=ARENA_A+.3+j*.78;ib=ARENA_B+.3+j*.67;oa=ia+.78;ob=ib+.67
   lo=z+.25+j*.38;hi=lo+.38
   for i in range(n):
    a=i*math.tau/n;b=(i+1)*math.tau/n
    # ceremonial entrances on both long-axis ends are kept open.
    if min(abs(math.sin((a+b)/2)),1.)<.075:continue
    top=[xyz(rx*math.cos(t),ry*math.sin(t),hi) for rx,ry,t in [(ia,ib,a),(oa,ob,a),(oa,ob,b),(ia,ib,b)]]
    low=[(x,y,lo) for x,y,_ in top]
    self.solid(low+top,[(0,1,2,3),(7,6,5,4),*( (i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))],'ludus_stone_base')
    self.count['inferred_physical_seating_segments']+=1
  self.count['source_supported_arena']=1

GATE=g.map_oval(0,17.7,0)[:2]
WEST=xy(-W-.38,0)
APPROACH=(GATE,(135.,12.),(151.,25.),WEST)
SOUTH_A=(120.,-12.6);SOUTH_B=xy(W+9,-D-8.6)
NORTH_A=(151.,82.);NORTH_B=xy(W+12,D+8.4)
STREETS=(APPROACH,(SOUTH_A,SOUTH_B),(NORTH_A,NORTH_B))
def outside(p):
 # Avoid dense old terrace or building footprint. No archaeological
 # grade reconstruction is claimed; candidate integrates into CP5 flat
 # datum for visual test.
 if math.hypot(p[0]/(g.A+17.45),p[1]/(g.B+17.45))<1.:return False
 u,v=uv(*p)
 if abs(u)<W and abs(v)<D:return False
 return True
def in_road(p):
 if not outside(p):return False
 if c.dist(p,WEST)<7.8:return True
 return any(c.segment_dist(p,a,b)<3.7 for line in STREETS for a,b in zip(line,line[1:]))
def ground_mesh(build,road_extra=None):
 rng=random.Random(959618)
 # Bounded individually articulated basalt-like road route, interpreted
 # width, joints and shape; no copied modern pavement.
 step=.64
 lo=(-16,-60) if road_extra else (110,-24);hi=(273,125) if road_extra else (273,99)
 isroad=lambda p: in_road(p) or (road_extra is not None and outside(p) and road_extra(p))
 seeds={(i,j):(i*step+rng.uniform(-.19,.19),j*step+rng.uniform(-.19,.19))
 for i in range(math.floor(lo[0]/step)-2,math.ceil(hi[0]/step)+2)
 for j in range(math.floor(lo[1]/step)-2,math.ceil(hi[1]/step)+2)}
 for (i,j),p in seeds.items():
  if not isroad(p):continue
  x,y=p;poly=[(x-.9,y-.9),(x+.9,y-.9),(x+.9,y+.9),(x-.9,y+.9)]
  for ii in range(i-2,i+3):
   for jj in range(j-2,j+3):
    q=seeds.get((ii,jj))
    if q is None or q==p:continue
    n=c.sub(q,p);h=(c.dot(q,q)-c.dot(p,p))/2
    poly=c.clip(poly,n,h)
    if len(poly)<3:break
   if len(poly)<3:break
  if len(poly)<3 or not all(isroad(v) for v in poly):continue
  mid=(sum(v[0] for v in poly)/len(poly),sum(v[1] for v in poly)/len(poly));z=BASE+.066+rng.uniform(-.007,.008)
  top=[c.add(mid,c.mul(c.sub(v,mid),.94)) for v in poly]
  rim=[c.add(mid,c.mul(c.sub(v,mid),.987)) for v in poly];k=len(poly)
  pts=[(*v,z) for v in top]+[(*v,z-.015) for v in rim]+[(*v,BASE-.04) for v in rim]
  fs=[tuple(range(k)),tuple(reversed(range(2*k,3*k)))]
  for start in (0,k):
   for aa in range(k):
    b=(aa+1)%k;fs.append((start+b,start+aa,start+aa+k,start+b+k))
  build.solid(pts,fs,'ludus_road_'+str(rng.randrange(4)));build.count['interpreted_road_stone_volumes']+=1
 # Continuous sidewalk strip at the south and west frontage, local
 # curb stone solids with restrained rise and physical joints.
 for side in ('south','west','north'):
  f,half=build.frame(side)
  count=round(2*half/1.15)
  for i in range(count):
   s0=-half+i*2*half/count;s1=-half+(i+1)*2*half/count
   if side in ('west','north') and abs((s0+s1)/2)<3.5:continue
   build.facebox(side,s0+.012,s1-.012,-2.15,-.03,BASE-.02,BASE+.082,'ludus_footpath_stone')
   build.facebox(side,s0+.012,s1-.012,-2.31,-2.15,BASE-.05,BASE+.105,'ludus_stone_base')
   build.count['inferred_frontage_footpath_slabs']+=1
 # Stone threshold across likely west entrance.
 build.box(-W-.35,-W+.75,-2.20,2.20,BASE-.06,BASE+.045,'ludus_travertine')

def build(batches=None,road_extra=None):
 a=Build(batches);a.frontage();a.courtyard();ground_mesh(a,road_extra)
 return a
def walk_samples():
 # From original terrain/terrace toward interpreted west gate, stop
 # short of gate threshold. Excludes uncertain inaccessible interior.
 route=[]
 for a,b in zip(APPROACH,APPROACH[1:]):
  n=max(2,math.ceil(c.dist(a,b)/.25))
  for i in range(n):
   route.append(c.add(a,c.mul(c.sub(b,a),i/n)))
 route.append(APPROACH[-1])
 return route

def cameras():
 # Both fixed scene-wide views are on interpreted southern approach
 # street at same walking eye height, near the shared plaza.
 return [{'name':'ludus-approach-context','position':(132.5,-12.2,BASE+1.65+.066),'look_at':(147.,44.,7.),'fov':96},
         {'name':'ludus-approach-translated','position':(134.6,-11.9,BASE+1.65+.066),'look_at':(149.1,44.3,7.),'fov':96},
         {'name':'ludus-west-entry','position':(WEST[0]-11.,WEST[1]-.4,BASE+1.65+.066),'look_at':(*xy(-W+3,0),BASE+3.8),'fov':74}]

def audit(a):
 stats={k:v.stats() for k,v in a.mesh.items() if k.startswith('ludus_')}
 for k,b in a.mesh.items():
  if not k.startswith('ludus_'):continue
  for v in b.v:assert all(math.isfinite(x) for x in v)
  for f in b.f:assert len(f)>=3 and all(0<=i<len(b.v) for i in f)
 assert a.count['source_supported_arena']==1 and a.count['source_supported_corner_fountain_hypotheses']==4
 assert a.count['interpreted_road_stone_volumes']>2000,a.count
 return {'selected':False,'phase':'approximate late-Flavian ca. 95–96 CE, not 84 CE launch exterior',
  'source_extent_center_local_m':[CX,CY],'outer_dimensions_hypothesis_m':[2*W,2*D],
  'source_arena_m':[2*ARENA_A,2*ARENA_B],'current_site_anchor_not_ancient_survey':True,
  'no_measured_ancient_grade':True,'uncertainty':'Later plan/material phase and modern fence constrain location only; exact outer walls, roof, windows, grade, street pattern all inferred.',
  'counts':dict(a.count),'mesh_stats':stats,'vertices':sum(x['vertices'] for x in stats.values()),
  'triangles':sum(x['triangles'] for x in stats.values()),'route_probes':walk_samples(),'camera_views':cameras()}
if __name__=='__main__':
 x=build();print(json.dumps(audit(x),indent=2))
