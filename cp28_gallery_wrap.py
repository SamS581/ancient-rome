"""CP28 bounded source-qualified coherent red/ivory circulation plaster.
Independent from rejected CP25: actual finish returns around lower
pilaster fronts/cheeks and jambs, maintaining exposed upper carved
stone architecture. Exact pigment and coverage interpretation only.
"""
import math
import geometry as g
import cp15_annular as a
import cp16_stone as c
import cp13_north as n
BAYS=tuple(range(16,28))
FACES=((0,-g.THICK,-1),(1,-a.R1,1),(1,-a.R1-a.THICK,-1),(2,-a.R2,1))
RINGS=((0,0.,g.THICK),(1,-a.R1,a.THICK),(2,-a.R2,a.THICK))
Z0=.016;DADO=1.12;Z1=g.LEVELS[0]['opening']-g.ARCH_R-.018
BED=.040;FINISH=.064
def build():
 b=c.Builder();probes=[];area=0.
 def add_probe(kind,s,d,z,s0,d0,s1,d1,material):
  probes.append({'kind':kind,'start':list(g.map_oval(s0,d0,z)),'end':list(g.map_oval(s1,d1,z)),'material':material})
 for ir,d,sign in FACES:
  for i in BAYS:
   s=(i+.5)*g.PITCH
   left=n.R if ir==0 and i==20 else g.ARCH_R
   right=n.R if ir==0 and (i+1)%80==20 else g.ARCH_R
   lo=-g.PITCH/2+left+.032;hi=g.PITCH/2-right-.032
   # Existing background stone remains physically behind real coating.
   mapper=lambda u,z,t:g.map_oval(s+u,d+sign*t,z)
   for z0,z1,k in ((Z0,DADO,'red'),(DADO,Z1,'ivory')):
    b.block(mapper,lo,hi,z0,z1,BED,FINISH,'articulated_cp28_'+k,0.,0.)
    b.count['pier_background_'+k]+=1
    area+=(hi-lo)*(z1-z0)
   # Continue lower dado over actual projecting pilaster's face and
   # real side returns. Upper shaft and spring-level stone mouldings
   # stay exposed; actual matching front projection preserved. The
   # CP15 core is ±.390m, wider than CP16 face courses ±.374m.
   # Finish encloses the core edge and connects continuously with
   # the front; earlier ±.378m treatment was buried in the core.
   pil=lambda u,z,t:g.map_oval(s+u,d+sign*(.14+t),z)
   b.block(pil,-.414,.414,.269,DADO,BED,FINISH,'articulated_cp28_red',0.,0.)
   b.count['wrapped_lower_pilaster_fronts']+=1
   for side in (-1,1):
    cheek=lambda u,z,t:g.map_oval(s+side*(.390+t),d+sign*u,z)
    b.block(cheek,FINISH-.005,.14+FINISH,.269,DADO,-.001,.023,'articulated_cp28_red',0.,0.)
    b.count['wrapped_lower_pilaster_cheeks']+=1
    add_probe('pilaster_cheek',s,d,.60,s+side*.56,d+sign*.132,s+side*.22,d+sign*.132,'articulated_cp28_red')
   area+=(.828+2*.14)*(DADO-.269)
   for z,k in ((.60,'red'),(2.25,'ivory')):
    assert lo<.72<hi
    add_probe('background_'+k,s,d,z,s+.72,d+sign*.8,s+.72,d-sign*.04,'articulated_cp28_'+k)
   add_probe('lower_pilaster_front',s,d,.60,s,d+sign*.8,s,d-sign*.04,'articulated_cp28_red')
   add_probe('upper_pilaster_stone',s,d,2.25,s,d+sign*.8,s,d-sign*.04,'articulated_stone')
 # Both return faces of each actual coated pier connect around the
 # radial aperture. Preserve northern special arch #20 cladding and
 # exterior-facing reveals; no continuation into unmapped third ring.
 for ir,front,thick in RINGS:
  for i in BAYS:
   for arch,side in ((i,1),(i+1,-1)):
    if arch==20:continue
    s=arch*g.PITCH
    # Inner ring's two faces are both covered in this bounded gallery.
    # The external face and deepest unmodeled back face retain original
    # stone reveal as an explicit boundary.
    d0=front-thick-FINISH if ir<2 else front-thick+.04
    d1=front+FINISH if ir>0 else front-.06
    f=lambda d,z,t:g.map_oval(s+side*(g.ARCH_R-t),d,z)
    for z0,z1,k in ((Z0,DADO,'red'),(DADO,Z1,'ivory')):
     b.block(f,d0,d1,z0,z1,BED,FINISH,'articulated_cp28_'+k,0.,0.)
     b.count['radial_return_'+k]+=1;area+=(d1-d0)*(z1-z0)
     z=(z0+z1)/2;dm=(d0+d1)/2
     add_probe('return_'+k,s,dm,z,s+side*(g.ARCH_R-.4),dm,s+side*(g.ARCH_R+.08),dm,'articulated_cp28_'+k)
 stats={k:m.stats() for k,m in b.mesh.items()}
 assert b.count['pier_background_red']==48 and b.count['pier_background_ivory']==48
 assert b.count['radial_return_red']==66 and b.count['radial_return_ivory']==66
 assert b.count['wrapped_lower_pilaster_fronts']==48 and b.count['wrapped_lower_pilaster_cheeks']==96
 assert len(probes)==420
 assert all(math.isfinite(v) for m in b.mesh.values() for p in m.v for v in p)
 return b.mesh,{'source_color_evidence':'ordinary circulation white and red plaster, exact ancient layout not demonstrated','modeled_coverage_hypothesis':'12 adjacent bays, four interior backgrounds, their lower pilaster fronts and cheeks, ordinary radial returns only','inferred_red_dado_height_m':DADO,'modeled_skin_depth_m':FINISH-BED,'gross_finish_area_m2_before_overlaps':area,'upper_stone_architecture_retained':True,'exact_ancient_palette_or_surface_claim':False,'counts':dict(b.count),'predeclared_probes':probes,'mesh_stats':stats}

def material(name,images):
 import bpy
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 def N(k):return n.new(k)
 p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface'])
 pos=N('ShaderNodeTexCoord');sc=N('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=1/3.;l.new(pos.outputs['Object'],sc.inputs[0])
 def tex(key):
  t=N('ShaderNodeTexImage');t.image=images[key];t.projection='BOX';t.projection_blend=.12;l.new(sc.outputs[0],t.inputs['Vector']);return t
 col=tex('plaster-diff.jpg');height=tex('plaster-disp.jpg');rough=tex('plaster-rough.jpg')
 mono=N('ShaderNodeRGBToBW');l.new(col.outputs['Color'],mono.inputs[0])
 ramp=N('ShaderNodeValToRGB');red=name.endswith('red')
 ramp.color_ramp.elements[0].position=.12;ramp.color_ramp.elements[1].position=.86
 # Bounded muted mineral-red/ivory palette hypothesis. Registered
 # modern generic plaster photo grain, not Roman pigment measurement.
 ramp.color_ramp.elements[0].color=(.18,.047,.029,1) if red else (.41,.35,.27,1)
 ramp.color_ramp.elements[1].color=(.36,.095,.054,1) if red else (.71,.65,.54,1)
 l.new(mono.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 r=N('ShaderNodeMapRange');r.inputs['To Min'].default_value=.72;r.inputs['To Max'].default_value=.90;l.new(rough.outputs['Color'],r.inputs['Value']);l.new(r.outputs['Result'],p.inputs['Roughness'])
 b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.38;b.inputs['Distance'].default_value=.0023;l.new(height.outputs['Color'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
if __name__=='__main__':
 import json
 print(json.dumps(build()[1],indent=2))
