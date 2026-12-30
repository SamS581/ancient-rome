"""Bounded dry Claudianum eastern nymphaeum source-relative local scene.
Not a surveyed whole 167m facade, no historical operational water assertion.
"""
from dataclasses import dataclass,field
from collections import defaultdict,Counter
from pathlib import Path
from math import sin,cos,pi,sqrt,atan2
import json,math
ROOT=Path(__file__).parent
TOP=11.8 # >11m published; 11.8m specifically inferred
BASE=.48 # inferred partial exposure of documented rusticated tufa foundation
LEFT,RIGHT=-38.0,36.0
BACK=10.5
CAMERAS={
 'nym48-primary':dict(position=(-5.0,-24.0,1.65),target=(-1.5,0,5.8),fov=79),
 'nym48-translated':dict(position=(-3.0,-24.0,1.65),target=(.5,0,5.8),fov=79),
}
@dataclass(frozen=True)
class Niche:
 name:str;c:float;w:float;depth:float;spring:float;rise:float;throat:float;major:bool
 @property
 def a(self):return self.c-self.w/2
 @property
 def b(self):return self.c+self.w/2
@dataclass
class Mesh:
 v:list=field(default_factory=list);f:list=field(default_factory=list);uv:list=field(default_factory=list)
 def indexed(self,vs,fs):
  k=len(self.v);self.v.extend(vs)
  for f in fs:
   if len(f)>=3:
    self.f.append(tuple(k+i for i in f))
 def stats(self):return dict(vertices=len(self.v),faces=len(self.f),triangles=sum(len(f)-2 for f in self.f))

def configure():
 # Rounded within source relative picks; exact dimension not surveyed.
 source=json.loads((ROOT/'proof/cp48-candidate/source-plan-relative-picks.json').read_text())
 records={a['name']:a for a in source['major_niches']}
 major=[Niche('north_inner_round',-24.9,10.3,5.5,5.75,4.7,0,True),
        Niche('center',0,14.6,7.5,5.9,5.2,2.35,True),
        Niche('south_inner_round',22.,10.8,5.4,5.75,4.7,0,True)]
 deviations=[]
 for q in major:
  a=records[q.name]
  deviations.append(dict(name=q.name,center_error_m=abs(q.c-a['center_relative_to_central_m']),
                         width_error_m=abs(q.w-a['width_m']),depth_error_m=abs(q.depth-a['back_depth_m'])))
  assert max(deviations[-1][k] for k in ('center_error_m','width_error_m','depth_error_m'))<.12
 small=[]
 # Minor intervening scallops visible in source plan. Sizes and heights inferred.
 for qa,qb,count in zip(major,major[1:],(5,4)):
  gap=qb.a-qa.b
  for j in range(count):
   c=qa.b+(j+1)*gap/(count+1);w=min(1.35,gap/(count+1)*.73)
   small.append(Niche(f'{qa.name}_small_{j+1}',c,w,.48*w,3.15,.50*w,0,False))
 niches=sorted(major+small,key=lambda n:n.c)
 for q in niches:assert LEFT<q.a<q.b<RIGHT and q.spring+q.rise<TOP-.35 and .5<q.depth<BACK-.5
 for a,b in zip(niches,niches[1:]):assert a.b+.28<b.a,(a,b)
 return niches,deviations

def box(m,a,b,y0,y1,z0,z1):
 if b<=a+1e-7 or y1<=y0+1e-7 or z1<=z0+1e-7:return
 vs=[(x,y,z) for z in (z0,z1) for x,y in ((a,y0),(b,y0),(b,y1),(a,y1))]
 m.indexed(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def ext(m,ps,y0,y1):
 n=len(ps)
 if y1<=y0 or n<3:return
 v=[(x,y,z) for y in (y0,y1) for x,z in ps]
 m.indexed(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def prism(m,p,z0,z1):
 n=len(p);v=[(x,y,z) for z in (z0,z1) for x,y in p]
 m.indexed(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])

def arch_z(q,x):return q.spring+q.rise*sqrt(max(0.,1-((x-q.c)/(q.w/2))**2))
def wall_path(q,i,N,off=0.):
 # Circular/elliptic plan exedra, behind the rectangular central throat.
 r=q.w/2;d=q.depth-q.throat;t=pi*i/N
 return (q.c+(r+off)*cos(t),q.throat+(d+off)*sin(t))
def wall_strip(m,q,z0,z1,N=48):
 for i in range(N):
  p,q1=wall_path(q,i,N),wall_path(q,i+1,N)
  u,v=wall_path(q,i,N,.25),wall_path(q,i+1,N,.25)
  prism(m,[p,q1,v,u],z0,z1)
 if q.throat:
  box(m,q.a-.25,q.a,0,q.throat,z0,z1)
  box(m,q.b,q.b+.25,0,q.throat,z0,z1)
def conch_shell(m,q,N=48,M=15):
 # Bounded real closed shell: same elliptical crown as the source-relative
 # face throat, no arbitrary hollow floating roof. Exact phase height unknown.
 r=q.w/2;d=q.depth-q.throat;vs=[];fs=[]
 for thick in (0.,.24):
  for j in range(M):
   a=(pi/2)*j/M
   for i in range(N+1):
    t=pi*i/N
    vs.append((q.c+(r+thick)*cos(a)*cos(t),q.throat+(d+thick)*cos(a)*sin(t),q.spring+(q.rise+thick)*sin(a)))
  vs.append((q.c,q.throat,q.spring+q.rise+thick))
 block=M*(N+1)+1;pole=block-1
 for layer in (0,block):
  for j in range(M-1):
   for i in range(N):
    k=layer+j*(N+1)+i;fs.append((k,k+1,k+N+2,k+N+1))
  for i in range(N):
   k=layer+(M-1)*(N+1)+i;fs.append((k,k+1,layer+pole))
 # Both external shell boundaries attached to inner shell. Use rim around
 # spring-index row and the two sides ending at crown.
 border=list(range(N+1))+[j*(N+1)+N for j in range(1,M)]+[pole]+[j*(N+1) for j in range(M-1,0,-1)]
 for i,a in enumerate(border):
  b=border[(i+1)%len(border)];fs.append((a,b,b+block,a+block))
 edges=Counter(tuple(sorted((a,b))) for f in fs for a,b in zip(f,f[1:]+f[:1]))
 assert set(edges.values())=={2}
 m.indexed(vs,fs)
 if q.throat:
  # A physical elliptical barrel vault across the central rectilinear room.
  for i in range(N):
   a=pi*i/N;b=pi*(i+1)/N
   p=[(q.c+(r+off)*cos(t),q.spring+(q.rise+off)*sin(t)) for off,t in ((0,a),(.24,a),(.24,b),(0,b))]
   ext(m,p,0,q.throat)
def spandrel(m,q,N=48):
 # Cut actual masonry core to the OUTER vault shell, not duplicate the
 # interior arch face. This fixes the three central crown first-hit failures
 # found by unchanged independent mesh rays. Match the physical rim vertices
 # and only clip the rim to the neighboring full-depth piers.
 r=q.w/2+.24;rise=q.rise+.24
 if q.throat:
  ts=[pi*i/N for i in range(N+1)]
 else:
  M=15 if q.major else 9
  ts=[(pi/2)*j/M for j in range(2*M+1)]
 outer=sorted((q.c+r*cos(t),q.spring+rise*sin(t)) for t in ts)
 def h(x):
  for (a,z),(b,w) in zip(outer,outer[1:]):
   if a-1e-9<=x<=b+1e-9:return z+(w-z)*(x-a)/(b-a)
  raise AssertionError(('outer vault envelope',x))
 xs=[q.a,*[x for x,z in outer if q.a<x<q.b],q.b]
 for x,u in zip(xs,xs[1:]):
  ext(m,[(x,h(x)),(u,h(u)),(u,TOP),(x,TOP)],0,BACK)

def build():
 niches,dev=configure();m=defaultdict(Mesh)
 # Local supported compact floor; no precise ancient paving/grade assertion.
 box(m['ground'],LEFT-6,RIGHT+6,-42,BACK+4,-.22,0)
 # Foundation recorded as concrete faced with rusticated tufa. Only a
 # modest inferred exposed foundation zone; no assumption modern exposure.
 box(m['foundation'],LEFT,RIGHT,-.05,BACK,-.12,BASE)
 x=LEFT
 for q in niches:
  box(m['brick_front'],x,q.a,0,BACK,BASE,TOP)
  # Deep dead-end recess and physical backing, no invented rear chambers.
  box(m['brick_backing'],q.a,q.b,q.depth+.24,BACK,BASE,TOP)
  spandrel(m['brick_front'],q)
  # Material distinction uses the exact same geometric volume in both modes;
  # dry lower cavity surfaces can take a source-adornment hypothesis only.
  mid=3.45 if q.major else BASE
  if mid>BASE:wall_strip(m[q.name+'_lower'],q,BASE,mid)
  wall_strip(m[q.name+'_wall'],q,mid,q.spring,N=48 if q.major else 18)
  conch_shell(m[q.name+'_vault'],q,N=48 if q.major else 18,M=15 if q.major else 9)
  x=q.b
 box(m['brick_front'],x,RIGHT,0,BACK,BASE,TOP)
 # Foundation facing blocks at documented material scale only (course and
 # exposure inferred). Back faces embedded in existing physical substrate.
 x=LEFT
 while x<RIGHT-.001:
  end=min(x+1.22,RIGHT);box(m['tufa_face'],x+.007,end-.007,-.095,-.038,.015,BASE-.008);x=end
 # Niche floor support is foundation top, not a claimed ancient walk.
 audit={'source_relative_major_deviations':dev,'niches':[vars(q) for q in niches],
        'estimated_local_scene_width_m':RIGHT-LEFT,'source_facade_reported_approx_m':167,'modeled_height_m_inferred':TOP,
        'source_height_lower_bound_m':11.,'foundation_exposed_height_inferred_m':BASE,'dry_only':True,
        'no_temple_statues_or_portico':True,'connected_route_claim':False,
        'mesh_by_material':{k:v.stats() for k,v in m.items()}}
 return m,audit
def planned_checks():
 niches,_=configure();r=[]
 # Rays into dead-end recesses and upward at the exact front layers.
 for q in niches:
  for z in (BASE+.20,BASE+1.10):
   r.append(('recess_depth',(q.c,-.6,z),(0,1,0),q.depth+.9,q.depth,.08,q.name))
  for xn in (-.55,0.,.55):
   x=q.c+xn*q.w/2; y=.06
   f=1-xn*xn
   if not q.throat:f-=(y/(q.depth-q.throat))**2
   expected=q.spring+q.rise*sqrt(max(0,f))
   r.append(('vault_crown',(x,y,BASE+.8),(0,0,1),TOP,expected,.10,q.name))
  # True supported floor immediately within finished recess.
  r.append(('niche_floor',(q.c,min(.6,q.depth*.3),1.65),(0,0,-1),2,BASE,.02,q.name))
 for a,b in zip(niches,niches[1:]):
  x=(a.b+b.a)/2
  r.append(('front_pier',(x,-.6,1.65),(0,1,0),2,0.,.02,'brick_front'))
 for cam in CAMERAS.values():
  x,y,z=cam['position']
  r.append(('observer_center',(x,y,z),(0,0,-1),2,0.,.02,'ground'))
  for j in range(8):
   a=pi*j/4;dx,dy=cos(a),sin(a)
   r.append(('observer_foot',(x+.30*dx,y+.30*dy,z),(0,0,-1),2,0.,.02,'ground'))
   for h in (.4,1.65,2.0):r.append(('observer_body',(x,y,h),(dx,dy,0),.35,None,0.,'clear'))
 return r
if __name__=='__main__':
 m,a=build();print(json.dumps(a,indent=2));print('planned actual probes',len(planned_checks()))
