"""CP25 bounded ordinary gallery lime finish (source-qualified hypothesis).
Official archaeology records mainly red/white plaster in internal galleries;
exact ancient paint layout, color, thickness and extent are not surveyed.
"""
import math
import geometry as g
import cp15_annular as a
import cp16_stone as c
import cp13_north as n
BAYS=tuple(range(16,28))
# Actual internal faces of two reconstructed annular corridors.
FACES=((0,-g.THICK,-1),(1,-a.R1,1),(1,-a.R1-a.THICK,-1),(2,-a.R2,1))
Z0=.016;DADO=1.12;Z1=g.LEVELS[0]['opening']-g.ARCH_R-.018
# 24mm modeled thin physical coat over the existing face blocks. The
# first surface is embedded into the actual outer stone block face
# (.043–.055m), upper face is .064m. No true ancient thickness claim.
BED=.040;FINISH=.064

def build():
 b=c.Builder();probes=[];area=0.
 for ir,d,sign in FACES:
  for i in BAYS:
   s=(i+.5)*g.PITCH
   left=n.R if ir==0 and i==20 else g.ARCH_R
   right=n.R if ir==0 and (i+1)%80==20 else g.ARCH_R
   lo=-g.PITCH/2+left+.032;hi=g.PITCH/2-right-.032
   # Same exact original pier face envelope. No skin over axial opening,
   # no space-filling behind arches, no coating on actual pilaster
   # projections, exposed return stone or spring entablature.
   mapper=lambda u,z,t:g.map_oval(s+u,d+sign*t,z)
   for z0,z1,k in ((Z0,DADO,'red'),(DADO,Z1,'ivory')):
    b.block(mapper,lo,hi,z0,z1,BED,FINISH,'articulated_cp25_'+k,0.,0.)
    b.count['continuous_plaster_'+k+'_panels']+=1
   # Source geometry wall extends beyond the central engaged stone
   # pilaster. This is a test of its flank actual finish at both heights.
   for z,k in ((.60,'red'),(2.25,'ivory')):
    u=.72
    assert lo<u<hi
    probes.append({'s':s+u,'d':d,'sign':sign,'z':z,'material':'articulated_cp25_'+k})
   # Separate actual ray must still hit projecting original exposed
   # travertine pilaster, not the new plaster face background.
   probes.append({'s':s,'d':d,'sign':sign,'z':2.25,'material':'articulated_stone'})
   area+=(hi-lo)*(Z1-Z0)
 stats={k:m.stats() for k,m in b.mesh.items()}
 assert len(probes)==len(BAYS)*len(FACES)*3==144
 assert all(math.isfinite(v) for m in b.mesh.values() for p in m.v for v in p)
 return b.mesh,{'scope':'12 adjacent bays on four interior-facing pier planes only','inferred_red_white_dado_height_m':DADO,'modeled_coat_thickness_m':FINISH-BED,'approx_gross_plaster_face_m2_before_occlusion_by_pilasters':area,'exact_ancient_color_placement_claim':False,'source_travertine_architectural_trim_retained':True,'counts':dict(b.count),'predeclared_probes':probes,'mesh_stats':stats}

def material(name,images):
 import bpy
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 def N(k):return n.new(k)
 p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface'])
 pos=N('ShaderNodeTexCoord');sc=N('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=1/3.;l.new(pos.outputs['Object'],sc.inputs[0])
 def tex(key):
  t=N('ShaderNodeTexImage');t.image=images[key];t.projection='BOX';t.projection_blend=.12;l.new(sc.outputs[0],t.inputs['Vector']);return t
 # Existing source-verified modern plaster microstructure; source palette
 # is an illustrative mineral iron-red/ivory, not an archaeological
 # reflectance measurement. Preserve actual roughness/grain correlation.
 col=tex('plaster-diff.jpg');height=tex('plaster-disp.jpg');rough=tex('plaster-rough.jpg')
 mono=N('ShaderNodeRGBToBW');l.new(col.outputs['Color'],mono.inputs[0])
 ramp=N('ShaderNodeValToRGB');red=name.endswith('red')
 ramp.color_ramp.elements[0].position=.12;ramp.color_ramp.elements[1].position=.86
 ramp.color_ramp.elements[0].color=(.20,.036,.021,1) if red else (.41,.35,.27,1)
 ramp.color_ramp.elements[1].color=(.47,.112,.060,1) if red else (.71,.65,.54,1)
 l.new(mono.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 r=N('ShaderNodeMapRange');r.inputs['To Min'].default_value=.72;r.inputs['To Max'].default_value=.90;l.new(rough.outputs['Color'],r.inputs['Value']);l.new(r.outputs['Result'],p.inputs['Roughness'])
 b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.38;b.inputs['Distance'].default_value=.0023;l.new(height.outputs['Color'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
if __name__=='__main__':
 import json
 print(json.dumps(build()[1],indent=2))
