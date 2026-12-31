"""Native float32 mesh, packed source image and exact scene-setting hashes."""
import array,hashlib
from pathlib import Path
import bpy
def hash_file(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def mesh_digests(scene):
 out={}
 for ob in sorted(scene.objects,key=lambda x:x.name):
  if ob.type!='MESH':continue
  m=ob.data;h=hashlib.sha256()
  for collection, prop, typecode, n in [(m.vertices,'co','f',3*len(m.vertices)),(m.loops,'vertex_index','i',len(m.loops)),(m.polygons,'loop_start','i',len(m.polygons)),(m.polygons,'loop_total','i',len(m.polygons)),(m.polygons,'material_index','i',len(m.polygons))]:
   a=array.array(typecode,[0])*n;collection.foreach_get(prop,a);h.update(a.tobytes())
  h.update(bytes(int(p.use_smooth) for p in m.polygons))
  out[ob.name]={'vertices':len(m.vertices),'faces':len(m.polygons),'digest_sha256':h.hexdigest(),'matrix_world':[[float(x) for x in row] for row in ob.matrix_world]}
 return out
def image_digests(packed):
 out={}
 for im in sorted(bpy.data.images,key=lambda x:x.name):
  if im.source!='FILE':continue
  raw=bytes(im.packed_file.data) if packed else Path(bpy.path.abspath(im.filepath)).read_bytes()
  out[im.name]={'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'size':list(im.size),'color_space':im.colorspace_settings.name}
 return out
def scene_signature(scene):
 c=scene.camera;w=scene.world.node_tree
 skies=[n for n in w.nodes if n.bl_idname=='ShaderNodeTexSky']
 assert len(skies)==1;s=skies[0]
 lights=[ob for ob in scene.objects if ob.type=='LIGHT' and ob.data.type=='SUN'];assert len(lights)==1;sun=lights[0]
 return {'camera_name':c.name,'camera_matrix':[[float(x) for x in row] for row in c.matrix_world],'lens':c.data.lens,'clip_end':c.data.clip_end,'engine':scene.render.engine,'resolution':[scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage],'samples':scene.cycles.samples,'adaptive':scene.cycles.use_adaptive_sampling,'denoise':scene.cycles.use_denoising,'device':scene.cycles.device,'threads':scene.render.threads,'threads_mode':scene.render.threads_mode,'bounces':[scene.cycles.max_bounces,scene.cycles.diffuse_bounces,scene.cycles.glossy_bounces,scene.cycles.transparent_max_bounces],'view_transform':scene.view_settings.view_transform,'exposure':scene.view_settings.exposure,'gamma':scene.view_settings.gamma,'sky_type':s.sky_type,'sky_elevation':s.sun_elevation,'sky_rotation':s.sun_rotation,'sky_disc':s.sun_disc,'world_strength':w.nodes['Background'].inputs['Strength'].default_value,'sun_matrix':[[float(x) for x in row] for row in sun.matrix_world],'sun_energy':sun.data.energy,'sun_angle':sun.data.angle}
