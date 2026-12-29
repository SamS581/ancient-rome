"""Physical interior masonry articulation for the source-scaled CP15 arcade.

Modern CC0 generic stone analogues, not photogrammetry of ancient Rome.
Joint/bond dimensions, transverse strengthening arch bands, and mineral
tones are inferred from source architecture and historical material type.
Closed face blocks cover existing structural cores without recreating
their mass or interfering with the documented open circulation.
"""
import math,random,json,hashlib
from collections import defaultdict
from pathlib import Path
import geometry as g
import cp15_annular as a
import cp13_north as north
class Builder:
 def __init__(self):
  self.mesh=defaultdict(g.Batch);self.rng=random.Random(169601);self.count=defaultdict(int)
 def material(self):return 'articulated_stone_'+str(self.rng.randrange(7))
 def solid(self,points,faces,mat):
  self.mesh[mat].indexed(points,faces)
 def block(self,mapper,u0,u1,v0,v1,t0,t1,mat,bevel=.006,gap=.003):
  """Closed 3-ring inset bevel parallelepiped mapped to curved wall."""
  assert u0<u1 and v0<v1 and t0<t1
  j=min(gap,.13*(u1-u0),.13*(v1-v0))
  e=min(bevel,.1*(u1-u0),.1*(v1-v0),.25*(t1-t0))
  def ring(inset,t):
   return [mapper(u,v,t) for u,v in ((u0+inset,v0+inset),(u1-inset,v0+inset),(u1-inset,v1-inset),(u0+inset,v1-inset))]
  if bevel==0. and gap==0.:
   p=ring(0,t0)+ring(0,t1)
   fs=[(3,2,1,0),(4,5,6,7),*((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))]
   out=g.sub(p[4],p[0]);f=g.cross(g.sub(p[5],p[4]),g.sub(p[6],p[4]))
   if sum(v*w for v,w in zip(out,f))<0:fs=[tuple(reversed(q)) for q in fs]
   self.solid(p,fs,mat);return
  p=ring(0,t0)+ring(j,t1-e)+ring(j+e,t1)
  fs=[(3,2,1,0),(8,9,10,11),*((k+i,k+(i+1)%4,k+(i+1)%4+4,k+i+4) for k in (0,4) for i in range(4))]
  # Orient front normals toward the exposed surface vector.
  out=g.sub(p[8],p[0]);f=g.cross(g.sub(p[9],p[8]),g.sub(p[10],p[8]))
  if sum(v*w for v,w in zip(out,f))<0:fs=[tuple(reversed(q)) for q in fs]
  self.solid(p,fs,mat)
 def face_courses(self,mapper,u0,u1,z0,z1,label,backing=True):
  # Large travertine blocks seen in the source; bond and heights inferred.
  # Avoid fake relief at random pixels: all joints are actual edge geometry.
  if backing:self.block(mapper,u0,u1,z0,z1,.001,.009,'articulated_joint',0.,0.)
  h=z1-z0;n=max(1,round(h/.54));levels=[z0]+[z0+h*i/n+self.rng.uniform(-.028,.028) for i in range(1,n)]+[z1]
  for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
   span=u1-u0
   m=max(1,round(span/(.95 if i%2 else 1.18)))
   cuts=[u0]+[u0+span*j/m+self.rng.uniform(-.085,.085) for j in range(1,m)]+[u1]
   for x,y in zip(cuts,cuts[1:]):
    self.block(mapper,x,y,lo,hi,.009,.049+self.rng.uniform(-.006,.006),self.material())
    self.count[label]+=1
 def ring_faces(self):
  # Outer back + both faces of each inner ring, with 80 piers each.
  rings=[(0,g.THICK),(-a.R1,a.THICK),(-a.R2,a.THICK)]
  spring=g.LEVELS[0]['opening']-g.ARCH_R
  for ir,(front,thick) in enumerate(rings):
   faces=[(front-thick,-1)] if ir==0 else [(front,1),(front-thick,-1)]
   for d,sign in faces:
    for i in range(g.BAYS):
     s=(i+.5)*g.PITCH
     # Preserve widened CP13 portal and cladding at adjacent north piers.
     rleft=north.R if ir==0 and i==20 else g.ARCH_R
     rright=north.R if ir==0 and (i+1)%80==20 else g.ARCH_R
     u0=-g.PITCH/2+rleft+.026;u1=g.PITCH/2-rright-.026
     f=lambda u,z,t:g.map_oval(s+u,d+sign*t,z)
     self.face_courses(f,u0,u1,.016,spring-.018,'pier_face_blocks')
     self.count['pier_faces']+=1
     # Actual blocks layered onto the outward face of already-modeled
     # pilaster shaft; base and broad impost are still CP15 stone volumes.
     f2=lambda u,z,t:g.map_oval(s+u,d+sign*(.14+t),z)
     self.face_courses(f2,-.374,.374,.269,4.412,'pilaster_face_blocks')
     self.count['pilaster_faces']+=1
     # Source shows spring-level horizontal stone bands. Three physically
     # stepped cap courses confined to existing pier, not crossing aperture.
     for z0,z1,w,base,extra in [(4.53,4.59,.468,.21,.038),(4.60,4.665,.53,.27,.033),(4.671,4.719,.541,.27,.050)]:
      f3=lambda u,z,t:g.map_oval(s+u,d+sign*(base+t),z)
      self.block(f3,-w,w,z0,z1,.001,extra,self.material(),bevel=.004,gap=.0015)
      self.count['impost_trim_courses']+=1
   # Jamb return faces along aperture depth; source confirms original
   # travertine arches/piers. Skip axial portal's source-specific linings.
   for i in range(g.BAYS):
    if i==20:continue
    s=i*g.PITCH
    for side in (-1,1):
     f=lambda d,z,t:g.map_oval(s+side*(g.ARCH_R-t),d,z)
     # Outer face starts .055m inside so no altered exterior facade.
     self.face_courses(f,front-thick+.04,front-.06,.016,spring-.025,'jamb_return_blocks')
     self.count['jamb_returns']+=1
 def ribs(self):
  # Plate CXXIV depicts successive transverse arches/visible bands in
  # annular soffits. Their exact width and profile vary; choose shallow
  # physical bands within CP15 vault geometry at inferred pier centers.
  roof=g.LEVELS[0]['opening']+.17
  n=17
  for d0,d1 in a.intervals():
   r=(d1-d0)/2;center=(d0+d1)/2
   spring=min(g.LEVELS[0]['opening']-g.ARCH_R-.22,roof-.28-r)
   for i in range(g.BAYS):
    s=(i+.5)*g.PITCH
    for j in range(n):
     t0=math.pi*j/n+.001;t1=math.pi*(j+1)/n-.001
     # Inner arch follows exact soffit curve at <= 11cm depth.
     p=[]
     for ss in (s-.21,s+.21):
      for rr,t in [(r-.107,t0),(r-.107,t1),(r+.012,t1),(r+.012,t0)]:
       p.append(g.map_oval(ss,center+rr*math.cos(t),spring+rr*math.sin(t)))
     fs=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
     self.solid(p,[tuple(reversed(q)) for q in fs],self.material())
     self.count['vault_band_voussoirs']+=1
    self.count['transverse_vault_bands']+=1
def build():
 b=Builder();b.ring_faces();b.ribs()
 for mesh in b.mesh.values():
  assert all(math.isfinite(v) for p in mesh.v for v in p)
  assert all(len(f)>=3 and all(0<=i<len(mesh.v) for i in f) for f in mesh.f)
 assert b.count['pier_faces']==400 and b.count['pilaster_faces']==400
 assert b.count['jamb_returns']==474 and b.count['transverse_vault_bands']==160
 stats={k:v.stats() for k,v in b.mesh.items()}
 return b.mesh,{'count':dict(b.count),'mesh_stats':stats,'vertices':sum(q['vertices'] for q in stats.values()),'triangles':sum(q['triangles'] for q in stats.values()),'maximum_face_depth_m':.055,'arch_band_intrusion_m':.107,'source_verified_exact_ancient_bond':False,'original_cp15_cores_retained':True}

def load_materials():
 import bpy
 root=Path(__file__).resolve().parent/'assets'
 data=json.loads((root/'cp7-materials.json').read_text())
 imgs={}
 for i in range(4):
  for suffix in ('color.jpg','height.png'):
   name=f'dressed{i}-{suffix}'
   info=data['derived'][name];p=root/'cp7-material'/name
   assert hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256'],name
   img=bpy.data.images.load(str(p),check_existing=True)
   img.colorspace_settings.name=info['color_space']
   imgs[name]=img
 return imgs,data
def make_material(name,bundle):
 import bpy
 imgs,data=bundle
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 nodes=mat.node_tree.nodes;links=mat.node_tree.links;nodes.clear()
 def N(k):return nodes.new(k)
 p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');links.new(p.outputs['BSDF'],o.inputs['Surface'])
 p.inputs['Roughness'].default_value=.76
 coord=N('ShaderNodeTexCoord')
 if name=='articulated_joint':
  p.inputs['Base Color'].default_value=(.31,.28,.237,1);p.inputs['Roughness'].default_value=.88
 elif name=='articulated_lime':
  # Thin lime stucco covers rubble concrete according to the 1822 text.
  # No fake exposed ruins, damp stains, or precise ancient finish claim.
  noise=N('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.3;noise.inputs['Detail'].default_value=2.0
  links.new(coord.outputs['Object'],noise.inputs['Vector'])
  ramp=N('ShaderNodeValToRGB')
  ramp.color_ramp.elements[0].position=.08;ramp.color_ramp.elements[0].color=(.56,.525,.46,1)
  ramp.color_ramp.elements[1].position=.92;ramp.color_ramp.elements[1].color=(.76,.735,.66,1)
  links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs['Color'],p.inputs['Base Color'])
  grain=N('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=92.;grain.inputs['Detail'].default_value=1.7
  links.new(coord.outputs['Object'],grain.inputs['Vector'])
  bump=N('ShaderNodeBump');bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.002
  links.new(grain.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
  p.inputs['Roughness'].default_value=.86
 else:
  ix=int(name[-1]);i=ix%4;col=f'dressed{i}-color.jpg';h=f'dressed{i}-height.png'
  # Actual CC0 photographed modern sandstone grain as surface analogue,
  # not lithological or color measurement of original Roman travertine.
  # Preserve asset maker scale, use box projection on actual walls.
  ex,ey=data['derived'][col]['meter_extent_xy']
  scale=N('ShaderNodeVectorMath');scale.operation='MULTIPLY'
  scale.inputs[1].default_value=(1./ex,1./ex,1./ey);links.new(coord.outputs['Object'],scale.inputs[0])
  phase=N('ShaderNodeVectorMath');phase.operation='ADD';phase.inputs[1].default_value=(.173*ix,.319*ix,.487*ix);links.new(scale.outputs[0],phase.inputs[0])
  def tex(key):
   t=N('ShaderNodeTexImage');t.image=imgs[key];t.projection='BOX';t.projection_blend=.12
   links.new(phase.outputs[0],t.inputs['Vector']);return t
  photo=tex(col);ht=tex(h)
  # Per-course slight tone variety, not modern weathering copied onto
  # the antique site. Neutral pale limestone blend avoids dark patches.
  shade=[.86,.93,.98,1.04,1.08,1.13,.90][ix]
  blend=N('ShaderNodeMixRGB');blend.blend_type='MIX';blend.inputs[0].default_value=.61
  blend.inputs[1].default_value=(.64*shade,.57*shade,.46*shade,1)
  links.new(photo.outputs['Color'],blend.inputs[2])
  tint=N('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.0
  tint.inputs[2].default_value=(shade,shade,shade,1);links.new(blend.outputs[0],tint.inputs[1]);links.new(tint.outputs[0],p.inputs['Base Color'])
  bump=N('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.0045
  links.new(ht.outputs['Color'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
  p.inputs['Roughness'].default_value=.73+(ix%3)*.045
 mat.diffuse_color=(.65,.59,.49,1)
 return mat
