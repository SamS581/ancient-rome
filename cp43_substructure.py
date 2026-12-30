"""Source-bounded hypothetical lower chambers near Dolabella gateway.
Marliano 1544 p71 upper plan plus Ligorio f64r lower dimensions/entrances.
Approximate placement, profile and facing inferred; not proven location or use.
"""
from math import sqrt,ceil,floor,pi
import random
import cp40_gate as q
import cp42_context as base
from geometry import Batch
from collections import Counter
FT=.296
WIDTHS=tuple(FT*x for x in (8,16,14,13,12.5,9.5))
OUTER=6*FT
INNER=3*FT
LENGTH=100*FT
DEPTH=57*FT
ROOM_D=21*FT
# Source plan adjacency only, not a georeferenced plan. Place entirely
# south of the bounded virtual roadway and original aqueduct piers.
X1=-6.65
X0=X1-LENGTH
Y0=-.45
Y1=Y0+DEPTH
FLOOR=.08
TOP=3.65
DOOR_R=.59
DOOR_S=1.64
DOOR_C=DOOR_S+DOOR_R
VAULT_S=2.10
VAULT_C=3.30
def rooms():
 x=X0+OUTER
 out=[]
 for w in WIDTHS:
  out.append((x,x+w))
  x+=w+INNER
 assert abs(out[-1][1]+OUTER-X1)<1e-9
 return out
ROOMS=rooms()
YROOMS=((Y0+OUTER,Y0+OUTER+ROOM_D),(Y1-OUTER-ROOM_D,Y1-OUTER))
assert abs(YROOMS[1][0]-YROOMS[0][1]-INNER)<1e-9

class Lower(q.Builder):
 def __init__(self):
  super().__init__(True);self.rng=random.Random(4300)
 def box(self,x0,x1,y0,y1,z0,z1,m):
  super().box(x0,x1,y0,y1,z0,z1,'cp43_'+m)
 def ext(self,p,y0,y1,m):
  # q.Builder.box calls ext, already prefixed
  if not m.startswith('cp43_'):m='cp43_'+m
  super().ext(p,y0,y1,m)
 def vault(self,a,b,y0,y1):
  c=(a+b)/2;r=(b-a)/2
  for i in range(36):
   x0=a+(b-a)*i/36;x1=a+(b-a)*(i+1)/36
   h=lambda x:VAULT_S+(VAULT_C-VAULT_S)*sqrt(max(0,1-((x-c)/r)**2))
   self.ext([(x0,h(x0)),(x1,h(x1)),(x1,TOP),(x0,TOP)],y0,y1,'core')
 def exterior(self,y0,y1):
  # Outer wall actually cut around each inferred single lower doorway.
  l=X0
  doors=[]
  for a,b in ROOMS:
   c=(a+b)/2;doors.append(c)
   self.box(l,c-DOOR_R,y0,y1,-.31,TOP,'core')
   self.spandrel(c,DOOR_R,DOOR_S,TOP,y0,y1,'core',n=32)
   l=c+DOOR_R
  self.box(l,X1,y0,y1,-.31,TOP,'core')
  return doors
 def retic(self,side,door_centers):
  # Generic early Imperial tufa reticulatum: 65mm true square face
  # diagonally laid, not this lost wall's measured masonry. Color and joint
  # details are illustrative, contemporary damage deliberately excluded.
  # Front and east-facing side only, real stones over mortar core.
  side_len=.065;pitch=(side_len+.004)*sqrt(2);r=side_len/sqrt(2)
  lo,hi=(X0,X1) if side=='front' else (Y0,Y1)
  z=FLOOR+r;row=0
  while z+r<TOP-.13:
   t=lo+r+pitch/2*(row%2)
   while t+r<hi:
    if side=='front':
     inside=False
     for c in door_centers:
      dx=max(0,abs(t-c)-r)
      if dx<DOOR_R:
       arch=DOOR_S+sqrt(max(0,DOOR_R**2-dx**2))
       if z-r<arch+.035:inside=True;break
     if inside:t+=pitch;continue
     pts=[(t-r,z),(t,z-r),(t+r,z),(t,z+r)]
     self.ext(pts,Y0-.008,Y0+.004,'retic_'+str(self.rng.randrange(7)))
    else:
     # side-plane extruded diamond with same course scale.
     pp=[(t-r,z),(t,z-r),(t+r,z),(t,z+r)]
     v=[(x,y,zz) for x in (X1-.004,X1+.008) for y,zz in pp]
     self.b['cp43_retic_'+str(self.rng.randrange(7))].indexed(v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
    self.count['retic_stones']+=1;t+=pitch
   z+=pitch/2;row+=1
 def build_lower(self):
  # Continuous ground support under extension, never alter previous ground.
  self.box(X0-.4,-18,Y0-.5,Y1+.5,-.36,-.028,'earth')
  self.box(X0,X1,Y0,Y1,-.31,FLOOR,'floor')
  ds=self.exterior(Y0,Y0+OUTER)
  self.exterior(Y1-OUTER,Y1)
  self.box(X0,X0+OUTER,Y0+OUTER,Y1-OUTER,-.31,TOP,'core')
  self.box(X1-OUTER,X1,Y0+OUTER,Y1-OUTER,-.31,TOP,'core')
  self.box(X0+OUTER,X1-OUTER,YROOMS[0][1],YROOMS[1][0],-.31,TOP,'core')
  for (a,b),(na,nb) in zip(ROOMS,ROOMS[1:]):
   self.box(b,na,Y0+OUTER,Y1-OUTER,-.31,TOP,'core')
  for a,b in ROOMS:
   for y0,y1 in YROOMS:self.vault(a,b,y0,y1)
  # Thin generic stone impost/door surround is inferred, not drawn.
  for c in ds:
   for l,r in ((c-DOOR_R-.14,c-DOOR_R),(c+DOOR_R,c+DOOR_R+.14)):
    self.box(l,r,Y0-.016,Y0+.018,FLOOR,DOOR_S,'quoin')
   self.ring(c,DOOR_R,DOOR_S,.14,Y0-.016,Y0+.018,'quoin',n=13,gap=.0025)
  self.retic('front',ds);self.retic('east',ds)
  # Source lower-story upper interface only; plain modeled boundary,
  # not an ancient visible roof or reconstructed upper level.
  self.box(X0,X1,Y0,Y1,TOP-.10,TOP,'core')
  self.count['lower_rooms']=12
  return self.b,dict(self.count)

def build():
 meshes,audit=base.build()
 old={k:base.exact_mesh_sha(v) for k,v in meshes.items()}
 extra,counts=Lower().build_lower()
 assert not(set(extra)&set(meshes));meshes.update(extra)
 assert all(base.exact_mesh_sha(meshes[k])==v for k,v in old.items())
 audit['cp43']={'source_original_upper_plan_ft':[100,57],'outer_wall_ft':6,
  'internal_wall_ft':3,'clear_room_length_ft':21,'clear_room_widths_ft':[8,16,14,13,12.5,9.5],
  'roman_foot_assumption_m':FT,'placement_bounds_m':[X0,X1,Y0,Y1],
  'inferred_lower_profile_m':[FLOOR,TOP,DOOR_R,DOOR_S,VAULT_S,VAULT_C],
  'counts':counts,'lower_door_placement_inferred':True,'source_location_uncertain':True,
  'upper_unmodeled':True,'hydraulic_use_claim':False,'connected_route_claim':False,
  'exact_previous_mesh_sha256':old}
 return meshes,audit

def probes():
 # Independently predicted opening identities and actual modeled room supports.
 for i,(a,b) in enumerate(ROOMS):
  c=(a+b)/2
  for j,(y0,y1) in enumerate(YROOMS):
   d=1 if j==0 else -1
   entry=Y0 if j==0 else Y1
   mid=(y0+y1)/2
   for h in (.6,1.65):
    yield ('door_clear',(c,entry-.25*d,h),(0,d,0),OUTER+.65,None,None)
   yield ('room_floor',(c,mid,1.5),(0,0,-1),2.0,'cp43_floor',FLOOR)
   yield ('vault_crown',(c,mid,2.4),(0,0,1),1.4,'cp43_core',VAULT_C)
   outside=(X0-.2 if i==0 else a-.20)
   yield ('room_partition',(c,mid,1.3),(-1,0,0),c-outside+.21,'cp43_core',a)
 for y in (Y0+.5,(Y0+Y1)/2,Y1-.5):
  yield ('side_wall',(X1+.25,y,.20),(-1,0,0),.75,'cp43_',X1)
 for x in (X0-.2,X0+1,X0+6,-18.3):
  yield ('foundation_support',(x,Y0-.2,1.0),(0,0,-1),2.,'cp43_earth',-.028)
