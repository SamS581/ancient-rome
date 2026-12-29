"""Efficient photo-derived stone analogue for alternative physical paving.
Only two sampled maps and one low-frequency mineral variation field per
material; roughness constant within plausible dull dressed stone range.
"""
from pathlib import Path
import hashlib,json
import bpy
ROOT=Path(__file__).resolve().parent
def load():
 m=json.loads((ROOT/'assets/cp7-materials.json').read_text());assert m['license']=='CC0-1.0'
 im={}
 for k,q in m['derived'].items():
  if not (k.startswith('dressed') and (k.endswith('color.jpg') or k.endswith('height.png'))):continue
  p=ROOT/'assets/cp7-material'/k;assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
  a=bpy.data.images.load(str(p),check_existing=True);a.colorspace_settings.name=q['color_space']
  assert list(a.size)==q['mirrored_dimensions'];im[k]=a
 assert len(im)==8
 return m,im
def make(name,bundle):
 ix=int(name[-1]);j=ix%4
 data,images=bundle
 mat=bpy.data.materials.new(name+' • CP8 inferred dressed travertine')
 mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0])
 p.inputs['Roughness'].default_value=.62+(ix%3)*.035
 p.inputs['IOR'].default_value=1.49
 co=n.new('ShaderNodeTexCoord')
 key='dressed'+str(j)+'-color.jpg'
 ex,ey=data['derived'][key]['meter_extent_xy']
 scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1/ex,1/ey,1/ey)
 l.new(co.outputs['Object'],scale.inputs[0])
 shift=n.new('ShaderNodeVectorMath');shift.operation='ADD';shift.inputs[1].default_value=(.19*ix,.37*ix,.51*ix);l.new(scale.outputs[0],shift.inputs[0])
 def mapped(key):
  node=n.new('ShaderNodeTexImage');node.image=images[key];node.projection='BOX';node.projection_blend=.09
  l.new(shift.outputs[0],node.inputs['Vector']);return node.outputs['Color']
 a=mapped(key)
 # Different sampled sandstone crop is an analogue of fine mineral pattern,
 # not ancient quarry-specific or period wear. Retain a pale stone palette
 # and smooth moderate broad variation without baked-in source shadows.
 n0=n.new('ShaderNodeTexNoise');n0.inputs['Scale'].default_value=1.7;n0.inputs['Detail'].default_value=1.5
 l.new(co.outputs['Object'],n0.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB')
 tone=1.+(ix-3)*.045
 ramp.color_ramp.elements[0].color=(.42*tone,.366*tone,.295*tone,1)
 ramp.color_ramp.elements[1].color=(.64*tone,.58*tone,.49*tone,1)
 l.new(n0.outputs['Fac'],ramp.inputs[0])
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.67
 l.new(ramp.outputs[0],mix.inputs[1]);l.new(a,mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
 h=mapped('dressed'+str(j)+'-height.png')
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.57;b.inputs['Distance'].default_value=.0058
 l.new(h,b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 mat.diffuse_color=(.52*tone,.46*tone,.38*tone,1)
 return mat
