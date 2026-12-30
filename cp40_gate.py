"""Independent late-Flavian Dolabella gateway / Neronian aqueduct hypothesis.
Local metres; no geodetic placement, no connection to earlier scene.
Archaeological W 4m H 6.56m interpreted as original clear opening; all other
dimensions except generic aqueduct survey module and tufa course are inferred.
"""
from collections import defaultdict,Counter
from geometry import Batch
from math import pi,cos,sin,sqrt
import random,json

W=4.0; CROWN=6.56; R=W/2; SPRING=CROWN-R
STONE_DEPTH=2.4; PIER_OUT=3.45; ATTIC_TOP=8.02
AQ_W=7.75; AQ_R=AQ_W/2; AQ_SPRING=9.50; AQ_CROWN=AQ_SPRING+AQ_R
AQ_PIER_W=2.30; AQ_DEPTH=2.10; AQ_TOP=15.65

CAMERAS={
 'dol40-east':dict(position=(1.45,-14.5,1.65),target=(0,0,5.95),fov=82),
 'dol40-translated':dict(position=(-.55,-14.5,1.65),target=(0,0,5.95),fov=82),
 'dol40-through':dict(position=(0,-.75,1.65),target=(0,6,1.95),fov=72),
}

class Builder:
 def __init__(self,detail=True):
  self.b=defaultdict(Batch);self.count=Counter();self.rng=random.Random(4010);self.detail=detail
 def ext(self,p,y0,y1,m):
  assert y1>y0 and len(p)>=3
  n=len(p);v=[(x,y,z) for y in (y0,y1) for x,z in p]
  self.b[m].indexed(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
 def box(self,x0,x1,y0,y1,z0,z1,m):
  if x1>x0+1e-6 and y1>y0+1e-6 and z1>z0+1e-6:self.ext([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m)
 def ring(self,c,r,s,t,y0,y1,m,n=64,gap=0):
  for i in range(n):
   a=pi*i/n+gap;b=pi*(i+1)/n-gap
   p=[(c+rr*cos(v),s+rr*sin(v)) for rr,v in ((r,a),(r+t,a),(r+t,b),(r,b))]
   self.ext(p,y0,y1,m if isinstance(m,str) else m(i))
 def spandrel(self,c,r,s,top,y0,y1,m,n=64):
  assert top>=s+r
  for i in range(n):
   a=c-r+2*r*i/n;b=c-r+2*r*(i+1)/n
   h=lambda x:s+sqrt(max(0,r*r-(x-c)**2))
   self.ext([(a,h(a)),(b,h(b)),(b,top),(a,top)],y0,y1,m)
 def face_blocks(self,a,b,z0,z1,yfront,yback,mat,course=.53,width=.72):
  for side in (-1,1):
   yy=(yfront-.024,yfront+.015) if side<0 else (yback-.015,yback+.024)
   z=z0;j=0
   while z<z1-1e-6:
    h=min(course*(.97+.06*self.rng.random()),z1-z)
    x=a
    while x<b-.001:
     w=min(width*(.74+.52*self.rng.random()),b-x)
     if w<.15:w=b-x
     self.box(x+.004,x+w-.004,*yy,z+.004,z+h-.004,mat+str((j+self.rng.randrange(7))%7))
     self.count[mat+'blocks']+=1;x+=w
    z+=h;j+=1
 def gate(self):
  d=STONE_DEPTH/2
  # Mortar-backed load-bearing travertine, genuine opening through whole depth.
  for a,b in ((-PIER_OUT,-R),(R,PIER_OUT)):
   self.box(a,b,-d,d,-.05,ATTIC_TOP,'trav_3')
   if self.detail:self.face_blocks(a,b,0,SPRING-.16,-d,d,'trav_')
  self.spandrel(0,R,SPRING,ATTIC_TOP,-d,d,'trav_3')
  if self.detail:
   # Radial wedge joints on both faces; continuous core supports contact.
   for y0,y1 in ((-d-.026,-d+.012),(d-.012,d+.026)):
    self.ring(0,R,SPRING,.68,y0,y1,lambda i:'trav_'+str(i%7),17,.0028)
   self.count['visible_stone_voussoirs']=34
   # Rectangular upper stone facing; no claim of exact joint course plan.
   self.face_blocks(-PIER_OUT,PIER_OUT,SPRING+R+.68,ATTIC_TOP-.20,-d,d,'trav_',course=.56,width=1.0)
  # Two simple cornice / impost profiles, not ornate triumphal carvings.
  # Lateral impost ends leave 4m opening clear, no fake trim through portal.
  for a,b in ((-PIER_OUT-.08,-R),(R,PIER_OUT+.08)):
   self.box(a,b,-d-.10,d+.10,SPRING-.17,SPRING-.055,'trav_4')
   self.box(a,b,-d-.13,d+.13,SPRING-.055,SPRING,'trav_5')
  self.box(-PIER_OUT-.08,PIER_OUT+.08,-d-.08,d+.08,ATTIC_TOP-.20,ATTIC_TOP-.10,'trav_4')
  self.box(-PIER_OUT-.14,PIER_OUT+.14,-d-.14,d+.14,ATTIC_TOP-.10,ATTIC_TOP,'trav_5')
  # Short clearly bounded surviving Servian-wall tufa-lacing hypothesis.
  # Observed tufa blocks .55m height; extent/sequence inferred.
  for j in range(5):
   x=PIER_OUT-.04
   for width in (1.0,1.0,.83):
    self.box(x+.006,x+width-.006,-1.03,1.03,j*.55+.004,(j+1)*.55-.004,'tufa_'+str((j+int(x))%4));x+=width
  self.count['tufa_blocks']=15
 def aqueduct(self):
  # Central enclosing arcade only, distinct from exposed modern appearance.
  # The historical rebuild above its gate is unresolved; generic measured
  # Neronian span/pier module supplies bounded hypothesis, not surveyed here.
  d=AQ_DEPTH/2
  for side in (-1,1):
   a,b=(AQ_R,AQ_R+AQ_PIER_W) if side>0 else (-AQ_R-AQ_PIER_W,-AQ_R)
   self.box(a,b,-d,d,-.10,AQ_TOP,'brick_core')
   # Shoulder fills lower gap between travertine and enclosing pier.
   aa,bb=(PIER_OUT,AQ_R) if side>0 else (-AQ_R,-PIER_OUT)
   self.box(aa,bb,-d,d,-.10,ATTIC_TOP-.06,'brick_core')
   if self.detail:
    self.face_blocks(a,b,.05,AQ_SPRING,-d,d,'brick_',course=.073,width=.29)
   # Simple brick stringcourse, above stone gate.
   self.box(a-.045,b+.045,-d-.035,d+.035,AQ_SPRING-.12,AQ_SPRING,'brick_2')
  self.spandrel(0,AQ_R,AQ_SPRING,AQ_TOP,-d,d,'brick_core')
  if self.detail:
   for y0,y1 in ((-d-.022,-d+.01),(d-.01,d+.022)):
    self.ring(0,AQ_R,AQ_SPRING,.54,y0,y1,lambda i:'brick_'+str(i%7),131,.0008)
   self.count['visible_brick_voussoirs']=262
   # Naturally staggered small bricks, bounded top spandrel only.
   self.face_blocks(-AQ_R,AQ_R,AQ_CROWN+.54,AQ_TOP-.14,-d,d,'brick_',course=.073,width=.29)
  self.box(-AQ_R-AQ_PIER_W-.06,AQ_R+AQ_PIER_W+.06,-d-.055,d+.055,AQ_TOP-.14,AQ_TOP,'brick_3')
  # Adjacent continuation one source-analogue bay on north side only;
  # no assertion of exact connection angle, length or surviving extent.
  center=AQ_W+AQ_PIER_W
  right=center+AQ_R
  self.box(right,right+AQ_PIER_W,-d,d,-.10,AQ_TOP,'brick_core')
  self.spandrel(center,AQ_R,AQ_SPRING,AQ_TOP,-d,d,'brick_core')
  if self.detail:
   self.face_blocks(right,right+AQ_PIER_W,.05,AQ_SPRING,-d,d,'brick_',course=.073,width=.29)
   for y0,y1 in ((-d-.022,-d+.01),(d-.01,d+.022)):
    self.ring(center,AQ_R,AQ_SPRING,.54,y0,y1,lambda i:'brick_'+str(i%7),131,.0008)
   self.count['visible_brick_voussoirs']+=262
 def ground(self):
  # Local supported test pad only, analogous paved ancient axial road;
  # no excavated grade or original lithology claimed for this exact site.
  self.box(-18,21,-22,22,-.30,-.028,'earth')
  self.box(-2.30,2.30,-22,22,-.07,-.008,'road_bedding')
  # Irregular staggered physical surface polygons, subtle crown and gaps.
  # Shared row boundaries prevent inter-tile overlap; support mortar below.
  rows=[-22.]
  while rows[-1]<22:rows.append(min(22.,rows[-1]+self.rng.uniform(.43,.72)))
  def road_z(x):return .012-.012*(abs(x)/2.3)**2
  for j,(y0,y1) in enumerate(zip(rows,rows[1:])):
   x=-2.30
   while x<2.30-1e-6:
    x1=min(2.30,x+self.rng.uniform(.39,.69))
    if 2.30-x1<.17:x1=2.30
    aa=x+.006;bb=x1-.006;cc=y0+.006;dd=y1-.006
    # Tapered clipped corners give worn irregular rather than square paving.
    cut=min(.07,(bb-aa)*.16,(dd-cc)*.16)
    xy=[(aa+cut,cc),(bb-cut,cc),(bb,cc+cut),(bb,dd-cut),(bb-cut,dd),(aa+cut,dd),(aa,dd-cut),(aa,cc+cut)]
    off=self.rng.uniform(-.006,.006)
    v=[(u,v,-.058) for u,v in xy]+[(u,v,road_z(u)+off) for u,v in xy]
    self.b['road_'+str(self.rng.randrange(4))].indexed(v,[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)])
    self.count['physical_road_pavers']+=1;x=x1
  for a,b in ((-2.47,-2.3),(2.3,2.47)):
   self.box(a,b,-22,22,-.08,.035,'trav_2')
 def build(self):
  self.ground();self.gate();self.aqueduct()
  return self.b,dict(self.count)

def build(detail=True):
 b=Builder(detail);meshes,counts=b.build()
 return meshes,{'schema':1,'chronology_ce':[95,96],'isolated_local_scene':True,'connected_route_claim':False,
 'gate_source_span_m':W,'gate_source_height_m':CROWN,'opening_height_interpretation':True,'gate_depth_inferred_m':STONE_DEPTH,
 'aqueduct_generic_module_span_m':AQ_W,'aqueduct_generic_pier_m':[AQ_PIER_W,AQ_DEPTH],'aqueduct_top_height_inferred_m':AQ_TOP,
 'aqueduct_demolished_configuration_inferred':True,'tufa_course_source_m':.55,'detail':detail,'counts':counts,
 'mesh_by_material':{k:v.stats() for k,v in meshes.items()}}
