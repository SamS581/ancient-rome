"""Optional explicit inferred marble panel surface, preserving CP48 mesh exactly.
Contemporaneous Neronian panel construction analog; no exact historical layout.
"""
import math
# Neutral large panels with two independently defined elevation courses, all dimensions inferred.
# Dado scale is architectural, not a transplant of Domus Aurea interior.
WIDTH=1.38
HEIGHT=1.52
JOINT=.0035
# A narrow physically raised edge band only through shading (not false geometry).
EDGE_BEVEL=.0012

def make(mat,images,meta):
 mat.use_nodes=True
 n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear();p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0]);p.inputs['IOR'].default_value=1.49
 co=n.new('ShaderNodeTexCoord');uv=co.outputs['UV'];s=n.new('ShaderNodeVectorMath');s.operation='MULTIPLY';s.inputs[1].default_value=(1/WIDTH,1/HEIGHT,1);l.new(uv,s.inputs[0]);grid=s.outputs[0]
 ids=n.new('ShaderNodeVectorMath');ids.operation='FLOOR';l.new(grid,ids.inputs[0]);ids=ids.outputs[0]
 white=n.new('ShaderNodeTexWhiteNoise');l.new(ids,white.inputs['Vector']);rand=white.outputs['Color']
 # Each individual stone panel has a coherent native mineral sample offset,
 # rather than a repeated identical tile repeated over the entire wall.
 sep=n.new('ShaderNodeSeparateXYZ');l.new(rand,sep.inputs[0]);xyz=n.new('ShaderNodeCombineXYZ');l.new(sep.outputs[0],xyz.inputs[0]);l.new(sep.outputs[1],xyz.inputs[1]);off=n.new('ShaderNodeVectorMath');off.operation='SCALE';off.inputs['Scale'].default_value=3.5;l.new(xyz.outputs[0],off.inputs[0])
 native=n.new('ShaderNodeVectorMath');native.operation='MULTIPLY';w,h=meta['physical_repeat_m'];native.inputs[1].default_value=(1/w,1/h,1);l.new(uv,native.inputs[0]);add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(native.outputs[0],add.inputs[0]);l.new(off.outputs[0],add.inputs[1]);coords=add.outputs[0]
 def tex(k):
  m=n.new('ShaderNodeTexImage');m.image=images[k];l.new(coords,m.inputs['Vector']);return m.outputs['Color']
 col=tex('diff');rough=tex('rough')
 # Narrow joints exactly defined in physical meter UV, not a screen overlay.
 br=n.new('ShaderNodeTexBrick');l.new(uv,br.inputs['Vector']);br.inputs['Scale'].default_value=1.;br.inputs['Brick Width'].default_value=WIDTH;br.inputs['Row Height'].default_value=HEIGHT;br.inputs['Mortar Size'].default_value=JOINT/2;br.inputs['Mortar Smooth'].default_value=.22;br.offset=0.
 # Subtle slab-level naturally neutral stone differences, not checkerboard.
 scale=n.new('ShaderNodeMapRange');scale.inputs['To Min'].default_value=.90;scale.inputs['To Max'].default_value=1.07;l.new(white.outputs['Value'],scale.inputs['Value'])
 mult=n.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.;l.new(col,mult.inputs[1]);l.new(scale.outputs[0],mult.inputs[2]);
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(br.outputs['Fac'],mix.inputs[0]);l.new(mult.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.35,.32,.28,1);l.new(mix.outputs[0],p.inputs['Base Color'])
 ramp=n.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.30;ramp.inputs['To Max'].default_value=.51;l.new(rough,ramp.inputs['Value']);l.new(ramp.outputs[0],p.inputs['Roughness'])
 bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Distance'].default_value=EDGE_BEVEL;bump.inputs['Strength'].default_value=.68;l.new(br.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
 return mat
