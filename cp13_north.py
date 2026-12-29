"""North axial portal interpretation; arch ratio from Coner and Roman
floor thickness/plaster evidence. No invented precise figured stucco."""
import math,random
from collections import defaultdict
import geometry as g
S=20*g.PITCH
R=g.ARCH_R*8.5/7.4
H=g.LEVELS[0]['opening']
SPR=H-R
RO=R+.52
def build(source_annular=False):
 a=g.Scene("cp5")
 a.rng=random.Random(139601)
 z=0.;top=H+g.HAUNCH;half=g.PITCH/2
 # Separate replacement geometry only for northern first-order bay.
 for x0,x1,z1 in [(-half,-RO,top),(RO,half,top),(-RO,-R,SPR),(R,RO,SPR)]:
  a.courses(S,x0,x1,z,z1,-g.THICK,0.)
 for j in range(20):
  t0=j*math.pi/20+.001;t1=(j+1)*math.pi/20-.001
  a.extrude(S,[(R*math.cos(t1),SPR+R*math.sin(t1)),(R*math.cos(t0),SPR+R*math.sin(t0)),(RO*math.cos(t0),SPR+RO*math.sin(t0)),(RO*math.cos(t1),SPR+RO*math.sin(t1))],-g.THICK,.018,a.stone())
  t0=j*math.pi/20;t1=(j+1)*math.pi/20;x0=RO*math.cos(t1);x1=RO*math.cos(t0);zz0=SPR+RO*math.sin(t1);zz1=SPR+RO*math.sin(t0)
  a.extrude(S,[(x0+.003,zz0+.008),(x1-.003,zz1+.008),(x1-.003,top-.008),(x0+.003,top-.008)],-g.THICK,0.,a.stone())
 a.arch_band_detail(S,SPR,R,RO,0.)
 mesh=defaultdict(g.Batch)
 for n,b in a.mesh.items():mesh["north_new_"+n].indexed(b.v,b.f)
 b=Portal(mesh)
 b.threshold_and_floor(); b.stucco();b.jambs()
 if source_annular:
  old=defaultdict(g.Batch);orig=Portal(old);orig.inner_finish()
  for k,v in old.items():mesh['survey_original_'+k]=v
  import cp15_annular as survey
  newer=defaultdict(g.Batch);replacement=Portal(newer)
  replacement.inner_finish([(-survey.R1-survey.THICK,-survey.R1),(-survey.R2-survey.THICK,-survey.R2)])
  for k,v in newer.items():mesh['survey_new_'+k]=v
  b.count.update(orig.count)
 else:b.inner_finish()
 stats={n:q.stats() for n,q in mesh.items()}
 for q in mesh.values():
  assert all(math.isfinite(x) for p in q.v for x in p)
  assert all(len(f)>=3 and all(0<=i<len(q.v) for i in f) for f in q.f)
 return mesh,{"selected":False,"source_ratio":8.5/7.4,"modeled_adjacent_width_m":2*g.ARCH_R,"modeled_north_clear_width_m":2*R,"width_surveyed":False,"source_caveats":"Coner antiquarian relative measurement, exact Flavian aperture/grade uncertain; panels and stone finish inference","count":dict(b.count),"mesh_stats":stats,"vertices":sum(q['vertices'] for q in stats.values()),"triangles":sum(q['triangles'] for q in stats.values())}
class Portal:
 def __init__(self,mesh):self.mesh=mesh;self.count=defaultdict(int);self.rng=random.Random(132026)
 def face(self,pts,fs,mat):self.mesh['north_'+mat].indexed(pts,fs)
 def block(self,s0,s1,d0,d1,z0,z1,mat,join=.003,bevel=.009):
  # Substantial backing; inset rounded upper arris, exact block size inferred.
  def ring(j,z):return [g.map_oval(s,d,z) for s,d in [(s0+j,d0+j),(s1-j,d0+j),(s1-j,d1-j),(s0+j,d1-j)]]
  p=ring(0,z0)+ring(join,z1-bevel)+ring(join+bevel,z1)
  f=[(3,2,1,0),(8,9,10,11),*((k+i,k+(i+1)%4,k+(i+1)%4+4,k+i+4) for k in (0,4) for i in range(4))]
  self.face(p,[tuple(reversed(q)) for q in f],mat)
 def threshold_and_floor(self):
  # Actual original travertine paving and 0.45/0.90m thickness are reported
  # by PArCo excavations in southern sectors; northern details inferred.
  # Place floors atop older simplified bedding, not z-fighting.
  for ring,(d0,d1,thickness) in enumerate([(-.13,.44,.45),(-2.7,-.13,.45),(-5.8,-2.7,.45),(-7.75,-5.8,.90),(-10.3,-7.75,.45),(-11.0,-10.3,.45)]):
   nr=max(1,round((d1-d0)/1.16))
   for k in range(nr):
    low=d0+(d1-d0)*k/nr;high=d0+(d1-d0)*(k+1)/nr
    # Extend across 7 bays to make actual circumferential vista coherent;
    # beneath existing structural piers, no claim about exposed slab layout.
    extent=3.5*g.PITCH
    # Source-derived substantial rectangular blocks; layout and finish inferred.
    count=round(2*extent/1.65);cuts=[-extent]+[-extent+2*extent*i/count+self.rng.uniform(-.12,.12) for i in range(1,count)]+[extent]
    if ring==0:cuts=[-R,R] # only portal threshold, no exterior surface overlap
    for s0,s1 in zip(cuts,cuts[1:]):
     # Floor top slightly above old mortar and at existing threshold grade.
     z=.006+self.rng.uniform(-.002,.003) if ring else .008
     self.block(S+s0,S+s1,low,high,z-thickness,z,'floor_'+str(self.rng.randrange(7)),join=.0035,bevel=.007)
     self.count['substantial_travertine_blocks']+=1
     self.count[('thickness_90cm' if thickness==.90 else 'thickness_45cm')]+=1
  # Crepidoma outside unchanged; two existing physical steps at -.24 and 0.
 def surf(self,r,t,d,pro=0.):
  # Inward relief projects from arch intrados into passage; avoid facets.
  return g.map_oval(S+(r-pro)*math.cos(t),d,SPR+(r-pro)*math.sin(t))
 def band(self,r,t0,t1,d0,d1,mat,pro=.0):
  n=max(1,math.ceil((t1-t0)*r/.09))
  for j in range(n):
   a=t0+(t1-t0)*j/n;b=t0+(t1-t0)*(j+1)/n
   p=[self.surf(r,a,d0,pro),self.surf(r,b,d0,pro),self.surf(r,b,d1,pro),self.surf(r,a,d1,pro)]
   self.face(p,[(0,1,2,3)],mat)
 def rail(self,r,t0,t1,d0,d1,mat,depth=.023):
  n=max(1,math.ceil((t1-t0)*r/.085))
  for j in range(n):
   a=t0+(t1-t0)*j/n;b=t0+(t1-t0)*(j+1)/n
   p=[self.surf(r,a,d0),self.surf(r,b,d0),self.surf(r,b,d1),self.surf(r,a,d1)]
   q=[self.surf(r,a,d0,depth),self.surf(r,b,d0,depth),self.surf(r,b,d1,depth),self.surf(r,a,d1,depth)]
   self.face(p+q,[(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
 def stucco(self):
  # Met 60.708(10) Caylus after da Udine shows shallow raised framed curved
  # panels, rosettes at junctions and beaded ornament. Recreate framework
  # only, leaving unknown figural centers blank. No exact position claim.
  # Existing faceted arch has 20 sectors; conservative radial offset
  # exceeds its sagitta to prevent collision and preserve continuous lining.
  r=R-.045
  self.band(r,0,math.pi,-2.68,-.035,'stucco_base')
  ts=[0.,math.pi*.20,math.pi*.40,math.pi*.60,math.pi*.80,math.pi]
  ds=[-2.62,-1.78,-.90,-.08]
  for k,(a,b) in enumerate(zip(ts,ts[1:])):
   for j,(d0,d1) in enumerate(zip(ds,ds[1:])):
    # Four borders distinctly articulated, not drawn textures.
    da=.035/r;dd=.038
    self.rail(r,a+da,b-da,d0+dd,d0+dd+.042,'stucco_trim',.029)
    self.rail(r,a+da,b-da,d1-dd-.042,d1-dd,'stucco_trim',.029)
    for t in [a+da,b-da-.017]:
     self.rail(r,t,t+.017,d0+dd,d1-dd,'stucco_trim',.025)
    self.rail(r,a+.105/r,b-.105/r,d0+.105,d0+.128,'stucco_inner',.017)
    self.rail(r,a+.105/r,b-.105/r,d1-.128,d1-.105,'stucco_inner',.017)
    self.count['unfigured_stucco_panel_frames']+=1
  # Rosette-like structural corner blooms after archival motif, subtly
  # rounded individual eight-lobed projections with no invented scenes.
  for t in ts[1:-1]:
   for d in ds[1:-1]:
    p0=self.surf(r,t,d,.045)
    points=[p0]
    for j in range(32):
     u=j*math.tau/32;rad=.067*(.78+.22*math.cos(u*8))
     points.append(self.surf(r,t+rad*math.cos(u)/r,d+rad*math.sin(u),.027))
    self.face(points,[(0,1+j,1+(j+1)%32) for j in range(32)],'stucco_trim')
    self.count['inferred_rosette_junctions']+=1
  # Physically raised short bead rail around opening ends.
  for d in (-2.65,-.06):
   self.rail(r,.015,math.pi-.015,d-.026,d+.026,'stucco_trim',.035)
 def panel(self,s,d0,d1,z0,z1,side,mat):
  # Flat jamb cladding with finite depth face; source supports marble
  # cladding and painted plaster but panel division here illustrative.
  x0=s-side*.022;x1=s-side*.047
  p=[g.map_oval(S+x0,d0,z0),g.map_oval(S+x0,d1,z0),g.map_oval(S+x0,d1,z1),g.map_oval(S+x0,d0,z1)]
  q=[g.map_oval(S+x1,d0,z0),g.map_oval(S+x1,d1,z0),g.map_oval(S+x1,d1,z1),g.map_oval(S+x1,d0,z1)]
  self.face(p+q,[(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
 def jambs(self):
  for side in (-1,1):
   s=side*R
   # Marble/stone dado and red/white plaster upper walls. Flavian
   # wall coverings documented but original colors/precise patterns unknown.
   for j in range(3):
    a=-2.67+j*2.62/3;b=-2.67+(j+1)*2.62/3
    self.panel(s,a+.003,b-.003,.03,.22,side,'marble_dark')
    self.panel(s,a+.005,b-.005,.23,1.46,side,'marble_light')
    self.panel(s,a+.003,b-.003,1.47,1.60,side,'marble_dark')
    self.panel(s,a+.003,b-.003,1.61,SPR-.04,side,'plaster_white')
    self.panel(s-side*.025,a+.06,b-.06,1.72,SPR-.16,side,'plaster_red')
    self.panel(s-side*.049,a+.105,b-.105,1.78,SPR-.22,side,'plaster_white')
    self.count['clad_jamb_modules']+=1
 def inner_finish(self,intervals=None):
  # Inside each of the first two rings, retain the selected structure;
  # lower arch tunnel jamb finishes only. No false complete imperial aisle
  # opening behind the model's seating support ring.
  for d0,d1 in (intervals or [(-7.75,-5.8),(-12.25,-10.3)]):
   for side in (-1,1):
    s=side*g.ARCH_R
    self.panel(s,d0+.03,d1-.03,.03,1.48,side,'marble_light')
    self.panel(s,d0+.03,d1-.03,1.50,1.64,side,'marble_dark')
    self.panel(s,d0+.03,d1-.03,1.65,4.82,side,'plaster_white')
    self.panel(s-side*.025,d0+.09,d1-.09,1.78,4.69,side,'plaster_red')
    self.panel(s-side*.049,d0+.135,d1-.135,1.84,4.63,side,'plaster_white')
    self.count['interior_clad_jamb_modules']+=1
def cameras():
 # Adjacent shade/portal view at actual 1.65m terrace eye height, front
 # view and forward/lateral translated. Same pose for baseline/candidate.
 return [{'name':'north-portal-eye','position':g.walk_point(S+1.4,7.1),'look_at':g.map_oval(S-.15,-3.7,3.24),'fov':74},
         {'name':'north-portal-translated','position':g.walk_point(S+.49,4.65),'look_at':g.map_oval(S-.15,-3.7,3.14),'fov':74},
         {'name':'north-portal-inside','position':g.map_oval(S+.16,-3.35,1.656),'look_at':g.map_oval(S,-9.8,3.1),'fov':76}]
def probes():
 # Floor center along radial passage, avoiding exact boundary seams.
 ds=[.21,-.32,-1.05,-1.83,-2.42,-3.04,-3.7,-4.4,-5.21,-6.11,-6.67,-7.46,-8.09,-8.8,-9.73,-10.55]
 return [g.map_oval(S+s,d,1.65) for s in (-.80,0.,.80) for d in ds]
