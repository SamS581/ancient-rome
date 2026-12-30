"""Actual standalone CP48 dry source-relative architectural scene."""
import sys,argparse,json,time,hashlib,math
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
import cp48_nymphaeum as q
import cp49_marble as cladding
import cp44_palette as palette,cp33_clay as clay,cp8_material as stone,cp11_gatti_materials as ground
p=argparse.ArgumentParser()
p.add_argument('--out',required=True);p.add_argument('--view',choices=q.CAMERAS,default='nym48-primary')
p.add_argument('--marble-interpretation',action='store_true');p.add_argument('--full-marble-facing',action='store_true');p.add_argument('--samples',type=int,default=24);p.add_argument('--width',type=int,default=640);p.add_argument('--height',type=int,default=480);p.add_argument('--threads',type=int,default=1);p.add_argument('--audit-only',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
meshes,audit=q.build();source=json.loads((Path(__file__).parent/'proof/cp48-candidate/preflight.json').read_text());assert source['passed']==source['total']
import numpy as np
assert {k:hashlib.sha256(np.array(m.v,np.float64).tobytes()+repr(m.f).encode()).hexdigest() for k,m in meshes.items()}==source['mesh_sha256']
cdata=clay.load();sdata=stone.load();road=ground.load();niches={v['name']:q.Niche(**v) for v in audit['niches']}
ma=Path(__file__).parent/'assets/cp48-material';mm=json.loads((ma/'manifest.json').read_text());assert mm['license']=='CC0-1.0'
images={}
for k,v in mm['maps'].items():
 path=ma/f'marble-{k}-crop.png';assert hashlib.sha256(path.read_bytes()).hexdigest()==v['crop_sha256']
 im=bpy.data.images.load(str(path),check_existing=True);im.colorspace_settings.name=v['color_space'];assert list(im.size)==v['crop_resolution'];images[k]=im

def newmat(name):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0]);p.inputs['IOR'].default_value=1.49
 return mat,n,l,p

def brick():
 mat=palette.make('brick_3',cdata);mat.name='CP48 documented fired clay + analog physically scaled mortar bond'
 n=mat.node_tree.nodes;l=mat.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
 co=n.new('ShaderNodeTexCoord');br=n.new('ShaderNodeTexBrick');l.new(co.outputs['UV'],br.inputs['Vector'])
 br.inputs['Scale'].default_value=1.;br.inputs['Brick Width'].default_value=.285;br.inputs['Row Height'].default_value=.040;br.inputs['Mortar Size'].default_value=.0048;br.inputs['Mortar Smooth'].default_value=.22
 br.inputs['Color1'].default_value=(.46,.225,.105,1);br.inputs['Color2'].default_value=(.31,.128,.054,1)
 br.inputs['Mortar'].default_value=(.25,.205,.15,1);br.offset=.5;br.offset_frequency=2
 old=p.inputs['Base Color'].links[0].from_socket
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.55;l.new(old,mix.inputs[1]);l.new(br.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
 normal=p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].is_linked else None
 bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Distance'].default_value=.004;bump.inputs['Strength'].default_value=.52;l.new(br.outputs['Fac'],bump.inputs['Height'])
 if normal:l.new(normal,bump.inputs['Normal'])
 l.new(bump.outputs['Normal'],p.inputs['Normal'])
 return mat

def marble():
 mat,n,l,p=newmat('CP48 interpretive warm pale marble, source analogue CC0')
 co=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeVectorMath');s.operation='MULTIPLY';w,h=mm['physical_repeat_m'];s.inputs[1].default_value=(1/w,1/h,1);l.new(co.outputs['UV'],s.inputs[0])
 def tex(k):
  m=n.new('ShaderNodeTexImage');m.image=images[k];l.new(s.outputs[0],m.inputs['Vector']);return m.outputs['Color']
 col=tex('diff');rough=tex('rough')
 # Modern source grout removed. Inferred large veneer joints generated
 # separately and faintly, not transplanted from the modern pattern.
 br=n.new('ShaderNodeTexBrick');l.new(co.outputs['UV'],br.inputs['Vector']);br.inputs['Scale'].default_value=1.;br.inputs['Brick Width'].default_value=.78;br.inputs['Row Height'].default_value=1.18;br.inputs['Mortar Size'].default_value=.0018;br.inputs['Mortar Smooth'].default_value=.10;br.offset=0.
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(br.outputs['Fac'],mix.inputs[0]);l.new(col,mix.inputs[1]);mix.inputs[2].default_value=(.37,.32,.25,1);l.new(mix.outputs[0],p.inputs['Base Color'])
 ramp=n.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.29;ramp.inputs['To Max'].default_value=.52;l.new(rough,ramp.inputs['Value']);l.new(ramp.outputs[0],p.inputs['Roughness'])
 return mat

def tufa():
 mat,n,l,p=newmat('CP48 inferred exposed rusticated tufa')
 co=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=9.;tex.inputs['Detail'].default_value=3.;l.new(co.outputs['Object'],tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.24,.17,.09,1);ramp.color_ramp.elements[1].color=(.48,.36,.21,1);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 small=n.new('ShaderNodeTexNoise');small.inputs['Scale'].default_value=90;small.inputs['Detail'].default_value=3;l.new(co.outputs['Object'],small.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.005;b.inputs['Strength'].default_value=.65;l.new(small.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal']);p.inputs['Roughness'].default_value=.85
 return mat
materials={'full_facing':cladding.make(bpy.data.materials.new('CP49 inferred neutral marble veneer panels'),images,mm) if a.full_marble_facing else None,'brick':brick(),'marble':marble(),'tufa':tufa(),'ground':ground.make('gatti_shoulder',sdata,road,((1.,0.),(0.,1.)))}
def uv(niche,name,p,normal):
 x,y,z=p
 if niche and ('_wall' in name or '_lower' in name):
  if abs(normal.z)>.85:return (x,y)
  if niche.throat and y<niche.throat-1e-5:
   u=y if x>=niche.c else niche.throat+math.pi*niche.w/2+niche.throat-y
  else:
   ang=math.atan2(max(0.,(y-niche.throat)/(niche.depth-niche.throat)),(x-niche.c)/(niche.w/2));u=niche.throat+ang*niche.w/2
  return (u,z)
 if niche and '_vault' in name:
  # Physically approximate along curved ceiling/row; true vault geometry
  # remains independent of UV treatment.
  if abs(normal.y)>.85:return (x,z)
  th=math.atan2(max(0,z-niche.spring)/niche.rise,(x-niche.c)/(niche.w/2))
  return (th*niche.w/2,y)
 if abs(normal.z)>.80:return (x,y)
 if abs(normal.x)>abs(normal.y):return (y,z)
 return (x,z)
for name,b in meshes.items():
 m=bpy.data.meshes.new('nym48_'+name);m.from_pydata(b.v,[],b.f);m.validate(clean_customdata=False)
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
 ob=bpy.data.objects.new('nym48_'+name,m);bpy.context.collection.objects.link(ob)
 if name=='ground':key='ground'
 elif name in ('foundation','tufa_face'):key='tufa'
 elif name.endswith('_lower') and a.marble_interpretation:key='marble'
 else:key='brick'
 ob.data.materials.append(materials[key]);layer=m.uv_layers.new(name='physical_meters')
 if a.full_marble_facing and (name=='brick_front' or name.endswith(('_lower','_wall'))):ob.data.materials.append(materials['full_facing'])
 ni=next((v for k,v in niches.items() if name.startswith(k+'_') and name.rsplit('_',1)[0]==k),None)
 for poly in m.polygons:
  if a.full_marble_facing and len(ob.data.materials)==2:
   # Treat only visible vertical front faces and actual niche cavity walls;
   # preserve hidden core, top, vault and foundation material.
   if (name=='brick_front' and abs(poly.center.y)<1e-5 and abs(poly.normal.y)>.8) or (name!='brick_front' and abs(poly.normal.z)<.25):poly.material_index=1
  for li in poly.loop_indices:
   v=m.vertices[m.loops[li].vertex_index].co
   layer.data[li].uv=uv(ni,name,v,poly.normal)
 # Curved walls and domes genuine polygonal geometry, not photographic
 # billboard; custom smooth normals not used to hide physical shape.
bpy.context.view_layer.update();scene=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
def ray(o,d,dist):
 hit,l,n,i,ob,m=scene.ray_cast(deps,Vector(o),Vector(d),distance=dist)
 return (ob.name.removeprefix('nym48_'),list(l)) if hit else (None,None)
checks=[]
for kind,o,d,dist,expected,tol,tag in q.planned_checks():
 h,l=ray(o,d,dist)
 if expected is None:ok=h is None;err=0. if ok else 100.
 else:
  axis=1 if kind in ('recess_depth','front_pier') else 2;err=abs(l[axis]-expected) if l else 100.
  ok=bool(h and err<=tol and (h.startswith(tag) if kind in ('recess_depth','vault_crown') else h=='foundation' if kind=='niche_floor' else h==tag))
 checks.append(dict(kind=kind,origin=o,direction=d,expected=expected,expected_object=tag,actual=h,hit=l,modeled_error_m=err,pass_=bool(ok)))
audit['checks']=checks;audit['passed']=sum(c['pass_'] for c in checks);audit['total']=len(checks);audit['camera_views']=q.CAMERAS;audit['marble_interpretation']=a.marble_interpretation;audit['full_marble_facing']=a.full_marble_facing;audit['full_facing_face_counts']={o.name:sum(f.material_index==1 for f in o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.materials)==2};audit['exact_geometry_mesh_sha256']=source['mesh_sha256']
(out/'physical-audit.json').write_text(json.dumps(audit,indent=2))
assert all(c['pass_'] for c in checks),[c for c in checks if not c['pass_']]
print('CP48 physical checks passed',audit['passed'],audit['total'],flush=True)
if a.audit_only:sys.exit(0)
cd=bpy.data.cameras.new('CP48 source relative eye');ob=bpy.data.objects.new('CP48 camera',cd);bpy.context.collection.objects.link(ob)
cam=q.CAMERAS[a.view];ob.location=cam['position'];ob.rotation_euler=(Vector(cam['target'])-ob.location).to_track_quat('-Z','Y').to_euler();cd.angle=math.radians(cam['fov']);cd.clip_end=160;scene.camera=ob
# Physically coherent illustrative front-side daylight on NE-facing local
# east-facing region; approximate presentation, not a reconstructed date/hour.
light=bpy.data.lights.new('Daylight','SUN');light.energy=2.8;light.angle=math.radians(1.2);sun=bpy.data.objects.new('Daylight',light);bpy.context.collection.objects.link(sun)
sun.rotation_euler=Vector((-.58,.56,-.60)).to_track_quat('-Z','Y').to_euler()
world=bpy.data.worlds.new('Illustrative daylight');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background');sky=world.node_tree.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=math.radians(37);sky.sun_rotation=math.radians(-45);world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs['Strength'].default_value=.24
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=a.samples;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=False
scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3
scene.render.resolution_x=a.width;scene.render.resolution_y=a.height;scene.render.resolution_percentage=100;scene.render.threads_mode='FIXED';scene.render.threads=a.threads
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.45;scene.render.image_settings.file_format='PNG';scene.render.filepath=str((out/(a.view+'.png')).resolve())
t=time.monotonic();bpy.ops.render.render(write_still=True)
audit['render']={'view':a.view,'width':a.width,'height':a.height,'samples':a.samples,'denoise':False,'adaptive':False,'threads':a.threads,'exposure':-.45,'sun_energy':2.8,'sun_vector':[-.58,.56,-.60],'world_strength':.24,'bounces':[5,3],'seconds':time.monotonic()-t}
(out/'physical-audit.json').write_text(json.dumps(audit,indent=2));print('CP48 completed',audit['render'],flush=True)
