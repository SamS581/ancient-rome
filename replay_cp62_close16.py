"""Read-only replay verified packed CP62 cache, same raw24 recipe."""
import sys,json,time,hashlib,math
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cp62_cache_helpers import mesh_digests,image_digests,scene_signature,hash_file
args=sys.argv[sys.argv.index('--')+1:]
assert len(args)==2
auditpath,out=Path(args[0]),Path(args[1]);out.mkdir(parents=True,exist_ok=True)
a=json.loads(auditpath.read_text())
assert a['cache_only'] and a['passed']==a['total']==964
assert Path(bpy.data.filepath).stat().st_size==a['cache_bytes'] and hash_file(Path(bpy.data.filepath))==a['cache_sha256']
scene=bpy.context.scene;bpy.context.view_layer.update()
assert mesh_digests(scene)==a['native_mesh_digests'],'native mesh digest mismatch'
assert image_digests(packed=True)==a['source_image_digests'],'packed image manifest mismatch'
assert scene_signature(scene)==a['frozen_scene_signature'],'frozen native scene mismatch'
deps=bpy.context.evaluated_depsgraph_get()
# The original native audit mixes 916 true scene BVH rays and 48 source
# plant-bound conditions. Keep order/identity, do not pretend all are rays.
recipes={q['label']:q for q in a['cache_ray_recipes']}
assert len(recipes)==916 and len(a['actual_checks'])==964
rs=[];plants=[]
for prior in a['actual_checks']:
 label=prior['label']
 if label in recipes:
  recipe=recipes[label]
  hit,loc,normal,idx,ob,_=scene.ray_cast(deps,Vector(recipe['origin']),Vector(recipe['direction']),distance=recipe['dist'])
  got=ob.name if hit else None;point=list(loc) if hit else None
  exact=(got==prior['name'] and point==prior['hit'])
  rs.append({'label':label,'name':got,'hit':point,'exact_prior_native':exact})
 else:
  assert label.startswith('mature geometry plant ')
  i=int(label.removeprefix('mature geometry plant '))
  plant=a['preflight']['actual_plant_bounds'][i]
  # Exact native vertex/face/setting digests above prove that serialized
  # plant meshes were not changed; reapply the original source AABB gate
  # to its archived completed geometry facts, not a synthetic fresh ray.
  passed=(plant==prior['actual'] and .5<=plant['width_m']<=1.04 and plant['gap_to_podium_m']>=.028 and -.008<=plant['root_height_m']<=0 and .5<=plant['max'][2]<=1.03)
  plants.append({'label':label,'actual':plant,'exact_prior_source_bound':bool(passed)})
assert len(rs)==916 and len(plants)==48
proof={'cache_sha256':a['cache_sha256'],'native_mesh_digests_exact':True,'source_image_digests_exact':True,'scene_signature_exact':True,'actual_prior_rays_exact':sum(q['exact_prior_native'] for q in rs),'ray_total':len(rs),'source_plant_bound_checks_exact':sum(q['exact_prior_source_bound'] for q in plants),'plant_total':len(plants),'total':len(rs)+len(plants),'actual_rays':rs,'source_plant_bounds':plants,'frozen_scene_signature':a['frozen_scene_signature']}
(out/'replay-audit.json').write_text(json.dumps(proof,indent=2)+'\n')
assert proof['actual_prior_rays_exact']==916 and proof['source_plant_bound_checks_exact']==48,'cache replay physical mismatch; no render'
print('CP62 EXACT CACHE REPLAY',len(rs),len(plants),flush=True)
# Separate predeclared supported detail-eye comparison. Do not mutate the
# archived cache or claim this view matched the previous whole-wing image.
from cp62_probe_oracle import CAM62
loc,target=CAM62['wing-detail-eye']
assert loc==(56.,20.,1.65) and target==(64.,20.,6.3)
body=[q for q in rs if q['label'].startswith('CP62 eye ')]
assert len(body)==11 and all(q['exact_prior_native'] for q in body)
c=scene.camera;c.name='wing-detail-eye';c.data.name='wing-detail-eye'
c.location=loc;c.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.data.lens=28
assert scene.cycles.samples==24;scene.cycles.samples=16
bpy.context.view_layer.update()
close_sig=scene_signature(scene)
keys={'camera_name','camera_matrix','lens','samples'}
assert {k:v for k,v in close_sig.items() if k not in keys}=={k:v for k,v in a['frozen_scene_signature'].items() if k not in keys}
assert close_sig['lens']==28 and close_sig['camera_name']=='wing-detail-eye' and close_sig['samples']==16
assert math.dist(c.matrix_world.translation,loc)<1e-6
assert (c.matrix_world.to_quaternion()@Vector((0,0,-1))).dot((Vector(target)-Vector(loc)).normalized())>.999999
proof['camera_only_override']={'original_frozen_signature_verified':True,'other_settings_except_samples_exact':True,'original_cache_samples':24,'paired_screening_samples':16,'same_meshes_and_packed_assets':True,'supported_eye_controls_exact':len(body),'location_m':loc,'target_m':target,'lens_mm':28,'close_scene_signature':close_sig,'scope':'new fixed source-scale raw16 screening view only, not raw24 equivalent; exact CP61 raw16 baseline must be separately rendered'}
(out/'replay-audit.json').write_text(json.dumps(proof,indent=2)+'\n')
print('CP62 CLOSE CAMERA AND RAW16 SCREENING ONLY',loc,target,flush=True)
scene.render.filepath=str((out/'raw.png').resolve())
t=time.monotonic();bpy.ops.render.render(write_still=True)
proof['render_seconds']=time.monotonic()-t
proof['raw_sha256']=hashlib.sha256((out/'raw.png').read_bytes()).hexdigest()
(out/'replay-audit.json').write_text(json.dumps(proof,indent=2)+'\n')
