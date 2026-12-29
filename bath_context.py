"""CP6 candidate north-east Flavian context. Geometry in the CP3 local frame.

A source-aligned, deliberately approximate exterior massing of Baths of
Titus approach, terrace, stair and garden. The mapped layout and lighting
are interpretations; no precise bath-room or later Trajanic reconstruction.
"""
from __future__ import annotations
from pathlib import Path
from collections import defaultdict
import json,math,random
import geometry as g

HERE=Path(__file__).resolve().parent
ALIGN=json.loads((HERE/'proof/cp6-candidate/sheet-alignment.json').read_text())
ANCHOR=json.loads((HERE/'proof/context-anchor-candidate.json').read_text())
MAP_PICKS={"stair_base":(475,972),"stair_lower_landing":(474,900),
           "stair_upper_landing":(477,880),"stair_top":(478,775),
           "terrace_front_left":(225,862),"terrace_front_right":(739,881),
           "rear_left":(290,437),"rear_right":(700,452),
           "bath_body_center":(487,553),"front_terrace_center":(478,740)}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def unit(a):return mul(a,1/norm(a))
def transform(p,q):
 x,y=q;tx,ty,k,phi=p;c=math.cos(phi);s=math.sin(phi)
 return tx+k*(x*c-y*s),ty+k*(x*s+y*c)
def inverse(p,q):
 tx,ty,k,phi=p;x=(q[0]-tx)/k;y=(q[1]-ty)/k;c=math.cos(phi);s=math.sin(phi)
 return x*c+y*s,-x*s+y*c
def map_local(q):
 p=inverse(ALIGN['crop_to_29_similarity'],transform(ALIGN['30_to_29_similarity'],q))
 x,y=sub(p,ANCHOR['center_px']);phi=ANCHOR['angle_clockwise_from_raster_x_rad'];k=ANCHOR['pixels_per_m']
 return ((x*math.cos(phi)+y*math.sin(phi))/k,(x*math.sin(phi)-y*math.cos(phi))/k)
LAND={k:map_local(p) for k,p in MAP_PICKS.items()}
ORIGIN=LAND["stair_base"]
U=unit(sub(LAND["terrace_front_right"],LAND["terrace_front_left"]))
V=(-U[1],U[0])
GRADE=-.50
RISE=18.
TOP=GRADE+RISE
WIDTH=120.   # approximate literature 105 × 120 m, front aligned to atlas
FRONT=23.8
REAR=FRONT+105.
STAIR_W=14.0
# Modern historic atlas hachure foot boundary manually read before this
# geometry revision. It is a shape guide, NOT a late-Flavian DEM.
SLOPE_HACHURE_PICKS=[(214,945),(280,980),(350,1005),(420,1020),(475,1010),(540,1024),(600,1036),(670,1045),(730,1045)]
L0=17.0
L1=21.75
L2=46.56
GATE=g.map_oval(12*g.PITCH,18.3,0)[:2]
TERRACE=g.map_oval(12*g.PITCH,17.15,0)[:2]
def xyz(u,v,z):
 p=add(ORIGIN,add(mul(U,u),mul(V,v)))
 return (p[0],p[1],z)
def uv(x,y):
 p=sub((x,y),ORIGIN)
 return dot(p,U),dot(p,V)

class Build:
 def __init__(self,mesh=None,refined=False):
  self.refined=refined
  self.mesh=mesh if mesh is not None else defaultdict(g.Batch)
  self.rng=random.Random(96080)
  self.count=defaultdict(int)
 def box(self,u0,u1,v0,v1,z0,z1,name):
  assert u1>u0 and v1>v0 and z1>z0
  a=[xyz(u0,v0,z0),xyz(u1,v0,z0),xyz(u1,v1,z0),xyz(u0,v1,z0)]
  b=[xyz(u0,v0,z1),xyz(u1,v0,z1),xyz(u1,v1,z1),xyz(u0,v1,z1)]
  self.mesh[name].indexed(a+b,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def extrude(self,profile,v0,v1,name):
  k=len(profile);a=[xyz(x,v0,z) for x,z in profile];b=[xyz(x,v1,z) for x,z in profile]
  faces=[tuple(range(k)),tuple(reversed(range(k,2*k)))]
  for i in range(k):
   j=(i+1)%k;faces.append((j,i,i+k,j+k))
  self.mesh[name].indexed(a+b,faces)
 def step_flight(self,start,end,from_z,to_z,count):
  for i in range(count):
   a=start+(end-start)*i/count;b=start+(end-start)*(i+1)/count
   h=from_z+(to_z-from_z)*(i+1)/count
   self.box(-STAIR_W/2,STAIR_W/2,a,b,GRADE-.03,h,"bath_stair_stone")
  self.count["inferred_steps"]+=count
 def terrace(self):
  # The lead stairs run through a recessed approach, not into a monolithic
  # vertical wall. Solid side wings and rear assembly are separated.
  for side in (-1,1):
   lo,hi=(-WIDTH/2,-STAIR_W/2) if side<0 else (STAIR_W/2,WIDTH/2)
   self.box(lo,hi,FRONT,L2,GRADE-.2,TOP-.17,"bath_retaining_brick")
   self.box(lo,hi,FRONT,L2,TOP-.17,TOP,"bath_platform_stone")
   # Low coping wrapping upper garden perimeter; opening at stair remains.
   self.box(lo,hi,FRONT,FRONT+.52,TOP,TOP+.62,"bath_stair_stone")
  self.box(-WIDTH/2,WIDTH/2,L2,REAR,GRADE-.2,TOP-.17,"bath_retaining_brick")
  self.box(-WIDTH/2,WIDTH/2,L2,REAR,TOP-.17,TOP,"bath_platform_stone")
  self.step_flight(0.,L0,GRADE,GRADE+8.15,48)
  self.box(-STAIR_W/2,STAIR_W/2,L0,L1,GRADE-.03,GRADE+8.15,"bath_stair_stone")
  self.step_flight(L1,L2,GRADE+8.15,TOP,58)
  # Plain solid stair cheek walls, height follows actual step grade.
  for sign in (-1,1):
   a,b=(sign*STAIR_W/2,sign*(STAIR_W/2+.65))
   if a>b:a,b=b,a
   for v0,v1,z0,z1 in [(0,L0,GRADE,GRADE+8.15),(L1,L2,GRADE+8.15,TOP)]:
    n=18
    for k in range(n):
     lo=v0+(v1-v0)*k/n;hi=v0+(v1-v0)*(k+1)/n
     z=z0+(z1-z0)*(k+1)/n+.65
     self.box(a,b,lo,hi,GRADE-.06,z,"bath_stair_stone")
  self.count["source_anchored_stair_flights"]=2
  self.count["inferred_terrace_foundation_volumes"]=3
 def arch(self,u,half,v0,v1,z0,spring,wall_top,extra=.42):
  # Real wall above round opening; physical voussoirs and piers. The exact
  # count, heights, ornament and facade arrangement are inferred.
  ri=half;ro=half+extra
  self.box(u-ro-extra,u-ri,v0,v1,z0,z0+spring,"bath_plaster_stone")
  self.box(u+ri,u+ro+extra,v0,v1,z0,z0+spring,"bath_plaster_stone")
  for i in range(14):
   t0=i*math.pi/14+.001;t1=(i+1)*math.pi/14-.001
   a=(u+ri*math.cos(t1),z0+spring+ri*math.sin(t1))
   b=(u+ri*math.cos(t0),z0+spring+ri*math.sin(t0))
   c=(u+ro*math.cos(t0),z0+spring+ro*math.sin(t0))
   d=(u+ro*math.cos(t1),z0+spring+ro*math.sin(t1))
   self.extrude([a,b,c,d],v0-.045,v1,"bath_stair_stone")
   self.extrude([d,c,(c[0],wall_top),(d[0],wall_top)],v0,v1,"bath_plaster_stone")
  self.box(u-ro-extra,u-ro,v0,v1,z0+spring,wall_top,"bath_plaster_stone")
  self.box(u+ro,u+ro+extra,v0,v1,z0+spring,wall_top,"bath_plaster_stone")
  self.count["inferred_arch_openings"]+=1
 def portico(self):
  # Source supports a vaulted access portico, but its precise arcade
  # count and exterior decoration are unknown. The candidate uses side
  # arcades only, keeping stair and sightline open.
  z=TOP;v=FRONT+.8
  for side in (-1,1):
   for i in range(7):
    u=side*(STAIR_W/2+3.8+i*6.8)
    self.arch(u,2.36,v,v+1.0,z,3.1,z+6.0,.47)
   a,b=(-56.,-8.2) if side<0 else (8.2,56.)
   self.box(a,b,v,v+5.6,z+5.88,z+6.48,"bath_platform_stone")
   self.box(a,b,v,v+5.6,z+6.48,z+6.74,"bath_roof_tile")
   # Side/rear piers support a real open arcade roof, not floating planes.
   for k in range(8):
    u=a+(b-a)*k/7
    self.box(u-.42,u+.42,v+5.0,v+5.6,z,z+5.88,"bath_plaster_stone")
   self.count["inferred_portico_wings"]+=1
 def lower_vaulted_frontage(self):
  # The partly surviving approach was faced by a vaulted portico per
  # Stanford and antiquarian evidence. The exact construction phase,
  # arcade count, grade and composition are unresolved. These are
  # human-scale massing hypotheses flanking the central ascent.
  for side in (-1,1):
   for k in range(6):
    u=side*(10.9+k*4.8)
    v=4.4
    self.arch(u,1.68,v,v+1.22,GRADE,2.50,GRADE+5.15,.37)
    # A physical, vaulted corridor. Curved intrados and outer shell,
    # supported by the arch's actual piers and a buried back retaining wall.
    for i in range(12):
     t0=i*math.pi/12;t1=(i+1)*math.pi/12
     ri=1.68;ro=ri+.26;zc=GRADE+2.50
     self.extrude([(u+ri*math.cos(t1),zc+ri*math.sin(t1)),
                   (u+ri*math.cos(t0),zc+ri*math.sin(t0)),
                   (u+ro*math.cos(t0),zc+ro*math.sin(t0)),
                   (u+ro*math.cos(t1),zc+ro*math.sin(t1))],
                  v+1.19,v+5.85,"bath_retaining_brick")
    self.box(u-2.31,u-1.68,v+1.19,v+5.85,GRADE,GRADE+2.5,"bath_retaining_brick")
    self.box(u+1.68,u+2.31,v+1.19,v+5.85,GRADE,GRADE+2.5,"bath_retaining_brick")
    self.box(u-2.31,u+2.31,v+5.55,v+5.85,GRADE,GRADE+5.15,"bath_retaining_brick")
   a,b=(-37.2,-8.4) if side<0 else (8.4,37.2)
   self.box(a,b,4.34,10.27,GRADE+5.03,GRADE+5.39,"bath_platform_stone")
   self.box(a,b,4.26,4.70,GRADE+5.39,GRADE+5.67,"bath_stair_stone")
   # Intermediate retaining shelf physically interrupts blank terrain; its
   # exact height and face treatment are hypothetical, anchored to the
   # approach zone rather than a free-floating wall.
   self.box(a,b,15.2,16.0,GRADE,GRADE+9.15,"bath_retaining_brick")
   self.box(a-.09,b+.09,15.05,16.17,GRADE+9.15,GRADE+9.38,"bath_stair_stone")
  self.count["inferred_lower_vaulted_corridors"]=12
  self.count["inferred_intermediate_retaining_shelves"]=2
 def gabled_roof(self,u0,u1,v0,v1,z0,rise):
  mid=(u0+u1)/2
  self.extrude([(u0-.28,z0),(u1+.28,z0),(mid,z0+rise)],v0-.25,v1+.25,"bath_roof_tile")
 def hall(self):
  # Rear half occupied by broadly symmetric bath volume. Only its
  # location and general late-Flavian massing are supported; no invented
  # exact interior or private bath layout.
  z=TOP
  vf=83.;vb=125.
  # Central hall facade with actual arches on a thick wall.
  for u in (-12.,0.,12.):
   self.arch(u,3.6,vf,vf+1.5,z,5.1,z+10.4,.67)
  for u in (-17.8,-6.,6.,17.8):
   self.box(u-1.08,u+1.08,vf,vf+1.5,z,z+10.4,"bath_plaster_stone")
  self.box(-19.7,-18.5,vf,vb,z,z+10.4,"bath_plaster_stone")
  self.box(18.5,19.7,vf,vb,z,z+10.4,"bath_plaster_stone")
  self.box(-19.7,19.7,vb-1.2,vb,z,z+10.4,"bath_plaster_stone")
  # Broad barrel-vault contour. A closed extruded crown, exact rise inferred.
  pts=[(-20.,z+10.15),(20.,z+10.15)]
  pts.extend((20.*math.cos(i*math.pi/24),z+10.15+8.*math.sin(i*math.pi/24)) for i in range(1,24))
  self.extrude(pts,vf-.35,vb+.35,"bath_roof_tile")
  # Side volumes and low pedimented roofs. Simple raised stone bands keep
  # source-informed massing tangible without inventing relief subjects.
  for side in (-1,1):
   u0,u1=(-48.,-19.7) if side<0 else (19.7,48.)
   self.box(u0,u1,vf+2.,vb,z,z+7.9,"bath_plaster_stone")
   for w in [0.20,0.45,0.65]:
    self.box(u0-.07,u1+.07,vf+1.86,vf+2.01,z+7.0+w,z+7.10+w,"bath_stair_stone")
   self.gabled_roof(u0,u1,vf+2.,vb,z+7.75,3.5)
  self.count["inferred_rear_bath_volumes"]=3
 def terrain(self):
  # Inferred bounded slope tied only to the reported 18 m rise, not a DEM
  # or reconstructed ancient grade. It joins flat CP3 earth at the margins
  # and leaves the stair axis unobstructed.
  grid=2 if self.refined else 4
  us=list(range(-92,93,grid));vs=list(range(-20,153,grid))
  guide=sorted(uv(*map_local(p)) for p in SLOPE_HACHURE_PICKS)
  def slope_start(u):
   if u<=guide[0][0]:return guide[0][1]
   if u>=guide[-1][0]:return guide[-1][1]
   for a,b in zip(guide,guide[1:]):
    if a[0]<=u<=b[0]:
     t=(u-a[0])/(b[0]-a[0]);return a[1]*(1-t)+b[1]*t
  vertices=[]
  for v in vs:
   for u in us:
    start=slope_start(u) if self.refined else -16.
    t=max(0.,min(1.,(v-start)/(FRONT-start)))
    smooth=t*t*(3.-2.*t)
    lateral=max(0.,min(1.,(88.-abs(u))/24.))
    rear=max(0.,min(1.,(150.-v)/20.))
    # Carve the interpreted flat access band to the stair foot. Terrain
    # is physically below path paving, avoiding raised intersections.
    xy=xyz(u,v,0.)[:2];ab=sub(ORIGIN,GATE);pv=sub(xy,GATE)
    tline=max(0.,min(1.,dot(pv,ab)/dot(ab,ab)))
    approach_dist=norm(sub(pv,mul(ab,tline)))
    on_terrace=math.hypot(xy[0]/(g.A+17.6),xy[1]/(g.B+17.6))<1.04
    front_flat=self.refined and ((abs(u)<20.7 and -6.5<v<4.4) or (8.0<abs(u)<38.0 and 3.7<v<10.4))
    if front_flat or on_terrace or (abs(u)<=8.5 and v<L2) or (v<1. and approach_dist<6.5):height=GRADE-.065
    else:
     gate=max(0.,min(1.,(abs(u)-8.5)/5.)) if v<L2 else 1.
     # The refined version preserves the 18m terrace but keeps significant
     # lower structural retaining faces exposed. The hachure-derived
     # transition is asymmetric; max grade below the portico is a chosen
     # hypothesis, not a reconstruction of the original hill.
     maximum=RISE-.36
     if self.refined and v<FRONT+2:
      maximum=10.65
      if abs(u)<37.2 and v<10.3:maximum=min(maximum,4.1)
     height=GRADE-.045+maximum*smooth*lateral*rear*gate
    # Original mild local undulation, never above platform.
    j=0. if front_flat or on_terrace or (v<1. and approach_dist<6.5) or (abs(u)<=8.5 and v<L2) else .12*math.sin(u*.29)*math.sin(v*.21)*smooth*lateral*rear
    if self.refined and not (front_flat or on_terrace or (v<1. and approach_dist<6.5) or (abs(u)<=8.5 and v<L2)):
     # Low-frequency and metre-scale physical surface irregularity, not
     # a generic flat grass carpet. Fade into historic-context boundary.
     j+=smooth*lateral*rear*(.24*math.sin(u*.41+v*.21)+.15*math.sin(u*.83-v*.59))
    vertices.append(xyz(u,v,min(TOP-.20,height+j)))
  faces=[]
  for a in range(len(vs)-1):
   for b in range(len(us)-1):
    k=a*len(us)+b;w=len(us)
    faces.append((k,k+1,k+w+1,k+w))
  self.mesh["bath_hillside_earth_refined" if self.refined else "bath_hillside_earth"].indexed(vertices,faces)
  self.count["inferred_hillside_quads"]=len(faces)
  self.terrain_grid=(us,vs,vertices)
 def terrain_height(self,u,v):
  us,vs,verts=self.terrain_grid;du=us[1]-us[0];dv=vs[1]-vs[0]
  x=(u-us[0])/du;y=(v-vs[0])/dv
  i=max(0,min(len(us)-2,int(x)));j=max(0,min(len(vs)-2,int(y)))
  fx=max(0.,min(1.,x-i));fy=max(0.,min(1.,y-j));k=j*len(us)+i;w=len(us)
  return (1-fy)*((1-fx)*verts[k][2]+fx*verts[k+1][2])+fy*((1-fx)*verts[k+w][2]+fx*verts[k+w+1][2])
 def slope_details(self):
  rng=random.Random(9616)
  # Sparse illustrative geological texture/planting outside the interpreted
  # access and portico. No claim of site-specific rock exposures or flora.
  for k in range(56):
   side=-1 if k%2 else 1
   u=side*rng.uniform(41.,74.);v=rng.uniform(-4.,FRONT-1.)
   z=self.terrain_height(u,v)
   if z<GRADE+.45:continue
   center=xyz(u,v,z-.12);rx=rng.uniform(.24,.84);ry=rx*rng.uniform(.72,1.45);rz=rx*rng.uniform(.34,.66)
   verts=[g.add(center,(0.,0.,-rz*.55))];rings=[]
   phase=rng.random()*g.TAU
   for i in range(1,5):
    t=i*math.pi/5;ring=[]
    for j in range(9):
     a=j*g.TAU/9+phase;f=rng.uniform(.83,1.16)
     q=(rx*math.sin(t)*math.cos(a)*f,ry*math.sin(t)*math.sin(a)*f,-rz*.60*math.cos(t))
     ring.append(len(verts));verts.append(g.add(center,q))
    rings.append(ring)
   top=len(verts);verts.append(g.add(center,(0.1*rx,-.12*ry,rz*.78)))
   faces=[]
   for j in range(9):faces.append((0,rings[0][(j+1)%9],rings[0][j]))
   for a,b in zip(rings,rings[1:]):
    for j in range(9):faces.append((a[j],a[(j+1)%9],b[(j+1)%9],b[j]))
   for j in range(9):faces.append((rings[-1][j],rings[-1][(j+1)%9],top))
   self.mesh["bath_tufa_analog"].indexed(verts,faces);self.count["inferred_slope_rocks"]+=1
  for k in range(28):
   u=(-1 if k%2 else 1)*rng.uniform(41,72);v=rng.uniform(-2.,FRONT-1.)
   z=self.terrain_height(u,v)
   if z<GRADE+.4:continue
   center=xyz(u,v,z+.35)
   for j in range(100):
    q=(center[0]+rng.gauss(0,.31),center[1]+rng.gauss(0,.28),max(z+.06,center[2]+rng.gauss(0,.24)))
    a=rng.random()*g.TAU;l=rng.uniform(.06,.14)
    axis=g.unit((math.cos(a),math.sin(a),rng.uniform(.15,1.0)));side=g.unit(g.cross(axis,(0,0,1)))
    self.mesh["bath_slope_leaf"].indexed([g.add(q,g.mul(axis,-l)),g.add(q,g.mul(side,l*.29)),
      g.add(q,g.mul(axis,l)),g.add(q,g.mul(side,-l*.29))],[(0,1,2,3)])
   self.count["inferred_slope_shrubs"]+=1
 def road(self):
  # The source records approach from the amphitheatre; the exact stones,
  # width and grade are reconstructed, not antiquity mapping.
  direction=unit(sub(ORIGIN,GATE));side=(-direction[1],direction[0])
  length=norm(sub(ORIGIN,GATE));step=.65
  def position(s,v,z):
   q=add(GATE,add(mul(direction,s),mul(side,v)))
   return (q[0],q[1],z)
  for col in range(math.ceil(length/step)):
   a=col*step;b=min(length,a+step)
   if b-a<.1:continue
   for j in range(14):
    lo=-4.5+j*.64+(0.04 if col%2 else -.04)
    hi=lo+.625
    q=[position(a+.012,lo,GRADE+.04),position(b-.012,lo,GRADE+.04),
       position(b-.012,hi,GRADE+.04),position(a+.012,hi,GRADE+.04)]
    if any(math.hypot(x/(g.A+17.4),y/(g.B+17.4))<1 for x,y,_ in q):continue
    if any(uv(x,y)[1]>.04 for x,y,_ in q):continue
    height=GRADE+.056+self.rng.uniform(0,.012)
    center=npmean(q)
    top=[(center[0]+.94*(x-center[0]),center[1]+.94*(y-center[1]),height) for x,y,_ in q]
    shoulder=[(x,y,height-.014) for x,y,_ in q]
    lower=[(x,y,GRADE-.01) for x,y,_ in q]
    faces=[(0,1,2,3),(11,10,9,8)]
    for off in (0,4):
     for i in range(4):
      j2=(i+1)%4;faces.append((off+j2,off+i,off+i+4,off+j2+4))
    self.mesh["bath_approach_paving_"+str(self.rng.randrange(5))].indexed(top+shoulder+lower,faces)
    self.count["inferred_approach_pavers"]+=1
 def forecourt(self):
  rng=random.Random(96081)
  ab=sub(ORIGIN,GATE);den=dot(ab,ab)
  # Staggered, irregular stone cells, physically bevelled edges and
  # bounded widths. This is an interpreted approach surface, not exact
  # copied modern or later paving.
  for row,j in enumerate(range(-10,7)):
   v0=j*.60;v1=v0+.60
   cuts=[-20.0]
   while cuts[-1]<19.5:
    k=cuts[-1]+rng.uniform(.54,.71)
    if len(cuts)==1 and row%2:k=cuts[-1]+.32
    cuts.append(min(20.,k))
   for a,b in zip(cuts,cuts[1:]):
    if b-a<.25:continue
    u0=a+.014;u1=b-.014;lo=v0+.013;hi=v1-.013
    p=xyz((u0+u1)/2,(lo+hi)/2,0.)[:2]
    t=max(0.,min(1.,dot(sub(p,GATE),ab)/den));dist=norm(sub(sub(p,GATE),mul(ab,t)))
    if dist<4.95 or (abs(u0)<7.2 and v0>=-.4):continue
    if abs(u0)>20 or v0>3.8 or v0<-5.9:continue
    if math.hypot(p[0]/(g.A+17.6),p[1]/(g.B+17.6))<1.04:continue
    c=.035+rng.uniform(0,.021)
    ring=[(u0+c,lo),(u1-c,lo),(u1,lo+c),(u1,hi-c),
          (u1-c,hi),(u0+c,hi),(u0,hi-c),(u0,lo+c)]
    mid=npmean(ring);z=GRADE+.056+rng.uniform(-.005,.009)
    top=[add(mid,mul(sub(q,mid),.95)) for q in ring]
    points=[xyz(*q,z) for q in top]+[xyz(*q,z-.011) for q in ring]+[xyz(*q,GRADE-.013) for q in ring]
    n=len(ring);faces=[tuple(range(n)),tuple(reversed(range(2*n,3*n)))]
    for off in (0,n):
     for i in range(n):
      j2=(i+1)%n;faces.append((off+j2,off+i,off+i+n,off+j2+n))
    self.mesh["bath_approach_paving_"+str(rng.randrange(5))].indexed(points,faces)
    self.count["inferred_forecourt_stones"]+=1
 def tree(self,u,v,height):
  # Generic broadleaf trees are candidate garden plantings, not evidence
  # of a particular species or surviving tree location.
  p=xyz(u,v,TOP)
  rng=self.rng
  def branch(a,b,r0,r1):
   delta=g.sub(b,a);axis=g.unit(delta)
   side=g.unit(g.cross(axis,(0,1,0))) if abs(axis[1])<.92 else g.unit(g.cross(axis,(1,0,0)))
   side2=g.unit(g.cross(axis,side))
   points=[]
   for q,r in ((a,r0),(b,r1)):
    points.extend(g.add(q,g.add(g.mul(side,r*math.cos(i*g.TAU/9)),g.mul(side2,r*math.sin(i*g.TAU/9)))) for i in range(9))
   faces=[tuple(reversed(range(9))),tuple(range(9,18))]
   faces.extend((i,(i+1)%9,9+(i+1)%9,9+i) for i in range(9))
   self.mesh["bath_tree_bark"].indexed(points,faces)
  root=p;mid=(p[0]+rng.uniform(-.28,.28),p[1]+rng.uniform(-.28,.28),p[2]+height*.52)
  tip=(mid[0]+rng.uniform(-.2,.2),mid[1]+rng.uniform(-.2,.2),p[2]+height*.92)
  branch(root,mid,.19,.12);branch(mid,tip,.12,.045)
  for b in range(8):
   t=b*g.TAU/8+rng.uniform(-.35,.35);r=rng.uniform(.75,1.45)
   end=(mid[0]+r*math.cos(t),mid[1]+r*math.sin(t),p[2]+height*rng.uniform(.67,.93))
   branch(mid,end,.055,.016)
   for k in range(220):
    # Leaf blades have actual independent 3D orientations and pointed
    # card shape; not view-dependent billboards.
    a=rng.randrange(3);q=(end[0]+rng.gauss(0,.62),end[1]+rng.gauss(0,.62),end[2]+rng.gauss(0,.49))
    ang=rng.random()*g.TAU;axis=g.unit((math.cos(ang),math.sin(ang),rng.uniform(-.85,.85)))
    side=g.unit(g.cross(axis,(0,0,1)))
    l=rng.uniform(.10,.21);w=l*.43
    pts=[g.add(q,g.mul(axis,-l)),g.add(q,g.mul(side,w)),g.add(q,g.mul(axis,l)),g.add(q,g.mul(side,-w))]
    self.mesh["bath_leaf_"+str(a)].indexed(pts,[(0,1,2,3)])
  self.count["inferred_garden_trees"]+=1
 def garden(self):
  # Probable open garden terrace, generic bounded layout. Exact plantings
  # and seating are not represented as archaeological facts.
  for side in (-1,1):
   a,b=(-47.,-9.) if side<0 else (9.,47.)
   self.box(a,b,53.,77.,TOP-.015,TOP+.10,"bath_garden_soil")
   for v in (53.,76.5):self.box(a-.15,b+.15,v,v+.48,TOP+.10,TOP+.47,"bath_stair_stone")
   for i in range(4):
    u=a+6.+i*(b-a-12)/3
    self.tree(u,62.+(i%2)*5.,4.8+self.rng.uniform(-.4,.9))
  self.count["inferred_garden_beds"]=2
 def build(self):
  self.terrace();self.terrain();self.portico();self.hall();self.road();self.garden()
  if self.refined:self.lower_vaulted_frontage();self.forecourt();self.slope_details()
  return self

def npmean(points):return tuple(sum(p[i] for p in points)/len(points) for i in range(len(points[0])))
def route_samples():
 # Existing terrace to stair base, lower and upper flight centers,
 # stepping probes at actual tread midpoints with nominal eye height.
 p=[]
 for a,b in ((TERRACE,GATE),(GATE,ORIGIN)):
  n=max(2,math.ceil(norm(sub(b,a))/.25))
  for i in range(n):
   q=add(a,mul(sub(b,a),i/n));p.append((*q,GRADE+.065,1.65))
 def flight(a,b,z0,z1,n):
  for i in range(n):
   v=a+(b-a)*(i+.5)/n;z=z0+(z1-z0)*(i+1)/n
   p.append((*xyz(0,v,z),1.65))
 flight(0,L0,GRADE,GRADE+8.15,48)
 for i in range(12):
  p.append((*xyz(0,L0+(L1-L0)*(i+.5)/12,GRADE+8.15),1.65))
 flight(L1,L2,GRADE+8.15,TOP,58)
 p.append((*xyz(0,L2+2,TOP),1.65))
 return p

def audit(build):
 counts=dict(build.count);assert counts["inferred_steps"]==106
 assert counts["inferred_portico_wings"]==2 and counts["inferred_garden_trees"]==8
 assert counts["inferred_approach_pavers"]>450
 for b in build.mesh.values():
  assert all(math.isfinite(x) for p in b.v for x in p)
  assert all(len(set(f))==len(f) and min(f)>=0 and max(f)<len(b.v) for f in b.f)
 # Actual terrace/stair metric and layout checks; route rays pending.
 assert abs(norm(sub(LAND["terrace_front_left"],LAND["terrace_front_right"]))-120)<4.
 assert abs(norm(sub(LAND["stair_top"],LAND["stair_base"]))-L2)<2.
 assert abs(RISE-(TOP-GRADE))<1e-10
 return {"selected":False,"refined_terrain_portico_trial":build.refined,"source_context":"Flavian Baths of Titus exterior approach, approximate ca.95–96 CE",
         "cartographic_anchors_local_m":LAND,"stair_base_m":GRADE,"terrace_top_m":TOP,"stair_run_m":L2,
         "nominal_literature_terrace_m":[WIDTH,105.],"stair_rise_m":RISE,
         "actual_phase_plan_measured":False,"ancient_grade_measured":False,
         "counts":counts,"route_probe_specs":route_samples(),
         "mesh_by_material":{k:b.stats() for k,b in build.mesh.items()},
         "vertices":sum(len(b.v) for b in build.mesh.values()),
         "triangles":sum(b.stats()["triangles"] for b in build.mesh.values())}
def cameras():
 # Both views same virtual 1.65 m above the interpreted flat ground.
 # The near view faces the stair; context view reveals the north/east
 # facade and terrace massing. Exact ancient grades are unknown.
 return [{"name":"baths-approach-context","position":[130.,83.,GRADE+.065+1.65],
          "look_at":[40.,115.,23.],"fov":87},
         {"name":"baths-stair-foot","position":list(xyz(3.,-4.,GRADE+.065+1.65)),
          "look_at":list(xyz(0.,33.,12.0)),"fov":72},
         {"name":"baths-terrace-walk","position":list(xyz(0.,52.,TOP+1.65)),
          "look_at":list(xyz(0.,93.,TOP+7.5)),"fov":78}]

if __name__=="__main__":
 import argparse
 p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--refined",action="store_true");a=p.parse_args()
 b=Build(refined=a.refined).build();r=audit(b);r["camera_views"]=cameras();a.out.write_text(json.dumps(r,indent=2)+"\n")
 print(json.dumps({k:v for k,v in r.items() if k not in ("route_probe_specs","mesh_by_material")},indent=2))
