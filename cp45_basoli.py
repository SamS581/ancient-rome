"""Source-analog tightly fitted polygonal basoli on unchanged CP42 road.
Road curve/grade/material/curbs unchanged. Pattern and joints inferred."""
from math import sqrt,ceil,hypot
from collections import Counter
import random
from geometry import Batch
import cp42_context as base
U0,U1=-2.3,2.3
S0,S1=-22.,base.END
PITCH=.565
ROW=PITCH*sqrt(3)/2
JOINT=.003
BEVEL=.005
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def area(p):return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2 if len(p)>2 else 0.
def clip(poly,fn):
 if not poly:return []
 result=[];prev=poly[-1];v=fn(prev)
 for curr in poly:
  w=fn(curr)
  if (v>=-1e-12)!=(w>=-1e-12):
   f=v/(v-w);result.append((prev[0]+f*(curr[0]-prev[0]),prev[1]+f*(curr[1]-prev[1])))
  if w>=-1e-12:result.append(curr)
  prev=curr;v=w
 return result
def inset(poly,dist):
 p=poly
 for i,a in enumerate(poly):
  b=poly[(i+1)%len(poly)];d=hypot(b[0]-a[0],b[1]-a[1])
  p=clip(p,lambda x:cross(a,b,x)-dist*d)
  if not p:return []
 return p
def clean(p):
 q=[]
 for a in p:
  if not q or hypot(a[0]-q[-1][0],a[1]-q[-1][1])>1e-7:q.append(a)
 if len(q)>2 and hypot(q[0][0]-q[-1][0],q[0][1]-q[-1][1])<1e-7:q.pop()
 return q
def cells():
 rng=random.Random(4500);rows=[]
 for j in range(ceil((S1-S0)/ROW)+5):
  ss=S0+(j-2)*ROW;row=[]
  for i in range(ceil((U1-U0)/PITCH)+5):
   uu=U0+(i-2+.5*(j%2))*PITCH
   row.append((uu+rng.uniform(-.19,.19),ss+rng.uniform(-.19,.19)))
  rows.append(row)
 for j,row in enumerate(rows):
  for i,(x,y) in enumerate(row):
   if x<U0-.65 or x>U1+.65 or y<S0-.65 or y>S1+.65:continue
   p=[(U0,S0),(U1,S0),(U1,S1),(U0,S1)]
   for jj in range(max(0,j-3),min(len(rows),j+4)):
    for ii in range(max(0,i-3),min(len(rows[jj]),i+4)):
     if ii==i and jj==j:continue
     a,b=rows[jj][ii];dx=a-x;dy=b-y
     if dx*dx+dy*dy>2.4:continue
     midx=(a+x)/2;midy=(b+y)/2
     p=clip(p,lambda v:dx*(midx-v[0])+dy*(midy-v[1]))
     if not p:break
    if not p:break
   p=clean(p)
   if len(p)>=3 and area(p)>1e-7:yield p
def surface(u,s):return .012-.012*(abs(u)/2.3)**2
def road_point(u,s,z):
 if s<=base.CUT:return (u,s,z)
 return base.road_point(u,s,z)
def build_surface():
 rng=random.Random(4501);batches={f'road_{i}':Batch() for i in range(4)}
 sizes=[];sides=Counter();recover=trim=0.;small=infill=0
 for p in cells():
  ar=area(p);recover+=ar
  q=clean(inset(p,JOINT));r=clean(inset(p,JOINT+BEVEL))
  if len(q)<3 or area(q)<1e-7:small+=1;continue
  equal=len(q)==len(r) and area(r)>1e-6
  if equal:
   best=min(range(len(r)),key=lambda j:sum(hypot(q[i][0]-r[(i+j)%len(r)][0],q[i][1]-r[(i+j)%len(r)][1]) for i in range(len(q))))
   r=r[best:]+r[:best]
   equal=max(hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(q,r))<.065
  sizes.append(ar);sides[len(p)]+=1;trim+=area(q)
  off=rng.uniform(-.0035,.0035)
  def vtop(pt,offset=0):
   u,s=pt;return road_point(u,s,surface(u,s)+off+offset)
  n=len(q)
  verts=[road_point(u,s,-.058) for u,s in q]+[vtop(t,-BEVEL if equal else 0.) for t in q]
  faces=[tuple(range(n-1,-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  if equal:
   verts.extend(vtop(t) for t in r)
   faces.extend([(i+n,(i+1)%n+n,(i+1)%n+2*n,i+2*n) for i in range(n)])
   c=(sum(u for u,s in r)/n,sum(s for u,s in r)/n)
   verts.append(vtop(c,.0015));faces.extend([(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)])
  else:
   infill+=1;faces.append(tuple(range(n,2*n)))
  batches[f'road_{rng.randrange(4)}'].indexed(verts,faces)
 target=(U1-U0)*(S1-S0)
 assert abs(recover-target)<1e-5,(recover,target)
 assert trim/target>.96
 audit={'source_analogue':True,'nominal_pitch_m':PITCH,'seed_jitter_m':.19,'joint_m':2*JOINT,'bevel_m':BEVEL,
 'unwarped_corridor_area_m2':target,'voronoi_partition_area_m2':recover,'physical_plan_inset_area_m2':trim,
 'physical_pavers':len(sizes),'source_like_5_or_6_sides':sides[5]+sides[6],'side_histogram':dict(sides),
 'tiny_border_slivers_bedding_only':small,'nonbeveled_edge_cells':infill,
 'median_unwarped_cell_area_m2':sorted(sizes)[len(sizes)//2],'source_exact_local_pattern_claim':False,'actual_route_claim':False}
 return batches,audit
def replace(meshes,audit,expected):
 old={k:base.exact_mesh_sha(v) for k,v in meshes.items()};assert old==expected
 new,info=build_surface()
 assert set(new)=={'road_0','road_1','road_2','road_3'}
 meshes.update(new)
 unchanged={k:base.exact_mesh_sha(v) for k,v in meshes.items() if k not in new}
 assert unchanged=={k:v for k,v in old.items() if k not in new}
 info['untouched_mesh_sha256']=unchanged;info['old_road_hashes']={k:old[k] for k in new};info['new_road_hashes']={k:base.exact_mesh_sha(v) for k,v in new.items()}
 audit['cp45']=info
 return meshes,audit
def probes():
 for i in range(123):
  s=S0+.25+i*(S1-S0-.5)/122
  for u in (-2.15,-1.7,-1.1,-.55,0,.55,1.1,1.7,2.15):
   x,y,z=road_point(u,s,surface(u,s))
   yield (x,y,z,u,s)
