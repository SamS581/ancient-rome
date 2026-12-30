"""Source-informed optional exterior travertine finishing contrast.
No site-specific measured albedo, no medieval clamp holes, no ruin.
Uses existing verified CC0 analogues and original metric procedural bump.
"""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'assets'
GROUPS={'ashlar':{'indices':[0,1,2,3,4,5,6],'roughness':(.67,.85),'pore_m':.0065,'tool_m':.0025},
        'shaft':{'indices':[0,1,2,3,4,5,6],'roughness':(.57,.77),'pore_m':.0028,'tool_m':.00065},
        'moulding':{'indices':[],'roughness':(.50,.69),'pore_m':.0018,'tool_m':.00035}}
ROUGH_BLOCK_GROUPS=(1,4,6) # material groups, not measured placement or count
NAMES=tuple([f'travertine_{i}' for i in range(7)]+[f'travertine_shaft_{i}' for i in range(7)]+['ornamental_stone'])
def group(name):
 if name=='ornamental_stone':return 'moulding',3
 if name.startswith('travertine_shaft_'):return 'shaft',int(name[-1])
 assert name.startswith('travertine_');return 'ashlar',int(name[-1])
def load():
 import bpy
 info=json.loads((ROOT/'cp7-materials.json').read_text());imgs={}
 for i in range(4):
  name=f'dressed{i}-color.jpg';m=info['derived'][name];p=ROOT/'cp7-material'/name
  assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],name
  img=bpy.data.images.load(str(p),check_existing=True);img.colorspace_settings.name=m['color_space'];imgs[name]=img
 info29=json.loads((ROOT/'cp29-material'/'manifest.json').read_text())
 p=ROOT/'cp29-material'/'point-chisel-height.png'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==info29['sha256']
 img=bpy.data.images.load(str(p),check_existing=True);img.colorspace_settings.name='Non-Color';imgs[p.name]=img
 return imgs,info,info29
def make(name,base,bundle):
 import bpy
 kind,i=group(name);spec=GROUPS[kind];imgs,manifest,chisel=bundle
 m=bpy.data.materials.new('cp29_exposed_'+name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 def N(k):return n.new(k)
 def scale(pos,values):
  v=N('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=values;l.new(pos,v.inputs[0]);return v.outputs[0]
 def phase(pos,values):
  v=N('ShaderNodeVectorMath');v.operation='ADD';v.inputs[1].default_value=values;l.new(pos,v.inputs[0]);return v.outputs[0]
 def tex(img,pos):
  t=N('ShaderNodeTexImage');t.image=img;t.projection='BOX';t.projection_blend=.12;t.extension='REPEAT';l.new(pos,t.inputs['Vector']);return t.outputs['Color']
 def mathn(op,a,b):
  t=N('ShaderNodeMath');t.operation=op
  for j,x in enumerate((a,b)):
   if isinstance(x,(int,float)):t.inputs[j].default_value=x
   else:l.new(x,t.inputs[j])
  return t.outputs[0]
 def mix(a,b,fac):
  v=N('ShaderNodeMixRGB');v.blend_type='MIX'
  for j,x in enumerate((fac,a,b)):
   if isinstance(x,(int,float,tuple)):v.inputs[j].default_value=x
   else:l.new(x,v.inputs[j])
  return v.outputs['Color']
 def ramp(a,low,high,minv=.0,maxv=1.):
  r=N('ShaderNodeValToRGB');r.color_ramp.elements[0].position=minv;r.color_ramp.elements[1].position=maxv;r.color_ramp.elements[0].color=(*low,1);r.color_ramp.elements[1].color=(*high,1);l.new(a,r.inputs[0]);return r.outputs[0]
 def noise(pos,size,detail=2.):
  q=N('ShaderNodeTexNoise');q.inputs['Scale'].default_value=size;q.inputs['Detail'].default_value=detail;l.new(pos,q.inputs['Vector']);return q.outputs['Fac']
 def grey(c):
  q=N('ShaderNodeRGBToBW');l.new(c,q.inputs[0]);return q.outputs[0]
 p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface'])
 co=N('ShaderNodeTexCoord').outputs['Object']
 offset=(.173*i,.287*i,.413*i)
 pos=phase(scale(co,(1/1.2,)*3),offset)
 # Existing CC0 geological-looking procedural travertine reference:
 # use only its subtle low-frequency banding, not polished appearance.
 strata=grey(tex(base['stone-color.jpg'],pos))
 # Existing real CC0 modern dressed sandstone grain. Different lithology,
 # strictly analogue; preserve source metric crop not exaggerated tiling.
 key=f'dressed{i%4}-color.jpg';ex,ey=manifest['derived'][key]['meter_extent_xy']
 photo_pos=phase(scale(co,(1/ex,1/ex,1/ey)),offset)
 photo=grey(tex(imgs[key],photo_pos))
 value=mathn('ADD',mathn('MULTIPLY',strata,.28),mathn('MULTIPLY',photo,.72))
 # Reserve differing pale matte quality within broad travertine category.
 # A narrow warm-neutral contrast, not exact ancient quarry color.
 tint=[.93,.96,.99,1.025,1.055,1.08,.965][i]
 lo,hi=((.34,.315,.272),(.64,.605,.535)) if kind=='ashlar' else ((.44,.414,.362),(.73,.70,.637))
 clean=ramp(value,tuple(c*tint for c in lo),tuple(c*tint for c in hi),.12,.57)
 # Small bounded mineral dust at base, stochastic low contrast, no rain
 # streaks copied from today, medieval holes, crusts, algae, or wear map.
 z=N('ShaderNodeSeparateXYZ');l.new(co,z.inputs['Vector'])
 dust=N('ShaderNodeMapRange');dust.clamp=True;dust.inputs['From Min'].default_value=-.35;dust.inputs['From Max'].default_value=.88
 dust.inputs['To Min'].default_value=.26;dust.inputs['To Max'].default_value=0;l.new(z.outputs['Z'],dust.inputs['Value'])
 mottling=noise(scale(co,(1,1,.4)),3.5)
 fac=mathn('MULTIPLY',dust.outputs['Result'],mottling)
 color=mix(clean,(.30,.267,.214,1),fac)
 l.new(color,p.inputs['Base Color'])
 # Coherent mineral pore bump and true roughness from same CC0 map
 # asset, no geometry displacement or fake baked shadows.
 pores=tex(base['stone-pores.png'],pos)
 rough=tex(base['stone-roughness.png'],pos)
 r=N('ShaderNodeMapRange');r.inputs['To Min'].default_value=spec['roughness'][0];r.inputs['To Max'].default_value=spec['roughness'][1]
 l.new(rough,r.inputs['Value']);l.new(r.outputs['Result'],p.inputs['Roughness'])
 pore=N('ShaderNodeBump');pore.inputs['Strength'].default_value=.45;pore.inputs['Distance'].default_value=spec['pore_m']
 l.new(pores,pore.inputs['Height'])
 # Original procedural sparse short point-tool depressions, not a photo,
 # inferred mm marks (archaeology supports rough tooling, not these sizes).
 # Only some groups intensify rough work; carved shafts/caps very subtle.
 tools=tex(imgs['point-chisel-height.png'],pos)
 tool=N('ShaderNodeBump');tool.inputs['Distance'].default_value=spec['tool_m']
 tool.inputs['Strength'].default_value=(.46 if kind=='ashlar' and i in ROUGH_BLOCK_GROUPS else .15)
 l.new(tools,tool.inputs['Height']);l.new(pore.outputs['Normal'],tool.inputs['Normal']);l.new(tool.outputs['Normal'],p.inputs['Normal'])
 m.diffuse_color=(.63,.60,.54,1)
 m['scope']='exterior finish only; no geometry displacement';m['historical_exact_color_or_mark_placement']=False;m['finish_grade']=kind;m['pore_bump_m']=spec['pore_m'];m['tool_bump_m']=spec['tool_m'];m['roughness_min']=spec['roughness'][0];m['roughness_max']=spec['roughness'][1]
 return m
def verify(objects):
 results={};expected=set(NAMES)
 for ob in objects:
  if ob.name not in expected:continue
  assert len(ob.data.materials)==1;mat=ob.data.materials[0];k,i=group(ob.name);s=GROUPS[k]
  assert mat.name=='cp29_exposed_'+ob.name and mat['finish_grade']==k
  assert abs(mat['pore_bump_m']-s['pore_m'])<1e-8 and abs(mat['tool_bump_m']-s['tool_m'])<1e-8
  bs=[n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'][0]
  out=[n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeOutputMaterial'][0]
  assert bs.inputs['Base Color'].is_linked and bs.inputs['Roughness'].is_linked and bs.inputs['Normal'].is_linked
  assert not out.inputs['Displacement'].is_linked
  results[ob.name]={'finish_grade':k,'vertices':len(ob.data.vertices),'polygons':len(ob.data.polygons),'pore_bump_m':s['pore_m'],'tool_bump_m':s['tool_m'],'roughness_interval':s['roughness'],'actual_shader_links':True}
 assert set(results)==expected,(set(results),expected)
 assert GROUPS['ashlar']['pore_m']>GROUPS['shaft']['pore_m']>GROUPS['moulding']['pore_m']
 return {'actual_material_assignment':results,'actual_groups':{'ashlar':7,'shaft':7,'moulding':1},'geometry_displacement':False,'rough_tool_group_ids_inferred':list(ROUGH_BLOCK_GROUPS),'exact_historic_appearance_claim':False,'known_later_clamp_removal_holes_added':False}
