"""Original red/white mineral plaster and marble cladding hypotheses.
Existing rights-verified generic CC0 stone/marble images at physical scale."""
import bpy
import cp8_material
def make(name,stone_bundle,marble_image):
 label=name.removeprefix('north_')
 if label.startswith('floor_'):
  return cp8_material.make('paving_'+label[-1],stone_bundle)
 mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0])
 co=n.new('ShaderNodeTexCoord');pos=co.outputs['Object']
 def noise(s,detail):
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=detail;l.new(pos,q.inputs['Vector']);return q.outputs['Fac']
 def ramp(a,lo,hi):
  q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].color=(*lo,1);q.color_ramp.elements[1].color=(*hi,1);l.new(a,q.inputs[0]);return q.outputs[0]
 def bump(a,d,s):
  q=n.new('ShaderNodeBump');q.inputs['Distance'].default_value=d;q.inputs['Strength'].default_value=s;l.new(a,q.inputs['Height']);l.new(q.outputs[0],p.inputs['Normal'])
 if label.startswith('marble_'):
  scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.92;l.new(pos,scale.inputs[0])
  im=n.new('ShaderNodeTexImage');im.image=marble_image;im.projection='BOX';im.projection_blend=.12;l.new(scale.outputs[0],im.inputs['Vector'])
  bw=n.new('ShaderNodeRGBToBW');l.new(im.outputs[0],bw.inputs[0])
  lo,hi=((.075,.038,.021),(.25,.17,.091)) if label.endswith('dark') else ((.34,.28,.19),(.74,.68,.56))
  shade=ramp(bw.outputs[0],lo,hi)
  l.new(shade,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.32 if label.endswith('light') else .39
  bump(noise(100.,2),.0015,.18)
 elif label=='plaster_red':
  l.new(ramp(noise(2.7,3),(.25,.056,.028),(.48,.118,.061)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.76
  bump(noise(74,2),.0027,.45)
 elif label in ('stucco_base','stucco_trim','stucco_inner','plaster_white'):
  lo,hi={'stucco_base':((.50,.43,.32),(.72,.65,.51)),'stucco_trim':((.62,.54,.41),(.82,.76,.64)),'stucco_inner':((.57,.48,.36),(.76,.70,.57)),'plaster_white':((.46,.39,.28),(.69,.61,.45))}[label]
  l.new(ramp(noise(4.,2),lo,hi),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.75
  bump(noise(90,2),.0016,.31)
 else:raise ValueError(label)
 return mat
