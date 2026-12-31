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
rs=[]
for recipe,prior in zip(a['cache_ray_recipes'],a['actual_checks']):
 assert recipe['label']==prior['label']
 hit,loc,normal,idx,ob,_=scene.ray_cast(deps,Vector(recipe['origin']),Vector(recipe['direction']),distance=recipe['dist'])
 got=ob.name if hit else None;point=list(loc) if hit else None
 # Reproduce previously exact native hit coordinates and identity, not just
 # pass count. Serialization may not silently alter field geometry.
 exact=(got==prior['name'] and point==prior['hit'])
 rs.append({'label':prior['label'],'name':got,'hit':point,'exact_prior_native':exact})
assert len(rs)==964 and all(q['exact_prior_native'] for q in rs)
proof={'cache_sha256':a['cache_sha256'],'native_mesh_digests_exact':True,'source_image_digests_exact':True,'scene_signature_exact':True,'actual_prior_checks_exact':sum(q['exact_prior_native'] for q in rs),'total':len(rs),'actual_checks':rs,'frozen_scene_signature':a['frozen_scene_signature']}
(out/'replay-audit.json').write_text(json.dumps(proof,indent=2)+'\n')
print('CP62 EXACT CACHE REPLAY',len(rs),flush=True)
scene.render.filepath=str((out/'raw.png').resolve())
t=time.monotonic();bpy.ops.render.render(write_still=True)
proof['render_seconds']=time.monotonic()-t
proof['raw_sha256']=hashlib.sha256((out/'raw.png').read_bytes()).hexdigest()
(out/'replay-audit.json').write_text(json.dumps(proof,indent=2)+'\n')
