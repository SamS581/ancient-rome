"""Tone-map one actual linear RGB PFM with the same Blender AgX settings.
This is a color conversion, not image synthesis or a scene render.
"""
import argparse,sys,json,hashlib
from pathlib import Path
import bpy,numpy as np
p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--exposure',type=float,default=.65)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
src=Path(a.input);dst=Path(a.output)
with src.open('rb') as f:
 assert f.readline().strip()==b'PF'
 w,h=map(int,f.readline().split());scale=float(f.readline())
 assert scale<0,'expected little-endian PFM'
 arr=np.frombuffer(f.read(),dtype='<f4').reshape(h,w,3)*abs(scale)
assert np.isfinite(arr).all()
rgba=np.ones((h,w,4),dtype=np.float32);rgba[:,:,:3]=arr
im=bpy.data.images.new('cp27 actual linear image',width=w,height=h,alpha=False,float_buffer=True)
im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(rgba.ravel())
scene=bpy.context.scene
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=a.exposure
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
im.save_render(str(dst.resolve()),scene=scene)
meta={'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'resolution':[w,h],'view_transform':scene.view_settings.view_transform,'look':scene.view_settings.look,'exposure':scene.view_settings.exposure,'gamma':scene.view_settings.gamma,'display':scene.display_settings.display_device,'no_3d_render':True}
dst.with_suffix('.json').write_text(json.dumps(meta,indent=2));print('CP27_TONEMAP',json.dumps(meta))
