"""Build the first Ancient Rome exterior scene with Blender 4.3+.

Run: blender -b --factory-startup --python-exit-code 1 --python render_scene.py -- --render --view east-approach
No network, plugins, stock assets, textures or music. Material colors are illustrative, not measurements.
"""
import argparse, json, math, os, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import geometry as g

P=argparse.ArgumentParser()
P.add_argument("--render",action="store_true")
P.add_argument("--view",choices=[i["name"] for i in g.camera_targets()],default="east-approach")
P.add_argument("--out",default="out")
P.add_argument("--samples",default=12,type=int)
P.add_argument("--width",default=640,type=int)
P.add_argument("--height",default=480,type=int)
P.add_argument("--threads",default=1,type=int)
P.add_argument("--save-blend",action="store_true")
P.add_argument("--exposure",default=-.10,type=float)
P.add_argument("--sun-energy",default=3.10,type=float)
P.add_argument("--world-strength",default=.55,type=float)
args=P.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
out=Path(args.out);out.mkdir(parents=True,exist_ok=True)

bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.0
world=bpy.data.worlds.new("Rome • clear daylight (illustrative, no observed 84 CE radiometry)")
scene.world=world
world.use_nodes=True
nodes=world.node_tree.nodes
links=world.node_tree.links
nodes.clear()
sky=nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA'
sky.sun_elevation=math.radians(42)
sky.sun_rotation=math.radians(-40)
sky.sun_disc=False
sky.altitude=.03
sky.air_density=1.0
sky.dust_density=1.35
sky.ozone_density=1.0
bg=nodes.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=args.world_strength
ow=nodes.new('ShaderNodeOutputWorld')
links.new(sky.outputs['Color'],bg.inputs['Color']);links.new(bg.outputs[0],ow.inputs[0])
sun=bpy.data.lights.new('Direct sun','SUN');sun.energy=args.sun_energy;sun.angle=.025
sunob=bpy.data.objects.new('Direct sun',sun);scene.collection.objects.link(sunob)
# Sun direction is chosen to reveal façade relief, not historical time.
sunob.rotation_euler=Vector((-.65,.65,-.83)).to_track_quat('-Z','Y').to_euler()

def stone_material(name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links
    n.clear();p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial')
    l.new(p.outputs['BSDF'],o.inputs['Surface'])
    if name=='bronze':
        p.inputs['Base Color'].default_value=(.30,.15,.045,1)
        p.inputs['Metallic'].default_value=.84
        p.inputs['Roughness'].default_value=.39
        return mat
    dark=name=='vault';floor=name.startswith('paving');earth=name=='earth';mortar=name=='mortar'
    ix=int(name.rsplit('_',1)[-1]) if name.rsplit('_',1)[-1].isdigit() else 3
    tone=1+(ix-3)*.022
    if dark:base=(.36,.295,.22)
    elif earth:base=(.22,.15,.091)
    elif mortar:base=(.29,.25,.19)
    elif floor:base=(.62,.54,.425)
    else:base=(.72,.646,.53)
    coord=n.new('ShaderNodeTexCoord')
    scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.0,2.0,9.0 if not floor else 1.8)
    l.new(coord.outputs['Object'],scale.inputs[0])
    slow=n.new('ShaderNodeTexNoise');slow.inputs['Scale'].default_value=1.5
    slow.inputs['Detail'].default_value=3.;slow.inputs['Roughness'].default_value=.73
    l.new(scale.outputs[0],slow.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.21
    ramp.color_ramp.elements[0].color=tuple(min(.95,x*tone*.75) for x in base)+(1,)
    ramp.color_ramp.elements[1].position=.81
    ramp.color_ramp.elements[1].color=tuple(min(.98,x*tone*1.13) for x in base)+(1,)
    l.new(slow.outputs['Fac'],ramp.inputs[0])
    pores=n.new('ShaderNodeTexNoise');pores.inputs['Scale'].default_value=43.
    pores.inputs['Detail'].default_value=2.6;pores.inputs['Roughness'].default_value=.67
    l.new(coord.outputs['Object'],pores.inputs['Vector'])
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.18
    l.new(ramp.outputs['Color'],tint.inputs[1])
    l.new(pores.outputs['Fac'],tint.inputs[2]);l.new(tint.outputs[0],p.inputs['Base Color'])
    broad=n.new('ShaderNodeBump');broad.inputs['Strength'].default_value=.11
    broad.inputs['Distance'].default_value=.014
    l.new(slow.outputs['Fac'],broad.inputs['Height'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24
    bump.inputs['Distance'].default_value=.0034
    l.new(pores.outputs['Fac'],bump.inputs['Height']);l.new(broad.outputs['Normal'],bump.inputs['Normal'])
    l.new(bump.outputs['Normal'],p.inputs['Normal'])
    rough=n.new('ShaderNodeMapRange')
    rough.inputs['From Min'].default_value=.2;rough.inputs['From Max'].default_value=.8
    rough.inputs['To Min'].default_value=.48 if floor else .63
    rough.inputs['To Max'].default_value=.77 if floor else .88
    l.new(pores.outputs['Fac'],rough.inputs['Value']);l.new(rough.outputs[0],p.inputs['Roughness'])
    mat.diffuse_color=tuple(x*tone for x in base)+(1.0,)
    return mat

start=time.monotonic()
model=g.Scene().build();audit=g.validate(model)
# One batched mesh/material, not thousands of Blender objects.
audit['blender_meshes']=len(model.mesh)
coll=bpy.data.collections.new("Colosseum — CP1 archaeological exterior")
scene.collection.children.link(coll)
changed=0
for name,batch in model.mesh.items():
    m=bpy.data.meshes.new(name)
    m.from_pydata(batch.v,[],batch.f)
    if m.validate():changed+=1
    m.update()
    obj=bpy.data.objects.new(name,m);coll.objects.link(obj)
    obj.data.materials.append(stone_material(name))
    # Flat faces intentionally articulate individual masonry. The generator
    # itself stores indexed closed extrusions, not image planes.
del model
audit["blender_meshes_requiring_validation_correction"]=changed
assert changed==0, "Unexpected mesh validation correction; inspect before rendering"
cams=bpy.data.collections.new("Eye-height exterior tour • local metres")
scene.collection.children.link(cams)
for p in g.camera_targets():
    ca=bpy.data.cameras.new(p['name']);ca.angle=math.radians(p['fov'])
    ca.clip_start=.04;ca.clip_end=500.
    ob=bpy.data.objects.new(p['name'],ca);cams.objects.link(ob)
    ob.location=p['position'];ob.rotation_euler=(Vector(p['look_at'])-ob.location).to_track_quat('-Z','Y').to_euler()
    if p['name']==args.view:scene.camera=ob
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()

def ray(origin,end):
    a,b=Vector(origin),Vector(end)
    d=b-a
    return scene.ray_cast(deps,a,d.normalized(),distance=d.length)

# Test all 80 exterior walkway samples against actual built mesh, separate
# from the metric geometry tests. Allow joints revealing mortar just below.
ground_hits=0
for i in range(g.BAYS):
    p=g.walk_point(i*g.PITCH,10.)
    hit,loc,*_=ray(p,(p[0],p[1],-1.))
    if hit and -.54<=loc.z<=-.40:ground_hits+=1
assert ground_hits==g.BAYS,(ground_hits,"paving hit mismatch")
audit["actual_blender_walk_ground_hits"]=ground_hits
# Radial ray into lower arch, from just outside to just inside primary wall.
# Backing ambulacra farther inside are outside this 4.7m test segment.
arch_clear=0
for i in range(g.BAYS):
    s=i*g.PITCH
    hit,*_=ray(g.map_oval(s,1.4,1.8),g.map_oval(s,-3.4,1.8))
    if not hit:arch_clear+=1
assert arch_clear==g.BAYS,(arch_clear,"blocked opening")
audit["actual_blender_open_arch_rays"]=arch_clear
pillars=0
for i in range(g.BAYS):
    s=(i+.5)*g.PITCH
    hit,*_=ray(g.map_oval(s,1.4,2.4),g.map_oval(s,-1,2.4))
    if hit:pillars+=1
assert pillars==g.BAYS,(pillars,"column ray miss")
audit["actual_blender_pillar_rays"]=pillars
audit["camera_views"]=g.camera_targets()
audit["build_seconds"]=time.monotonic()-start
scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.render.threads_mode='FIXED';scene.render.threads=args.threads
scene.cycles.samples=args.samples
scene.cycles.adaptive_threshold=.13
scene.cycles.use_denoising=False
scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=2
scene.render.resolution_x=args.width;scene.render.resolution_y=args.height;scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
scene.view_settings.exposure=args.exposure
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
if args.save_blend:
    bpy.ops.wm.save_as_mainfile(filepath=str((out/'colosseum-pilot.blend').resolve()))
if args.render:
    scene.render.filepath=str((out/(args.view+'.png')).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["render"]={"view":args.view,"resolution":[args.width,args.height],"samples":args.samples,"denoised":False,"seconds":time.monotonic()-t,"exposure":args.exposure,"sun_energy":args.sun_energy,"world_strength":args.world_strength}
(out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
print("ROME_AUDIT",json.dumps(audit,separators=(',',':')))

