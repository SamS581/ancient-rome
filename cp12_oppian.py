"""Optional source-constrained Oppian terrace beyond verified Gatti foreground.
No rejected CP6/Ludus code is imported. Surface layout and decoration inferred."""
from pathlib import Path
from collections import defaultdict
import math, random,json
import geometry as g
A=json.loads((Path(__file__).resolve().parent/'proof/cp12-candidate/oppian-anchor.json').read_text())
O=A['origin_m'];U=A['axis_u'];V=A['axis_v']
GRADE=-.48;TOP=GRADE+18.;WIDTH=120.;STAIR=14.;L0=17.;L1=21.75;L2=46.56
def xyz(u,v,z):return O[0]+u*U[0]+v*V[0],O[1]+u*U[1]+v*V[1],z
def uv(x,y):return (x-O[0])*U[0]+(y-O[1])*U[1],(x-O[0])*V[0]+(y-O[1])*V[1]
class Build:
 def __init__(self):self.mesh=defaultdict(g.Batch);self.count=defaultdict(int);self.rng=random.Random(960024)
 def solid(self,p,f,mat):self.mesh['oppian_'+mat].indexed(p,f)
 def box(self,u0,u1,v0,v1,z0,z1,mat):
  assert u0<u1 and v0<v1 and z0<z1
  a=[xyz(u0,v0,z0),xyz(u1,v0,z0),xyz(u1,v1,z0),xyz(u0,v1,z0)]
  b=[(x,y,z1) for x,y,z in a]
  self.solid(a+b,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
 def extrude(self,p,v0,v1,mat):
  n=len(p);a=[xyz(u,v0,z) for u,z in p];b=[xyz(u,v1,z) for u,z in p]
  self.solid(a+b,[tuple(range(n)),tuple(reversed(range(n,2*n))),*((j,i,i+n,j+n) for i,j in zip(range(n),[*range(1,n),0]))],mat)
 def stairs(self):
  # Two flights and landing approximated from the historical plan trace.
  for a,b,z0,z1,n in [(0.,L0,GRADE,GRADE+8.15,48),(L1,L2,GRADE+8.15,TOP,58)]:
   for i in range(n):
    v=a+(b-a)*i/n;vn=a+(b-a)*(i+1)/n;z=z0+(z1-z0)*(i+1)/n
    self.box(-STAIR/2,STAIR/2,v,vn,GRADE-.09,z,'stair')
    self.box(-STAIR/2-.04,STAIR/2+.04,v-.025,v+.055,z-.06,z+.015,'stair_nosing')
    self.count['inferred_treads']+=1
   # Continuous side cheek wall follows the flight, not a blunt box.
   for side in [-1,1]:
    lo,hi=sorted([side*STAIR/2,side*(STAIR/2+.73)])
    for i in range(12):
     va=a+(b-a)*i/12;vb=a+(b-a)*(i+1)/12;z=z0+(z1-z0)*(i+1)/12+.67
     self.box(lo,hi,va,vb,GRADE-.05,z,'brick')
     self.box(lo-.07,hi+.07,va,vb,z,z+.12,'cap')
  self.box(-STAIR/2,STAIR/2,L0,L1,GRADE-.09,GRADE+8.15,'stair')
  for side in [-1,1]:
   lo,hi=sorted([side*STAIR/2,side*(STAIR/2+.73)])
   self.box(lo,hi,L0,L1,GRADE-.05,GRADE+8.82,'brick')
   self.box(lo-.07,hi+.07,L0,L1,GRADE+8.82,GRADE+8.94,'cap')
 def archfront(self,center,v,base,height,r,mat='brick'):
  # Inferred structural bay profile; true arch recesses and voussoirs.
  spring=base+height-r-.45;ro=r+.29
  self.box(center-r-.48,center-r,v,v+1.05,base,spring,mat)
  self.box(center+r,center+r+.48,v,v+1.05,base,spring,mat)
  for j in range(18):
   a=j*math.pi/18+.002;b=(j+1)*math.pi/18-.002
   p=[(center+r*math.cos(a),spring+r*math.sin(a)),(center+ro*math.cos(a),spring+ro*math.sin(a)),(center+ro*math.cos(b),spring+ro*math.sin(b)),(center+r*math.cos(b),spring+r*math.sin(b))]
   self.extrude(p,v-.055,v+1.05,'archstone')
   q=p[1:3];self.extrude([q[0],q[1],(q[1][0],base+height),(q[0][0],base+height)],v,v+1.05,'plaster')
  self.box(center-r-.48,center+r+.48,v+1.05,v+1.30,base,base+height,mat)
  self.count['inferred_recessed_arch_bays']+=1
 def terrace(self):
  # Source map approximate terrace frontage, but the independently
  # reconstructed archaeological Gatti portico overlaps the nominal
  # western front plan line. Deliberately leave a 3m separation behind
  # its backwall instead of asserting these two plans are independent
  # exact Flavian buildings. Stepped wing is a bounded hypothesis.
  for side in [-1,1]:
   wing=(-60.,-7.85) if side<0 else (7.85,60.)
   for j in range(9):
    u0=wing[0]+(wing[1]-wing[0])*j/9;u1=wing[0]+(wing[1]-wing[0])*(j+1)/9
    # west-front retained further uphill near archaeological sequence.
    vf=(33.0 if side<0 else 24.)+max(0.,abs((u0+u1)/2)-43.)*.04
    w=(u1-u0);c=(u0+u1)/2;base=GRADE
    # Human-scale architectural front around 8m intermediate platform;
    # another tapered level behind it avoids a single featureless 18m wall.
    self.box(u0,u1,vf+1.30,vf+15.,base,base+8.4,'brick')
    self.archfront(c,vf,base,7.55,min(2.38,w*.41))
    self.box(u0-.015,u1+.015,vf-.10,vf+15.,base+7.57,base+8.40,'brick')
    self.box(u0-.02,u1+.02,vf-.28,vf+15.12,base+8.40,base+8.65,'cap')
    self.box(u0+.12,u1-.12,vf-.15,vf+.46,base+8.65,base+9.30,'plaster')
    # upper retaining architecture follows hillside, with actual
    # recessed buttresses and stone courses; not surveyed historic extent.
    back=max(L2,vf+15.)
    self.box(u0,u1,back+1.30,128.,base+8.65,TOP-.18,'brick')
    self.archfront(c,back,base+8.65,8.15,min(2.30,w*.40))
    self.box(u0-.02,u1+.02,back-.18,128.,TOP-.18,TOP,'cap')
    self.box(u0+.08,u1-.08,back-.12,back+.50,TOP,TOP+.76,'plaster')
    self.box(u0-.09,u1+.09,back-.23,back+.61,TOP+.76,TOP+.93,'cap')
  self.box(-7.85,7.85,L2,128.,GRADE-.09,TOP,'cap')
 def terrace_garden(self):
  # Stanford describes probable garden occupying front half.
  # Individual trees are generic broadleaf physical volumetric foliage,
  # no historical species, precise tree position or exact count stated.
  for u,v in [(-48,57),(-34,62),(-21,59),(-12,66),(14,58),(26,64),(42,59),(53,69)]:
   self.tree(u,v,TOP)
  # No asserted specific Palladian room plan. Source places compact
  # central bath mass at rear; one explicitly inferred silhouette.
  for u0,u1,v0,v1,h in [(-45,-16,87,114,9.9),(-16,16,85,116,13.8),(16,45,87,114,9.9)]:
   # Backed actual openings, not dark decals; no exact window plan.
   self.box(u0,u1,v0+.8,v1,TOP,TOP+h,'plaster')
   sill=TOP+h-3.8;lintel=TOP+h-1.30
   self.box(u0,u1,v0,v0+.8,TOP,sill,'plaster')
   self.box(u0,u1,v0,v0+.8,lintel,TOP+h,'plaster')
   prev=u0
   for i in range(3):
    x=u0+(u1-u0)*(i+.5)/3
    self.box(prev,x-1.1,v0,v0+.8,sill,lintel,'plaster')
    prev=x+1.1
   self.box(prev,u1,v0,v0+.8,sill,lintel,'plaster')
   self.box(u0-.25,u1+.25,v0-.26,v1+.26,TOP+h,TOP+h+.40,'cap')
   # Physical pitched roof with terracotta strips at 0.36m spacing.
   m=(v0+v1)/2;ridge=TOP+h+3.7;zz=TOP+h+.4
   for side in [-1,1]:
    edge=v0-.35 if side<0 else v1+.35
    for j in range(math.ceil((u1-u0)/.36)):
     a=u0+j*.36;b=min(u1,a+.36)
     if b<=a:continue
     p=[xyz(a,edge,zz),xyz(b,edge,zz),xyz(b,m,ridge),xyz(a,m,ridge)]
     self.solid(p,[(0,1,2,3)],'tile'+str(j%3))
   # upper window recesses expressed as shaded shallow cavities,
   # positions inferred, no identity/source-specific window claims.
   for i in range(3):
    x=u0+(u1-u0)*(i+.5)/3
    self.box(x-1.1,x+1.1,v0+.74,v0+.80,TOP+h-3.8,TOP+h-1.30,'shadow')
    self.box(x-1.4,x+1.4,v0-.12,v0+.02,TOP+h-4.05,TOP+h-3.8,'cap')
   # closed triangular roof-end walls.
   for side in [-1,1]:
    u=u0 if side<0 else u1
    self.solid([xyz(u,v0,zz),xyz(u,v1,zz),xyz(u,m,ridge)],[(0,1,2)],'plaster')
  self.count['rear_bath_mass_volumes_inferred']=3
 def tube(self,a,b,r0,r1,mat,n=8):
  # world vertical-ish small branch with stable ring basis in local coords.
  d=tuple(y-x for x,y in zip(a,b));D=math.sqrt(sum(x*x for x in d));d=tuple(x/D for x in d)
  h=math.hypot(d[0],d[1]);e=(-d[1]/h,d[0]/h,0.) if h>.01 else (1.,0.,0.)
  f=(d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0])
  p=[]
  for c,r in [(a,r0),(b,r1)]:
   p.extend(xyz(*(tuple(c[k]+r*(math.cos(i*2*math.pi/n)*e[k]+math.sin(i*2*math.pi/n)*f[k]) for k in range(3)))) for i in range(n))
  self.solid(p,[tuple(reversed(range(n))),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))],mat)
 def tree(self,u,v,z):
  r=self.rng;H=r.uniform(4.5,6.4);w=r.uniform(1.7,2.6)
  self.tube((u,v,z),(u+.12,v-.14,z+H*.78),.18,.07,'bark')
  for k in range(9):
   t=k*2*math.pi/9+r.uniform(-.18,.18);R=w*r.uniform(.72,1.0);a=(u+.12,v-.14,z+H*r.uniform(.44,.65));b=(u+math.cos(t)*R*.69,v+math.sin(t)*R*.69,z+H*r.uniform(.68,.9))
   self.tube(a,b,.075,.025,'bark',6)
   # 115 actual double-sided leaf blades on each clustered branch.
   for j in range(115):
    theta=r.uniform(0,math.tau);phi=r.uniform(-1,1);rad=r.random()**(1/3)*w*.49
    p=(b[0]+math.cos(theta)*rad,b[1]+math.sin(theta)*rad,b[2]+phi*rad)
    ang=r.uniform(0,math.tau);s=r.uniform(.09,.19)
    e=(math.cos(ang)*s,math.sin(ang)*s,r.uniform(-.08,.08));f=(-math.sin(ang)*s*.45,math.cos(ang)*s*.45,r.uniform(-.07,.07))
    raw=[tuple(p[i]-e[i] for i in range(3)),tuple(p[i]+f[i] for i in range(3)),tuple(p[i]+e[i] for i in range(3)),tuple(p[i]-f[i] for i in range(3))]
    self.solid([xyz(*q) for q in raw],[(0,1,2,3)],'leaf'+str(r.randrange(4)))
    self.count['physical_leaf_blades']+=1
  self.count['generic_garden_trees']+=1
 def approach(self):
  # Stair foot starts about 3m beyond the confirmed Gatti paved band.
  # Join with bounded rough cut-stone surface to the near road, no
  # survey of exact original route or slope.
  for j in range(7):
   for i in range(24):
    u=-8.+(i+.5)*16/24;v=-4.2+(j+.5)*4.2/7
    x,y,z=xyz(u,v,GRADE+.04)
    # only where there is no existing CP11 source-informed road surface
    from cp11_gatti import road_zone
    if road_zone((x,y)):continue
    self.box(u-.318,u+.318,v-.285,v+.285,GRADE-.08,GRADE+.052,'stair')
    self.count['inferred_stair_foot_pavers']+=1
def build():
 a=Build();a.stairs();a.terrace();a.terrace_garden();a.approach()
 for k,b in a.mesh.items():
  assert all(math.isfinite(x) for q in b.v for x in q)
  assert all(len(f)>=3 and all(0<=i<len(b.v) for i in f) for f in b.f)
 assert a.count['inferred_treads']==106
 assert a.count['inferred_recessed_arch_bays']==36
 assert a.count['generic_garden_trees']==8
 return a.mesh,{'selected':False,'no_rejected_work_dependency':True,'count':dict(a.count),'mesh_stats':{k:b.stats() for k,b in a.mesh.items()},'source_anchor':A,'measured_staircase':False,'measured_terrace_grade':False,'inferred_vertical_rise_m':18.,'nominal_terrace_m':[120,105],'constrained_stair_run_m':46.56}
def probes():
 # Center treads, landing and arrival; actual clearance check uses
 # vertical rays followed by level within-tread eye-height segments.
 p=[]
 for a,b,z0,z1,n in [(0.,L0,GRADE,GRADE+8.15,48),(L1,L2,GRADE+8.15,TOP,58)]:
  for i in range(n):
   v=a+(b-a)*(i+.5)/n;z=z0+(z1-z0)*(i+1)/n;p.append((v,z))
 p.extend([(19.,GRADE+8.15),(48.,TOP)])
 return p
