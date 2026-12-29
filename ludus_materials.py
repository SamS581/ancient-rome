"""Physically shaded Roman construction analogues, not exact historic colors.
Uses existing source-hash-verified licensed stone samples; all other material
patterns original and deliberately interpreted.
"""
import bpy,hashlib,json
from pathlib import Path
import cp8_material
ROOT=Path(__file__).resolve().parent
def load():
 manifest=json.loads((ROOT/'assets/cp7-materials.json').read_text())
 assert manifest['license']=='CC0-1.0'
 ims={}
 for k,v in manifest['derived'].items():
  if k.startswith('walk') and (k.endswith('-color.jpg') or k.endswith('-height.png')):
   p=ROOT/'assets/cp7-material'/k;assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']
   im=bpy.data.images.load(str(p),check_existing=True);im.colorspace_settings.name=v['color_space']
   assert list(im.size)==v['mirrored_dimensions'];ims[k]=im
 assert len(ims)==8
 return manifest,ims
def make(name,stone_bundle,road_bundle,axes):
 if name in ('ludus_travertine','ludus_arch_stone','ludus_stone_base','ludus_footpath_stone'):
  mat=cp8_material.make('paving_'+str({'ludus_travertine':3,'ludus_arch_stone':4,'ludus_stone_base':1,'ludus_footpath_stone':2}[name]),stone_bundle)
  mat.name=name
  return mat
 n0=bpy.data.materials.new(name);n0.use_nodes=True;n=n0.node_tree.nodes;l=n0.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0])
 c=n.new('ShaderNodeTexCoord');pos=c.outputs['Object']
 def noise(scale,detail=2,vec=None):
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;l.new(pos if vec is None else vec,q.inputs['Vector']);return q.outputs['Fac']
 def ramp(a,lo,hi):
  q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].color=(*lo,1);q.color_ramp.elements[1].color=(*hi,1);l.new(a,q.inputs[0]);return q.outputs[0]
 def bump(a,d,s,prev=None):
  q=n.new('ShaderNodeBump');q.inputs['Distance'].default_value=d;q.inputs['Strength'].default_value=s;l.new(a,q.inputs['Height'])
  if prev:l.new(prev,q.inputs['Normal'])
  return q.outputs[0]
 def m(op,a,b=None):
  q=n.new('ShaderNodeMath');q.operation=op
  if isinstance(a,(int,float)):q.inputs[0].default_value=a
  else:l.new(a,q.inputs[0])
  if b is not None:
   if isinstance(b,(int,float)):q.inputs[1].default_value=b
   else:l.new(b,q.inputs[1])
  return q.outputs[0]
 def dot(a,xy):
  q=n.new('ShaderNodeVectorMath');q.operation='DOT_PRODUCT';l.new(a,q.inputs[0]);q.inputs[1].default_value=(*xy,0.);return q.outputs['Value']
 if name.startswith('ludus_road_'):
  j=int(name[-1]);dr,im=road_bundle
  key='walk'+str(j)+'-color.jpg';ex,ey=dr['derived'][key]['meter_extent_xy']
  scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1/ex,1/ey,1/ey);l.new(pos,scale.inputs[0])
  phase=n.new('ShaderNodeVectorMath');phase.operation='ADD';phase.inputs[1].default_value=(.32*j,.37*j,.47*j);l.new(scale.outputs[0],phase.inputs[0])
  def tex(k):
   q=n.new('ShaderNodeTexImage');q.image=im[k];q.projection='BOX';q.projection_blend=.10;l.new(phase.outputs[0],q.inputs[0]);return q.outputs[0]
  # Source paver's mineral luminance texture only, not brown modern
  # stone color or joints. Dull basalt-like muted color, no claim of
  # actual Roman quarry mineral reflectance.
  bw=n.new('ShaderNodeRGBToBW');l.new(tex(key),bw.inputs[0])
  shade=(j-1.5)*.011
  color=ramp(bw.outputs[0],(.055+shade,.049+shade,.038+shade),(.19+shade,.17+shade,.145+shade))
  l.new(color,p.inputs['Base Color']);l.new(bump(tex('walk'+str(j)+'-height.png'),.006,.53),p.inputs['Normal']);p.inputs['Roughness'].default_value=.78
 elif name.startswith('ludus_plaster'):
  j=int(name[-1]);tone=1+(j-1)*.08
  # Plausible warm lime-plaster finish, variable mineral dust on brick
  # substrate. The historic facade treatment is not known in detail.
  l.new(ramp(noise(.72,3),(.36*tone,.26*tone,.15*tone),(.63*tone,.52*tone,.36*tone)),p.inputs['Base Color'])
  l.new(bump(noise(52,2),.003,.35),p.inputs['Normal']);p.inputs['Roughness'].default_value=.81
 elif name=='ludus_brick':
  # Brick-facing is archaeologically supported for cavea structure.
  # Brick course size and face treatment here are plausible analogues.
  geo=n.new('ShaderNodeNewGeometry');normal=geo.outputs['Normal'];u,v=axes
  useu=m('GREATER_THAN',m('ABSOLUTE',dot(normal,v)),m('ABSOLUTE',dot(normal,u)))
  uv0=m('ADD',m('MULTIPLY',dot(pos,u),useu),m('MULTIPLY',dot(pos,v),m('SUBTRACT',1,useu)))
  sep=n.new('ShaderNodeSeparateXYZ');l.new(pos,sep.inputs[0]);vec=n.new('ShaderNodeCombineXYZ');l.new(uv0,vec.inputs['X']);l.new(sep.outputs['Z'],vec.inputs['Y'])
  q=n.new('ShaderNodeTexBrick');q.inputs['Scale'].default_value=1.;q.inputs['Brick Width'].default_value=.29;q.inputs['Row Height'].default_value=.052;q.inputs['Mortar Size'].default_value=.004;q.inputs['Mortar Smooth'].default_value=.003
  q.inputs['Color1'].default_value=(.36,.17,.087,1);q.inputs['Color2'].default_value=(.47,.25,.13,1);q.inputs['Mortar'].default_value=(.39,.32,.24,1)
  l.new(vec.outputs[0],q.inputs['Vector']);l.new(q.outputs[0],p.inputs['Base Color']);l.new(bump(m('SUBTRACT',1,q.outputs['Fac']),.005,.51),p.inputs['Normal']);p.inputs['Roughness'].default_value=.83
 elif name in ('ludus_terracotta','ludus_tile_edge'):
  l.new(ramp(noise(3.2,2),(.25,.08,.035),(.47,.20,.082)),p.inputs['Base Color'])
  l.new(bump(noise(42,2),.004,.30),p.inputs['Normal']);p.inputs['Roughness'].default_value=.72
 elif name=='ludus_room_dark':
  p.inputs['Base Color'].default_value=(.15,.10,.067,1);p.inputs['Roughness'].default_value=.83
 elif name=='ludus_water':
  p.inputs['Base Color'].default_value=(.85,.92,.92,1);p.inputs['Transmission Weight'].default_value=1.;p.inputs['IOR'].default_value=1.333;p.inputs['Roughness'].default_value=.12
 elif name=='ludus_arena_sand':
  l.new(ramp(noise(22,2),(.30,.21,.10),(.54,.40,.25)),p.inputs['Base Color'])
  l.new(bump(noise(110,2),.003,.46),p.inputs['Normal']);p.inputs['Roughness'].default_value=.90
 else:raise ValueError(name)
 return n0
