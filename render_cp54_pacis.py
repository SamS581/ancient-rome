"""One-thread standalone CP54 actual Blender stage; no import of other scene.
blender -b -t 1 --python render_cp54_pacis.py -- --view garden-primary --out out/cp54-primary
"""
import bpy, math, sys, json, hashlib, argparse, time
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cp54_pacis import *
P=argparse.ArgumentParser()
P.add_argument('--view',choices=CAMERAS,default='garden-primary')
P.add_argument('--out',type=Path,required=True)
P.add_argument('--samples',type=int,default=16)
P.add_argument('--width',type=int,default=768)
P.add_argument('--height',type=int,default=576)
P.add_argument('--audit-only',action='store_true')
P.add_argument('--mature-cp55',action='store_true')
P.add_argument('--continuous-cp56',action='store_true')
P.add_argument('--source-podium-cp57',action='store_true')
P.add_argument('--wet-podium-cp57',action='store_true')
args=P.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not args.continuous_cp56 or args.mature_cp55,'CP56 extends CP55 only'
assert not args.source_podium_cp57 or args.continuous_cp56,'CP57 corrects CP56 regional context only'
assert not args.wet_podium_cp57 or args.source_podium_cp57,'Wet interpretation independently qualified on CP57 source structure only'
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
 if name=='packed_earth':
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
 elif name.startswith('cp57_water'):
  color((.997,.997,.992));p.inputs['Transmission Weight'].default_value=1.;p.inputs['IOR'].default_value=1.333;p.inputs['Roughness'].default_value=.038
  bump(noise(16,2),.00065,.24)
 elif name.startswith('cp57_marble'):
  sig=tex(base/'assets/material/meta-marble-color.jpg',scale=.95)
  q=int(name[-1]) if name[-1].isdigit() else 2
  # Original physical marble analog, restrained natural stone variation,
  # no measured period surface reflectance or reproduced later ruin staining.
  qmul=(.82+.025*q,.80+.023*q,.76+.022*q)
  if 'gutter' in name:qmul=(.68,.66,.62)
  l.new(multiply(sig,qmul),p.inputs['Base Color'])
  p.inputs['Roughness'].default_value=.29 if 'top' in name else .39 if 'wall' in name else .42
  bump(noise(82,2),.0013,.25)
 elif name in ('cp57_wall_core','cp57_foundation','cp57_earth_fill'):
  sig=tex(base/'assets/material/stone-color.jpg',scale=.87);l.new(multiply(sig,(.54,.47,.38)),p.inputs['Base Color']);bump(tex(base/'assets/material/stone-pores.png',True,.87),.006,.45)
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
if args.source_podium_cp57:
 from cp57_podium import replace
 p=replace(p,wet=args.wet_podium_cp57)
objects={}
for name,b in p.mesh.items():
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(b.v,[],b.f);mesh.update()
 assert not mesh.validate(verbose=False),name+' invalid mesh'
 ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);ob.data.materials.append(material(name));objects[name]=ob
 if name in ('giallo_fluted_drums','white_base','white_capital_core','white_capital_leaf'):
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
  if args.source_podium_cp57:
   from cp57_podium import H,F
   # Exactly ten original deliberately replaced old podium top identities
   # retained in audit as source-corrected expectations, no tolerance relaxation.
   ray(f'dry podium {x} {y}',(x,y,2),(0,0,-1),'cp57_water_film' if args.wet_podium_cp57 else tuple(f'cp57_marble_top_{j}' for j in range(5)),H+(F if args.wet_podium_cp57 else 0))
   checks[-1]['legacy_expected_name']='podium_white_top';checks[-1]['legacy_expected_z']=.92;checks[-1]['legacy_pass']=False
  else:ray(f'dry podium {x} {y}',(x,y,2),(0,0,-1),'podium_white_top',.92)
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
if args.source_podium_cp57:
 from cp57_podium import X0,X1,Y0,Y1,H,F,GUTTERS
 # Independently predeclared physical near-face/width/gutter and joint checks.
 wall=tuple(f'cp57_marble_wall_{j}' for j in range(5))
 for x in (4.2,8.8,13.8,18.6,22.4):
  for y,d,expected in ((Y0-.09,(0,1,0),Y0+.006),(Y1+.09,(0,-1,0),Y1-.006)):
   ray(f'CP57 marble side {x} {y}',(x,y,.53),d,wall,dist=.15)
   c=checks[-1];c['expected_y']=expected;c['y_tolerance_m']=.006
   c['pass']=bool(c['pass'] and abs(c['hit'][1]-expected)<=.006)
  for a,b in GUTTERS:
   ray(f'CP57 gutter bottom {x} {a}',(x,(a+b)/2,.15),(0,0,-1),'cp57_water_film' if args.wet_podium_cp57 else 'cp57_marble_gutter_bottom',.018+(F if args.wet_podium_cp57 else 0))
   for y in (a+.020,b-.020):
    ray(f'CP57 gutter masonry lip {x} {y}',(x,y,.15),(0,0,-1),'cp57_marble_gutter_side',.062)
  for y in (Y0+.02,Y1-.02):
   ray(f'CP57 source-width border {x} {y}',(x,y,1.2),(0,0,-1),'cp57_water_film' if args.wet_podium_cp57 else 'cp57_marble_border',H+(F if args.wet_podium_cp57 else 0))
 # Narrow original inferred slab seams give continuous opaque stone backing.
 for j in (2,5,8,12,14):
  x=X0+.16+j*(X1-X0-.32)/16
  ray(f'CP57 cap-bed seam {j}',(x,10.2,1.22),(0,0,-1),'cp57_water_film' if args.wet_podium_cp57 else 'cp57_marble_bedding',H+F if args.wet_podium_cp57 else H-.008)
 checks.append({'label':'CP57 source perimeter and outside batch qualification','pass':abs(p.audit['source_structure_width_m']-4.7)<1e-10 and p.audit['interpreted_height_m']>=1 and all(p.audit['outside_batches_exact'].values()) and p.audit['new_solid_pairwise_interior_overlap_count']==0 and p.audit['minimum_existing_plant_gutter_gap_m']>.04,'outside_scope_exact':p.audit['outside_batches_exact']})
audit={'cp':'57-wet' if args.wet_podium_cp57 else '57-dry' if args.source_podium_cp57 else '56' if args.continuous_cp56 else '55' if args.mature_cp55 else '54','preflight':p.audit,'actual_meshes':{n:{'vertices':len(ob.data.vertices),'faces':len(ob.data.polygons)} for n,ob in objects.items()},'asset_sha256':manifest,'actual_checks':checks,'passed':sum(c['pass'] for c in checks),'total':len(checks),'source_scope':'bounded inferred regional section; no connected route or ancient exact location','build_seconds':time.monotonic()-t0}
(args.out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print('CP57-WET' if args.wet_podium_cp57 else 'CP57-DRY' if args.source_podium_cp57 else 'CP56' if args.continuous_cp56 else 'CP55' if args.mature_cp55 else 'CP54','ACTUAL CHECK',audit['passed'],audit['total'],flush=True)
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
loc,target=CAMERAS[args.view]
c=bpy.data.cameras.new(args.view);c.lens=28;c.clip_end=200
co=bpy.data.objects.new(args.view,c);scene.collection.objects.link(co);co.location=loc;co.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();scene.camera=co
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=1
scene.cycles.samples=args.samples;scene.cycles.use_adaptive_sampling=False;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.transparent_max_bounces=4
scene.render.resolution_x=args.width;scene.render.resolution_y=args.height;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.filepath=str((args.out/'raw.png').resolve())
t=time.monotonic();bpy.ops.render.render(write_still=True)
audit['render']={'view':args.view,'location':loc,'target':target,'lens_mm':28,'samples':args.samples,'resolution':[args.width,args.height],'raw':True,'denoised':False,'seconds':time.monotonic()-t,'sun_elevation':38,'sun_azimuth':62,'sun_energy':2.6,'world_strength':.55,'exposure':0.}
(args.out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
