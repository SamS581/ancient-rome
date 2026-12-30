"""Physical CP45 terminal splice from exact old tessellated road footprint.
No old mesh edits; build new stone strips only beyond old envelope.
"""
from geometry import Batch
from math import sqrt,hypot
import random
import cp45_basoli as p

def projected(x,y,c0,cut,d):
 k=sqrt(1+d*d);dx=x-c0;dy=y-cut
 return ((dx-d*dy)/k,cut+(d*dx+dy)/(k*k))
def world(u,s,z,c0,cut,d,grade):
 k=sqrt(1+d*d);t=s-cut
 return (c0+d*t+u/k,s-u*d/k,grade(s)+z)
def triangles(batch,c0,cut,d,minimum):
 out=[]
 for f in batch.f:
  vv=[batch.v[i] for i in f]
  a=[projected(x,y,c0,cut,d) for x,y,z in vv]
  if max(s for u,s in a)<minimum:continue
  for i in range(1,len(a)-1):
   aa=[a[0],a[i],a[i+1]]
   ar=p.area(aa)
   if abs(ar)<1e-12:continue
   if ar<0:aa.reverse()
   out.append(aa)
 return out

def envelope(tris,lo=-2.3,hi=2.3):
 seg=[];us={lo,hi}
 for tri in tris:
  for i,a in enumerate(tri):
   b=tri[(i+1)%3]
   if abs(b[0]-a[0])<1e-11:continue
   l=max(lo,min(a[0],b[0]));r=min(hi,max(a[0],b[0]))
   if r<=l+1e-10:continue
   m=(b[1]-a[1])/(b[0]-a[0]);v=a[1]-m*a[0]
   seg.append((l,r,m,v));us.update((l,r))
 for i,(a,b,m,v) in enumerate(seg):
  for c,e,n,w in seg[i+1:]:
   l=max(a,c);r=min(b,e)
   if r<=l+1e-10 or abs(m-n)<1e-11:continue
   u=(w-v)/(m-n)
   if l<u<r:us.add(u)
 us=sorted(us)
 # Piecewise linear upper envelope, using conservative endpoint max (the
 # old paver union may have small open joints; bridge those with a safe
 # envelope, not intersect the previous physical stone surfaces).
 top=[]
 for u in us:
  vals=[m*u+v for l,r,m,v in seg if l-1e-9<=u<=r+1e-9]
  top.append(max(vals) if vals else None)
 for i,z in enumerate(top):
  if z is None:
   prev=next((top[j] for j in range(i-1,-1,-1) if top[j] is not None),None)
   nex=next((top[j] for j in range(i+1,len(top)) if top[j] is not None),None)
   top[i]=max(v for v in (prev,nex) if v is not None)
 # Remove collinear near-identical knots, never lower below old envelope.
 keep=[]
 for u,s in zip(us,top):
  if keep and u-keep[-1][0]<1e-8:
   keep[-1]=(keep[-1][0],max(keep[-1][1],s));continue
  keep.append((u,s))
  while len(keep)>=3:
   a,b,c=keep[-3:]
   lin=a[1]+(c[1]-a[1])*(b[0]-a[0])/(c[0]-a[0])
   if abs(lin-b[1])<1e-8:keep.pop(-2)
   else:break
 return keep

def eval_env(env,u):
 for (a,x),(b,y) in zip(env,env[1:]):
  if a-1e-9<=u<=b+1e-9:return x+(y-x)*(u-a)/(b-a)
 raise ValueError(('envelope',u))
def bbox(p):return min(v[0] for v in p),max(v[0] for v in p),min(v[1] for v in p),max(v[1] for v in p)
def overlap_area(a,b):
 x=bbox(a);y=bbox(b)
 if x[1]<=y[0] or y[1]<=x[0] or x[3]<=y[2] or y[3]<=x[2]:return 0.
 o=a
 for i,u in enumerate(b):
  v=b[(i+1)%len(b)];o=p.clip(o,lambda x:p.cross(u,v,x))
  if not o:return 0.
 return max(0.,p.area(o))

def make(old,c0,cut,d,grade,road_point):
 old_tris=[]
 for k in ('road_0','road_1','road_2','road_3'):
  old_tris+=triangles(old[k],c0,cut,d,cut-1.6)
 env=envelope(old_tris)
 max_old=max(s for u,s in env)
 # Fixed source-independent stitch width derived from actual old envelope,
 # enough for two roughly half-metre stone bands beyond the farthest old edge.
 join=max_old+.86
 rng=random.Random(4610)
 mats={f'road_{i}':Batch() for i in range(4)}
 cuts=[-2.3]
 while cuts[-1]<2.3-1e-8:
  u=min(2.3,cuts[-1]+rng.uniform(.42,.62))
  if 2.3-u<.20:u=2.3
  cuts.append(u)
 count=0
 def v(u,s,z):
  # Exact old-tangent projection for the lower contact and controlled blend
  # to the true continuing road at join. Tiny source curvature is kept.
  lin=world(u,s,z,c0,cut,d,grade)
  t=min(1,max(0,(s-(join-.14))/.14))
  real=road_point(u,s,z)
  return tuple((1-t)*a+t*b for a,b in zip(lin,real))
 for a,b in zip(cuts,cuts[1:]):
  lo=a+.003;hi=b-.003
  uu=[lo]+[u for u,s in env if lo+1e-7<u<hi-1e-7]+[hi]
  low=[eval_env(env,u)+.009 for u in uu]
  mid=[(s+join)/2 for s in low]
  for lower,upper in ((low,[s-.003 for s in mid]),([s+.003 for s in mid],[join-.003]*len(uu))):
   n=len(uu);off=rng.uniform(-.0025,.0025)
   pts=[]
   for h in (False,True):
    for u,s,t in zip(uu,lower,upper):
     pts.extend([v(u,s,p.surface(u,s)+off if h else -.058),v(u,t,p.surface(u,t)+off if h else -.058)])
   N=2*n;f=[]
   for i in range(n-1):
    a=2*i;b=a+2
    f.extend([(a,b,b+1,a+1),(N+a,N+a+1,N+b+1,N+b),(a,N+a,N+b,b),(a+1,b+1,N+b+1,N+a+1)])
   f.extend([(0,1,N+1,N),(N-2,2*N-2,2*N-1,N-1)])
   mats[f'road_{rng.randrange(4)}'].indexed(pts,f);count+=1
 new_tris=[]
 for k,b in mats.items():new_tris+=triangles(b,c0,cut,d,cut-2.)
 overlap=sum(overlap_area(a,b) for a in old_tris for b in new_tris)
 assert overlap<1e-8,overlap
 return mats,join,{'old_projected_triangles_tested':len(old_tris),'seam_projected_triangles_tested':len(new_tris),'projected_overlap_area_m2':overlap,
 'old_outer_envelope_us':env,'old_max_terminal_s_m':max_old,'new_regular_row_start_s_m':join,'seam_stones':count,'joint_clearance_m':.009,
 'source_exact_old_geometry_preserved':True}
