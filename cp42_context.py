"""CP42 bounded source-relative road bend and north-side aqueduct approach.
Historic atlas road/ pier directions, nominal earlier module. Not precise
georeference or surveyed ancient grade. Existing near pad/gate retained.
"""
from collections import Counter
from geometry import Batch
import cp40_gate as q,cp41_masonry as prior
from math import hypot,sqrt,sin,cos,pi,ceil
import random

# Original CP40 polygon row boundary, beyond the last original pad gate y=12.
CUT=13.555932637
END=39.2
SOURCE_Y=(0,3.62,6.46,9.50,14.55,19.35,24.58,31.16,37.07,39.2)
SOURCE_X=(0,0,-.4,-1.46,-3.12,-4.87,-6.85,-9.29,-11.58,-12.36)
def interp(s):
 for a,b,x,z in zip(SOURCE_Y,SOURCE_Y[1:],SOURCE_X,SOURCE_X[1:]):
  if s<=b:return x+(z-x)*(s-a)/(b-a)
 return SOURCE_X[-1]
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def center(s):
 return 0 if s<=CUT else (interp(s)-interp(CUT))*smooth((s-CUT)/4)
def grade(s):
 # Qualitative descending western Clivus, no ancient metric grade claim.
 # Small smooth 2.1% grade, first 4m blend matches the old level pad.
 d=max(0,s-CUT)
 return -.021*(d*d/8 if d<=4 else d-2)
def normal(s):
 dx=(center(min(END,s+.01))-center(max(CUT,s-.01)))/(.02 if CUT+.01<s<END-.01 else .01)
 k=sqrt(1+dx*dx);return (1/k,-dx/k)
def road_point(u,s,z):
 nx,ny=normal(s);return (center(s)+u*nx,s+u*ny,grade(s)+z)
def row_slices(a,b,step=.45):
 n=ceil((b-a)/step)
 return [a+(b-a)*i/n for i in range(n+1)]
def slab(batch,rows,lo,hi,top,bottom):
 # Closed shared-vertex extruded strip, continuous grade and true support.
 pts=[]
 for z in (bottom,top):
  for s in rows:
   pts.extend([road_point(lo,s,z),road_point(hi,s,z)])
 N=2*len(rows);f=[]
 for i in range(len(rows)-1):
  j=2*i;k=j+2
  f.extend([(j,k,k+1,j+1),(N+j,N+j+1,N+k+1,N+k),(j,N+j,N+k,k),(j+1,k+1,N+k+1,N+j+1)])
 f.extend([(0,1,N+1,N),(N-2,2*N-2,2*N-1,N-1)])
 batch.indexed(pts,f)
def terrain(batch,rows):
 # Bounded generic underlying soil, not DEM. Keep sections uniformly
 # graded beyond old flat pad. Local shoulders rise only modestly.
 xs=(-18,-12,-9,-6,-3,0,3,6,12,21);pts=[]
 for lower in (True,False):
  for s in rows:
   for x in xs:
    dist=abs(x-center(s));h=-.035+min(.16,max(0,dist-3)*.018)*smooth((s-CUT)/5)
    pts.append((x,s,grade(s)+(h-.37 if lower else h)))
 n=len(xs);N=n*len(rows);f=[]
 for j in range(len(rows)-1):
  for i in range(n-1):
   a=j*n+i;b=a+n;f.extend([(a,b,b+1,a+1),(N+a,N+a+1,N+b+1,N+b)])
  a=j*n;b=a+n;f.extend([(a,N+a,N+b,b),(a+n-1,b+n-1,N+b+n-1,N+a+n-1)])
 for i in range(n-1):
  a=i;b=N-n+i;f.extend([(a,a+1,N+a+1,N+a),(b,N+b,N+b+1,b+1)])
 batch.indexed(pts,f)

def unit(dx,dy):
 n=hypot(dx,dy);return dx/n,dy/n
# Arch turn axes derived from actual atlas pier picks in gate-frame:
# p1 direction near parallel gate road, p2 direction bends west. Use typical
# 7.75m clear span + generic 2.3m pier instead of assigning later piers exact.
P0=(4.90,0.)
U1=unit(-.05,10.47);U2=unit(-2.87,10.84)
P1=(P0[0]+9.95*U1[0],P0[1]+9.95*U1[1])
P2=(P1[0]+10.05*U2[0],P1[1]+10.05*U2[1])
P=(P0,P1,P2);DIR=(U1,U2)

class Builder(prior.Builder):
 def ground(self):
  # Generate original pad first, then retain identical original physical
  # pavers through exact original row boundary. RNG state stays unmodified
  # for every subsequent original gate stone/brick.
  super().ground()
  kept=Counter()
  for name in ('road_0','road_1','road_2','road_3'):
   old=self.b[name];new=Batch();faces={}
   for f in old.f:faces.setdefault(min(f)//16,[]).append(f)
   for start in range(0,len(old.v),16):
    vv=old.v[start:start+16]
    if max(v[1] for v in vv)<CUT-.005:
     new.indexed(vv,[tuple(i-start for i in f) for f in faces[start//16]])
     kept[name]+=1
   self.b[name]=new
  self.count['cp42_retained_old_road_pavers']=sum(kept.values())
  self.count['physical_road_pavers']=sum(kept.values())
  # Recreate original ground volume to new exact longitudinal cut; no
  # obstruction from the old planar ground over the descending continuation.
  for name in ('earth','road_bedding','trav_2'):self.b[name]=Batch()
  self.box(-18,21,-22,CUT,-.30,-.028,'earth')
  self.box(-2.30,2.30,-22,CUT,-.07,-.008,'road_bedding')
  for a,b in ((-2.47,-2.3),(2.3,2.47)):self.box(a,b,-22,CUT,-.08,.035,'trav_2')
  rows=row_slices(CUT,END,.40);terrain(self.b['earth'],rows)
  slab(self.b['road_bedding'],rows,-2.30,2.30,-.008,-.07)
  for a,b in ((-2.47,-2.3),(2.3,2.47)):slab(self.b['trav_2'],rows,a,b,.035,-.08)
  rr=random.Random(4200);rs=[CUT]
  while rs[-1]<END-1e-8:rs.append(min(END,rs[-1]+rr.uniform(.43,.72)))
  for y0,y1 in zip(rs,rs[1:]):
   x=-2.3
   while x<2.3-1e-8:
    x1=min(2.3,x+rr.uniform(.39,.69))
    if 2.3-x1<.17:x1=2.3
    aa=x+.006;bb=x1-.006;cc=y0+.006;dd=y1-.006
    cut=min(.07,(bb-aa)*.16,(dd-cc)*.16)
    if min(bb-aa,dd-cc)<.018:break
    xy=[(aa+cut,cc),(bb-cut,cc),(bb,cc+cut),(bb,dd-cut),(bb-cut,dd),(aa+cut,dd),(aa,dd-cut),(aa,cc+cut)]
    off=rr.uniform(-.006,.006)
    v=[road_point(u,v,-.058) for u,v in xy]+[road_point(u,v,.012-.012*(abs(u)/2.3)**2+off) for u,v in xy]
    self.b['road_'+str(rr.randrange(4))].indexed(v,[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)])
    self.count['cp42_new_road_pavers']+=1;self.count['physical_road_pavers']+=1;x=x1
 def extend_arcade(self):
  # Preserve CP41 transverse gateway. Bounded earlier-module continuation
  # from its north pier, aligned to historical pier direction, not surveyed.
  rng=random.Random(4201);D=q.AQ_DEPTH/2;SPR=q.AQ_SPRING;TOP=q.AQ_TOP
  def coord(origin,axis,t,d,z):
   return (origin[0]+t*axis[0]-d*axis[1],origin[1]+t*axis[1]+d*axis[0],z)
  def ext(origin,axis,p,d0,d1,m):
   n=len(p);v=[coord(origin,axis,t,d,z) for d in (d0,d1) for t,z in p]
   self.b['cp42_'+m].indexed(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
  def box(o,u,t0,t1,z0,z1,d0,d1,m):
   if t1>t0+1e-6 and z1>z0+1e-6:ext(o,u,[(t0,z0),(t1,z0),(t1,z1),(t0,z1)],d0,d1,m)
  def cover(o,u,t0,t1,z0,z1,faceD=D):
   # Existing source-specific continuous 29mm ceramic/11mm lime beds.
   for j in range(int(z0/prior.COURSE),ceil(z1/prior.COURSE)):
    a=max(z0,j*prior.COURSE+prior.BED/2);b=min(z1,(j+1)*prior.COURSE-prior.BED/2)
    if b-a<.009:continue
    t=t0-.12*(j%2)
    while t<t1:
     w=min(t1-t,rng.uniform(.185,.305));x=max(t0,t+prior.BED/2);y=min(t1,t+w-prior.BED/2)
     if y-x>.025:
      k='brick_'+str(rng.randrange(7))
      for d0,d1 in ((-faceD-prior.FACE_OUT,-faceD+prior.FACE_IN),(faceD-prior.FACE_IN,faceD+prior.FACE_OUT)):
       box(o,u,x,y,a,b,d0,d1,k);self.count['cp42_arcade_face_bricks']+=1
     t+=w
  # New piers sit on/subgrade both original flat and new sloping terrain.
  for j,o in enumerate(P[1:]):
   u=DIR[j] if j==1 else unit(DIR[0][0]+DIR[1][0],DIR[0][1]+DIR[1][1])
   z0=grade(o[1])-.22
   box(o,u,-1.15,1.15,z0,TOP,-D,D,'brick_core')
   cover(o,u,-1.15,1.15,z0+.22,TOP-.14)
   cover(o,(-u[1],u[0]),-D,D,z0+.22,TOP-.14,faceD=1.15)
   box(o,u,-1.19,1.19,TOP-.14,TOP,-D-.035,D+.035,'brick_3')
   self.count['cp42_new_piers']+=1
  for i,(o,end,u) in enumerate(zip(P,P[1:],DIR)):
   length=hypot(end[0]-o[0],end[1]-o[1]);a=1.05 if i==0 else 1.15;b=length-1.15
   r=(b-a)/2;c=(a+b)/2;assert abs(2*r-7.75)<1e-7
   # Actual connected spandrel with cylindrical opening and shallow
   # inboard joint contact into both pier bodies. No fake floating beams.
   for zt in range(80):
    t0=a+(b-a)*zt/80;t1=a+(b-a)*(zt+1)/80
    h=lambda t:SPR+sqrt(max(0,r*r-(t-c)**2))
    ext(o,u,[(t0,h(t0)),(t1,h(t1)),(t1,TOP),(t0,TOP)],-D,D,'brick_core')
   box(o,u,a-.18,a,SPR,TOP,-D,D,'brick_core');box(o,u,b,b+.18,SPR,TOP,-D,D,'brick_core')
   # Real radial brick courses, narrow mortar-backed seams at source scale.
   n=ceil(pi*(r+prior.RING_TH/2)/prior.COURSE);gap=prior.BED/(2*(r+prior.RING_TH/2))
   for k in range(n):
    p0=pi*k/n+gap;p1=pi*(k+1)/n-gap
    p=[(c+rr*cos(v),SPR+rr*sin(v)) for rr,v in ((r-.003,p0),(r+prior.RING_TH,p0),(r+prior.RING_TH,p1),(r-.003,p1))]
    for d0,d1 in ((-D-.010,-D+.003),(D-.003,D+.010)):
     ext(o,u,p,d0,d1,'brick_'+str(rng.randrange(7)));self.count['cp42_radial_bricks']+=1
   # Source-scale actual radial intrados facing across full depth.
   for jj in range(9):
    d0=-D+2*D*jj/9+prior.BED/2;d1=-D+2*D*(jj+1)/9-prior.BED/2
    for k in range(n):
     p0=pi*k/n+gap;p1=pi*(k+1)/n-gap
     p=[(c+rr*cos(v),SPR+rr*sin(v)) for rr,v in ((r-.003,p0),(r+.012,p0),(r+.012,p1),(r-.003,p1))]
     ext(o,u,p,d0,d1,'brick_'+str(rng.randrange(7)));self.count['cp42_radial_soffit_bricks']+=1
   # Fill high wall both sides of radial crown with physically cut small
   # courses: conservative ring exclusion at lower row edge, no rectangle.
   for j in range(int(SPR/prior.COURSE),ceil((TOP-.14)/prior.COURSE)):
    z0=max(SPR,j*prior.COURSE+prior.BED/2);z1=min(TOP-.14,(j+1)*prior.COURSE-prior.BED/2)
    if z1-z0<.009:continue
    rad=r+prior.RING_TH
    w0=sqrt(max(0,rad*rad-(z0-SPR)**2)) if z0<SPR+rad else 0
    w1=sqrt(max(0,rad*rad-(z1-SPR)**2)) if z1<SPR+rad else 0
    spans=[(a,c-w0,a,c-w1),(c+w0,b,c+w1,b)] if w0>0 else [(a,b,a,b)]
    for l0,r0,l1,r1 in spans:
     # radial wedge fills all inside ring; cut cells to slanted boundary.
     t=a-.12*(j%2)
     while t<b:
      w=min(b-t,rng.uniform(.185,.305));t0=t+prior.BED/2;t1=t+w-prior.BED/2;t+=w
      if t1-t0<.025 or t1<min(l0,l1) or t0>max(r0,r1):continue
      p=[(t0,z0),(t1,z0),(t1,z1),(t0,z1)]
      left=lambda z:l0+(l1-l0)*(z-z0)/(z1-z0)
      right=lambda z:r0+(r1-r0)*(z-z0)/(z1-z0)
      p=prior.clip(p,lambda v:v[0]-left(v[1])-.002);p=prior.clip(p,lambda v:right(v[1])-v[0]-.002)
      if len(p)<3 or prior.area(p)<.00015:continue
      k='brick_'+str(rng.randrange(7))
      for d0,d1 in ((-D-.006,-D+.003),(D-.003,D+.006)):
       ext(o,u,p,d0,d1,k);self.count['cp42_arcade_face_bricks']+=1
   box(o,u,a-.05,b+.05,TOP-.14,TOP,-D-.035,D+.035,'brick_3')
   self.count['cp42_continuation_bays']+=1

 def build(self):
  m,a=super().build();self.extend_arcade();return m,dict(self.count)

def build():
 old=q.Builder;q.Builder=Builder
 try:m,a=q.build(True)
 finally:q.Builder=old
 a.update(continuous_source_masonry=True,source_analog_brick_height_m=prior.BRICK_H,
   source_analog_bed_m=prior.BED,source_analog_course_m=prior.COURSE,
   modeled_ring_intrados_relief_m=prior.RING_INSIDE,
   source_relative_road=True,road_cut_m=CUT,road_end_m=END,
   approximate_road_picks=list(zip(SOURCE_X,SOURCE_Y)),
   actual_inferred_model_pier_centers=P,old_near_gates_preserved=True,
   connected_route_claim=False,source_qualifiers=True)
 return m,a

def new_checks():
 # Support and shoulder clarity along inferred road, not certified walk.
 support=[];clear=[];structure=[]
 for s in (CUT+.12,15,18,21,24,28,32,36,38):
  for u in (-1.4,0,1.4):
   x,y,z=road_point(u,s,0);support.append((x,y,z,u,s))
  for u in (-1.4,0,1.4):
   x,y,z=road_point(u,s,1.1);clear.append((x,y,z,u,s))
 for i,(o,axis) in enumerate(zip(P,DIR)):
  # Actual arc crown in each new opening, well clear of pier.
  c=(1.05 if i==0 else 1.15)+7.75/2
  x=o[0]+c*axis[0];y=o[1]+c*axis[1]
  structure.append((x,y,q.AQ_CROWN,'crown'))
 for x,y in P[1:]:structure.append((x,y,q.AQ_TOP,'pier_top'))
 return support,clear,structure

def exact_mesh_sha(batch):
 import hashlib,struct
 h=hashlib.sha256()
 for v in batch.v:h.update(struct.pack('<3d',*v))
 for f in batch.f:h.update(struct.pack('<I',len(f)));h.update(struct.pack('<'+'I'*len(f),*f))
 return h.hexdigest()

def predicted_occluding_ray(meshes):
 """Independent triangle-projection oracle for the one intentionally occluded
 legacy ray. All inputs pure modeled vertices, no Blender hit used."""
 x,z,ys=5.1,12.,2.;hits=[]
 for name,b in meshes.items():
  if not name.startswith('cp42_brick_'):continue
  for f in b.f:
   v=[b.v[i] for i in f]
   if not (min(t[0] for t in v)-1e-9<=x<=max(t[0] for t in v)+1e-9 and min(t[2] for t in v)-1e-9<=z<=max(t[2] for t in v)+1e-9):continue
   A=v[0]
   for B,C in zip(v[1:-1],v[2:]):
    ux,uz=B[0]-A[0],B[2]-A[2];vx,vz=C[0]-A[0],C[2]-A[2];wx,wz=x-A[0],z-A[2]
    den=ux*vz-uz*vx
    if abs(den)<1e-12:continue
    s=(wx*vz-wz*vx)/den;t=(ux*wz-uz*wx)/den
    if s>=-1e-9 and t>=-1e-9 and s+t<=1+1e-9:
     y=A[1]+s*(B[1]-A[1])+t*(C[1]-A[1])
     if ys-3<=y<=ys+1e-9:hits.append((y,name))
 return max(hits)
