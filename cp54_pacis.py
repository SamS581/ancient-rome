"""Bounded Templum Pacis southwest portico and garden interpretation; metres.
Source dimensions and assumptions are documented in docs/CP54_PACIS.md.
No surviving Severan granite copied. No water or complete temple.
"""
from geometry import Batch, unit, sub, add, mul, cross, norm
from collections import defaultdict
import math, random, json
from pathlib import Path
PITCH=4.0
COLS=tuple(PITCH*i for i in range(7))
PLATFORM=1.43
RISER=PLATFORM/5
DIA=.90
HEIGHT=8.615
REAR=-12.15
XMIN,XMAX=-1.0,25.0
STEP_EDGE=.75
RUN=.40
BASE=.62
CAP=1.02
SHAFT=HEIGHT-BASE-CAP
TOP=PLATFORM+HEIGHT
# Fixed virtual cameras, not georegistered ancient viewpoints.
CAMERAS={
 'garden-primary':((-2.4,17.1,1.65),(13.5,0.0,4.9)),
 'garden-translated':((-.4,17.1,1.65),(15.5,0.0,4.9)),
 'portico-eye':((1.9,-4.0,PLATFORM+1.65),(18,-4.3,PLATFORM+2.7)),
}
class Pacis:
 def __init__(self):
  self.mesh=defaultdict(Batch);self.rng=random.Random(542754);self.audit={}
  self.roses=[]
 def box(self,n,x0,x1,y0,y1,z0,z1):
  assert x1>x0 and y1>y0 and z1>z0,(n,x0,x1,y0,y1,z0,z1)
  self.mesh[n].indexed([(x,y,z) for z in (z0,z1) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def lathe(self,n,x,y,profile,flutes=0,segments=96):
  points=[]
  for z,r,d in profile:
   for j in range(segments):
    a=math.tau*j/segments
    # Real concave channel with narrow raised arris, not material stripe.
    r2=r-d*(.5+.5*math.cos(flutes*a))**.64 if flutes else r
    points.append((x+r2*math.cos(a),y+r2*math.sin(a),z))
  faces=[]
  for k in range(len(profile)-1):
   for j in range(segments):
    a=k*segments+j;b=k*segments+(j+1)%segments
    faces.append((a,b,b+segments,a+segments))
  # Each drum closed. no duplicate coplanar visible surfaces.
  faces.extend([tuple(reversed(range(segments))),tuple(range(len(points)-segments,len(points)))])
  self.mesh[n].indexed(points,faces)
 def panel(self,n,x0,x1,y0,y1,z0,z1,bevel=.004):
  # Thin closed cladding face with physical bevel, opaque structural backing.
  b=min(bevel,.12*(x1-x0),.12*(z1-z0),.2*(y1-y0))
  q=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
  w=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]
  pts=[(x,y0,z) for x,z in q]+[(x,y1-b,z) for x,z in q]+[(x,y1,z) for x,z in w]
  faces=[(3,2,1,0),(8,9,10,11)]
  for k in range(2):
   for i in range(4):
    j=(i+1)%4;faces.append((4*k+i,4*k+j,4*k+j+4,4*k+i+4))
  # Front face winding in x/z plane points -y; reverse all to +y front.
  self.mesh[n].indexed(pts,[tuple(reversed(f)) for f in faces])
 def capital_leaf(self,x,y,z,az,r0,r1,h,w):
  # Representative sculptural acanthus blades, not copied exact lost capitals.
  points=[]
  for i in range(6):
   t=i/5;r=r0+(r1-r0)*t**1.8
   spread=w*(.18+.82*math.sin(math.pi*t)**.7)
   for k in (-1,-.5,0,.5,1):
    a=az+spread*k
    rr=r+.035*(1-abs(k))*math.sin(math.pi*t)
    points.append((x+rr*math.cos(a),y+rr*math.sin(a),z+h*t+.035*abs(k)*math.sin(math.pi*t)))
  faces=[]
  for i in range(5):
   for j in range(4):
    a=i*5+j;faces.append((a,a+1,a+6,a+5))
  self.mesh['white_capital_leaf'].indexed(points,faces)
 def column(self,x):
  z=PLATFORM
  self.box('white_base_plinth',x-.665,x+.665,-.665,.665,z,z+.115)
  self.lathe('white_base',x,0,[(z+.115,.59,0),(z+.16,.63,0),(z+.22,.63,0),(z+.285,.53,0),(z+.33,.49,0),(z+.37,.47,0),(z+.42,.53,0),(z+.48,.54,0),(z+.54,.49,0),(z+BASE,.45,0)])
  # Separate drums with 2.0mm inferred joint, backing keeps physical stone solid.
  a=z+BASE
  self.lathe('yellow_joint_backing',x,0,[(a,.355,0),(a+SHAFT,.319,0)])
  for k in range(6):
   lo=k/6;hi=(k+1)/6
   prof=[]
   for j in range(7):
    t=lo+(hi-lo)*j/6
    zz=a+SHAFT*t+(.001 if k>0 and j==0 else -.001 if k<5 and j==6 else 0)
    r=.45-.055*t+.018*math.sin(math.pi*t)
    d=.033*min(1,t*30,(1-t)*30)
    prof.append((zz,r,d))
   self.lathe('giallo_fluted_drums',x,0,prof,24,192)
  a=z+BASE+SHAFT
  self.lathe('white_capital_core',x,0,[(a,.395,0),(a+.06,.44,0),(a+.15,.46,0),(a+.28,.43,0),(a+.62,.49,0),(a+.85,.57,0),(a+.92,.64,0)])
  for ring in range(2):
   for k in range(8):
    self.capital_leaf(x,0,a+.11+ring*.27,math.tau*(k+ring*.5)/8,.43+ring*.015,.55+ring*.07,.53,.34)
  self.box('white_abacus',x-.61,x+.61,-.61,.61,a+.92,z+HEIGHT)
 def build_architecture(self):
  self.box('packed_earth',-13,40,-17,35,-.36,0)
  self.box('podium_bedding',XMIN,XMAX,REAR-1,STEP_EDGE,-.02,PLATFORM-.055)
  # Physical tile strips with backing, original floor pattern unknown.
  u=1.15
  for i in range(23):
   x0=XMIN+i*u;x1=min(XMAX,x0+u)
   if x1<=x0:continue
   for j in range(12):
    y0=REAR+j*u;y1=min(STEP_EDGE,y0+u)
    if y1<=y0:continue
    self.box('portico_marble_floor',x0+.003,x1-.003,y0+.003,y1-.003,PLATFORM-.055,PLATFORM)
  # Floor axis strip interpreted as flat, not the rival barrier hypothesis.
  self.box('cipollino_axis_strip',XMIN,XMAX,-6.13,-5.93,PLATFORM,PLATFORM+.002)
  for i in range(5):
   y1=STEP_EDGE+(5-i)*RUN;y0=y1-RUN
   z=(i+1)*RISER
   self.box('white_stair_backing',XMIN,XMAX,y0,y1,-.02,z-.04)
   for j in range(18):
    x0=XMIN+j*(XMAX-XMIN)/18;x1=XMIN+(j+1)*(XMAX-XMIN)/18
    self.box('white_stair_treads',x0+.002,x1-.002,y0,y1,z-.04,z)
  for x in COLS:self.column(x)
  # Rear tuff structure, genuine physical red/ivory contrasted cladding is inferred.
  self.box('rear_tuff_wall',XMIN,XMAX,REAR-.7,REAR-.12,PLATFORM,TOP+2.15)
  for i in range(6):
   x0=COLS[i]+.53;x1=COLS[i+1]-.53
   for k in range(3):
    z0=PLATFORM+.25+k*2.5;z1=min(TOP-.12,z0+2.48)
    self.panel('rear_panel_yellow' if k==1 else 'rear_panel_white',x0,x1,REAR-.12,REAR,z0,z1)
   self.box('wall_plinth',x0-.06,x1+.06,REAR-.12,REAR+.04,PLATFORM,PLATFORM+.25)
  for x in COLS:
   self.box('pilaster_base',x-.62,x+.62,REAR-.12,REAR+.25,PLATFORM,PLATFORM+BASE)
   self.box('flat_pilaster_white',x-.45,x+.45,REAR-.12,REAR+.19,PLATFORM+BASE,TOP-CAP)
   self.box('flat_pilaster_cap',x-.61,x+.61,REAR-.12,REAR+.30,TOP-CAP,TOP)
  # Trabeation with physically separated moulded bands and shadow edges.
  for y in (0,REAR+.14):
   for d0,d1,h0,h1,n in [(-.60,.60,0,.20,'architrave'),(-.63,.63,.20,.47,'architrave'),(-.69,.69,.47,.72,'architrave'),(-.60,.60,.72,1.24,'frieze'),(-.72,.72,1.24,1.32,'cornice'),(-.80,.80,1.32,1.44,'cornice'),(-.96,.96,1.44,1.61,'cornice')]:
    self.box('white_'+n,XMIN,XMAX,y+d0,y+d1,TOP+h0,TOP+h1)
   for i in range(105):
    x=XMIN+.12+i*.245
    if x+.11>XMAX:break
    self.box('white_dentils',x,x+.11,y+.57,y+.79,TOP+1.31,TOP+1.45)
  # Physically opaque timber shallow barrel ceiling, crown 1.5m above spring.
  # Segmented per longitudinal bay; interior UV texture inferred.
  n=28
  for i in range(7):
   xa=XMIN if i==0 else COLS[i-1]+.10
   xb=COLS[i]-.10 if i<6 else XMAX
   if xb<=xa:continue
   for k in range(n):
    u0=k/n;u1=(k+1)/n
    y0=REAR+u0*(-REAR);y1=REAR+u1*(-REAR)
    z0=TOP+1.12+1.48*math.sin(math.pi*u0);z1=TOP+1.12+1.48*math.sin(math.pi*u1)
    self.mesh['wood_ceiling'].indexed([(xa,y0,z0),(xb,y0,z0),(xb,y1,z1),(xa,y1,z1),(xa,y0,z0+.12),(xb,y0,z0+.12),(xb,y1,z1+.12),(xa,y1,z1+.12)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
  for x in COLS:self.box('wood_tie_beams',x-.10,x+.10,REAR+.2,-.2,TOP+1.05,TOP+1.30)
  self.box('attic_plain',XMIN,XMAX,-.56,.56,TOP+1.61,TOP+2.34)
  self.box('attic_coping',XMIN-.06,XMAX+.06,-.72,.72,TOP+2.34,TOP+2.48)
  # Inferred bounded low pitched roof; no assertions about roof span or attic sculpture.
  for ii in range(2):
   ya,yb=(-13.02,-6.075) if ii==0 else (-6.075,.96)
   za,zb=(TOP+2.44,TOP+4.1) if ii==0 else (TOP+4.1,TOP+2.44)
   self.mesh['roof_tile_underlay'].indexed([(XMIN-.1,ya,za),(XMAX+.1,ya,za),(XMAX+.1,yb,zb),(XMIN-.1,yb,zb),(XMIN-.1,ya,za+.17),(XMAX+.1,ya,za+.17),(XMAX+.1,yb,zb+.17),(XMIN-.1,yb,zb+.17)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def leaf(self,center,az,tilt,scale,mat):
  along=(math.cos(az)*math.cos(tilt),math.sin(az)*math.cos(tilt),math.sin(tilt));side=(-math.sin(az),math.cos(az),0)
  pts=[add(center,mul(along,-scale*.49))]
  for k in range(1,8):
   t=k/8;w=scale*.27*math.sin(math.pi*t)**.70*(.90 if k%2 else 1.)
   p=add(center,mul(along,scale*(t-.5)))
   pts.extend([add(p,mul(side,-w)),add(p,(0,0,.09*scale*math.sin(math.pi*t))),add(p,mul(side,w))])
  pts.append(add(center,mul(along,scale*.52)))
  faces=[(0,1,2),(0,2,3)]
  for k in range(6):
   a=1+3*k;faces.extend([(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)])
  faces.extend([(19,22,20),(20,22,21)])
  self.mesh[mat].indexed(pts,faces)
 def shoot(self,a,b,r):
  d=unit(sub(b,a));u=unit(cross(d,(0,0,1))) if abs(d[2])<.999 else (1,0,0);v=cross(d,u)
  pts=[add(c,add(mul(u,rr*math.cos(math.tau*j/6)),mul(v,rr*math.sin(math.tau*j/6)))) for c,rr in ((a,r),(b,r*.35)) for j in range(6)]
  self.mesh['rose_stem'].indexed(pts,[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]+[(5,4,3,2,1,0),(6,7,8,9,10,11)])
 def plant(self,x,y):
  R=self.rng;h=R.uniform(.57,.86);self.roses.append((x,y,h))
  for k in range(16):
   az=R.uniform(0,math.tau);rad=R.uniform(.13,.42);hh=h*R.uniform(.54,1.0)
   a=(x+R.uniform(-.04,.04),y+R.uniform(-.04,.04),0);b=(x+rad*math.cos(az),y+rad*math.sin(az),hh)
   self.shoot(a,b,.0035)
   for j in range(5):
    t=.35+.65*j/5;base=add(a,mul(sub(b,a),t))
    la=az+R.uniform(-1.3,1.3)
    tip=add(base,(.10*math.cos(la),.10*math.sin(la),R.uniform(-.018,.032)))
    self.shoot(base,tip,.0015)
    for ii in range(5):
     q=(ii//2+1)/3;cc=add(base,mul(sub(tip,base),q));phi=la+(0 if ii==4 else (-1 if ii%2 else 1)*.76)
     cc=add(cc,(.023*math.cos(phi),.023*math.sin(phi),0))
     self.leaf(cc,phi,R.uniform(-.5,.7),R.uniform(.033,.057),f'rose_leaf_{R.randrange(4)}')
   if k%3==0:
    c=add(b,(0,0,.026));self.shoot(b,c,.0015)
    az0=R.uniform(0,math.tau);radius=R.uniform(.028,.038)
    for j in range(5):
     a0=az0+math.tau*j/5;pts=[c]
     for q in range(7):
      theta=a0-.66+q*.22;rad2=radius*(.88+.12*math.sin(math.pi*q/6))
      pts.append(add(c,(rad2*math.cos(theta),rad2*math.sin(theta),.006+.007*math.sin(math.pi*q/6))))
     self.mesh[f'rose_petal_{R.randrange(3)}'].indexed(pts,[(0,i,i+1) for i in range(1,7)])
    self.lathe('rose_stamen',c[0],c[1],[(c[2],.008,0),(c[2]+.013,.006,0)],0,10)
 def build_garden(self):
  # One 20 x 5m strip segment, source-compatible length and width; height unknown.
  x0,x1,y0,y1=3,23,8.2,13.2
  self.box('dry_podium_core',x0,x1,y0,y1,0,.78)
  self.box('dry_podium_plinth',x0-.08,x1+.08,y0-.08,y1+.08,0,.14)
  self.box('dry_podium_coping',x0-.06,x1+.06,y0-.06,y1+.06,.78,.88)
  for i in range(16):
   a=x0+i*(x1-x0)/16;b=x0+(i+1)*(x1-x0)/16
   self.box('podium_white_cladding',a+.004,b-.004,y0-.025,y0,.14,.78)
   self.box('podium_white_cladding',a+.004,b-.004,y1,y1+.025,.14,.78)
   self.box('podium_white_top',a+.004,b-.004,y0+.005,y1-.005,.88,.92)
  for j in range(4):
   a=y0+j*1.25;b=y0+(j+1)*1.25
   self.box('podium_white_cladding',x0-.025,x0,a+.004,b-.004,.14,.78)
   self.box('podium_white_cladding',x1,x1+.025,a+.004,b-.004,.14,.78)
  for y in (7.55,13.85):
   for i in range(24):
    x=x0+.45+i*.82+self.rng.uniform(-.05,.05)
    self.plant(x,y+self.rng.uniform(-.06,.06))
 def build(self):
  self.build_architecture();self.build_garden()
  self.audit={'source_column_axes_m':COLS,'shaft_lower_diameter_m':DIA,'column_height_m':HEIGHT,'rear_axis_to_ashlar_wall_m':-REAR,'five_risers_m':[RISER]*5,'platform_m':PLATFORM,'garden_segment_m':[20,5],'rose_count':len(self.roses),'rose_heights_m':[min(r[2] for r in self.roses),max(r[2] for r in self.roses)],'mesh_stats':{n:b.stats() for n,b in self.mesh.items()},'cameras':CAMERAS}
  return self
if __name__=='__main__':
 p=Pacis().build();print(json.dumps(p.audit,indent=2))
