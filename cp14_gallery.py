"""Source-informed extension behind north portal. Existing compressed outer
ring proxies retained; actual 1822 plan-relative intermediate offsets guide
three new arches. No actual ancient exact grade, route or lamp claim."""
from pathlib import Path
from collections import defaultdict
import math,random,json
import geometry as g
import cp13_north as n
A=json.loads((Path(__file__).resolve().parent/'proof/cp14-candidate/plan-anchor.json').read_text())
S=n.S
DEPTHS=[A['mean_radial_offsets_m'][i] for i in (2,3,4)]
GROUND_END=A['mean_radial_offsets_m'][5]
# Rounded plan picks constrain intermediate support position, not exact
# Flavian stonework. Exact width and grade unavailable.
HALF=2.23
CROWN=6.66
def xyz(x,d,z):return (x,g.B+d,z)
def grade(d):return .007+max(0.,min(1.,(-d-10.95)/(GROUND_END-10.95)))*.90
class Gallery:
 def __init__(self):self.mesh=defaultdict(g.Batch);self.count=defaultdict(int);self.rng=random.Random(149600)
 def solid(self,p,f,m):self.mesh['deep_'+m].indexed(p,f)
 def box(self,x0,x1,d0,d1,z0,z1,m):
  assert x0<x1 and d0<d1 and z0<z1
  a=[xyz(x0,d0,z0),xyz(x1,d0,z0),xyz(x1,d1,z0),xyz(x0,d1,z0)]
  b=[(x,y,z1) for x,y,z in a]
  self.solid(a+b,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def profile(self,p,d0,d1,m):
  k=len(p);a=[xyz(x,d0,z) for x,z in p];b=[xyz(x,d1,z) for x,z in p]
  self.solid(a+b,[tuple(range(k)),tuple(reversed(range(k,2*k))),*((j,i,i+k,j+k) for i,j in zip(range(k),[*range(1,k),0]))],m)
 def floor(self):
  d_start=-10.95;d_end=-GROUND_END-5.
  steps=math.ceil(abs(d_end-d_start)/.94)
  for j in range(steps):
   da=d_start+(d_end-d_start)*j/steps;db=d_start+(d_end-d_start)*(j+1)/steps
   for i in range(4):
    xa=-HALF-.04+i*(2*HALF+.08)/4;xb=-HALF-.04+(i+1)*(2*HALF+.08)/4
    # Constant slope across each actual slab, thick support and slightly
    # bevelled top arris; floor rise is explicitly inferred, not surveyed.
    da0,db0=min(da,db),max(da,db)
    def ring(jj,dz):
     p=[(xa+jj,da0+jj),(xb-jj,da0+jj),(xb-jj,db0-jj),(xa+jj,db0-jj)]
     return [xyz(x,d,grade(d)+dz) for x,d in p]
    pts=ring(0,-.45)+ring(.003,-.007)+ring(.011,0.)
    fs=[(3,2,1,0),(8,9,10,11),*((k+i,k+(i+1)%4,k+(i+1)%4+4,k+i+4) for k in (0,4) for i in range(4))]
    self.solid(pts,fs,'floor_'+str(self.rng.randrange(7)))
    self.count['sloped_large_floor_blocks']+=1
  # Source-supported physical bedding below 0.45m blocks, plus
  # explicitly inferred thin lime/grit joint closure high in the seam.
  # The structural bed itself is not the historical exposed walking floor.
  def graded_volume(x0,x1,d0,d1,h0,h1,mat):
   low=[xyz(x,d,grade(d)+h0) for x,d in [(x0,d0),(x1,d0),(x1,d1),(x0,d1)]]
   top=[xyz(x,d,grade(d)+h1) for x,d in [(x0,d0),(x1,d0),(x1,d1),(x0,d1)]]
   self.solid(low+top,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
  for j in range(steps):
   da=d_start+(d_end-d_start)*j/steps;db=d_start+(d_end-d_start)*(j+1)/steps
   d0,d1=min(da,db),max(da,db)
   graded_volume(-HALF-.075,HALF+.075,d0,d1,-.49,-.45,'floor_bedding')
   self.count['continuous_bedding_cells']+=1
   # A few millimetres of seam fill at the bevel's lower arris rather than
   # an invisible duplicate solid occupying each entire stone volume.
   for i in range(1,4):
    x=-HALF-.04+i*(2*HALF+.08)/4
    graded_volume(x-.0035,x+.0035,d0+.0035,d1-.0035,-.025,-.012,'floor_mortar')
    self.count['inferred_thin_joint_fill_strips']+=1
   if j>0:
    graded_volume(-HALF-.04,HALF+.04,d1-.0035,d1+.0035,-.025,-.012,'floor_mortar')
    self.count['inferred_thin_joint_fill_strips']+=1
  # Final third annular gallery transverse floor, nominal grade.
  self.box(-7.4,7.4,-GROUND_END-5.,-GROUND_END,grade(-GROUND_END)-.45,grade(-GROUND_END)-.006,'floor_1')
 def splice(self):
  # Exact original upper support ring from earlier CP2 proxy geometry.
  # Four split 2.26m nominal segments restore their upper support volume,
  # and ground portions outside the new arch. New deeper passage beyond
  # is a source-constrained hypothesis; splice itself not historical.
  a=g.Scene('cp5')
  s0=58*g.PERIMETER/240;s1=62*g.PERIMETER/240
  for j in range(58,62):
   l=j*g.PERIMETER/240;r=(j+1)*g.PERIMETER/240
   a.annulus(l,r,-13,-11,6.82,g.ATTIC_Z-.45,'deep_splice')
  for lo,hi in ((s0,S-2.04),(S+2.04,s1)):
   # Solid sides retained at ground; no open exterior through missing arc.
   for j in range(3):
    a.annulus(lo+(hi-lo)*j/3,lo+(hi-lo)*(j+1)/3,-13,-11,-.35,6.82,'deep_splice')
  for k,b in a.mesh.items():self.mesh[k].indexed(b.v,b.f)
  # Physical center arch and barrel from the earlier proxy to new passage.
  self.arch(12.,1.64,6.47,2.10,splice=True)
 def arch(self,depth,r,crown,width,splice=False):
  # Source three intermediate supports share crown, with a narrower
  # stilted center arch (Soane source commentary). Explicit inferred
  # local dimensions and exact plan-relative station spacing.
  d=-depth;d0=d-width/2;d1=d+width/2;base=grade(d)
  spring=crown-r;ro=r+.38
  # For source center supports, solid pier core/spring profile.
  for side in (-1,1):
   a,b=sorted((side*r,side*HALF))
   if b-a>.015:self.box(a,b,d0,d1,base-.09,spring,'travertine')
   a,b=sorted((side*ro,side*HALF))
   if b-a>.015:self.box(a,b,d0,d1,spring,crown+.55,'travertine')
   # True pier base and raised impost, with inner opening unaffected.
   aa,bb=sorted((side*(r+.02),side*(min(HALF,r+.40))))
   if bb-aa>.01:
    self.box(aa,bb,d0-.045,d1+.045,base-.02,base+.20,'cap')
    self.box(aa,bb,d0-.052,d1+.052,spring-.15,spring+.02,'cap')
  # Ring face arch voussoirs, backing and actual curved intrados.
  for i in range(15):
   a=i*math.pi/15+.001;b=(i+1)*math.pi/15-.001
   p=[(r*math.cos(b),spring+r*math.sin(b)),(r*math.cos(a),spring+r*math.sin(a)),(ro*math.cos(a),spring+ro*math.sin(a)),(ro*math.cos(b),spring+ro*math.sin(b))]
   self.profile(p,d0,d1,'archstone')
   u,v=p[2:];self.profile([u,v,(v[0],crown+.55),(u[0],crown+.55)],d0,d1,'plaster')
  if not splice:self.count['source_positioned_intermediate_arches']+=1
  else:self.count['proxy_splice_arch']=1
 def vault(self,d0,d1):
  # Real longitudinal barrel vault shell over deep radial passage
  # (rubble/cement beneath thin plaster per the source); curved underside.
  spring=CROWN-HALF
  for i in range(24):
   a=i*math.pi/24;b=(i+1)*math.pi/24
   p=[(HALF*math.cos(a),spring+HALF*math.sin(a)),((HALF+.28)*math.cos(a),spring+(HALF+.28)*math.sin(a)),((HALF+.28)*math.cos(b),spring+(HALF+.28)*math.sin(b)),(HALF*math.cos(b),spring+HALF*math.sin(b))]
   self.profile(p,d0,d1,'vault_plaster')
  self.count['deep_barrel_shells']+=1
 def wall_and_linings(self):
  # Place genuine side recesses at contiguous supporting structure bays;
  # source measured radial walls and piers, exact recess/opening layout
  # in this imperial corridor unknown. No fictional external sunlight.
  bounds=[-13.,-17.6,-20.1,-22.4,-24.6,-27.0,-29.6,-32.,-GROUND_END]
  bounds=sorted(set(bounds),reverse=True)
  for j,(d1,d0) in enumerate(zip(bounds,bounds[1:])):
   if d1-d0<.10:continue
   for sign in (-1,1):
    x0,x1=sorted((sign*HALF,sign*(HALF+.55)))
    if j in (1,3,5) and d1-d0>1.0:
     # Small real recessed niches between walls; no concealed tunnel to
     # unmodeled city. Back wall positioned physically 0.55m beyond.
     lo,hi=d0+.16,d1-.16
     self.box(x0,x1,d0,lo,grade(d0)-.05,CROWN-HALF,'brick')
     self.box(x0,x1,hi,d1,grade(d1)-.05,CROWN-HALF,'brick')
     self.box(x0,x1,lo,hi,grade(d0)-.05,grade(d0)+.72,'plaster')
     self.box(x0,x1,lo,hi,grade(d0)+3.10,CROWN-HALF,'plaster')
     xx0,xx1=sorted((sign*(HALF+.55),sign*(HALF+.82)))
     self.box(xx0,xx1,lo,hi,grade(d0)+.72,grade(d0)+3.10,'plaster')
     self.count['inferred_recessed_side_bays']+=1
    else:
     self.box(x0,x1,d0,d1,grade(d0)-.12,CROWN-HALF,'plaster')
    # Source red-white plaster, plausible narrow red base field, not a
    # reconstructed original painted scheme.
    a,b=sorted((sign*(HALF-.012),sign*(HALF-.045)))
    if j not in (1,3,5):
     self.box(a,b,d0+.01,d1-.01,grade(d0)+.08,grade(d0)+.84,'plaster_red')
     self.box(a,b,d0+.01,d1-.01,grade(d0)+.85,grade(d0)+.96,'cap')
     self.count['inferred_clad_side_panels']+=1
  self.vault(-GROUND_END,-13.)
 def third_gallery(self):
  # A short part of the source-indicated higher third annular gallery
  # terminates this pilot with genuine lateral exits, not a complete
  # passage to podium. Roof and structural back/side boundaries are modeled.
  d1=-GROUND_END;d0=d1-5.;z=grade(d1)
  self.box(-7.4,7.4,d0-.48,d0,z-.02,z+4.8,'plaster')
  for sign in (-1,1):
   # continue annular opening lateral direction for 5.2m.
   lo,hi=sorted((sign*HALF,sign*7.4))
   self.box(lo,hi,d1,d1+.50,z-.04,z+4.8,'plaster')
   # bounded ends, not claim route further than physical asset.
   a,b=sorted((sign*7.2,sign*7.4));self.box(a,b,d0,d1,z-.02,z+4.8,'brick')
  center=(d0+d1)/2;radius=(d1-d0)/2;spring=z+3.5
  for j in range(24):
   a=j*math.pi/24;b=(j+1)*math.pi/24
   p=[(center+radius*math.cos(a),spring+radius*math.sin(a)),(center+(radius+.24)*math.cos(a),spring+(radius+.24)*math.sin(a)),(center+(radius+.24)*math.cos(b),spring+(radius+.24)*math.sin(b)),(center+radius*math.cos(b),spring+radius*math.sin(b))]
   # extruded transverse tube along x (solid 3D)
   q=[xyz(-7.4,d,zz) for d,zz in p]+[xyz(7.4,d,zz) for d,zz in p]
   self.solid(q,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'vault_plaster')
  self.count['bounded_annular_gallery_segments']=1
def build():
 a=Gallery();a.splice();a.floor()
 for i,depth in enumerate(DEPTHS):a.arch(depth,1.72 if i!=1 else 1.38,CROWN,1.35 if i!=1 else 1.18)
 a.wall_and_linings();a.third_gallery()
 stats={k:b.stats() for k,b in a.mesh.items()}
 for b in a.mesh.values():
  assert all(math.isfinite(x) for p in b.v for x in p)
  assert all(len(f)>=3 and all(0<=i<len(b.v) for i in f) for f in b.f)
 assert a.count['source_positioned_intermediate_arches']==3 and a.count['proxy_splice_arch']==1
 return a.mesh,{'selected':False,'source_depths_m':DEPTHS,'nominal_next_annular_front_m':GROUND_END,'rise_m_inferred':.90,'count':dict(a.count),'mesh_stats':stats,'vertices':sum(q['vertices'] for q in stats.values()),'triangles':sum(q['triangles'] for q in stats.values()),'existing_proxy_rings_depths_m':[5.8,10.3],'actual_plan_offsets_m_approx':A['mean_radial_offsets_m'][:2],'not_full_historical_interior':True}
def cameras():
 # Both matched camera and translated candidate on the selected CP13
 # floor before transition. Third deeper station candidate-only optional.
 return [{'name':'north-deep-approach','position':g.map_oval(S+.26,-3.35,1.656),'look_at':xyz(0,-22.,3.35),'fov':75},
         {'name':'north-deep-translated','position':g.map_oval(S-.20,-6.13,1.656),'look_at':xyz(0,-23.,3.10),'fov':75},
         {'name':'north-deep-inside','position':xyz(.2,-15.5,grade(-15.5)+1.65),'look_at':xyz(0,-29.,3.25),'fov':75}]
def probes():
 # center route floor and eye-level segments through all three arches.
 return [(x,d,grade(d)) for x in (-.65,0.,.65) for d in [-11.02-i*.24 for i in range(math.floor((GROUND_END+2.1-11.02)/.24)+1)]]
