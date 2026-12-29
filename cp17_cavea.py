"""Independent source-constrained lower marble bowl + arena pilot.

Historical source relative dimensions and explicitly bounded reconstruction.
No hypogeum machinery, connected spectator route, or exact seating claim.
"""
import math,random,json,hashlib
from collections import defaultdict
from pathlib import Path
import geometry as g
# 1822 Taylor/Cresy exposed inner shoulder wall; 2022 Beste/Rea
# actual corridor V and podium obstruction width from archaeology.
SHOULDER=(287*.3048,(180+3/12)*.3048)
V_WIDTH=1.65;PODIUM_WALL=1.05
A=SHOULDER[0]/2-V_WIDTH-PODIUM_WALL
B=SHOULDER[1]/2-V_WIDTH-PODIUM_WALL
ARENA_Z=-.15 # unknown relative to exterior local datum; inferred.
PODIUM_HEIGHT=3.20
PODIUM_WIDTH=5.15
PODIUM_RISE=math.tan(math.radians(19))*PODIUM_WIDTH
TREAD=2.4166666667*.3048;RISE=17*.0254
ROWS=43 # explicitly partial of Taylor/Cresy's circa 48 gran gradus estimate
AISLES=16;AISLE_HALF=.015
TOP_Q=PODIUM_WIDTH+ROWS*TREAD
TOP_Z=ARENA_Z+PODIUM_HEIGHT+PODIUM_RISE+ROWS*RISE
GATE_HALF=math.asin(2.25/B)
# An explicit pilot boundary above top reconstructed stone seats.
TOP_WALL_H=4.8
def point(t,q,z):return ((A+q)*math.cos(t),(B+q)*math.sin(t),z)
def floor_z(x,y):return ARENA_Z+.005*math.sin(x*1.8+y*.7)+.004*math.sin(y*2.41-x*.63)
class Builder:
 def __init__(self):
  self.mesh=defaultdict(g.Batch);self.rng=random.Random(179601);self.count=defaultdict(int);self.seat_sector_i=0;self.predicted_joint_midpoints=[]
 def block(self,t0,t1,q0,q1,z0,z1,mat,bevel=.005,gap=.002):
  assert t0<t1 and q0<q1 and z0<z1
  # Circumferential joint depth scaled to physical metres.
  r=(A+B+q0+q1)/2;g0=min(gap/r,(t1-t0)*.08)
  qg=min(gap,(q1-q0)*.08);eb=min(bevel,(q1-q0)*.10,(z1-z0)*.20)
  def ring(ca,cq,z):return [point(t,q,z) for t,q in [(t0+ca,q0+cq),(t1-ca,q0+cq),(t1-ca,q1-cq),(t0+ca,q1-cq)]]
  if not bevel and not gap:
   p=ring(0,0,z0)+ring(0,0,z1)
   f=[(0,1,2,3),(7,6,5,4),*((i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4))]
  else:
   p=ring(0,0,z0)+ring(g0,qg,z1-eb)+ring(g0+eb/r,qg+eb,z1)
   f=[(0,1,2,3),(11,10,9,8),*((k+i,k+i+4,k+(i+1)%4+4,k+(i+1)%4) for k in (0,4) for i in range(4))]
  self.mesh[mat].indexed(p,f)
 def split(self,t0,t1,q0,q1,z0,z1,matkind,span=1.28,bevel=.005,gap=.002,label='seats'):
  r=(A+B+q0+q1)/2;n=max(1,math.ceil((t1-t0)*r/span))
  cuts=[t0]+[t0+(t1-t0)*j/n+self.rng.uniform(-.04,.04)/r for j in range(1,n)]+[t1]
  for a,b in zip(cuts,cuts[1:]):
   mat=matkind+str(self.rng.randrange(5)) if matkind.endswith('_') else matkind
   self.block(a,b,q0,q1,z0,z1,mat,bevel,gap);self.count[label]+=1
  if label=='seat_blocks':
   mid=(t0+t1)/2;distance=min(abs(cut-mid)*r for cut in cuts)
   if distance<=.002:
    self.predicted_joint_midpoints.append({"row":self.seat_sector_i//AISLES,"wedge":self.seat_sector_i%AISLES,"distance_to_seam_m":distance})
   self.seat_sector_i+=1
   # Recessed physical fine grit/lime seam closure at the lower arris;
   # old open numerical joints were not walk-support geometry.
   # Actual historical joint packing is not surveyed. Same stone blocks
   # and seeded divisions unchanged; this is a bounded support detail.
   for t in cuts[1:-1]:
    h=.002/r
    self.block(t-h,t+h,q0+.003,q1-.003,z1-.031,z1-.009,'cavea_joint',0.,0.)
    self.count['recessed_physical_seat_seam_strips']+=1
 def floor(self):
  # Covered physical deck with thin sand top surface; no speculative
  # exposed trapdoor locations or detailed below-deck machinery.
  n=256;m=40
  verts=[(0.,0.,floor_z(0,0))];faces=[]
  for k in range(1,m+1):
   for j in range(n):
    t=g.TAU*j/n;x=A*k/m*math.cos(t);y=B*k/m*math.sin(t)
    verts.append((x,y,floor_z(x,y)))
  for j in range(n):faces.append((0,1+j,1+(j+1)%n))
  for k in range(1,m):
   for j in range(n):
    v0=1+(k-1)*n+j;v1=1+(k-1)*n+(j+1)%n;v2=v1+n;v3=v0+n
    faces.append((v0,v3,v2,v1))
  self.mesh['arena_sand'].indexed(verts,faces)
  # Physical closed disk supporting the sandy surface.
  q=[point(g.TAU*j/n,0.,ARENA_Z-.018) for j in range(n)]
  lo=[(x,y,ARENA_Z-.29) for x,y,z in q]
  f=[tuple(range(n)),tuple(reversed(range(n,2*n))),*((j,i,i+n,j+n) for i,j in zip(range(n),list(range(1,n))+[0]))]
  self.mesh['arena_deck'].indexed(q+lo,f);self.count['arena_sand_triangles']=sum(len(f)-2 for f in faces)
 def gates_and_podium(self):
  z0=ARENA_Z;top=z0+PODIUM_HEIGHT
  # Near arena wall with backing and actual large block cladding.
  # Two major-axis arena entrances; precise gate profile/width unknown.
  ends=[(GATE_HALF,math.pi-GATE_HALF),(math.pi+GATE_HALF,g.TAU-GATE_HALF)]
  for lo,hi in ends:
   self.split(lo,hi,0.,PODIUM_WALL,z0-.32,top,'cavea_core',span=1.30,bevel=0.,gap=0.,label='wall_core')
   for j in range(6):
    self.split(lo,hi,-.018,.055,z0+.015+j*(PODIUM_HEIGHT-.18)/6,z0+.015+(j+1)*(PODIUM_HEIGHT-.18)/6,'cavea_marble_',span=1.25,label='podium_facing_blocks')
   self.split(lo,hi,-.055,PODIUM_WALL+.07,top-.12,top+.04,'cavea_marble_',span=1.2,label='podium_cap_blocks')
  # Gate wall wedge sectors above actual circular arch profile.
  # They remain visibly approximate openings to bounded unmapped route.
  for c in (0.,math.pi):
   for j in range(40):
    t0=c-GATE_HALF+2*GATE_HALF*j/40;t1=c-GATE_HALF+2*GATE_HALF*(j+1)/40
    def spring(t):
     y=B*math.sin(t-c);r=2.05
     return z0+max(.1,.75+math.sqrt(max(0,r*r-y*y))) if abs(y)<=r else z0-.30
    p=[point(t0,0,spring(t0)),point(t1,0,spring(t1)),point(t1,PODIUM_WALL,spring(t1)),point(t0,PODIUM_WALL,spring(t0)),
       point(t0,0,top),point(t1,0,top),point(t1,PODIUM_WALL,top),point(t0,PODIUM_WALL,top)]
    f=[(0,1,2,3),(7,6,5,4),*((i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4))]
    self.mesh['cavea_core'].indexed(p,f)
   self.count['generic_major_axis_gate_openings']+=1
   self.block(c-GATE_HALF,c+GATE_HALF,PODIUM_WALL,PODIUM_WIDTH,z0-.29,z0-.01,'arena_deck',0.,0.)
   self.block(c-GATE_HALF,c+GATE_HALF,PODIUM_WIDTH-.32,PODIUM_WIDTH,z0-.27,top+PODIUM_RISE,'cavea_core',0.,0.)
  # Modern published proposal five broad terraces. exact count disputed.
  # The two high-status axis boxes and stairs are not yet reconstructed.
  for i in range(5):
   q0=PODIUM_WIDTH*i/5;q1=PODIUM_WIDTH*(i+1)/5
   z=top+PODIUM_RISE*(i+1)/5
   for lo,hi in ends:
    self.split(lo,hi,q0,q1,z-.39,z-.36,'cavea_core',span=1.5,bevel=0.,gap=0.,label='podium_terrace_bed')
    self.split(lo,hi,q0,q1,z-.36,z,'cavea_marble_',span=1.15,label='podium_seat_blocks')
 def cavea(self):
  # 43 actual reconstructed stone rows, five upper rows from the
  # 1822 estimate remain undelivered. At each wedge there are two
  # stair treads per gradus, inferred from source sectional drawings.
  zbase=ARENA_Z+PODIUM_HEIGHT+PODIUM_RISE;pitch=g.TAU/AISLES
  for j in range(ROWS):
   q0=PODIUM_WIDTH+j*TREAD;q1=q0+TREAD
   z=zbase+(j+1)*RISE
   for i in range(AISLES):
    c=i*pitch
    a=c+AISLE_HALF;b=c+pitch-AISLE_HALF
    # Thin structural/face backing beneath physical marble; no
    # full volume filled beneath cavea, retaining future routing.
    self.split(a,b,q0,q1,z-RISE-.045,z-RISE-.012,'cavea_core',span=2.,bevel=0.,gap=0.,label='cavea_seat_bedding')
    self.split(a,b,q0,q1,z-RISE-.012,z,'cavea_marble_',span=1.12,label='seat_blocks')
    for k in (0,1):
     lo=q0+TREAD*k/2;hi=lo+TREAD/2;zt=zbase+j*RISE+RISE*(k+1)/2
     self.block(c-AISLE_HALF,c+AISLE_HALF,lo,hi,zt-RISE*.5-.06,zt,'cavea_marble_2',.005,.001)
     self.count['aisle_treads']+=1
  # Bounded upper pilot wall, source older estimated 5m balteus;
  # placed at reconstructed boundary only, not exact top-of-cavea.
  upper_z=TOP_Z+TOP_WALL_H
  for j in range(320):
   t0=g.TAU*j/320;t1=g.TAU*(j+1)/320
   self.block(t0,t1,TOP_Q,TOP_Q+.36,TOP_Z-.12,upper_z,'cavea_core',0.,0.)
   self.block(t0,t1,TOP_Q-.05,TOP_Q+.39,upper_z-.14,upper_z,'cavea_marble_1',.003,.001)
  self.count['bounded_upper_wall_segments']=320
def build():
 b=Builder();b.floor();b.gates_and_podium();b.cavea()
 assert b.count['aisle_treads']==ROWS*AISLES*2
 stats={k:q.stats() for k,q in b.mesh.items()}
 for q in b.mesh.values():
  assert all(math.isfinite(x) for p in q.v for x in p)
  assert all(len(f)>=3 and all(0<=i<len(q.v) for i in f) for f in q.f)
 return b.mesh,{'source_shoulder_clear_axes_m':list(SHOULDER),'inferred_arena_axes_m':[2*A,2*B],
 'arena_z_inferred':ARENA_Z,'podium_width_m':PODIUM_WIDTH,'podium_height_proposed_m':PODIUM_HEIGHT,'podium_ramp_slope_evidence_deg':19,
 'podium_terraces_hypothesis':5,'modeled_cavea_rows':ROWS,'historical_row_estimate_approx':48,'row_tread_m':TREAD,'row_rise_m':RISE,
 'row_slope_deg':math.degrees(math.atan(RISE/TREAD)),'aisle_count_inferred':AISLES,'model_top_radius_q_m':TOP_Q,'model_top_seat_z_m':TOP_Z,
 'no_exact_ancient_seating_map_or_connected_route':True,'predicted_joint_midpoints_from_original_stone_layout':b.predicted_joint_midpoints,'count':dict(b.count),'mesh_stats':stats,
 'vertices':sum(q['vertices'] for q in stats.values()),'triangles':sum(q['triangles'] for q in stats.values())}
def cameras():
 return [{'name':'arena-eye','position':(-16.,-6.,floor_z(-16.,-6.)+1.65),'look_at':(11.,21.,11.5),'fov':82},
 {'name':'arena-eye-translated','position':(-13.6,-4.25,floor_z(-13.6,-4.25)+1.65),'look_at':(11.,21.,11.5),'fov':82},
 {'name':'arena-podium-close','position':(6.,B-5.0,floor_z(6.,B-5.0)+1.65),'look_at':(5.,B+7.5,6.9),'fov':82}]

def load_materials():
 import bpy
 root=Path(__file__).resolve().parent/'assets/cp17-material'
 manifest=json.loads((root/'manifest.json').read_text());m={}
 for k,v in manifest['maps'].items():
  p=root/k;assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']
  assert hashlib.md5(p.read_bytes()).hexdigest()==v['md5']
  img=bpy.data.images.load(str(p),check_existing=True);img.colorspace_settings.name=v['colorspace'];m[k]=img
 return m
def make_material(name,imgs,marble):
 import bpy
 mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
 def N(k):return n.new(k)
 p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface'])
 coord=N('ShaderNodeTexCoord')
 def tex(img,scale,phase=0.,box=False):
  sc=N('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=scale;l.new(coord.outputs['Object'],sc.inputs[0])
  shift=N('ShaderNodeVectorMath');shift.operation='ADD';shift.inputs[1].default_value=(phase,phase*.73,phase*1.3);l.new(sc.outputs[0],shift.inputs[0])
  t=N('ShaderNodeTexImage');t.image=img
  if box:t.projection='BOX';t.projection_blend=.10
  l.new(shift.outputs[0],t.inputs['Vector']);return t
 if name=='arena_sand':
  col=tex(imgs['sand03-color.jpg'],.5);h=tex(imgs['sand03-height.jpg'],.5);rough=tex(imgs['sand03-rough.jpg'],.5)
  # Mild broad tonal variation on an actually photographed two-metre
  # sand map; no ancient exact grain, no painted blood or crowd footprints.
  slow=N('ShaderNodeTexNoise');slow.inputs['Scale'].default_value=.13;slow.inputs['Detail'].default_value=2.;l.new(coord.outputs['Object'],slow.inputs['Vector'])
  ramp=N('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.78,.74,.66,1);ramp.color_ramp.elements[1].color=(1.,.96,.9,1);l.new(slow.outputs['Fac'],ramp.inputs[0])
  mix=N('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.30;l.new(col.outputs['Color'],mix.inputs[1]);l.new(ramp.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
  bump=N('ShaderNodeBump');bump.inputs['Strength'].default_value=.52;bump.inputs['Distance'].default_value=.015;l.new(h.outputs['Color'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
  l.new(rough.outputs['Color'],p.inputs['Roughness'])
 elif name.startswith('cavea_marble_'):
  ix=int(name[-1]);shade=[.88,.96,1.,1.04,1.09][ix]
  v=tex(marble,.83,.173*ix,True)
  mix=N('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.33;mix.inputs[1].default_value=(.72*shade,.68*shade,.60*shade,1);l.new(v.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.43+.035*(ix%3)
  fine=N('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=95;l.new(coord.outputs['Object'],fine.inputs['Vector'])
  bump=N('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.002;l.new(fine.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
 elif name=='cavea_joint':
  p.inputs['Base Color'].default_value=(.49,.46,.38,1);p.inputs['Roughness'].default_value=.90
 elif name=='arena_deck':
  p.inputs['Base Color'].default_value=(.21,.135,.075,1);p.inputs['Roughness'].default_value=.86
 else:
  p.inputs['Base Color'].default_value=(.48,.421,.326,1);p.inputs['Roughness'].default_value=.88
 mat.diffuse_color=(.65,.58,.47,1)
 return mat
