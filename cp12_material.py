"""Optional original procedural mineral surface and physical anonymous garden materials.
Uses previously rights-verified generic CC0 stone maps, no new image asset."""
import bpy
import cp11_gatti_materials as gm
import cp12_oppian as op
import cp8_material as m8
def make(name,stone_bundle,road_bundle):
 name=name.removeprefix('oppian_')
 if name in ('stair','cap','archstone','stair_nosing'):
  mat=m8.make('paving_'+str({'stair':3,'cap':4,'archstone':1,'stair_nosing':2}[name]),stone_bundle);mat.name='oppian_'+name;return mat
 if name=='brick':mat=gm.make('gatti_brick',stone_bundle,road_bundle,(op.U,op.V));mat.name='oppian_brick';return mat
 if name=='plaster':mat=gm.make('gatti_plaster_1',stone_bundle,road_bundle,(op.U,op.V));mat.name='oppian_plaster';return mat
 if name.startswith('tile'):
  mat=gm.make('gatti_terracotta',stone_bundle,road_bundle,(op.U,op.V));mat.name='oppian_'+name;return mat
 mat=bpy.data.materials.new('oppian_'+name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');out=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],out.inputs[0])
 co=n.new('ShaderNodeTexCoord');pos=co.outputs['Object']
 def noise(s,d):
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=d;l.new(pos,q.inputs['Vector']);return q.outputs['Fac']
 def ramp(a,lo,hi):
  q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].color=(*lo,1);q.color_ramp.elements[1].color=(*hi,1);l.new(a,q.inputs[0]);return q.outputs['Color']
 def bump(a,d,s):
  q=n.new('ShaderNodeBump');q.inputs['Distance'].default_value=d;q.inputs['Strength'].default_value=s;l.new(a,q.inputs['Height']);l.new(q.outputs[0],p.inputs['Normal'])
 if name=='earth':
  # Dry compact mineral soil analog. Procedural multiscale tonal and
  # roughness variation; no claim of surveyed unpaved ancient ground.
  broad=ramp(noise(.075,3),(.11,.074,.040),(.28,.212,.139))
  grit=ramp(noise(30.,3),(.57,.48,.38),(.95,.89,.77))
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.44;l.new(broad,mix.inputs[1]);l.new(grit,mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
  bump(noise(36.,2),.013,.47);p.inputs['Roughness'].default_value=.92
 elif name=='bark':
  l.new(ramp(noise(20.,3),(.06,.036,.019),(.15,.095,.046)),p.inputs['Base Color']);bump(noise(65,2),.012,.58);p.inputs['Roughness'].default_value=.84
 elif name.startswith('leaf'):
  t=int(name[-1])*.009;l.new(ramp(noise(13,2),(.027+t,.066+t,.017),(.11+t,.24+t,.039)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.7;p.inputs['Subsurface Weight'].default_value=.035
 elif name=='shadow':p.inputs['Base Color'].default_value=(.085,.049,.031,1);p.inputs['Roughness'].default_value=.85
 else:raise ValueError(name)
 return mat
