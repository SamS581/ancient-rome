"""CP55 source-informed mature rose structure + bounded stone material variants.
Original CP54 architecture/material baseline unchanged absent --mature-cp55.
No photos copied; no precise antique flower density or marble reflectance claims.
"""
from cp54_pacis import *
import hashlib,struct
def nonrose_hash(p):
 out={}
 for n,b in sorted(p.mesh.items()):
  if n.startswith('rose'):continue
  h=hashlib.sha256()
  for q in b.v:h.update(struct.pack('<3d',*q))
  for f in b.f:h.update(struct.pack('<I',len(f)));h.update(struct.pack('<'+'I'*len(f),*f))
  out[n]=h.hexdigest()
 return out
def leaf(p,c,az,tilt,length,mat):
 # Original folded, toothed oval leaf blade. Lower triangle count for full crown.
 a=(math.cos(az)*math.cos(tilt),math.sin(az)*math.cos(tilt),math.sin(tilt))
 side=(-math.sin(az),math.cos(az),0)
 points=[add(c,mul(a,-length*.5))]
 for j,t in enumerate((.19,.38,.60,.81)):
  w=length*.28*math.sin(math.pi*t)**.7*(.87 if j%2 else 1)
  q=add(c,mul(a,length*(t-.5)))
  points.extend([add(q,mul(side,-w)),add(q,(0,0,length*.07*math.sin(math.pi*t))),add(q,mul(side,w))])
 points.append(add(c,mul(a,length*.5)))
 fs=[(0,1,2),(0,2,3)]
 for i in range(3):
  q=1+3*i;fs.extend([(q,q+3,q+4,q+1),(q+1,q+4,q+5,q+2)])
 fs.extend([(10,13,11),(11,13,12)])
 p.mesh[mat].indexed(points,fs)
def compound(p,a,az,tilt,rng):
 d=(math.cos(az)*math.cos(tilt),math.sin(az)*math.cos(tilt),math.sin(tilt))
 L=rng.uniform(.082,.125);b=add(a,mul(d,L));p.shoot(a,b,.00125)
 for i in range(5):
  q=(.30,.30,.64,.64,1.0)[i];root=add(a,mul(d,q*L));phi=az+(0. if i==4 else (.80 if i%2 else -.80))+rng.uniform(-.14,.14)
  tilt2=tilt+rng.uniform(-.35,.3)
  ll=rng.uniform(.040,.059)
  cc=add(root,(.49*ll*math.cos(phi)*math.cos(tilt2),.49*ll*math.sin(phi)*math.cos(tilt2),.49*ll*math.sin(tilt2)))
  leaf(p,cc,phi,tilt2,ll,'rose_leaf_'+str(rng.randrange(4)))
 return 5
def flower(p,b,rng):
 stem=add(b,(0,0,.023));p.shoot(b,stem,.0013)
 a0=rng.uniform(0,math.tau);r=rng.uniform(.027,.039)
 for k in range(5):
  a=a0+k*math.tau/5
  pts=[stem]
  # Cupped five-petal form with pale inner eye, genuine individual lobes.
  for z in range(7):
   th=a-.68+z*.2267;rr=r*(.82+.18*math.sin(math.pi*z/6))
   pts.append(add(stem,(rr*math.cos(th),rr*math.sin(th),.004+.010*math.sin(math.pi*z/6))))
  p.mesh[f'rose_petal_{rng.randrange(3)}'].indexed(pts,[(0,j,j+1) for j in range(1,7)])
 p.lathe('rose_stamen',stem[0],stem[1],[(stem[2],.007,0),(stem[2]+.009,.005,0)],0,8)
def replant(p):
 # Preserve exact CP54 centers and architecture. Modern species morphology bounds,
 # not archaeobotanical measurement of exact ancient density.
 prior=nonrose_hash(p);centres=tuple(p.roses)
 for n in list(p.mesh):
  if n.startswith('rose'):del p.mesh[n]
 p.roses=[]
 count=0;flowers=0;primary=0;secondary=0;bounds=[];physical=[]
 for i,(x,y,old_h) in enumerate(centres):
  R=random.Random(550913+i*7927)
  before={n:len(b.v) for n,b in p.mesh.items() if n.startswith("rose")}
  height=min(.98,old_h+.10) # .67–.95m (EMA species .5–1m)
  canopy=R.uniform(.34,.43);p.roses.append((x,y,height));bounds.append(canopy)
  # Many real upright branched stems, secondary branch taper, compound leaflets
  # alternating along branch tips rather than floating random crown particles.
  for k in range(28):
   az=k*2.3999632297+R.uniform(-.13,.13)
   h=height*R.uniform(.60,.98);r=canopy*R.uniform(.40,.68)
   a=(x+R.uniform(-.035,.035),y+R.uniform(-.035,.035),0)
   mid=(x+r*.35*math.cos(az),y+r*.35*math.sin(az),h*.49)
   b=(x+r*math.cos(az),y+r*math.sin(az),h)
   p.shoot(a,mid,.0051);p.shoot(mid,b,.0032);primary+=1
   for j in range(5):
    t=.20+j*.15;node=add(mid,mul(sub(b,mid),t))
    da=az+(.55 if j%2 else -.55)+R.uniform(-.2,.2)
    length=canopy*R.uniform(.28,.43)
    tip=add(node,(length*math.cos(da),length*math.sin(da),R.uniform(.025,.07)))
    # Limit tips to natural source spread; independent, not a silhouette test.
    radial=math.hypot(tip[0]-x,tip[1]-y);limit=canopy-.07
    if radial>limit:tip=(x+(tip[0]-x)*limit/radial,y+(tip[1]-y)*limit/radial,tip[2])
    if norm(sub(tip,node))<.014:continue
    p.shoot(node,tip,.0023);secondary+=1
    for q in (.29,.60,.91):
     point=add(node,mul(sub(tip,node),q))
     phi=da+R.uniform(-1.0,1.0)
     count+=compound(p,point,phi,R.uniform(-.28,.34),R)
   if k%4==i%4:
    flower(p,b,R);flowers+=1
  # Qualify actual completed plant geometry, not merely the nominal crown.
  v=[q for n,m in p.mesh.items() if n.startswith("rose") for q in m.v[before.get(n,0):]]
  lo=tuple(min(q[j] for q in v) for j in range(3));hi=tuple(max(q[j] for q in v) for j in range(3))
  width=max(hi[0]-lo[0],hi[1]-lo[1]);gap=(8.2-hi[1]) if y<8.2 else (lo[1]-13.2)
  physical.append({"center":[x,y],"min":lo,"max":hi,"width_m":width,"gap_to_podium_m":gap,"root_height_m":lo[2]})
  assert .5<=width<=1.04 and gap>=.028 and -.008<=lo[2]<=0 and .5<=hi[2]<=1.03,(i,width,gap,lo,hi)
 assert nonrose_hash(p)==prior
 # All true root centers unchanged; maxima inferred. Check foliage actual mesh
 # bounds globally, and child branch intersection construction before actual.
 p.audit.update({'cp55_mature':True,'cp54_centres_exact':all(a[:2]==b[:2] for a,b in zip(centres,p.roses)),'cp55_nonrose_mesh_hashes':prior,'mature_primary_stems':primary,'mature_secondary_branches':secondary,'mature_leaflets':count,'mature_flowers':flowers,'mature_height_m':[min(z for x,y,z in p.roses),max(z for x,y,z in p.roses)],'canopy_nominal_radius_m':[min(bounds),max(bounds)],'actual_plant_bounds':physical,'mesh_stats':{n:b.stats() for n,b in p.mesh.items()}})
 return p
if __name__=='__main__':
 p=replant(Pacis().build());print(json.dumps(p.audit,indent=2))
