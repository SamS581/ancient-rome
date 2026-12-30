"""Continuous source-scaled brick-facing over unchanged CP40 gate and arc cores.
No image projection, no imitation of current damage, no exact original bond claim.
"""
from collections import Counter
from math import pi,sqrt,cos,sin,ceil
import random
import cp40_gate as q

# Middleton 1888 p34 Neronian branch observation: brick 1–1.25in;
# bedding 3/8–1/2in. Mid-range model units (not measurements at Dolabella).
BRICK_H=.029
BED=.011
COURSE=BRICK_H+BED
RING_TH=.54
C=(0,q.AQ_W+q.AQ_PIER_W)
L=-q.AQ_R-q.AQ_PIER_W
U=C[1]+q.AQ_R+q.AQ_PIER_W
D=q.AQ_DEPTH/2
FACE_IN=.003
FACE_OUT=.006
RING_OUT=.010
RING_INSIDE=.003

def clip(poly,func):
 """Strict half-plane clip using linear signed boundary; no nonphysical holes."""
 if not poly:return []
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  fa=func(a);fb=func(b)
  if fa>=-1e-12:out.append(a)
  if (fa>=0)!=(fb>=0):
   t=fa/(fa-fb);out.append(tuple(a[i]+t*(b[i]-a[i]) for i in (0,1)))
 cleaned=[]
 for pt in out:
  if not cleaned or max(abs(pt[i]-cleaned[-1][i]) for i in (0,1))>1e-9:cleaned.append(pt)
 if len(cleaned)>1 and max(abs(cleaned[0][i]-cleaned[-1][i]) for i in (0,1))<1e-9:cleaned.pop()
 return cleaned
def area(p):
 return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))/2

def spans(z,phase):
 if phase=='low':
  # Original piers plus the original gate-enclosing shoulder.
  a=q.PIER_OUT if z<q.ATTIC_TOP-.06 else q.AQ_R
  return [(L,-a),(a,q.AQ_R+q.AQ_PIER_W),(C[1]+q.AQ_R,U)]
 if phase=='arch':
  rad=q.AQ_R+RING_TH
  w=sqrt(max(0,rad*rad-(z-q.AQ_SPRING)**2))
  return [(L,-w),(w,C[1]-w),(C[1]+w,U)]
 return [(L,U)]

class Builder(q.Builder):
 def aqueduct(self):
  # Exactly old load-bearing brick volume and trim. Omit old partial facing.
  original=self.detail
  self.detail=False
  try:super().aqueduct()
  finally:self.detail=original
  if not original:return
  self.rng=random.Random(4101)
  self.continuous_faces()
  self.radial_arches()
  self.pier_returns()
 def face(self,p,k,side):
  y0,y1=(-D-FACE_OUT,-D+FACE_IN) if side<0 else (D-FACE_IN,D+FACE_OUT)
  self.ext(p,y0,y1,'brick_'+str(k));self.count['continuous_face_bricks']+=1
 def continuous_faces(self):
  # Coherent global datum, same staggered courses over all original side piers,
  # shoulder, spandrel and top; split only at real structural transitions.
  breaks=(-.02,q.ATTIC_TOP-.06,q.AQ_SPRING,q.AQ_CROWN+RING_TH,q.AQ_TOP-.14)
  levels=sorted(set([max(breaks[0],i*COURSE) for i in range(ceil(breaks[-1]/COURSE))]+list(breaks)))
  for j,(z0,z1) in enumerate(zip(levels,levels[1:])):
   if z1-z0<.012:continue
   a=z0+BED/2;b=z1-BED/2
   if b-a<.009:continue
   mid=(a+b)/2
   phase='low' if mid<q.AQ_SPRING else ('arch' if mid<q.AQ_CROWN+RING_TH else 'top')
   lo=spans(a,phase);hi=spans(b,phase);assert len(lo)==len(hi)
   # Irregular visible brick lengths, not exact historic bond. Rows alternate
   # phase; one coherent sequence crosses the former patch boundaries.
   bricks=[];x=L-.24*(j%2)
   while x<U:
    wid=self.rng.uniform(.185,.305)
    if U-x-wid<.08:wid=U-x
    p=x+BED/2;r=x+wid-BED/2
    if r-p>.025:bricks.append((p,r,self.rng.randrange(7)))
    x+=wid
   for ll,hh in zip(lo,hi):
    if ll[1]-ll[0]<=0 and hh[1]-hh[0]<=0:continue
    # Brick ends cut to adjacent outer arch ring. The slight chord
    # approximation is behind the slightly projecting radial face and hidden.
    left=lambda z:ll[0]+(hh[0]-ll[0])*(z-a)/(b-a)
    right=lambda z:ll[1]+(hh[1]-ll[1])*(z-a)/(b-a)
    for x0,x1,k in bricks:
     if x1<min(ll[0],hh[0]) or x0>max(ll[1],hh[1]):continue
     poly=[(x0,a),(x1,a),(x1,b),(x0,b)]
     poly=clip(poly,lambda v:v[0]-left(v[1])-.002)
     poly=clip(poly,lambda v:right(v[1])-v[0]-.002)
     if len(poly)<3 or area(poly)<.00015:continue
     for side in (-1,1):self.face(poly,k,side)
 def radial_arches(self):
  # Radial bricks at 29mm + 11mm wedge tangential spacing near outer midpoint;
  # source documented thin ceramic, exact wedge orientation/width inferred.
  r=q.AQ_R;spring=q.AQ_SPRING
  n=ceil(pi*(r+RING_TH/2)/COURSE)
  gap=BED/(2*(r+RING_TH/2))
  for center in C:
   for i in range(n):
    a=pi*i/n+gap;b=pi*(i+1)/n-gap
    p=[(center+rr*cos(t),spring+rr*sin(t)) for rr,t in ((r-RING_INSIDE,a),(r+RING_TH,a),(r+RING_TH,b),(r-RING_INSIDE,b))]
    k=self.rng.randrange(7)
    for yy0,yy1 in ((-D-RING_OUT,-D+FACE_IN),(D-FACE_IN,D+RING_OUT)):
     self.ext(p,yy0,yy1,'brick_'+str(k));self.count['radial_face_bricks']+=1
   # Full inner soffit fitted to previous contact geometry with a 3mm inward
   # relief maximum and physically separated depth courses.
   for j in range(9):
    y0=-D+2*D*j/9+BED/2;y1=-D+2*D*(j+1)/9-BED/2
    for i in range(n):
     a=pi*i/n+gap;b=pi*(i+1)/n-gap
     p=[(center+rr*cos(t),spring+rr*sin(t)) for rr,t in ((r-RING_INSIDE,a),(r+.012,a),(r+.012,b),(r-RING_INSIDE,b))]
     self.ext(p,y0,y1,'brick_'+str(self.rng.randrange(7)));self.count['radial_soffit_bricks']+=1
 def pier_returns(self):
  # Visible vertical faces of the existing piers. No new structures. Overlap
  # face skin at real corner by millimetres only, no texture patch boundary.
  faces=[(L,-1,0,q.AQ_TOP-.14),(U,1,0,q.AQ_TOP-.14),
         (-q.AQ_R,1,q.ATTIC_TOP-.06,q.AQ_SPRING),
         (q.AQ_R,-1,q.ATTIC_TOP-.06,q.AQ_SPRING),
         (C[1]-q.AQ_R,1,0,q.AQ_SPRING),
         (C[1]+q.AQ_R,-1,0,q.AQ_SPRING)]
  for x,side,bot,top in faces:
   for i in range(int(bot/COURSE),ceil(top/COURSE)):
    z0=max(bot,i*COURSE+BED/2);z1=min(top,(i+1)*COURSE-BED/2)
    if z1-z0<.009:continue
    y=-D-.12*(i%2)
    while y<D:
     nxt=min(D,y+self.rng.uniform(.185,.305))
     a=max(-D,y+BED/2);b=min(D,nxt-BED/2)
     x0,x1=(x-FACE_OUT,x+FACE_IN) if side<0 else (x-FACE_IN,x+FACE_OUT)
     if b-a>.025:self.box(x0,x1,a,b,z0,z1,'brick_'+str(self.rng.randrange(7)));self.count['return_face_bricks']+=1
     y=nxt

def build():
 old=q.Builder;q.Builder=Builder
 try:m,a=q.build(True)
 finally:q.Builder=old
 a['continuous_source_masonry']=True
 a['source_analog_brick_height_m']=BRICK_H;a['source_analog_bed_m']=BED
 a['source_analog_course_m']=COURSE;a['modeled_ring_intrados_relief_m']=RING_INSIDE
 return m,a

def extra_rays():
 # Predeclared representative front/rear masonry physical coverage positions
 # across both previously mismatched surface regions and pier returns.
 # A ray may hit a brick or its continuously backed lime/pozzolana joint.
 rays=[]
 for side in (-1,1):
  for x,z in [(-5.5,2),(-4.5,8),(-5,10.7),(-4.9,14.8),(-3.2,14.7),(0,14.7),(2.8,14.7),
              (4.7,2),(5.5,8),(5.1,12),(6.0,14.8),(10.05,14.8),(14.8,2),(15.5,14.8)]:
   rays.append(((x,side*2,z),(0,-side,0),'outer_face',side))
 # Return faces above gate shoulder and outer two-bay edge.
 for x,y,z,side in [(L,0,2,-1),(L,.55,11,-1),(U,0,2,1),(U,-.55,11,1)]:
  rays.append(((x+side*.4,y,z),(-side,0,0),'return_face',side))
 return rays
