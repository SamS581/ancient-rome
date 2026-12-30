"""Source-informed east-face masonry and physical incised Latin relief.
Original structural gate and road unchanged; no modern weathering transplanted.
"""
from pathlib import Path
import hashlib, json, zlib, math, random
from collections import Counter
from geometry import Batch
import cp40_gate as q
import cp42_context as ctx

ASSET=Path(__file__).parent/'assets/cp47-source'
X0,Z0=-.94,7.257
PIX=.001
W,H=1880,550
FRONT=-1.224
BACK=-1.185
CUT=.006
STEP=.002
def relief():
 d=zlib.decompress((ASSET/'incised-depth.u8.zlib').read_bytes())
 meta=json.loads((ASSET/'relief-layout.json').read_text())
 assert len(d)==W*H and hashlib.sha256(d).hexdigest()==meta['depth_sha256']
 def sample(x,z):
  u=(x-X0)/PIX-.5;v=(Z0+H*PIX-z)/PIX-.5
  if not (0<=u<W-1 and 0<=v<H-1):return 0.
  i,j=math.floor(u),math.floor(v);a,b=u-i,v-j
  return CUT/255*((1-b)*((1-a)*d[j*W+i]+a*d[j*W+i+1])+b*((1-a)*d[(j+1)*W+i]+a*d[(j+1)*W+i+1]))
 return sample

def axis(a,b,s,t):
 c=max(a,s);d=min(b,t)
 if d<=c:return [a,b]
 n=max(1,math.ceil((d-c)/STEP))
 v=[a]+[c+i*(d-c)/n for i in range(n+1)]+[b]
 return [x for i,x in enumerate(v) if i==0 or x-v[i-1]>1e-9]

def carved_box(batch,a,b,c,d,sample):
 # A closed manifold front skin prism; V-section depth sampled from original
 # procedural field; each block independently retains its existing boundaries.
 xs=axis(a,b,X0,X0+W*PIX);zs=axis(c,d,Z0,Z0+H*PIX)
 nx,nz=len(xs),len(zs);v=[(x,FRONT+sample(x,z),z) for z in zs for x in xs];f=[]
 for j in range(nz-1):
  for i in range(nx-1):
   k=j*nx+i;f.append((k,k+1,k+nx+1,k+nx))
 border=list(range(nx))+[j*nx+nx-1 for j in range(1,nz)]+[(nz-1)*nx+i for i in range(nx-2,-1,-1)]+[j*nx for j in range(nz-2,0,-1)]
 k=len(v)
 v.extend((v[i][0],BACK,v[i][2]) for i in border);v.append(((a+b)/2,BACK,(c+d)/2));center=len(v)-1
 for j,i in enumerate(border):
  l=(j+1)%len(border);f.append((i,border[l],k+l,k+j));f.append((k+j,k+l,center))
 edge=Counter(tuple(sorted((u,w))) for face in f for u,w in zip(face,face[1:]+face[:1]))
 assert set(edge.values())=={2},'new carved component must be closed manifold'
 batch.indexed(v,f)
 return {'vertices':len(v),'faces':len(f),'cut_vertices':sum(p[1]>FRONT+1e-10 and p[1]<BACK-1e-10 for p in v),'max_cut_m':max(p[1]-FRONT for p in v[:nx*nz])}

def affected_boxes(b):
 i=0
 while i+7<len(b.v):
  v=b.v[i:i+8]
  if (all(abs(p[1]-FRONT)<1e-9 and p[2]>q.CROWN+.68-1e-8 for p in v[:4]) and
      all(abs(p[1]-BACK)<1e-9 for p in v[4:]) and
      len({round(p[0],9) for p in v})==2 and len({round(p[2],9) for p in v})==2):
   a=min(p[0] for p in v);c=min(p[2] for p in v);bb=max(p[0] for p in v);d=max(p[2] for p in v)
   if a<X0+W*PIX and bb>X0 and c<Z0+H*PIX and d>Z0:
    yield i,a,bb,c,d
   i+=8
  else:i+=1

def spandrel_band(b,a,bb,zlo,zhi,r):
 def h(x):
  return max(zlo,q.SPRING+math.sqrt(max(0,r*r-x*x))+.005 if abs(x)<r else q.SPRING+.005)
 knots=sorted({a,bb,*[x for x in (-r,r) if a<x<bb]})
 xs=[knots[0]]
 for l,u in zip(knots,knots[1:]):
  n=max(1,math.ceil((u-l)/.036));xs.extend(l+(u-l)*i/n for i in range(1,n+1))
 low=[h(x) for x in xs]
 # Conservative analytic separation against the original 17-segment radial
 # exterior polygon, testing every break point of both piecewise lines.
 oldr=q.R+.68
 outer=sorted((oldr*math.cos(math.pi*i/17),q.SPRING+oldr*math.sin(math.pi*i/17)) for i in range(18))
 from bisect import bisect_right
 def interp(arr,x):
  j=min(len(arr)-2,max(0,bisect_right([p[0] for p in arr],x)-1))
  (u,v),(w,t)=arr[j:j+2];return v+(x-u)*(t-v)/(w-u)
 lower=list(zip(xs,low))
 lo=max(a,-oldr);hi=min(bb,oldr)
 if lo<=hi:
  for x in [lo,hi,*[x for x,z in outer+lower if lo<x<hi]]:
   assert interp(lower,x)>=interp(outer,x)+.001,'spandrel must not overlap true old ring polygon'
 assert max(low)<zhi+1e-9
 v=[(x,y,z) for y in (FRONT,BACK) for zlist in (low,[zhi]*len(xs)) for x,z in zip(xs,zlist)]
 n=len(xs);f=[]
 for i in range(n-1):
  f.extend(((i,i+1,n+i+1,n+i),(2*n+i,3*n+i,3*n+i+1,2*n+i+1),(i,2*n+i,2*n+i+1,i+1),(n+i,n+i+1,3*n+i+1,3*n+i)))
 f.extend(((0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)))
 b.indexed(v,f)
 return [(a+bb)/2,-1.25,(h((a+bb)/2)+zhi)/2]
def add(meshes,audit):
 old={k:ctx.exact_mesh_sha(v) for k,v in meshes.items()};sample=relief()
 edited=[];proof=[];new_faces=0;retained={}
 for k,b in meshes.items():
  if not k.startswith('trav_'):continue
  blocks=list(affected_boxes(b));cut_ids={i+j for i,*_ in blocks for j in range(8)}
  if not blocks:continue
  kept=[f for f in b.f if not set(f)&cut_ids]
  dropped=[f for f in b.f if set(f)&cut_ids]
  assert len(dropped)==6*len(blocks) and all(set(f)<=cut_ids for f in dropped)
  b.f=kept
  retained[k]={"retained_original_faces":len(kept),"removed_original_faces":len(dropped),"retained_original_indexed_face_sha256":hashlib.sha256(repr(kept).encode()).hexdigest(),"retained_original_vertex_count":len(b.v),"retained_original_vertex_sha256":hashlib.sha256(repr(b.v).encode()).hexdigest()}
  for i,a,bb,c,d in blocks:
   physical=carved_box(b,a,bb,c,d,sample)
   edited.append({'material':k,'old_bounds_xz':[a,c,bb,d],**physical})
   # Independent predeclared per-component cut oracle: identify deepest
   # modeled interior and a nearby no-letter pixel from field, not render.
   xs=axis(a,bb,X0,X0+W*PIX);zs=axis(c,d,Z0,Z0+H*PIX)
   prospects=[(sample(x,z),x,z) for x in xs[1:-1] for z in zs[1:-1]]
   if prospects:
    dep,x,z=max(prospects)
    if dep>.0007:proof.append([k,x,z,dep])
    dep,x,z=min(prospects)
    if dep==0:proof.append([k,x,z,0.])
 rng=random.Random(4701);probes=[];r=q.R+.68+.006
 for j,(lo,hi) in enumerate(zip([q.SPRING,5.11,5.66,6.21,6.76],[5.11,5.66,6.21,6.76,q.CROWN+.68])):
  zlo,zhi=lo+.004,hi-.004
  radial=max(0,zhi-q.SPRING-.005);limit=math.sqrt(max(0,r*r-radial*radial)) if radial<r else 0.
  cur=-q.PIER_OUT+(0. if j%2==0 else -.55)
  while cur<q.PIER_OUT:
   right=min(q.PIER_OUT,cur+rng.uniform(1.05,1.43));a=max(-q.PIER_OUT,cur)+.004;bb=right-.004
   for u,w in ((a,min(bb,-limit-.001)),(max(a,limit+.001),bb)):
    if w-u<.035:continue
    k='trav_'+str(rng.randrange(7));center=spandrel_band(meshes[k],u,w,zlo,zhi,r)
    probes.append([k,center[0],center[2],FRONT]);new_faces+=1
   cur=right
 assert len(edited)>=2 and new_faces>=12
 unchanged={k:v for k,v in old.items() if not k.startswith('trav_')}
 assert {k:ctx.exact_mesh_sha(meshes[k]) for k in unchanged}==unchanged
 info={'source_relative_epigraphy_not_exact_original':True,'source_relative_spandrel_only':True,'east_face_only':True,'old_non_travertine_meshes_exact':unchanged,
       'physical_cut_cap_m':CUT,'old_attic_block_only_replaced':retained,'ring_conservative_polygon_nonoverlap':True,'edited_attic_boxes':edited,'new_spandrel_stones':new_faces,'cut_probe_oracle':proof,'spandrel_probe_oracle':probes,'prior_geometry_gates_retained':True}
 audit['cp47_gate_face']=info;return meshes,audit
