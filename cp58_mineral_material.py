"""Material-only CP58, actual mineral-source palette and stationary grain.
No source photo motif, no measured ancient reflectometry or geometry change.
"""
from pathlib import Path
import json,hashlib
import bpy
base=Path(__file__).resolve().parent
M=(base/'assets/cp58/manifest.json')
manifest=json.loads(M.read_text())
for name,d in {**manifest['sources'],**manifest['grains']}.items():
 p=base/'assets/cp58'/name
 assert p.stat().st_size==d['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==d['sha256'],name
P=manifest['palette']
GIALLO={'giallo_fluted_drums','yellow_joint_backing','rear_panel_yellow'}
WHITE_EXACT={'portico_marble_floor','wall_plinth','pilaster_base','attic_plain','attic_coping','dry_podium_coping','dry_podium_plinth'}
def family(name):
 if name in GIALLO:return 'giallo'
 if name=='cipollino_axis_strip':return 'cipollino'
 if 'white' in name or name.startswith('flat_pilaster') or name in WHITE_EXACT:return 'white'
 if name=='packed_earth':return 'earth'
 return None
def make(name,imagefile):
 fam=family(name);assert fam
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 co=n.new('ShaderNodeTexCoord').outputs['Object']
 def vector(op,sig,val):
  q=n.new('ShaderNodeVectorMath');q.operation=op;l.new(sig,q.inputs[0])
  if op=='SCALE':q.inputs['Scale'].default_value=val
  else:q.inputs[1].default_value=val
  return q.outputs[0]
 def noise(scale,detail=2,vec=co):
  t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail;l.new(vec,t.inputs['Vector']);return t
 def ramp(sig,stops,interp='LINEAR'):
  t=n.new('ShaderNodeValToRGB');cr=t.color_ramp;cr.interpolation=interp
  for i,(x,color) in enumerate(stops):
   e=cr.elements[i] if i<2 else cr.elements.new(x);e.position=x;e.color=(*color,1) if len(color)==3 else (*([color[0]]*3),1)
  l.new(sig,t.inputs[0]);return t.outputs['Color']
 def mix(a,b,f,mode='MIX'):
  q=n.new('ShaderNodeMixRGB');q.blend_type=mode
  if isinstance(f,(int,float)):q.inputs[0].default_value=f
  else:l.new(f,q.inputs[0])
  if isinstance(a,(list,tuple)):q.inputs[1].default_value=(*a,1)
  else:l.new(a,q.inputs[1])
  if isinstance(b,(list,tuple)):q.inputs[2].default_value=(*b,1)
  else:l.new(b,q.inputs[2])
  return q.outputs[0]
 def tex(rel,scale=1.,non=False,vec=co):
  q=n.new('ShaderNodeTexImage');q.image=imagefile(base/rel,non);q.projection='BOX';q.projection_blend=.2
  l.new(vector('SCALE',vec,scale),q.inputs['Vector']);return q.outputs['Color']
 def bump(sig,dist,strength):
  q=n.new('ShaderNodeBump');q.inputs['Distance'].default_value=dist;q.inputs['Strength'].default_value=strength;l.new(sig,q.inputs['Height']);l.new(q.outputs['Normal'],p.inputs['Normal'])
 def grayr(sig,a,b):return ramp(sig,[(0.,(a,)),(1.,(b,))])
 if fam=='giallo':
  c=P['giallo_linear']
  # Two physical scales: broad variegated limestone matrix and irregular
  # few-mm iron vein, cm-wide pale calcite band, based on museum mineral source.
  warp=noise(12.,3).outputs['Color'];ws=vector('SCALE',warp,.10)
  v=n.new('ShaderNodeVectorMath');v.operation='ADD';l.new(co,v.inputs[0]);l.new(ws,v.inputs[1]);mapped=v.outputs[0]
  broad=noise(3.3,3,mapped).outputs['Fac']
  body=ramp(broad,[(.13,c[0]),(.50,c[1]),(.86,c[2])],'EASE')
  vor=n.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=7.5;l.new(mapped,vor.inputs['Vector']);dist=vor.outputs['Distance']
  pale=ramp(dist,[(0.,(.2,)),(.022,(.92,)),(.060,(.72,)),(.12,(0.,))],'EASE')
  angular=ramp(dist,[(0.,(.82,)),(.012,(.65,)),(.023,(0.,))],'EASE')
  occurrence=ramp(noise(2.6,2,mapped).outputs['Fac'],[(.2,(0.,)),(.65,(1.,))],'EASE')
  q=n.new('ShaderNodeMath');q.operation='MULTIPLY';l.new(angular,q.inputs[0]);l.new(occurrence,q.inputs[1])
  veins=mix(mix(body,P['giallo_pale_vein_linear'],pale),P['giallo_ferruginous_vein_linear'],q.outputs[0])
  # Small actual limestone analogue texture (CC0 Marble026) modulates
  # restrained grain; broad source color and veining are independent.
  fine=tex('assets/pacis/Marble026_1K-JPG_Color.jpg',1.15)
  l.new(mix(veins,grayr(fine,.78,1.18),.35,'MULTIPLY'),p.inputs['Base Color'])
  l.new(tex('assets/pacis/Marble026_1K-JPG_Roughness.jpg',1.15,True),p.inputs['Roughness'])
  bump(tex('assets/pacis/Marble026_1K-JPG_Displacement.jpg',1.15,True),.0016,.18)
 elif fam=='cipollino':
  # Folded green-clastic bands source Ephesus actual pigment family.
  # GeoDIL polished same-name specimen statistically supplies fine grain only.
  v=vector('MULTIPLY',co,(.48,2.2,1.0));q=n.new('ShaderNodeTexWave');q.wave_type='BANDS';q.bands_direction='DIAGONAL'
  q.inputs['Scale'].default_value=5.5;q.inputs['Distortion'].default_value=4.;q.inputs['Detail'].default_value=4.;q.inputs['Detail Scale'].default_value=1.4;l.new(v,q.inputs['Vector'])
  c=P['cipollino_linear'];body=ramp(q.outputs['Fac'],[(.12,c[0]),(.48,c[1]),(.85,c[2])],'EASE')
  grain=tex('assets/cp58/cipollino-grain.png',1./.074,True)
  l.new(mix(body,grayr(grain,.82,1.15),.38,'MULTIPLY'),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.36
  # Generic physically smooth marble normal only; not photometric normal.
  bump(noise(88,2).outputs['Fac'],.0009,.14)
 elif fam=='white':
  orig=tex('assets/material/meta-marble-color.jpg',.79)
  grain=tex('assets/cp58/white-grain.png',1./.042,True)
  # Preserve original CC0 marble body. Non-period Georgia calcite specimen
  # adds only restrained real source grain spectrum, never actual color/shape.
  body=mix(orig,grayr(grain,.78,1.14),.40,'MULTIPLY')
  broad=noise(1.85,3).outputs['Fac']
  var=grayr(broad,.77,1.03)
  l.new(mix(body,var,.48,'MULTIPLY'),p.inputs['Base Color'])
  p.inputs['Roughness'].default_value=.37 if ('floor' in name or 'treads' in name) else .31
  bump(noise(80,2).outputs['Fac'],.0011,.16)
 else:
  stem='assets/pacis/Ground102_1K-JPG_';c=tex(stem+'Color.jpg',.83)
  # Source photogrammetry itself, weak broad dry packing variation rather
  # than a flat brown procedural surface; no added historical trace.
  variation=grayr(noise(.47,3).outputs['Fac'],.66,1.15)
  l.new(mix(c,variation,.48,'MULTIPLY'),p.inputs['Base Color'])
  l.new(tex(stem+'Roughness.jpg',.83,True),p.inputs['Roughness'])
  bump(tex(stem+'Displacement.jpg',.83,True),.019,.63)
 return m
