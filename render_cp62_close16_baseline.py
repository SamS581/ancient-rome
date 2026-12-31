"""One-thread standalone CP54 actual Blender stage; no import of other scene.
blender -b -t 1 --python render_cp54_pacis.py -- --view garden-primary --out out/cp54-primary
"""
import bpy, math, sys, json, hashlib, argparse, time
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cp54_pacis import *
from cp59_transverse_front import CAM59
from cp60_axial_shrine import CAM60
CAM61_WING={'rear-wing-eye': ((37.0, 29.5, 1.65), (64.0, 22.4, 6.2)), 'rear-wing-translated': ((39.0, 29.5, 1.65), (66.0, 22.4, 6.2))}
from cp62_probe_oracle import CAM62,BODY62
ALL_CAMERAS={**CAMERAS,**CAM59,**CAM60,**CAM61_WING,**CAM62}
P=argparse.ArgumentParser()
P.add_argument('--view',choices=ALL_CAMERAS,default='garden-primary')
P.add_argument('--out',type=Path,required=True)
P.add_argument('--samples',type=int,default=16)
P.add_argument('--width',type=int,default=768)
P.add_argument('--height',type=int,default=576)
P.add_argument('--audit-only',action='store_true')
P.add_argument('--mature-cp55',action='store_true')
P.add_argument('--continuous-cp56',action='store_true')
P.add_argument('--front-cp59',action='store_true')
P.add_argument('--shrine-cp60',action='store_true')
P.add_argument('--rear-wing-cp61',action='store_true')
P.add_argument('--wing-attic-cp61',action='store_true')
P.add_argument('--capital-detail-cp62',action='store_true')
args=P.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not args.continuous_cp56 or args.mature_cp55,'CP56 extends CP55 only'
assert not args.front_cp59 or args.continuous_cp56,'CP59 extends CP56 only'
assert not args.shrine_cp60 or args.continuous_cp56,'CP60 extends CP56 region only'
assert not args.rear_wing_cp61 or args.shrine_cp60,'CP61 extends CP60 shrine only'
assert not args.wing_attic_cp61 or args.rear_wing_cp61,'attic is independent optional source scope'
assert not args.capital_detail_cp62 or args.rear_wing_cp61,'CP62 detail modifies CP61 only'
assert args.view not in CAM62 or args.rear_wing_cp61,'CP62 detail eye views actual CP61 wing baseline/candidate'
args.out.mkdir(parents=True,exist_ok=True)
base=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
images={}
manifest=json.loads((base/'assets/pacis/manifest.json').read_text())
for n,v in manifest.items():
 p=base/'assets/pacis'/n
 assert p.stat().st_size==v['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']
def imagefile(p,noncolor=False):
 key=(str(p),noncolor)
 if key not in images:
  im=bpy.data.images.load(str(p),check_existing=False)
  if noncolor:im.colorspace_settings.name='Non-Color'
  images[key]=im
 return images[key]
def material(name):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links
 p=n.get('Principled BSDF')
 p.inputs['Roughness'].default_value=.57
 name={'cp60_giallo_shafts':'giallo_fluted_drums','cp60_shaft_core':'yellow_joint_backing','cp60_hall_wall':'rear_tuff_wall','cp60_platform_bed':'podium_bedding','cp60_landing_bed':'podium_bedding','cp60_stair_bed':'podium_bedding','cp60_pier_core':'rear_tuff_wall','cp60_ground_extension':'packed_earth','cp60_roof_shell':'roof_tile_underlay','cp60_wood_ceiling':'wood_ceiling','cp60_wood_tie':'wood_tie_beams','cp60_wood_side_beam':'wood_tie_beams'}.get(name,name)
 if name.startswith('cp61_'):
  name=name[5:]
  name={'ground_extra':'packed_earth','platform_bedding':'podium_bedding','marble_floor':'portico_marble_floor','stair_backing':'white_stair_backing','white_stair_tread':'white_stair_treads'}.get(name,name)
 co=n.new('ShaderNodeTexCoord')
 def tex(path,non=False,scale=1):
  v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs['Scale'].default_value=scale
  l.new(co.outputs['Object'],v.inputs[0])
  im=n.new('ShaderNodeTexImage');im.image=imagefile(path,non);im.projection='BOX';im.projection_blend=.16
  l.new(v.outputs[0],im.inputs['Vector']);return im.outputs['Color']
 def color(c):p.inputs['Base Color'].default_value=(*c,1)
 def multiply(sig,c):
  mx=n.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[2].default_value=(*c,1);l.new(sig,mx.inputs[1]);return mx.outputs[0]
 def bump(sig,d,strength=.38):
  b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=d;b.inputs['Strength'].default_value=strength;l.new(sig,b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 def noise(scale,detail=2):
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;l.new(co.outputs['Object'],q.inputs['Vector']);return q.outputs['Fac']
 if name=='cp59_africano_drums' or name=='cp59_africano_core':
  # Source description: poorly sorted grey-brown limestone clasts in red/
  # brown ferruginous matrix. Original nonrepeating breccia interpretation.
  warp=n.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=4.;warp.inputs['Detail'].default_value=3.;l.new(co.outputs['Object'],warp.inputs['Vector'])
  scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.20;l.new(warp.outputs['Color'],scale.inputs[0])
  v=n.new('ShaderNodeVectorMath');v.operation='ADD';l.new(co.outputs['Object'],v.inputs[0]);l.new(scale.outputs[0],v.inputs[1])
  vor=n.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=6.0;l.new(v.outputs[0],vor.inputs['Vector'])
  cell=n.new('ShaderNodeTexVoronoi');cell.inputs['Scale'].default_value=6.0;l.new(v.outputs[0],cell.inputs['Vector'])
  clast=n.new('ShaderNodeValToRGB');clast.color_ramp.elements[0].color=(.065,.057,.054,1);clast.color_ramp.elements[1].color=(.48,.41,.36,1);l.new(cell.outputs['Color'],clast.inputs[0])
  mat=n.new('ShaderNodeValToRGB');mat.color_ramp.elements[0].color=(.10,.048,.042,1);mat.color_ramp.elements[1].color=(.32,.13,.09,1);l.new(noise(8,3),mat.inputs[0])
  edge=n.new('ShaderNodeValToRGB');edge.color_ramp.elements[0].position=.023;edge.color_ramp.elements[1].position=.075;l.new(vor.outputs['Distance'],edge.inputs[0])
  mix=n.new('ShaderNodeMixRGB');l.new(edge.outputs[0],mix.inputs[0]);l.new(mat.outputs[0],mix.inputs[1]);l.new(clast.outputs[0],mix.inputs[2])
  l.new(mix.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.39;bump(noise(100,2),.0012,.18)
 elif name in ('cp59_front_wall_core','cp59_peperino_outer_blocks','cp59_paving_bed'):
  sig=tex(base/'assets/material/stone-color.jpg',scale=.85);l.new(multiply(sig,(.61,.55,.49)),p.inputs['Base Color']);bump(tex(base/'assets/material/stone-pores.png',True,.85),.006,.42)
 elif name=='cp59_front_inner_finish':
  v=n.new('ShaderNodeValToRGB');v.color_ramp.elements[0].color=(.39,.35,.30,1);v.color_ramp.elements[1].color=(.59,.54,.46,1);l.new(noise(2.1,2),v.inputs[0]);l.new(v.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.68;bump(noise(49,2),.003,.24)
 elif name=='cp59_ground_extension':
  stem=base/'assets/pacis/Ground102_1K-JPG_';sig=tex(Path(str(stem)+'Color.jpg'),scale=.83);l.new(multiply(sig,(.80,.76,.69)),p.inputs['Base Color']);l.new(tex(Path(str(stem)+'Roughness.jpg'),True,.83),p.inputs['Roughness']);bump(tex(Path(str(stem)+'Displacement.jpg'),True,.83),.015,.65)
 elif name=='packed_earth':
  stem=base/'assets/pacis/Ground102_1K-JPG_'
  sig=tex(Path(str(stem)+'Color.jpg'),scale=.83)
  l.new(multiply(sig,(.80,.76,.69)) if args.mature_cp55 else sig,p.inputs['Base Color'])
  l.new(tex(Path(str(stem)+'Roughness.jpg'),True,.83),p.inputs['Roughness'])
  bump(tex(Path(str(stem)+'Displacement.jpg'),True,.83),.015,.65)
 elif name in ('giallo_fluted_drums','yellow_joint_backing','rear_panel_yellow'):
  stem=base/'assets/pacis/Marble026_1K-JPG_'
  # CC0 analog source actual diffuse, interpreted ochre/cream breccia over existing mineral texture.
  sig=tex(Path(str(stem)+'Color.jpg'),scale=1.15)
  vor=n.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=4.2
  warp=n.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=3.;warp.inputs['Detail'].default_value=3.;l.new(co.outputs['Object'],warp.inputs['Vector'])
  vscale=n.new('ShaderNodeVectorMath');vscale.operation='SCALE';vscale.inputs['Scale'].default_value=.15;l.new(warp.outputs['Color'],vscale.inputs[0])
  vs=n.new('ShaderNodeVectorMath');vs.operation='ADD';l.new(co.outputs['Object'],vs.inputs[0]);l.new(vscale.outputs[0],vs.inputs[1]);l.new(vs.outputs[0],vor.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.009;ramp.color_ramp.elements[0].color=(.53,.28,.11,1) if args.mature_cp55 else (.53,.38,.20,1);ramp.color_ramp.elements[1].position=.078;ramp.color_ramp.elements[1].color=(1,.95,.80,1);l.new(vor.outputs['Distance'],ramp.inputs[0])
  mx=n.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.76 if args.mature_cp55 else .58;l.new(sig,mx.inputs[1]);l.new(ramp.outputs['Color'],mx.inputs[2]);l.new(multiply(mx.outputs[0],(.82,.57,.30)) if args.mature_cp55 else mx.outputs[0],p.inputs['Base Color'])
  l.new(tex(Path(str(stem)+'Roughness.jpg'),True,1.15),p.inputs['Roughness']);bump(tex(Path(str(stem)+'Displacement.jpg'),True,1.15),.003,.18)
 elif 'white' in name or name.startswith('flat_pilaster') or name in ('portico_marble_floor','wall_plinth','pilaster_base','attic_plain','attic_coping','dry_podium_coping','dry_podium_plinth'):
  sig=tex(base/'assets/material/meta-marble-color.jpg',scale=.79)
  l.new(multiply(sig,(.75,.73,.68) if args.mature_cp55 else (.85,.83,.79)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.43
  bump(noise(75,2),.0017,.22)
 elif name=='cipollino_axis_strip':
  sig=tex(base/'assets/material/meta-marble-color.jpg',scale=1.2)
  if args.mature_cp55:
   # Folded chlorite/epidote-rich bands, inspired by Corsi 90; not a copied scan.
   v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(.45,1.0,4.5);l.new(co.outputs['Object'],v.inputs[0])
   q=n.new('ShaderNodeTexWave');q.wave_type='BANDS';q.bands_direction='DIAGONAL';q.inputs['Scale'].default_value=13.;q.inputs['Distortion'].default_value=4.;q.inputs['Detail'].default_value=4.;l.new(v.outputs[0],q.inputs['Vector'])
   ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.24;ramp.color_ramp.elements[0].color=(.34,.45,.30,1);ramp.color_ramp.elements[1].position=.76;ramp.color_ramp.elements[1].color=(.84,.85,.72,1);l.new(q.outputs['Fac'],ramp.inputs[0])
   mx=n.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.92;l.new(sig,mx.inputs[1]);l.new(ramp.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],p.inputs['Base Color'])
  else:l.new(multiply(sig,(.52,.67,.52)),p.inputs['Base Color'])
  p.inputs['Roughness'].default_value=.43
 elif name in ('rear_tuff_wall','podium_bedding','dry_podium_core'):
  sig=tex(base/'assets/material/stone-color.jpg',scale=.87);l.new(multiply(sig,(.63,.57,.48)),p.inputs['Base Color'])
  bump(tex(base/'assets/material/stone-pores.png',True,.87),.006,.45)
 elif name.startswith('wood_'):
  v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(7,2,55);l.new(co.outputs['Object'],v.inputs[0])
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=2.;q.inputs['Detail'].default_value=3.;l.new(v.outputs[0],q.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.12,.068,.034,1);ramp.color_ramp.elements[1].color=(.35,.23,.12,1);l.new(q.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color']);bump(q.outputs['Fac'],.002,.24)
 elif name=='roof_tile_underlay':
  color((.48,.43,.37));bump(noise(14),.005,.22)
 elif name.startswith('rose_leaf'):
  i=int(name[-1]);color((.036+.008*i,.135+.019*i,.033+.006*i) if args.mature_cp55 else (.035+.008*i,.105+.016*i,.028+.005*i));p.inputs['Roughness'].default_value=.56;p.inputs['Subsurface Weight'].default_value=.12
 elif name.startswith('rose_petal'):
  i=int(name[-1]);color((.48+.055*i,.035+.017*i,.13+.03*i));p.inputs['Roughness'].default_value=.64;p.inputs['Subsurface Weight'].default_value=.10
 elif name=='rose_stamen':color((.66,.39,.06))
 elif name=='rose_stem':color((.13,.16,.056))
 else:raise AssertionError(name)
 return m
t0=time.monotonic()
p=Pacis().build()
if args.mature_cp55:
 from cp55_mature import replant
 p=replant(p)
if args.continuous_cp56:
 from cp56_portico_continuity import extend
 p=extend(p)
if args.front_cp59:
 from cp59_transverse_front import extend_front
 p=extend_front(p)
if args.shrine_cp60:
 from cp60_axial_shrine import extend_shrine
 p=extend_shrine(p)
if args.rear_wing_cp61:
 from cp61_rear_wing import extend_rearwing
 p=extend_rearwing(p,args.wing_attic_cp61)
if args.capital_detail_cp62:
 from cp62_column_detail import extend_detail
 p=extend_detail(p)
objects={}
for name,b in p.mesh.items():
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(b.v,[],b.f);mesh.update()
 assert not mesh.validate(verbose=False),name+' invalid mesh'
 ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);ob.data.materials.append(material(name));objects[name]=ob
 if name in ('giallo_fluted_drums','white_base','white_capital_core','white_capital_leaf','cp59_africano_drums','cp59_white_base','cp59_white_capital_core','cp59_white_capital_leaf','cp60_giallo_shafts','cp60_white_base','cp60_white_capital_core','cp60_white_capital_leaf','cp61_giallo_fluted_drums','cp61_white_base','cp61_white_capital_core','cp61_white_capital_leaf','cp62_white_capital_helix','cp62_white_flat_cap_leaf','cp62_white_flat_cap_helix'):
  for poly in mesh.polygons:
   if len(poly.vertices)<20:poly.use_smooth=True
del p.mesh
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
checks=[]
def ray(label,o,d,name=None,z=None,tol=.008,dist=40,miss=False):
 ok,loc,normal,idx,ob,_=scene.ray_cast(deps,Vector(o),Vector(d),distance=dist)
 got=ob.name if ok else None
 passed=(not ok) if miss else bool(ok and (name is None or (got in name if isinstance(name,tuple) else got==name)) and (z is None or abs(loc.z-z)<=tol))
 checks.append({'label':label,'pass':passed,'origin':list(o),'direction':list(d),'name':got,'hit':list(loc) if ok else None,'expected_name':name,'expected_z':z,'tolerance_m':tol})
# Seven independent column section and supports.
for x in COLS:
 ray(f'base top {x}',(x,.65,PLATFORM+.4),(0,0,-1),'white_base_plinth',PLATFORM+.115)
 ray(f'shaft skin {x}',(x,1.2,PLATFORM+BASE+3.0),(0,-1,0),'giallo_fluted_drums',dist=1.3)
 ray(f'capital support {x}',(x,1.1,TOP-.04),(0,-1,0),'white_abacus',dist=.8)
for i in range(5):
 y=STEP_EDGE+(5-i-.5)*RUN
 for x in (1.001,5.114,12.501,18.624,23.209):
  ray(f'stair {i} {x}',(x,y,3.1),(0,0,-1),'white_stair_treads',(i+1)*RISER)
# Floor and packed courtyard.
for x in (1.0,5.1,10.2,16.3,23.4):
 for y in (-10.5,-7.1,-4.3,-2.1):
  ray(f'portico floor {x} {y}',(x,y,PLATFORM+.5),(0,0,-1),'portico_marble_floor',PLATFORM)
 for y in (4.1,5.5,16.4,19.2):
  ray(f'courtyard {x} {y}',(x,y,.9),(0,0,-1),'packed_earth',0)
# Dry podium and roof/solid wall depth.
for x in (4.2,8.8,13.8,18.6,22.4):
 for y in (9.0,12.6):
  ray(f'dry podium {x} {y}',(x,y,2),(0,0,-1),'podium_white_top',.92)
for x in (1.7,5.7,9.7,13.7,17.7,21.7):
 ray(f'rear wall {x}',(x,-5,PLATFORM+2.0),(0,-1,0),('rear_panel_white','rear_panel_yellow'),dist=8.0)
 ray(f'ceiling {x}',(x,-5.93,TOP-.25),(0,0,1),'wood_ceiling',TOP+1.12+1.48, .025,dist=5)
 ray(f'column interspace {x}',(x,1.1,PLATFORM+2.0),(0,-1,0),dist=2.2,miss=True)
for i,(x,y,h) in enumerate(p.roses):
 # Ground under planted root patch, not through the upper foliage.
 ray(f'root soil {i}',(x+.16,y,.075),(0,0,-1),'packed_earth',0)
 # A separate base-plane mesh coordinate condition establishes root attachment.
 # No exact ancient specimen geometries claimed.
if args.mature_cp55:
 for i,plant in enumerate(p.audit['actual_plant_bounds']):
  # Garden edge physically separated from stone face; exact plant AABB and the
  # old under-root support ray qualify source-scale growth independently.
  checks.append({'label':f'mature geometry plant {i}','pass':.5<=plant['width_m']<=1.04 and plant['gap_to_podium_m']>=.028 and -.008<=plant['root_height_m']<=0 and .5<=plant['max'][2]<=1.03,'actual':plant})
for label,(loc,target) in CAMERAS.items():
 x,y,z=loc;floor=PLATFORM if label=='portico-eye' else 0
 ray(f'{label} eye ground',(x,y,z),(0,0,-1),'portico_marble_floor' if floor else 'packed_earth',floor)
 for i in range(8):
  a=i*math.tau/8
  for dz in (0,-.50):
   ray(f'{label} body {i} {dz}',(x,y,z+dz),(math.cos(a),math.sin(a),0),dist=.35,miss=True)
# Verify virtual +2m movement, including support and shoulder.
for i in range(21):
 x=-2.4+i/10
 ray(f'virtual path floor {i}',(x,17.1,1.65),(0,0,-1),'packed_earth',0)
 for d in ((0,1,0),(0,-1,0)):
  ray(f'virtual path shoulder {i} {d}',(x,17.1,1.15),d,dist=.35,miss=True)
if args.continuous_cp56:
 from cp56_portico_continuity import ADDED_AXES,NEW_AXES
 # Independently qualified actual new column foot/core/abacus and open bays.
 for x in ADDED_AXES:
  ray(f'CP56 base top {x}',(x,.65,PLATFORM+.4),(0,0,-1),'white_base_plinth',PLATFORM+.115)
  ray(f'CP56 shaft skin {x}',(x,1.2,PLATFORM+BASE+3.),(0,-1,0),'giallo_fluted_drums',dist=1.3)
  ray(f'CP56 abacus {x}',(x,1.1,TOP-.04),(0,-1,0),'white_abacus',dist=.8)
 for x in (-34.3,-22.3,-10.3,-2.3,25.7,29.7,41.7,53.7,61.7):
  ray(f'CP56 open bay {x}',(x,1.1,PLATFORM+2.),(0,-1,0),dist=2.2,miss=True)
  ray(f'CP56 rear panel {x}',(x,-5,PLATFORM+2.),(0,-1,0),('rear_panel_white','rear_panel_yellow'),dist=8.)
  ray(f'CP56 ceiling {x}',(x,-5.93,TOP-.25),(0,0,1),'wood_ceiling',TOP+1.12+1.48,.025,dist=5)
 for xa,xb in ((-37.,-1.),(25.,65.)):
  for k in (1,7,13,19,25):
   x=xa+(k+.5)*1.15
   if x>=xb:continue
   for y in (-10.5,-7.1,-4.3,-2.1):
    ray(f'CP56 floor {x} {y}',(x,y,PLATFORM+.5),(0,0,-1),'portico_marble_floor',PLATFORM)
   xx=xa+(k+.5)*1.4
   if xx>=xb:continue
   for i in range(5):
    y=STEP_EDGE+(5-i-.5)*RUN
    ray(f'CP56 stair {xx} {i}',(xx,y,3.1),(0,0,-1),'white_stair_treads',(i+1)*RISER)
 # Join supports either side of exact original two x boundaries; old tile joints
 # are 6mm wide and bed physically spans them. Never assert virtual exact ancient route.
 for x in (-1.,25.):
  for dx in (-.025,.025):
   ray(f'CP56 floor join {x} {dx}',(x+dx,-4.3,PLATFORM+.5),(0,0,-1),'portico_marble_floor',PLATFORM)
   ray(f'CP56 vault join {x} {dx}',(x+dx,-5.93,TOP-.25),(0,0,1),'wood_ceiling',TOP+1.12+1.48,.025,dist=5)
  ray(f'CP56 narrow bed seam {x}',(x,-4.3,PLATFORM+.5),(0,0,-1),'podium_bedding',PLATFORM-.055)
 for x in (-13.,40.):
  for dx in (-.025,.025):
   ray(f'CP56 courtyard join {x} {dx}',(x+dx,17.1,1.65),(0,0,-1),'packed_earth',0)
# Preserve the selected 512 exact old ray records before any separate additions.
for label,(loc,target) in CAM59.items():
 x,y,z=loc;ray(f'CP59 {label} eye support',loc,(0,0,-1),'packed_earth',0)
 for j in range(8):
  a=j*math.tau/8
  for dz in (0,-.50):
   ray(f'CP59 {label} clearance {j} {dz}',(x,y,z+dz),(math.cos(a),math.sin(a),0),dist=.35,miss=True)
if args.front_cp59:
 from cp59_transverse_front import AXES_FRONT,XW,XC,YMIN,YMAX,Z,H,HT,PAVE_X
 for y in AXES_FRONT:
  ray(f'CP59 plinth {y}',(XC+.78,y,.5),(0,0,-1),'cp59_white_base_plinth',Z+.15)
  ray(f'CP59 shaft {y}',(XC+1.3,y,6.02),(-1,0,0),'cp59_africano_drums',dist=1.5)
  ray(f'CP59 abacus {y}',(XC+1.1,y,Z+H-.05),(-1,0,0),'cp59_white_abacus',dist=.5)
  ray(f'CP59 engaged top {y}',(XC+1.08,y,HT+.5),(0,0,-1),'cp59_white_engaged_entablature',HT)
 for a,b in zip(AXES_FRONT,AXES_FRONT[1:]):
  y=(a+b)/2
  ray(f'CP59 wall between columns {y}',(XC+1.3,y,5.),(-1,0,0),'cp59_front_inner_finish',dist=3.)
  ray(f'CP59 attached wall band {y}',(XW+.38,y,HT+.5),(0,0,-1),'cp59_white_wall_entablature',HT)
 from cp59_strip_oracle import predict
 strip_oracle=predict()
 for q in strip_oracle:
  ray(q['label'],q['origin'],q['direction'],q['expected_name'],q['expected_z'],q['tolerance_m'])
 # Actual support and shallow physical step onto original earthen floor.
 for y in (6.05,21.05,33.05):
  ray(f'CP59 substrate join earth {y}',(PAVE_X+.025,y,.5),(0,0,-1),'packed_earth',0)
  # Last partial tile center, not its 6mm inference joints.
  ray(f'CP59 substrate join paving {y}',(PAVE_X-.025,y,.5),(0,0,-1),'cp59_white_luni_paving',Z)
# New fixed and translated virtual eyes on unchanged CP56 supported pad.
for label,(loc,target) in CAM60.items():
 x,y,z=loc;ray(f'CP60 {label} eye support',loc,(0,0,-1),'packed_earth',0)
 for i in range(8):
  a=i*math.tau/8
  for dz in (0,-.50):
   ray(f'CP60 {label} body {i} {dz}',(x,y,z+dz),(math.cos(a),math.sin(a),0),dist=.35,miss=True)
if args.shrine_cp60:
 from cp60_axial_shrine import FRONT,SECOND,BACK,ROWS,COLY,MIDY,Y0,Y1,WALL,PIER_CLEAR,BASE60,CAP60,FLOOR,TOP60,EAVE,RISE
 for x in ROWS:
  for y in COLY:
   ray(f'CP60 plinth {x} {y}',(x-1.15,y,FLOOR+.5),(0,0,-1),'cp60_white_plinth',FLOOR+.17)
   ray(f'CP60 fluted shaft {x} {y}',(x-1.5,y,FLOOR+BASE60+4.),(1,0,0),'cp60_giallo_shafts',dist=1.5)
   ray(f'CP60 abacus {x} {y}',(x-1.5,y,TOP60-.05),(1,0,0),'cp60_white_abacus',dist=.6)
  for y in ((Y0+PIER_CLEAR[0])/2,(Y1+PIER_CLEAR[1])/2):
   ray(f'CP60 angular pier cap {x} {y}',(x-1.4,y,TOP60-.2),(1,0,0),'cp60_white_pier_cap',dist=.5)
  for y in ((COLY[1]+COLY[2])/2,MIDY,(COLY[3]+COLY[4])/2):
   ray(f'CP60 clear between shafts {x} {y}',(x-1.55,y,FLOOR+1.65),(1,0,0),dist=3.1,miss=True)
   ray(f'CP60 architrave support {x} {y}',(x,y,TOP60-.20),(0,0,1),'cp60_white_architrave',TOP60,dist=.5) 
 # Cella clear frontal axis, genuine deep side/back opaque enclosure.
 ray('CP60 open double row sightline',(FRONT-1.6,MIDY,FLOOR+1.65),(1,0,0),dist=SECOND-FRONT+4.,miss=True)
 ray('CP60 rear chamber closure',(SECOND+3.,Y0+WALL+.8,FLOOR+1.),(1,0,0),'cp60_white_wall_veneer',dist=23.)
 for d in (-1,1):
  ray(f'CP60 cella side closure {d}',(SECOND+2.,MIDY,FLOOR+1.),(0,d,0),'cp60_white_wall_veneer',dist=22.)
 # Floor sample centers beyond column footprints; 12 real support rays.
 for i in (16,22,27):
  for j in (6,12,18,24):
   x=FRONT-.75+(i+.5)*1.18;y=Y0+(j+.5)*1.18
   ray(f'CP60 source hall support {i} {j}',(x,y,FLOOR+.6),(0,0,-1),'cp60_white_floor',FLOOR)
 # Original 20 stair-center probes move exactly with actual riser geometry;
 # frozen independent arithmetic predicts every identity, no relaxed gate.
 from cp60_axial_shrine import OLD_PLATFORM_FRONT,LANDING_FRONT
 landing_oracle=json.loads((base/'proof/cp60-pacis/landing-oracle.json').read_text())
 assert abs(landing_oracle['new_platform_front_x']-LANDING_FRONT)<1e-9 and abs(landing_oracle['old_platform_front_x']-OLD_PLATFORM_FRONT)<1e-9
 assert abs(landing_oracle['column_front_support_margin_m']-(FRONT-1.18-LANDING_FRONT))<1e-9
 assert abs(landing_oracle['pier_front_support_margin_m']-(FRONT-1.14-LANDING_FRONT))<1e-9
 assert len(landing_oracle['new_fixed_stair_checks'])==20
 assert len(landing_oracle['new_landing_toe_checks'])==8 and len(landing_oracle['new_landing_join_checks'])==6
 for q in landing_oracle['new_fixed_stair_checks']+landing_oracle['new_landing_toe_checks']+landing_oracle['new_landing_join_checks']:
  ray(q['label'],q['origin'],q['direction'],q['expected_name'],q['expected_z'],q['tolerance_m'])
 for x in (FRONT+7.,SECOND+4.1):
  for y in (MIDY-4,MIDY+4):
   ray(f'CP60 timber ceiling {x} {y}',(x,y,EAVE-2.),(0,0,1),'cp60_wood_ceiling',EAVE-.24,dist=3.)
 for y in (MIDY-9,MIDY+9):
  z=EAVE+RISE*(1-abs(y-MIDY)/(Y1+.55-MIDY))+.23
  ray(f'CP60 pitched roof {y}',(FRONT+6.,y,EAVE+RISE+2.),(0,0,-1),'cp60_roof_shell',z,.018,dist=8.)
 for y in (34.975,35.025):
  ray(f'CP60 old/new pad contact {y}',(33.,y,.5),(0,0,-1),'packed_earth' if y<35. else 'cp60_ground_extension',0.)
# CP61 independent physical source checks; all prior766 untouched.
if args.rear_wing_cp61:
 from cp61_rear_wing import A,B,AXES61,VFR,VREAR,WING_EAVE,ATTIC_H
 from cp60_axial_shrine import FRONT,LANDING_FRONT
 for y in AXES61:
  ray(f'CP61 plinth {y}',(FRONT-.65,y,PLATFORM+.4),(0,0,-1),'cp61_white_base_plinth',PLATFORM+.115)
  ray(f'CP61 fluted shaft {y}',(FRONT-1.2,y,PLATFORM+BASE+3.),(1,0,0),'cp61_giallo_fluted_drums',dist=1.3)
  ray(f'CP61 abacus {y}',(FRONT-1.1,y,TOP-.04),(1,0,0),'cp61_white_abacus',dist=.8)
 for a,b in zip(AXES61,AXES61[1:]):
  y=(a+b)/2
  ray(f'CP61 open wing bay {y}',(FRONT-1.1,y,PLATFORM+2.),(1,0,0),dist=2.2,miss=True)
  ray(f'CP61 veneer backing {y}',(FRONT+5.,y,PLATFORM+2.),(1,0,0),'cp61_rear_panel_white',dist=8.)
  ray(f'CP61 physical vault {y}',(FRONT+6.075,y,TOP-.25),(0,0,1),'cp61_wood_ceiling',TOP+1.35+1.48,.025,dist=5)
 for i in (3,8,14,20,26):
  for j in (0,4,7,9):
   y=A+(i+.5)*1.18;v=VREAR+(j+.5)*1.18;x=FRONT-v
   ray(f'CP61 wing floor {i} {j}',(x,y,PLATFORM+.5),(0,0,-1),'cp61_marble_floor',PLATFORM)
 for i in range(5):
  x=LANDING_FRONT-(5-i-.5)*RUN;z=(i+1)*RISER
  for j in (4,10,17,24,27):
   y=A+(j+.5)*1.18
   ray(f'CP61 wing stair {i} {j}',(x,y,3.1),(0,0,-1),'cp61_white_stair_tread',z)
 # Actual adjacent shrine support and top-tread seam, no connected route claim.
 for x in (LANDING_FRONT+.06,FRONT+3.):
  for dy in (-.025,.025):
   ray(f'CP61 shrine floor seam {x} {dy}',(x,B+dy,PLATFORM+.4),(0,0,-1),'cp61_marble_floor' if dy<0 else 'cp60_white_floor',PLATFORM)
 for dy in (-.025,.025):
  ray(f'CP61 shrine stair seam {dy}',(LANDING_FRONT-.20,B+dy,3.1),(0,0,-1),'cp61_white_stair_tread' if dy<0 else 'cp60_white_treads',PLATFORM)
 for dy in (-.025,.025):
  ray(f'CP61 rear pad seam {dy}',(77.4,35.+dy,.5),(0,0,-1),'cp61_ground_extra' if dy<0 else 'cp60_ground_extension',0.)
 # Real rear wall contact (base joins bed) and roof eave supports.
 for y in (6.,14.,22.,30.):
  ray(f'CP61 wall substrate contact {y}',(FRONT+13.,y,PLATFORM-.025),(-1,0,0),'cp61_rear_tuff_wall',dist=1.)
  ray(f'CP61 front eave bearing {y}',(FRONT-.32,y,WING_EAVE+.05),(1,0,0),'cp61_wood_eave_support',dist=.5)
  ray(f'CP61 rear eave bearing {y}',(FRONT+13.,y,WING_EAVE+.05),(-1,0,0),'cp61_wood_eave_support',dist=.9)
 # Optional separate attic only; not enabled in initial actual.
 if args.wing_attic_cp61:
  for y in (6.,18.,30.):
   ray(f'CP61 optional attic top {y}',(FRONT,y,WING_EAVE+ATTIC_H+.6),(0,0,-1),'cp61_attic_coping',WING_EAVE+ATTIC_H+.14)
# Preserve all original 882 checks; additional 11 support/body controls
# on the previous CP56 pad qualify the source-relevant close view.
if args.rear_wing_cp61:
 for q in BODY62:
  ray(q['label'],q['origin'],q['direction'],q['expected_name'],q['expected_z'],dist=q['dist'],miss=q['miss'])
if args.capital_detail_cp62:
 oracle=json.loads((base/'cp62-probe-oracle.json').read_text())
 assert oracle['passed']==oracle['total']==71
 for q in oracle['surface_probes']:
  ray(q['label'],q['origin'],q['direction'],q['expected_name'],dist=q['dist'])
  c=checks[-1];c['predicted_point']=q['predicted_point'];c['predicted_name']=q['predicted_name']
  c['point_residual_m']=math.dist(c['hit'],q['predicted_point']) if c['hit'] else None
  c['pass']=bool(c['pass'] and c['point_residual_m'] is not None and c['point_residual_m']<=c['tolerance_m'])
audit={'cp':'62' if args.capital_detail_cp62 else '61' if args.rear_wing_cp61 else '60' if args.shrine_cp60 else '59' if args.front_cp59 else '56' if args.continuous_cp56 else '55' if args.mature_cp55 else '54','preflight':p.audit,'actual_meshes':{n:{'vertices':len(ob.data.vertices),'faces':len(ob.data.polygons)} for n,ob in objects.items()},'asset_sha256':manifest,'actual_checks':checks,'passed':sum(c['pass'] for c in checks),'total':len(checks),'source_scope':'bounded inferred regional section; no connected route or ancient exact location','build_seconds':time.monotonic()-t0}
if args.front_cp59:
 audit['strip_oracle']=strip_oracle
 audit['legacy_strip_gate']={'passed':sum(q['name']=='cp59_white_luni_paving' and abs(q['hit'][2]-Z)<=q['tolerance_m'] for q in checks if q['label'].startswith('CP59 source strip tiles') and q['hit'] is not None),'total':24,'preserved_original_failure_labels':[q['label'] for q in strip_oracle if not q['predicted_legacy_match']]}
if args.shrine_cp60:
 audit['landing_oracle']=landing_oracle
 audit['old_stair_gate_status']='Initial native failed before render, two console-tail failures observed; independent oracle predicts three original plinth contacts. Full old audit recovery pending if host retained.'
(args.out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print('CP62' if args.capital_detail_cp62 else 'CP61' if args.rear_wing_cp61 else 'CP60' if args.shrine_cp60 else 'CP59' if args.front_cp59 else 'CP56' if args.continuous_cp56 else 'CP55' if args.mature_cp55 else 'CP54','ACTUAL CHECK',audit['passed'],audit['total'],flush=True)
for c in checks:
 if not c['pass']:print('FAILED',c,flush=True)
assert audit['passed']==audit['total'],'FAIL CLOSED, no render'
if args.audit_only:raise SystemExit(0)
world=bpy.data.worlds.new('Illustrative clear Mediterranean daylight');world.use_nodes=True;scene.world=world
n=world.node_tree.nodes;l=world.node_tree.links
sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(38);sky.sun_rotation=math.radians(62);sky.sun_disc=False;sky.altitude=.03;sky.air_density=1;sky.dust_density=.9;sky.ozone_density=1
bg=n.get('Background');bg.inputs['Strength'].default_value=.55;l.new(sky.outputs[0],bg.inputs['Color'])
sun=bpy.data.lights.new('Illustrative sun','SUN');sun.energy=2.6;sun.angle=.025
ob=bpy.data.objects.new('Illustrative sun',sun);scene.collection.objects.link(ob)
a=math.radians(62);e=math.radians(38);ob.rotation_euler=Vector((-math.cos(e)*math.cos(a),-math.cos(e)*math.sin(a),-math.sin(e))).to_track_quat('-Z','Y').to_euler()
loc,target=ALL_CAMERAS[args.view]
lens=26 if args.view in CAM61_WING else 28
c=bpy.data.cameras.new(args.view);c.lens=lens;c.clip_end=200
co=bpy.data.objects.new(args.view,c);scene.collection.objects.link(co);co.location=loc;co.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();scene.camera=co
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=1
scene.cycles.samples=args.samples;scene.cycles.use_adaptive_sampling=False;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.transparent_max_bounces=4
scene.render.resolution_x=args.width;scene.render.resolution_y=args.height;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.filepath=str((args.out/'raw.png').resolve())
# Explicit exact matched CP61 screen qualification before rendering. Do not
# claim matching from the abbreviated settings alone. The two intentionally
# replaced CP62 meshes are excluded from native geometry equality; source
# CP61 baseline mesh counts are independently checked by prior native audit.
from cp62_cache_helpers import mesh_digests,image_digests,scene_signature
assert (args.rear_wing_cp61 and not args.capital_detail_cp62 and not args.wing_attic_cp61 and args.view=='wing-detail-eye' and args.samples==16 and args.width==768 and args.height==576)
bpy.context.view_layer.update()
cp62_a=json.loads((base/'out/cp62-cache/audit.json').read_text())
cp62_c=json.loads((base/'out/cp62-close16-candidate/replay-audit.json').read_text())
cp61_a=json.loads((base/'out/cp61-whole-wing/audit.json').read_text())
signature=scene_signature(scene)
audit['matched_screen_gate']={'native_checks_exact':json.loads(json.dumps(audit['actual_checks']))==cp62_a['actual_checks'][:893],
 'old_cp61_mesh_counts_exact':audit['actual_meshes']==cp61_a['actual_meshes'],
 'scene_signature_exact':signature==cp62_c['camera_only_override']['close_scene_signature'],
 'exact_scene_signature':signature,
 'source_images_exact':image_digests(packed=False)==cp62_a['source_image_digests']}
native=mesh_digests(scene);exclude={'cp61_white_capital_leaf','cp61_flat_pilaster_cap'}
native_same={n:v==cp62_a['native_mesh_digests'][n] for n,v in native.items() if n not in exclude}
audit['matched_screen_gate']['comparison_representation']='canonical JSON roundtrip only, native coordinates and all other gate facts exact'
audit['matched_screen_gate']['unchanged_native_mesh_hashes_exact']=native_same
audit['matched_screen_gate']['intentionally_different_meshes']=sorted(exclude)
audit['matched_screen_gate']['native_unchanged_count']=len(native_same)
(args.out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
assert audit['passed']==audit['total']==893 and all(audit['matched_screen_gate'][k] for k in ('native_checks_exact','old_cp61_mesh_counts_exact','scene_signature_exact','source_images_exact')) and len(native_same)==112 and all(native_same.values()),'Exact paired-screen gate failed; no render'
print('CP61 CLOSE16 EXACT MATCH',893,112,flush=True)
t=time.monotonic();bpy.ops.render.render(write_still=True)
audit['render']={'view':args.view,'location':loc,'target':target,'lens_mm':lens,'samples':args.samples,'resolution':[args.width,args.height],'raw':True,'denoised':False,'seconds':time.monotonic()-t,'sun_elevation':38,'sun_azimuth':62,'sun_energy':2.6,'world_strength':.55,'exposure':0.}
(args.out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
