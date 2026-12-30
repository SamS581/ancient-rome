"""Export actual Cycles linear beauty/albedo/normal guide passes.
No image enhancement in Blender; separate official OIDN CPU stage later.
"""
import hashlib,json
from pathlib import Path
PASS_MAP={'raw-linear':'Image','albedo-linear':'Denoising Albedo','normal-linear':'Denoising Normal'}
def configure(scene,out):
 import bpy
 scene.view_layers[0].cycles.denoising_store_passes=True
 scene.use_nodes=True
 t=scene.node_tree;t.nodes.clear()
 raw=t.nodes.new("CompositorNodeRLayers")
 comp=t.nodes.new("CompositorNodeComposite");t.links.new(raw.outputs["Image"],comp.inputs["Image"])
 links={}
 for label,source in PASS_MAP.items():
  assert raw.outputs[source].enabled,(label,source)
  dest=t.nodes.new("CompositorNodeOutputFile")
  dest.base_path=str(Path(out).resolve());dest.format.file_format="OPEN_EXR"
  dest.format.color_mode="RGB";dest.format.color_depth="32";dest.format.exr_codec="ZIP"
  dest.file_slots[0].path=label+"-"
  t.links.new(raw.outputs[source],dest.inputs[0]);links[label]=source
 return links

def export_pfm(out,links,scene):
 import bpy,numpy as np
 out=Path(out);w=scene.render.resolution_x;h=scene.render.resolution_y
 info={'guides_actual_linear':True,'source_sockets':links,'width':w,'height':h,'files':{},'OIDN_not_run_in_Blender':True}
 for label in PASS_MAP:
  files=sorted(out.glob(label+'-*.exr'))
  assert len(files)==1,(label,files)
  p=files[0];im=bpy.data.images.load(str(p.resolve()),check_existing=False)
  assert tuple(im.size)==(w,h),(p,tuple(im.size))
  loaded_colorspace=im.colorspace_settings.name
  # EXR is linear; treat all actual stored floats as data to avoid any
  # unintended color conversion of signed normal or albedo channels.
  im.colorspace_settings.name='Non-Color'
  rgba=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(rgba)
  v=np.ascontiguousarray(rgba.reshape(h,w,4)[:,:,:3],dtype='<f4')
  assert np.isfinite(v).all(),label
  mn,mx=float(v.min()),float(v.max())
  if label=='raw-linear':assert mn>=-.01 and mx>.01,(label,mn,mx)
  if label=='albedo-linear':
   assert mn>=-.01 and mx<=1.05 and float(v.std())>.01,(label,mn,mx)
  if label=='normal-linear':
   assert mn>=-1.05 and mx<=1.05 and float(v.std())>.05,(label,mn,mx)
   norm=np.linalg.norm(v,axis=2);assert float(np.mean(norm> .5))>.25, 'missing normal guide'
  dst=out/(label+'.pfm')
  dst.write_bytes(f"PF\n{w} {h}\n-1.0\n".encode()+v.tobytes())
  info['files'][label]={'exr_name':p.name,'exr_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
    'pfm_name':dst.name,'pfm_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),
    'pfm_bytes':dst.stat().st_size,'exr_loaded_colorspace':loaded_colorspace,'actual_min':mn,'actual_max':mx,
    'actual_mean':float(v.mean()),'actual_std':float(v.std()),'orientation':'Blender bottom-up rows, PFM bottom-up little-endian'}
  bpy.data.images.remove(im)
 (out/'guide-export-audit.json').write_text(json.dumps(info,indent=2))
 return info
