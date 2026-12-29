"""Bounded summit colonnade/wood-seating hypothesis (optional CP22).
The form is archaeological; exact Flavian order, dimensions, wood
tier layout, roof pitch and connection are not surveyed.
"""
import math,json
import geometry as g
import cp15_annular as ring

DECK=g.ATTIC_Z-.10
D_COLUMN=-(ring.R1+ring.THICK/2)
RADIUS=.43
BASE_TOP=DECK+.47
SHAFT_TOP=BASE_TOP+6.15
CAP_TOP=SHAFT_TOP+.74
ENT_TOP=CAP_TOP+.57
ROOF_FRONT=D_COLUMN-1.0
ROOF_BACK=-g.THICK+.03
FRONT_ROOF=ENT_TOP+.14
BACK_ROOF=ENT_TOP-.14
ROW_WIDTH=.89
TIER_START=D_COLUMN+1.0
ROWS=4
TIER_DEPTH=TIER_START+ROW_WIDTH*ROWS
RISE=.37
HALF_AISLE=.55

def build():
 a=g.Scene('cp5')
 # Columns are centred on the existing piers (between arches), not
 # drawn across their openings. The previously built roof/deck is
 # the supporting plane. Restrained profiles, not copies of the
 # mostly Severan surviving capitals.
 for i in range(g.BAYS):
  s=(i+.5)*g.PITCH
  a.cylinder(s,D_COLUMN,[(DECK,.64),(DECK+.11,.64),(DECK+.18,.56),(DECK+.32,.56),(BASE_TOP,.48)],'summit_trim',32)
  a.cylinder(s,D_COLUMN,[(BASE_TOP,.46),(BASE_TOP+1.,.47),(SHAFT_TOP-1.,.415),(SHAFT_TOP,.40)],'summit_shaft_'+str(i%3),32)
  a.cylinder(s,D_COLUMN,[(SHAFT_TOP,.43),(SHAFT_TOP+.09,.47),(SHAFT_TOP+.26,.55),(SHAFT_TOP+.52,.61),(CAP_TOP,.65)],'summit_trim',32)
  a.rect(s,-.72,.72,CAP_TOP-.025,CAP_TOP+.12,D_COLUMN-.72,D_COLUMN+.72,'summit_trim',join=0.)
 # Physical bearing architrave and upper cornice. No conjectural
 # sculpted motifs, painted order or exact original roof tiles.
 a.continuous_band(D_COLUMN-.65,D_COLUMN+.65,CAP_TOP+.12,ENT_TOP-.14,'summit_architrave')
 a.continuous_band(D_COLUMN-.79,D_COLUMN+.79,ENT_TOP-.14,ENT_TOP,'summit_trim')
 # Closed roof wedges slope slightly outward; conservative material
 # approximation. Separate underside beams not ornamental detail.
 for i in range(g.BAYS*4):
  s0=i*g.PERIMETER/(g.BAYS*4);s1=(i+1)*g.PERIMETER/(g.BAYS*4)
  p=[g.map_oval(s0,ROOF_FRONT,FRONT_ROOF),g.map_oval(s0,ROOF_BACK,BACK_ROOF),g.map_oval(s1,ROOF_BACK,BACK_ROOF),g.map_oval(s1,ROOF_FRONT,FRONT_ROOF)]
  bot=[(x,y,z-.10) for x,y,z in p]
  faces=[(0,1,2,3),(7,6,5,4),*((j,i,i+4,j+4) for i,j in zip(range(4),[1,2,3,0]))]
  a.mesh['summit_roof'].indexed(p+bot,faces)
 for i in range(g.BAYS*2):
  s=i*g.PITCH/2
  a.rect(s,-.07,.07,ENT_TOP-.16,ENT_TOP+.09,ROOF_FRONT+.05,ROOF_BACK,'summit_beam',join=0.)
 # One visibly bounded timber gallery: no claimed exact count,
 # joinery, species, ancient seating chart, or connected access.
 # The physical support blocks are behind the column row.
 for j in range(ROWS):
  d0=TIER_START+j*ROW_WIDTH;d1=d0+ROW_WIDTH
  z=DECK+(j+1)*RISE
  for i in range(g.BAYS):
   lo=i*g.PITCH+HALF_AISLE;hi=(i+1)*g.PITCH-HALF_AISLE
   for k in range(4):
    s0=lo+(hi-lo)*k/4;s1=lo+(hi-lo)*(k+1)/4
    a.annulus(s0,s1,d0,d1,DECK,z-.09,'summit_beam')
    a.annulus(s0+.002,s1-.002,d0,d1,z-.09,z,'summit_board_'+str((i+j+k)%3))
 # Every modeled timber sector has support atop prior annular slab.
 # Aisles excluded rather than invented stairs.
 stats={n:m.stats() for n,m in a.mesh.items()}
 assert TIER_DEPTH < -g.THICK and ROOF_BACK > -g.THICK
 assert 0<DECK<CAP_TOP<FRONT_ROOF<g.HEIGHT
 assert D_COLUMN-RADIUS > -(ring.R2+ring.THICK)
 assert g.PITCH-2*HALF_AISLE>2.
 assert all(math.isfinite(x) for m in a.mesh.values() for p in m.v for x in p)
 for m in a.mesh.values():
  assert all(len(f)>=3 and all(0<=i<len(m.v) for i in f) for f in m.f)
 return a.mesh,{'archaeological_portico_and_wood_seats':True,'exact_flavian_portico_shape_claim':False,'portico_columns_over_bearing_piers':g.BAYS,'modeled_timber_rows_hypothesis':ROWS,'deck_z_m':DECK,'column_d_m':D_COLUMN,'column_height_m':CAP_TOP-DECK,'roof_front_back_z_m':[FRONT_ROOF,BACK_ROOF],'roof_depth_m':ROOF_BACK-ROOF_FRONT,'timber_width_m':ROW_WIDTH,'timber_rise_m':RISE,'timber_tier_start_end_d_m':[TIER_START,TIER_DEPTH],'explicitly_not_connected_public_route':True,'mesh_stats':stats}

def material(name,finish_imgs,oldmarble):
 import bpy
 import cp21_finish as f
 # Stone mineral map is generic licensed modern marble, not ancient
 # column material; subdued gray colors distinguish upper order.
 if name.startswith(('summit_shaft','summit_trim','summit_architrave')):
  n=int(name[-1]) if name[-1].isdigit() else 2
  return f.make_material('cavea_marble_wall_'+str(n),finish_imgs,oldmarble)
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 def N(k):return n.new(k)
 p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface'])
 if name=='summit_roof':
  p.inputs['Base Color'].default_value=(.21,.12,.075,1);p.inputs['Roughness'].default_value=.87
 else:
  # Bounded natural timber tones and anisotropic microstructure,
  # procedural, no species or exact ancient pigmentation attribution.
  co=N('ShaderNodeTexCoord');s=N('ShaderNodeVectorMath');s.operation='MULTIPLY';s.inputs[1].default_value=(1.7,2.5,44.0);l.new(co.outputs['Object'],s.inputs[0])
  no=N('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.8;no.inputs['Detail'].default_value=2.;l.new(s.outputs[0],no.inputs['Vector'])
  v=N('ShaderNodeValToRGB');k=int(name[-1]) if name[-1].isdigit() else 1;scale=(.84,1.,1.15)[k]
  v.color_ramp.elements[0].color=(.10*scale,.047*scale,.018*scale,1);v.color_ramp.elements[1].color=(.31*scale,.17*scale,.076*scale,1)
  l.new(no.outputs['Fac'],v.inputs[0]);l.new(v.outputs[0],p.inputs['Base Color'])
  p.inputs['Roughness'].default_value=.78
  b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=.0011;l.new(no.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 return m

if __name__=='__main__':
 print(json.dumps(build()[1],indent=2))
