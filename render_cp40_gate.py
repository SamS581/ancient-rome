"""Standalone physical CP40 hypothesis. No previous Rome scene modified."""
import argparse,sys,time,json
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cp40_gate as q
import cp8_material as ms
import cp11_gatti_materials as gm
from math import sqrt,radians
DETAIL_VIEW='dol47-inscription-detail'
DETAIL_CAMERA=dict(position=(0,-7.5,1.65),target=(0,0,6.6),fov=32)
p=argparse.ArgumentParser()
p.add_argument('--out',required=True);p.add_argument('--view',choices=(*q.CAMERAS,DETAIL_VIEW),default='dol40-east')
p.add_argument('--oak-landscape',action='store_true');p.add_argument('--source-east-gate-face',action='store_true');p.add_argument('--arcade-ground-continuity',action='store_true');p.add_argument('--further-source-arcade',action='store_true');p.add_argument('--close-fit-basoli',action='store_true');p.add_argument('--neronian-clay-palette',action='store_true');p.add_argument('--clivus-context',action='store_true');p.add_argument('--continuous-masonry',action='store_true');p.add_argument('--simplified',action='store_true');p.add_argument('--samples',type=int,default=24)
p.add_argument('--width',type=int,default=640);p.add_argument('--height',type=int,default=480)
p.add_argument('--threads',type=int,default=1);p.add_argument('--audit-only',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not a.neronian_clay_palette or (a.continuous_masonry and a.clivus_context);assert not a.close_fit_basoli or (a.neronian_clay_palette and a.clivus_context);assert not a.further_source_arcade or a.close_fit_basoli;assert not a.arcade_ground_continuity or a.further_source_arcade;assert not a.source_east_gate_face or a.arcade_ground_continuity;out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
if a.view==DETAIL_VIEW:q.CAMERAS={**q.CAMERAS,DETAIL_VIEW:DETAIL_CAMERA}
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
if a.continuous_masonry:
 assert not a.simplified
 import cp41_masonry as skin
 import cp33_clay as clay
 if a.clivus_context:
  import cp42_context as clivus
  meshes,audit=clivus.build()
  occlusion_oracle=json.loads((Path(__file__).resolve().parent/'proof/cp42-candidate/occlusion-oracle.json').read_text())
  actual_old_hashes={k:clivus.exact_mesh_sha(meshes[k]) for k in occlusion_oracle['old_exact_mesh_sha256']}
  assert actual_old_hashes==occlusion_oracle['old_exact_mesh_sha256']
 else:meshes,audit=skin.build()
 clay_bundle=clay.load()
 if a.neronian_clay_palette:
  import cp44_palette as palette
  hashes=json.loads((Path(__file__).resolve().parent/'proof/cp44-candidate/prior-exact-meshes.json').read_text())
  actual={k:clivus.exact_mesh_sha(v) for k,v in meshes.items()}
  assert actual==hashes
  audit['cp44_material_only']={'all_previous_mesh_sha256':actual,'palette':palette.PALETTES,'mortar':palette.MORTAR,'ancient_rgb_claim':False,'geometry_unchanged':not a.close_fit_basoli}
  if a.close_fit_basoli:
   import cp45_basoli as basoli
   meshes,audit=basoli.replace(meshes,audit,hashes)
   if a.further_source_arcade:
    import cp46_arcade_extension as farther
    expected_cp45=json.loads((Path(__file__).resolve().parent/'proof/cp45-candidate/recovery-preflight.json').read_text())
    expected_all={**expected_cp45['untouched_29_exact_source_meshes'],**expected_cp45['new_4_road']}
    assert {k:clivus.exact_mesh_sha(v) for k,v in meshes.items()}==expected_all
    meshes,audit=farther.build(meshes,audit)
    if a.arcade_ground_continuity:
     import cp46_ground_wings as wings
     old_all={k:clivus.exact_mesh_sha(v) for k,v in meshes.items()}
     m,info=wings.build(meshes['earth'],meshes['cp46_earth'])
     meshes['cp46_ground_wings']=m
     assert {k:clivus.exact_mesh_sha(meshes[k]) for k in old_all}==old_all
     info['all_previous_meshes_exact_sha256']=old_all;audit['cp46_ground_wings']=info
else:
 assert not a.clivus_context
 meshes,audit=q.build(not a.simplified)
if a.source_east_gate_face:
 import cp47_gate_face as gateface
 meshes,audit=gateface.add(meshes,audit)
stone=ms.load();road=gm.load()
def grain(name,low,high,s=.045,rough=.82):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0]);p.inputs['Roughness'].default_value=rough
 co=n.new('ShaderNodeTexCoord');v=co.outputs['Object']
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3.4;tex.inputs['Detail'].default_value=3.;l.new(v,tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*low,1);ramp.color_ramp.elements[1].color=(*high,1);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=85;fine.inputs['Detail'].default_value=2.5;l.new(v,fine.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=s;b.inputs['Strength'].default_value=.28;l.new(fine.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return mat
def mat(name):
 if name=='cp46_ground_wings':return mat('earth')
 if name.startswith('cp46_'):return mat(name[len('cp46_'):])
 if name.startswith('cp42_'):return mat(name[len('cp42_'):])
 if a.continuous_masonry and name.startswith('brick_'):
  if a.neronian_clay_palette:return palette.make(name,clay_bundle)
  m=clay.make('claud31_brick' if name=='brick_core' else 'claud31_brick_relief_'+str(int(name[-1])%5),clay_bundle,None)
  m.name='dol41_'+name;return m
 if name.startswith('trav_'):return ms.make('paving_'+name[-1],stone)
 if name.startswith('road_') and name!='road_bedding':return gm.make('gatti_road_'+name[-1],stone,road,((1.,0.),(0.,1.)))
 if name=='brick_core':return gm.make('gatti_brick',stone,road,((1.,0.),(0.,1.)))
 if name.startswith('brick_'):
  k=1+(int(name[-1])-3)*.035
  return grain(name,tuple(k*i for i in (.19,.074,.035)),tuple(k*i for i in (.48,.225,.105)),.0025)
 if name.startswith('tufa_'):
  k=1+(int(name[-1])-1.5)*.08
  return grain(name,tuple(k*i for i in (.27,.20,.108)),tuple(k*i for i in (.49,.39,.23)),.005)
 if name=='earth':return gm.make('gatti_shoulder',stone,road,((1.,0.),(0.,1.)))
 return grain(name,(.09,.08,.063),(.19,.16,.12),.003)
for name,b in meshes.items():
 m=bpy.data.meshes.new('dol40_'+name);m.from_pydata(b.v,[],b.f);m.validate(clean_customdata=False)
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
 ob=bpy.data.objects.new('dol40_'+name,m);bpy.context.collection.objects.link(ob);ob.data.materials.append(mat(name))
bpy.context.view_layer.update()
scene=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
def ray(o,d,dist):
 hit,loc,n,idx,ob,m=scene.ray_cast(deps,Vector(o),Vector(d),distance=dist)
 return (ob.name,list(loc)) if hit else (None,None)
if a.oak_landscape:
 assert a.source_east_gate_face and a.arcade_ground_continuity and a.further_source_arcade
 import cp51_blender as trees
 audit['cp51_trees']=trees.add(scene,ray)
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
checks=[]
def check(k,ok,**kw):checks.append(dict(kind=k,pass_=bool(ok),**kw))
# Gate opening at multiple shoulder/body heights across width and passage.
for x in (-1.74,-1.2,0,1.2,1.74):
 for z in (.40,1.65,2.10,4.25):
  h,l=ray((x,-3,z),(0,1,0),6)
  check('body_and_opening',h is None,x=x,z=z,actual=h)
# Crown of both arch profiles independently from actual internal volume.
for label,r,s,xx,start in [('gate',q.R,q.SPRING,[-1.55,-1,-.5,0,.5,1,1.55],4.0),
                           ('aqueduct',q.AQ_R,q.AQ_SPRING,[-3.2,-2,-1,0,1,2,3.2],8.55)]:
 for x in xx:
  expected=s+sqrt(r*r-x*x);h,l=ray((x,0,start),(0,0,1),8)
  err=abs(l[2]-expected) if l else 100
  check(label+'_crown',bool(h and err<=.034 and h.startswith('dol40_'+('trav_' if label=='gate' else 'brick_'))),x=x,expected_m=expected,actual=h,hit_m=l[2] if l else None,modeled_error_m=err)
# Contact and travel support directly tested, not inferred route.
for y in (-12.2,-8,-4,-1.4,0,1.4,4,8,12):
 for x in (-1.4,0,1.4):
  h,l=ray((x,y,1.0),(0,0,-1),2.0)
  check('local_test_pad_support',bool(h and h.startswith('dol40_road') and abs(l[2])<.04),x=x,y=y,actual=h,hit_m=l[2] if l else None)
for x in (-2.7,2.7,-4.9,4.9,15.0):
 h,l=ray((x,-3,.25),(0,1,0),6)
 check('pier_contact',bool(h and h.startswith(('dol40_trav_','dol40_brick_'))),x=x,actual=h)
for name,cam in q.CAMERAS.items():
 x,y,z=cam['position'];h,l=ray((x,y,z),(0,0,-1),2)
 check('observer_support',bool(h and h.startswith('dol40_road') and abs((z-l[2])-1.65)<.04),view=name,actual=h,eye_height_m=z-l[2] if l else None)
if a.view==DETAIL_VIEW:
 from math import sin,cos,pi
 x,y,z=DETAIL_CAMERA['position']
 for j in range(8):
  dx,dy=cos(j*pi/4),sin(j*pi/4)
  h,l=ray((x+.25*dx,y+.25*dy,z),(0,0,-1),2.)
  check('cp47_detail_observer_footprint_support',bool(h and h.startswith('dol40_road') and abs((z-l[2])-1.65)<.04),direction=[dx,dy],actual=h,eye_height_m=z-l[2] if l else None)
  for ht in (.4,1.2,1.65,2.0):
   h,l=ray((x,y,ht),(dx,dy,0),.35)
   check('cp47_detail_observer_body_clearance',h is None,direction=[dx,dy],z=ht,actual=h)
if a.continuous_masonry:
 for origin,direction,label,side in skin.extra_rays():
  h,l=ray(origin,direction,3.)
  expected=skin.D*side if label=='outer_face' else (skin.L if side<0 else skin.U)
  axis=1 if label=='outer_face' else 0
  err=abs(l[axis]-expected) if l else 100.
  check('continuous_'+label,bool(h and h.startswith('dol40_brick_') and err<=.025),origin=origin,direction=direction,actual=h,modeled_error_m=err)
if a.clivus_context:
 sup,clr,struct=clivus.new_checks()
 for x,y,z,u,st in sup:
  h,l=ray((x,y,z+1.65),(0,0,-1),2.4);err=abs(l[2]-z) if l else 100.
  check('cp42_graded_support',bool(h and h.startswith('dol40_road') and err<=.04),u=u,s=st,actual=h,modeled_error_m=err)
 for x,y,z,u,st in clr:
  h,l=ray((x,y,z-1.0),(0,0,1),2.1)
  check('cp42_vertical_body_clearance',h is None,u=u,s=st,actual=h)
 for j in range(len(clr)-3):
  x,y,z,u,st=clr[j];xx,yy,zz,uu,ss=clr[j+3];assert u==uu
  direction=Vector((xx-x,yy-y,zz-z));dist=direction.length
  h,l=ray((x,y,z),direction.normalized(),dist)
  check('cp42_longitudinal_virtual_clearance',h is None,u=u,s0=st,s1=ss,actual=h)
 for x,y,z,label in struct:
  start=q.AQ_SPRING-.25 if label=='crown' else q.AQ_TOP+1.
  direction=(0,0,1) if label=='crown' else (0,0,-1)
  h,l=ray((x,y,start),direction,6.);err=abs(l[2]-z) if l else 100.
  check('cp42_'+label,bool(h and h.startswith('dol40_cp42_brick_') and err<=.035),xy=(x,y),actual=h,modeled_error_m=err)
 for x,y in clivus.P[1:]:
  z=clivus.grade(y)+.10;h,l=ray((x+2.2,y,z),(-1,0,0),3.)
  check('cp42_pier_ground_contact',bool(h and h.startswith('dol40_cp42_brick_')),xy=(x,y),actual=h)
 h,l=ray((6.9,1.0,14.7),(-1,0,0),3.)
 check('cp42_existing_pier_join',bool(h and h.startswith(('dol40_cp42_brick_','dol40_brick_'))),actual=h)
if a.clivus_context:
 # Preserve the unchanged original outer-face failure exactly; qualify the
 # explicitly anticipated new attached arch occlusion via independent oracle.
 h,l=ray(tuple(occlusion_oracle['origin']),tuple(occlusion_oracle['direction']),3.)
 err=abs(l[1]-occlusion_oracle['expected_y_m']) if l else 100.
 check('cp42_intentional_outer_face_occlusion',bool(h==occlusion_oracle['expected_mesh_name'] and err<=occlusion_oracle['physical_tolerance_m']),
       origin=occlusion_oracle['origin'],direction=occlusion_oracle['direction'],actual=h,expected=occlusion_oracle['expected_mesh_name'],modeled_error_m=err)
 audit['old_exact_mesh_sha256']=actual_old_hashes
 legacy_n=len(checks)-1
 expected_occlusion=checks[-1]
if a.close_fit_basoli:
 previous=None
 for x,y,z,u,st in basoli.probes():
  h,l=ray((x,y,z+1.65),(0,0,-1),2.4)
  err=abs(l[2]-z) if l else 100.
  check('cp45_dense_road_support',bool(h and h.startswith('dol40_road') and err<=.035),u=u,s=st,actual=h,modeled_error_m=err)
  if previous and abs(previous[0]-st)<1e-9:
   observed=abs((l[2]-z)-previous[1]) if l else 100.
   check('cp45_cross_section_relative_step',observed<=.035,u=u,s=st,relative_modeled_step_m=observed)
  previous=(st,l[2]-z) if l else None
if a.further_source_arcade:
 cp46_start=len(checks)
 for label,x,y,z,u,st in farther.probes():
  if label=='support':
   h,l=ray((x,y,z+1.65),(0,0,-1),2.4);err=abs(l[2]-z) if l else 100.
   ok=bool(h and h.startswith('dol40_cp46_road') and err<=.035)
  elif label=='body':
   h,l=ray((x,y,z-1.0),(0,0,1),2.1);err=None;ok=h is None
  elif label in ('crown','pier_top'):
   start=q.AQ_SPRING-.25 if label=='crown' else q.AQ_TOP+1.
   h,l=ray((x,y,start),(0,0,1) if label=='crown' else (0,0,-1),6.)
   err=abs(l[2]-z) if l else 100.;ok=bool(h and h.startswith('dol40_cp46_brick_') and err<=.035)
  else:
   h,l=ray((x+2.5,y,z),(-1,0,0),3.);err=None
   ok=bool(h and h.startswith('dol40_cp46_brick_'))
  check('cp46_'+label,ok,x=x,y=y,z=z,u=u,s=st,actual=h,modeled_error_m=err)
 cp46_legacy=checks[cp46_start:]
 cp46_oracle=[]
 for u,st,expected,ez in farther.OLD_SEAM_EXPECTED:
  x,y,z=farther.road_point(u,st,0)
  h,l=ray((x,y,z+1.65),(0,0,-1),2.4)
  err=abs(l[2]-ez) if l else 100.
  check('cp46_seam_predicted_preserved_old_support',h==expected and err<=.003,u=u,s=st,actual=h,expected=expected,modeled_error_m=err)
  cp46_oracle.append(checks[-1])
 for x,y,z,u,st in farther.seam_probes():
  h,l=ray((x,y,z+1.65),(0,0,-1),2.4);err=abs(l[2]-z) if l else 100.
  check('cp46_seam_support',bool(h and h.startswith(('dol40_road','dol40_cp46_road')) and err<=.035),u=u,s=st,actual=h,modeled_error_m=err)
if a.arcade_ground_continuity:
 for x,y,z,expected in wings.probes():
  h,l=ray((x,y,z+1.6),(0,0,-1),2.4);err=abs(l[2]-z) if l else 100.
  check('cp46_ground_wing_contact',bool(h==expected and err<=.035),x=x,y=y,actual=h,expected=expected,modeled_error_m=err)
if a.source_east_gate_face:
 info=audit['cp47_gate_face']
 for k,x,z,dep in info['cut_probe_oracle']:
  h,l=ray((x,-1.50,z),(0,1,0),.50)
  expected=-1.224+dep;err=abs(l[1]-expected) if l else 100.
  check('cp47_incised_actual_depth',h=='dol40_'+k and err<=.0004,x=x,z=z,actual=h,cut_depth_m=dep,modeled_error_m=err)
 for k,x,z,expected in info['spandrel_probe_oracle']:
  h,l=ray((x,-1.50,z),(0,1,0),.50)
  err=abs(l[1]-expected) if l else 100.
  check('cp47_spandrel_actual_surface',h=='dol40_'+k and err<=.001,x=x,z=z,actual=h,modeled_error_m=err)
if a.oak_landscape:
 for tree in audit['cp51_trees']:
  i=tree['index'];x,y=tree['base_xy_m'];z=tree['ground_z_m']
  for ht in (.12,.60,1.20):
   for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
    h,l=ray((x+.5*dx,y+.5*dy,z+ht),(-dx,-dy,0),.68)
    check('cp51_actual_trunk_contact',h==f'dol40_cp51_{i}_wood',tree=i,height=ht,direction=[dx,dy],actual=h,hit=l)
 # Walkable strip clearance along the existing virtual path, no historical route claim.
 for yy in (-10,-4,4,12,20,30):
  x=clivus.center(yy);z=clivus.grade(yy)
  for ht in (.5,1.65,2.1):
   for dx in (-1,1):
    h,l=ray((x,yy,z+ht),(dx,0,0),1.40)
    check('cp51_walk_strip_clearance',h is None,s=yy,height=ht,direction=dx,actual=h)
audit['physical_checks']=checks;audit['passed']=sum(t['pass_'] for t in checks);audit['total']=len(checks);audit['camera_views']=q.CAMERAS
(out/'physical-audit.json').write_text(json.dumps(audit,indent=2))
fail=[t for t in checks if not t['pass_']]
if a.clivus_context:
 # Original 186 gates retained (185/186 legacy), plus separately qualified
 # modeled intentional occlusion classification. No tolerance change.
 audit['legacy_gates_passed']=sum(t['pass_'] for t in checks[:legacy_n]);audit['legacy_gates_total']=legacy_n
 audit['qualified_gates_passed']=audit['passed'];audit['qualified_gates_total']=audit['total']-1
 qualified=(len(fail)==1 and fail[0]['kind']=='continuous_outer_face' and list(fail[0]['origin'])==occlusion_oracle['origin'] and expected_occlusion['pass_'])
 if a.further_source_arcade:
  # Preserve original name-only failures, qualify exactly the two known
  # physically supported seam coordinates with independent old mesh oracle.
  audit['cp46_original_gate_passed']=sum(t['pass_'] for t in cp46_legacy)
  audit['cp46_original_gate_total']=len(cp46_legacy)
  expected={(u,round(st,8),name) for u,st,name,z in farther.OLD_SEAM_EXPECTED}
  actual_fail={(t['u'],round(t['s'],8),t['actual']) for t in fail if t['kind']=='cp46_support'}
  known_old=[t for t in fail if t['kind']=='continuous_outer_face' and list(t['origin'])==occlusion_oracle['origin']]
  qualified=(len(fail)==3 and len(known_old)==1 and actual_fail==expected and expected_occlusion['pass_'] and all(t['pass_'] for t in cp46_oracle))
  audit['qualified_gates_total']=audit['total']-3
  audit['cp46_seam_independent_oracle_passed']=all(t['pass_'] for t in cp46_oracle)
 audit['qualified_source_occlusion_gate_passed']=bool(qualified)
 (out/'physical-audit.json').write_text(json.dumps(audit,indent=2))
 if not qualified:raise RuntimeError('physical gate fail '+str(fail))
elif fail:raise RuntimeError('physical gate fail '+str(fail))
print('CP40 gate passed',audit['passed'],audit['total'])
if a.audit_only:sys.exit(0)
c=bpy.data.cameras.new('CP40 source-relative camera');ob=bpy.data.objects.new('CP40 camera',c);bpy.context.collection.objects.link(ob)
cam=q.CAMERAS[a.view];ob.location=cam['position'];ob.rotation_euler=(Vector(cam['target'])-ob.location).to_track_quat('-Z','Y').to_euler();c.angle=radians(cam['fov']);c.clip_end=160;scene.camera=ob
# Coherent illustrative southeast daytime sun, no exact ancient hour.
light=bpy.data.lights.new('Daylight','SUN');light.energy=2.8;light.angle=radians(1.2);sun=bpy.data.objects.new('Daylight',light);bpy.context.collection.objects.link(sun)
sun.rotation_euler=Vector((-.58,.56,-.60)).to_track_quat('-Z','Y').to_euler()
world=bpy.data.worlds.new('Illustrative daylight');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background');sky=world.node_tree.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=radians(37);sky.sun_rotation=radians(-45);world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs['Strength'].default_value=.24
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=a.samples;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=False
scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3
scene.render.resolution_x=a.width;scene.render.resolution_y=a.height;scene.render.resolution_percentage=100
scene.render.threads_mode='FIXED';scene.render.threads=a.threads
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.45
scene.render.image_settings.file_format='PNG';scene.render.filepath=str((out/(a.view+'.png')).resolve())
t=time.monotonic();bpy.ops.render.render(write_still=True)
audit['render']={'view':a.view,'width':a.width,'height':a.height,'samples':a.samples,'denoise':False,'adaptive':False,'threads':a.threads,'exposure':-.45,'sun_energy':2.8,'sun_vector':[-.58,.56,-.60],'world_strength':.24,'bounces':[5,3],'seconds':time.monotonic()-t}
(out/'physical-audit.json').write_text(json.dumps(audit,indent=2))
print('CP40 completed',audit['render'])
