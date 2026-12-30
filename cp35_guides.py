"""Actual Cycles guide export and conservative nonsurface classification.
Never modifies rendered HDR beauty. No surface albedo exists for background.
Original float EXRs and PFM are preserved separately from derived guides.
"""
import hashlib,json
from pathlib import Path
PASS_MAP={'raw-linear':'Image','albedo-original':'Denoising Albedo','normal-original':'Denoising Normal','depth-original':'Depth','index-original':'IndexOB'}
def configure(scene,out):
    import bpy
    v=scene.view_layers[0]
    v.cycles.denoising_store_passes=True;v.use_pass_z=True;v.use_pass_object_index=True
    for ob in scene.objects:
        if ob.type=='MESH':ob.pass_index=1
    scene.use_nodes=True
    t=scene.node_tree;t.nodes.clear()
    raw=t.nodes.new('CompositorNodeRLayers')
    comp=t.nodes.new('CompositorNodeComposite');t.links.new(raw.outputs['Image'],comp.inputs['Image'])
    links={}
    for label,source in PASS_MAP.items():
        assert raw.outputs[source].enabled,(label,source)
        dest=t.nodes.new('CompositorNodeOutputFile');dest.base_path=str(Path(out).resolve());dest.format.file_format='OPEN_EXR';dest.format.color_mode='RGB';dest.format.color_depth='32';dest.format.exr_codec='ZIP'
        dest.file_slots[0].path=label+'-';t.links.new(raw.outputs[source],dest.inputs[0]);links[label]=source
    return links
def classify(alb,nrm,depth,index,clip_end):
    import numpy as np
    ids=(index[:,:,0]<.5)
    far=(depth[:,:,0]>=clip_end)
    zero_norm=np.linalg.norm(nrm,axis=2)<=.05
    mask=ids&far&zero_norm
    # Preserve mixed-edge pixels and every surface's actual guide values.
    a=alb.copy();n=nrm.copy();a[mask]=0;n[mask]=0
    invalid=(a.min(axis=2)<-.01)|(a.max(axis=2)>1.05)
    valid=bool(np.isfinite(a).all() and np.isfinite(n).all() and not invalid.any() and n.min()>=-1.05 and n.max()<=1.05 and a.std()>.01 and n.std()>.05 and (np.linalg.norm(n,axis=2)>.5).mean()>.25)
    return a,n,mask,dict(mask_pixels=int(mask.sum()),id0_pixels=int(ids.sum()),far_pixels=int(far.sum()),zero_normal_pixels=int(zero_norm.sum()),id_depth_disagreement=int((ids!=far).sum()),invalid_after_mask=int(invalid.sum()),foreground_range=[float(a.min()),float(a.max())],valid=valid)
def export(out,links,scene):
    import bpy,numpy as np
    out=Path(out);w=scene.render.resolution_x;h=scene.render.resolution_y
    def digest(x):return hashlib.sha256(x.read_bytes()).hexdigest()
    def pfm(label,arr):
        arr=np.ascontiguousarray(arr,dtype='<f4');dst=out/(label+'.pfm')
        dst.write_bytes(f"PF\n{w} {h}\n-1.0\n".encode()+arr.tobytes())
        return dict(pfm_name=dst.name,pfm_sha256=digest(dst),pfm_bytes=dst.stat().st_size,actual_min=float(arr.min()),actual_max=float(arr.max()),actual_mean=float(arr.mean()),actual_std=float(arr.std()),orientation='bottom-up PFM')
    info={'guides_actual_linear':True,'source_sockets':links,'width':w,'height':h,'files':{},'original_files':{},'OIDN_not_run_in_Blender':True,'no_surface_rule':'index0 AND depth at/beyond camera clip_end AND norm<=.05, no raw/pixel clamp, mixed-edge foreground remains actual'}
    vals={}
    for label in PASS_MAP:
        fs=list(out.glob(label+'-*.exr'));assert len(fs)==1,(label,fs)
        path=fs[0];im=bpy.data.images.load(str(path.resolve()),check_existing=False);assert tuple(im.size)==(w,h)
        loaded=im.colorspace_settings.name;im.colorspace_settings.name='Non-Color';rgba=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(rgba)
        v=np.ascontiguousarray(rgba.reshape(h,w,4)[:,:,:3],dtype='<f4');assert np.isfinite(v).all(),label
        vals[label]=v;info['original_files'][label]=dict(pfm(label,v),exr_name=path.name,exr_sha256=digest(path),exr_loaded_colorspace=loaded);bpy.data.images.remove(im)
    alb,nrm,mask,audit=classify(vals['albedo-original'],vals['normal-original'],vals['depth-original'],vals['index-original'],scene.camera.data.clip_end)
    info['surface_classification']=audit; info['clip_end']=scene.camera.data.clip_end
    np.save(out/'no-surface-mask.npy',mask,allow_pickle=False);info['mask_sha256']=digest(out/'no-surface-mask.npy')
    info['files']['raw-linear']=info['original_files']['raw-linear']
    info['files']['albedo-linear']=pfm('albedo-linear',alb)
    info['files']['normal-linear']=pfm('normal-linear',nrm)
    (out/'guide-export-audit.json').write_text(json.dumps(info,indent=2))
    assert vals['raw-linear'].min()>=-.01 and vals['raw-linear'].max()>.01
    assert audit['valid'],audit
    assert audit['mask_pixels']>0,'expected actual visible sky; no-surface guide case not exercised'
    return info
