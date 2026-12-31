"""CP57 explicit source-qualified original podium construction study, dry first.
Optional water film is separate disputed official interpretation (not historical certainty).
"""
from cp54_pacis import *
from cp56_portico_continuity import mesh_prefix
import json
OLD_PODIUM_BATCHES=('dry_podium_core','dry_podium_plinth','dry_podium_coping','podium_white_cladding','podium_white_top')
X0,X1=3.,23.
Y0,Y1=8.35,13.05
H=1.02 # source at least 1m; exact 1.02m model inference
F=.003  # illustrative thin film; not measured
GUTTERS=((Y0-.19,Y0),(Y1,Y1+.19))
def top_material(i,j):return f'cp57_marble_top_{(3*i+j)%5}'
def wall_material(i):return f'cp57_marble_wall_{i%5}'
def replace(p,wet=False):
 keep={n:(len(b.v),len(b.f),mesh_prefix(b,len(b.v),len(b.f))) for n,b in p.mesh.items() if n not in OLD_PODIUM_BATCHES}
 removed={n:p.mesh[n].stats() for n in OLD_PODIUM_BATCHES}
 for n in OLD_PODIUM_BATCHES:del p.mesh[n]
 # Source 4.70m broad, at least1m high marble-faced brick/concrete walls with
 # earth fill. Exact layer thickness, cap and slab pattern remain inferred.
 x0,x1,y0,y1=X0,X1,Y0,Y1
 solids=[]
 def box(n,a,b,c,d,e,f):
  solids.append((n,(a,c,e),(b,d,f)));p.box(n,a,b,c,d,e,f)
 def record(n,pts):
  solids.append((n,tuple(min(q[j] for q in pts) for j in range(3)),tuple(max(q[j] for q in pts) for j in range(3))))
 corex0,corex1=x0+.032,x1-.032
 corey0,corey1=y0+.032,y1-.032
 innerx0,innerx1=x0+.36,x1-.36
 innery0,innery1=y0+.36,y1-.36
 # Continuous physical perimeter, no overlaps across corners.
 for a,b,c,d in ((corex0,corex1,corey0,innery0),(corex0,corex1,innery1,corey1),(corex0,innerx0,innery0,innery1),(innerx1,corex1,innery0,innery1)):
  box('cp57_wall_core',a,b,c,d,.08,.94)
 box('cp57_earth_fill',innerx0,innerx1,innery0,innery1,.08,.94)
 box('cp57_foundation',x0,x1,y0,y1,0.,.08)
 # Shallow lower plinth and flat cap; no disputed 'sguscio' ornament, clamps
 # or later damage copied. Physical marble veneer (tightly jointed, inferred).
 for a,b,c,d in ((x0,x1,y0,corey0),(x0,x1,corey1,y1),(x0,corex0,corey0,corey1),(corex1,x1,corey0,corey1)):
  box('cp57_marble_plinth',a,b,c,d,.08,.135)
 for i in range(16):
  a=x0+i*(x1-x0)/16;b=x0+(i+1)*(x1-x0)/16
  p.panel(wall_material(i),a+.003,b-.003,y1-.032,y1-.006,.135,.94,.004)
  record(wall_material(i),p.mesh[wall_material(i)].v[-12:])
  # Opposite (south) facing use reflected physical panel vertices, normals.
  n=wall_material(i);batch=p.mesh[n];nv=len(batch.v);nf=len(batch.f)
  p.panel(n,a+.003,b-.003,y1-.032,y1-.006,.135,.94,.004)
  for j in range(nv,len(batch.v)):
   xx,yy,zz=batch.v[j];batch.v[j]=(xx,y0+y1-yy,zz)
  for j in range(nf,len(batch.f)):batch.f[j]=tuple(reversed(batch.f[j]))
  record(n,batch.v[nv:])
 # Short end panels physical solid stone with slight edge relief.
 for j in range(4):
  a=corey0+j*(corey1-corey0)/4;b=corey0+(j+1)*(corey1-corey0)/4
  box(wall_material(j+1),x0+.006,x0+.032,a+.003,b-.003,.135,.94)
  box(wall_material(j+3),x1-.032,x1-.006,a+.003,b-.003,.135,.94)
 # Opaque uniform support; slab joints do not open invisible voids.
 box('cp57_marble_bedding',x0,x1,y0,y1,.94,H-.008)
 # Segmented cap border, entirely within measured overall perimeter.
 border=.16
 box('cp57_marble_border',x0,x1,y0,y0+border,H-.008,H)
 box('cp57_marble_border',x0,x1,y1-border,y1,H-.008,H)
 box('cp57_marble_border',x0,x0+border,y0+border,y1-border,H-.008,H)
 box('cp57_marble_border',x1-border,x1,y0+border,y1-border,H-.008,H)
 # Original source doesn't give slab widths; representative near-continuous
 # jointed marble surface. Independent size bounded by realistic stone handling.
 for i in range(16):
  a=x0+border+i*(x1-x0-2*border)/16;b=x0+border+(i+1)*(x1-x0-2*border)/16
  for j in range(4):
   c=y0+border+j*(y1-y0-2*border)/4;d=y0+border+(j+1)*(y1-y0-2*border)/4
   box(top_material(i,j),a+.002,b-.002,c+.002,d-.002,H-.008,H)
 # Physical marble drainage channel beside both long sides (archaeological
 # evidence for gutters; section/width/level and operation are illustrative).
 for a,b in GUTTERS:
  box('cp57_marble_gutter_bottom',x0,x1,a,b,0,.018)
  box('cp57_marble_gutter_side',x0,x1,a,a+.045,.018,.062)
  box('cp57_marble_gutter_side',x0,x1,b-.045,b,.018,.062)
 if wet:
  # Closed, optically thin layer perfectly supported by the marble cap. No
  # animated hydraulic mechanism, speculative jets or deep blue pool.
  box('cp57_water_film',x0,x1,y0,y1,H,H+F)
  for a,b in GUTTERS:box('cp57_water_film',x0,x1,a+.045,b-.045,.018,.018+F)
 # Pairwise conservative AABB interior volume, physically joined faces allowed.
 overlaps=[]
 for i,(n,a,b) in enumerate(solids):
  for m,c,d in solids[:i]:
   v=math.prod(max(0.,min(b[j],d[j])-max(a[j],c[j])) for j in range(3))
   if v>1e-12:overlaps.append((n,m,v))
 assert not overlaps,overlaps[:10]
 exact={n:mesh_prefix(p.mesh[n],*v[:2])==v[2] and len(p.mesh[n].v)==v[0] and len(p.mesh[n].f)==v[1] for n,v in keep.items()}
 assert all(exact.values())
 assert abs((Y1-Y0)-4.7)<1e-10
 # Existing actual rose canopy min gap to new outer gutter. Derived directly
 # from each plant source AABB independent of future actual rendering.
 gaps=[]
 for plant in p.audit['actual_plant_bounds']:
  y=plant['center'][1];g=GUTTERS[0][0]-plant['max'][1] if y<Y0 else plant['min'][1]-GUTTERS[1][1]
  gaps.append(g)
 assert min(gaps)>.04,min(gaps)
 p.audit.update({'cp57_podium':True,'cp57_wet_hypothesis':wet,'source_structure_width_m':Y1-Y0,'interpreted_height_m':H,'source_height_lower_bound_m':1.0,'source_length_model_m':X1-X0,'removed_podium_meshes':removed,'preserved_outside_batch_hashes':{n:v[2] for n,v in keep.items()},'outside_batches_exact':exact,'minimum_existing_plant_gutter_gap_m':min(gaps),'new_solid_count':len(solids),'new_solid_pairwise_interior_overlap_count':len(overlaps),'illustrative_film_thickness_m':F if wet else 0,'mesh_stats':{n:b.stats() for n,b in p.mesh.items()}})
 return p
if __name__=='__main__':
 from cp55_mature import replant
 from cp56_portico_continuity import extend
 p=replace(extend(replant(Pacis().build())),wet='--wet' in __import__('sys').argv)
 print(json.dumps(p.audit,indent=2))
