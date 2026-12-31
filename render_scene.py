"""Build the first Ancient Rome exterior scene with Blender 4.3+.

Run: blender -b --factory-startup --python-exit-code 1 --python render_scene.py -- --render --view east-approach
No network, plugins, proprietary assets or music. CP2 uses bundled, hash-verified generic CC0 material maps; colors are illustrative, not measurements.
"""
import argparse, hashlib, json, math, os, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import geometry as g
import context_scene as ctx
import cp8_paving as paving8
import cp8_material as mat8
import cp11_gatti as gatti
import cp11_gatti_materials as gmat
import cp13_north as north
import cp13_material as nmat
import cp15_annular as survey
import cp16_stone as articulation
import cp17_cavea as cavea
import cp20_access as access20
import cp21_finish as finish21
import cp22_portico as portico22
import cp27_guides as guide27
import cp28_gallery_wrap as wrap28
import cp31_portico as claud31
import cp52_statue as statue52
import cp53_masts as masts53

# Fixed view from the earlier CP4 material experiment, whose raw CP3
# baseline is independently preserved on the rejected CP4 branch.
CP5_NEAR={'name':'stone-terrace-detail','position':g.walk_point(44.70*g.PITCH,5.5),
          'look_at':g.map_oval(45.55*g.PITCH,0,3.4),'fov':76}
CAMERAS=g.camera_targets()+ctx.cameras()+[CP5_NEAR,statue52.upward_camera(),
    {'name':'cornice-upward','position':g.walk_point(45.0*g.PITCH,4.8),
     'look_at':g.map_oval(45.50*g.PITCH,0,8.7),'fov':75}]+paving8.cameras()+gatti.cameras()+north.cameras()+survey.cameras()+cavea.cameras()+access20.cameras()+claud31.cameras()+claud31.frontage_cameras()

P=argparse.ArgumentParser()
P.add_argument("--render",action="store_true")
P.add_argument("--variant",choices=["cp1","cp2","cp5"],default="cp2")
P.add_argument("--view",choices=[i["name"] for i in CAMERAS],default="east-approach")
P.add_argument("--context",action="store_true",help="Unselected ca. 95–96 CE context candidate; requires CP2 architecture")
P.add_argument("--compare-context",action="store_true",help="Render matched baseline by hiding the new context only")
P.add_argument("--cp8-paving",action="store_true",help="Test alternate physically articulated travertine slab layout")
P.add_argument("--compare-cp8",action="store_true",help="Restore previous CP5 paving geometry and material in matched view")
P.add_argument("--cp8-second-view",action="store_true",help="Render translated CP8 eye-height view before restoring baseline")
P.add_argument("--gatti-context",action="store_true",help="Independent optional original-1895 eastern road, five cippi and north portico interpretation")
P.add_argument("--compare-gatti",action="store_true",help="Restore exact CP8 geometry for matched view, without independent Gatti context")
P.add_argument("--gatti-second-view",action="store_true",help="Render translated Gatti camera after exact matched pair")
P.add_argument("--north-portal",action="store_true",help="Independent source-constrained northern portal and cladding")
P.add_argument("--compare-north",action="store_true",help="Actual same-pose restore of CP11 original north aperture")
P.add_argument("--north-second-view",action="store_true",help="Render translated northern portal after matched pair")
P.add_argument("--source-annular",action="store_true",help="Source-scaled paired annular arcade pilot")
P.add_argument("--compare-annular",action="store_true")
P.add_argument("--annular-second-view",action="store_true")
P.add_argument("--articulated-arcade",action="store_true",help="CP16 physical block detail and lime stucco on CP15")
P.add_argument("--compare-articulation",action="store_true")
P.add_argument("--articulation-second-view",action="store_true")
P.add_argument("--denoised-preview",action="store_true",help="Produce additional labeled compositor-denoised preview; raw remains primary")
P.add_argument("--arena-cavea",action="store_true",help="Independent physical lower arena/cavea pilot; no connected route")
P.add_argument("--cavea-second-view",action="store_true")
P.add_argument("--spectator-access",action="store_true",help="CP20 bounded source-informed spectator portals")
P.add_argument("--spectator-view",action="store_true",help="Render additional new supported spectator eye viewpoint")
P.add_argument("--finished-cavea",action="store_true",help="CP21 source-informed marble panel and circulation finish pilot")
P.add_argument("--summit-portico",action="store_true",help="CP22 bounded inferred upper colonnade and timber gallery")
P.add_argument("--export-denoise-guides",action="store_true",help="CP27 export actual linear EXR/PFM beauty, albedo, normal; no image filtering")
P.add_argument("--gallery-wrap-plaster",action="store_true",help="CP28 source-qualified coherent red/ivory gallery finish wrapping actual architecture")
P.add_argument("--claudianum-portico-pilot",action="store_true")
P.add_argument("--claudianum-portico-detail",action="store_true")
P.add_argument("--claudianum-masonry",action="store_true",help="CP32 source-corrected lower lintel and masonry physical relief")
P.add_argument("--claudianum-rooms",action="store_true",help="CP36 source-relative deep separate vaulted chambers and bounded upper communication")
P.add_argument("--claudianum-frontage",action="store_true",help="CP37 bounded eight-bay archival frontage with individual source-relative aperture sizes and room depths")
P.add_argument('--upper-arcade-statue',action='store_true',help='CP52 single source-analog local upper-arcade cast; no original identification')
P.add_argument("--velarium-masts",action="store_true",help="CP53 source-qualified physical attic socket and illustrative mast frame, no awning")
P.add_argument("--cp53-camera-check",action="store_true",help="Check matched CP53 existing wide/approach eye support and original attic openings")
P.add_argument("--out",default="out")
P.add_argument("--samples",default=12,type=int)
P.add_argument("--width",default=640,type=int)
P.add_argument("--height",default=480,type=int)
P.add_argument("--threads",default=1,type=int)
P.add_argument("--save-blend",action="store_true")
P.add_argument("--exposure",default=-.10,type=float)
P.add_argument("--sun-energy",default=3.10,type=float)
P.add_argument("--world-strength",default=.55,type=float)
P.add_argument("--sun-elevation",default=42.,type=float)
P.add_argument("--sun-azimuth",default=-40.,type=float)
args=P.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
if not args.arena_cavea:
    assert args.view not in {q["name"] for q in cavea.cameras()},"Arena cameras require the physical arena-cavea pilot"
    CAMERAS=[q for q in CAMERAS if q["name"] not in {c["name"] for c in cavea.cameras()}]
if not args.spectator_access:
    assert args.view not in {q["name"] for q in access20.cameras()}
    CAMERAS=[q for q in CAMERAS if q["name"] not in {c["name"] for c in access20.cameras()}]
assert not args.claudianum_frontage or args.claudianum_rooms
assert not args.view.startswith("claud37-") or args.claudianum_rooms
assert not args.claudianum_rooms or args.claudianum_masonry
assert not args.claudianum_masonry or args.claudianum_portico_detail
assert not args.claudianum_portico_detail or args.claudianum_portico_pilot
assert not args.claudianum_portico_pilot or (args.context and args.gatti_context and args.cp8_paving and args.variant=="cp5")
assert args.claudianum_portico_pilot or not args.view.startswith("claud31-")
assert not args.spectator_access or args.arena_cavea
assert not args.spectator_view or (args.spectator_access and args.render)
assert not args.finished_cavea or args.spectator_access
assert not args.summit_portico or args.finished_cavea
assert not args.gallery_wrap_plaster or args.articulated_arcade
assert not args.export_denoise_guides or (args.render and args.articulated_arcade and not args.denoised_preview)
out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
assert not args.context or args.variant in ("cp2","cp5")
assert not args.velarium_masts or (args.variant=="cp5" and args.context and not args.arena_cavea and not args.source_annular and not args.gatti_context)
assert not args.upper_arcade_statue or (args.variant=='cp5' and args.context and not args.source_annular and not args.arena_cavea and not args.gatti_context)
assert not args.compare_context or (args.context and args.render)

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
sky.sun_elevation=math.radians(args.sun_elevation)
sky.sun_rotation=math.radians(args.sun_azimuth)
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
if args.sun_elevation==42. and args.sun_azimuth==-40.:
    # Preserve exact CP1--CP3 render settings.
    sunob.rotation_euler=Vector((-.65,.65,-.83)).to_track_quat('-Z','Y').to_euler()
else:
    elevation=math.radians(args.sun_elevation);azimuth=math.radians(args.sun_azimuth)
    direction=(-math.cos(azimuth)*math.cos(elevation),-math.sin(azimuth)*math.cos(elevation),-math.sin(elevation))
    sunob.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()

assert not args.cp8_paving or args.variant=="cp5"
assert not args.compare_cp8 or (args.cp8_paving and args.render)
assert not args.cp8_second_view or (args.cp8_paving and args.render)
assert not args.gatti_context or (args.context and args.cp8_paving and args.variant=="cp5")
assert not args.compare_gatti or (args.gatti_context and args.render)
assert not args.gatti_second_view or (args.gatti_context and args.render)
assert not args.north_portal or args.gatti_context
assert not args.compare_north or (args.north_portal and args.render)
assert not args.north_second_view or (args.north_portal and args.render)
assert not args.source_annular or (args.north_portal and not args.compare_north)
assert not args.compare_annular or (args.source_annular and args.render)
assert not args.annular_second_view or (args.source_annular and args.render)
assert not args.articulated_arcade or (args.source_annular and not args.compare_annular)
assert not args.compare_articulation or (args.articulated_arcade and args.render)
assert not args.articulation_second_view or (args.articulated_arcade and args.render)
assert not args.denoised_preview or args.articulated_arcade
assert not args.arena_cavea or (args.articulated_arcade and args.source_annular and not args.compare_annular and not args.compare_articulation)
assert not args.cavea_second_view or (args.arena_cavea and args.render)
cavea_imgs=cavea.load_materials() if args.arena_cavea else None
finish_imgs=finish21.load_materials() if (args.finished_cavea or args.gallery_wrap_plaster) else None
art_bundle=articulation.load_materials() if args.articulated_arcade else None
cp8_bundle=mat8.load() if args.cp8_paving else None
gatti_bundle=gmat.load() if args.gatti_context else None
material_images={}
if args.variant in ("cp2","cp5"):
    root=Path(__file__).resolve().parent/'assets'
    manifest=json.loads((root/'materials.json').read_text())
    for source in manifest['sources'].values():
        for name,info in source['derived'].items():
            path=root/'material'/name
            assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256'],name
            im=bpy.data.images.load(str(path),check_existing=True)
            im.colorspace_settings.name='sRGB' if info['color_space']=='sRGB' else 'Non-Color'
            material_images[name]=im

if args.context:
    root=Path(__file__).resolve().parent/'assets'
    manifest=json.loads((root/'context-materials.json').read_text())
    for name,info in manifest['derived'].items():
        path=root/'material'/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256'],name
        im=bpy.data.images.load(str(path),check_existing=True)
        im.colorspace_settings.name='sRGB'
        material_images[name]=im

def stone_material(name):
    if name.startswith("cp53_"):return masts53.material(name,stone_material)
    if name.startswith("claud31_"):return claud31.material(name,cp8_bundle,gatti_bundle)
    if args.gallery_wrap_plaster and name.startswith("articulated_cp28_"):return wrap28.material(name,finish_imgs)
    if args.summit_portico and name.startswith("summit_"):return portico22.material(name,finish_imgs,material_images["meta-marble-color.jpg"])
    if args.finished_cavea and name.startswith(("cavea_marble_","cavea_plaster_")):return finish21.make_material(name,finish_imgs,material_images["meta-marble-color.jpg"])
    if name.startswith(("arena_","cavea_")):return cavea.make_material(name,cavea_imgs,material_images["meta-marble-color.jpg"])
    if name.startswith("articulated_"):return articulation.make_material(name,art_bundle)
    if name.startswith("survey_original_"):return stone_material(name[len("survey_original_"):])
    if name.startswith("survey_new_"):return stone_material(name[len("survey_new_"):])
    if name.startswith("north_original_travertine_") or name.startswith("north_new_travertine_"):return stone_material("travertine_"+name[-1])
    if name.startswith("north_"):return nmat.make(name,cp8_bundle,material_images["meta-marble-color.jpg"])
    if name.startswith("gatti_original_cippus_"):return stone_material("travertine_"+name[-1])
    if name.startswith("gatti_"):return gmat.make(name,cp8_bundle,gatti_bundle,((1.,0.),(0.,1.)))
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links
    n.clear();p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial')
    l.new(p.outputs['BSDF'],o.inputs['Surface'])
    if name=='meta_water':
        # Physical clean shallow water, no photographic illusion or animated
        # historical flow claim. Small bump imitates illustrative ripples.
        p.inputs['Base Color'].default_value=(.94,.97,.97,1)
        p.inputs['Transmission Weight'].default_value=1.
        p.inputs['IOR'].default_value=1.333
        p.inputs['Roughness'].default_value=.09
        co=n.new('ShaderNodeTexCoord')
        noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=18.
        noise.inputs['Detail'].default_value=2.
        l.new(co.outputs['Object'],noise.inputs['Vector'])
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.007
        l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
        return mat
    if name.startswith('meta_') or name.startswith('basalt_') or name=='arch_marble':
        basalt=name.startswith('basalt_');wet=name=='meta_wet_marble'
        ix=int(name[-1]) if basalt else 2
        co=n.new('ShaderNodeTexCoord')
        texture=n.new('ShaderNodeTexNoise');texture.inputs['Scale'].default_value=12 if basalt else 4.
        texture.inputs['Detail'].default_value=4.
        texture.inputs['Roughness'].default_value=.75
        l.new(co.outputs['Object'],texture.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB')
        shade=(ix-2)*.007 if basalt else 0
        low=(.048+shade,.050+shade,.043+shade) if basalt else (.54,.52,.47)
        high=(.20+shade,.19+shade,.17+shade) if basalt else (.83,.80,.74)
        ramp.color_ramp.elements[0].color=(*low,1)
        ramp.color_ramp.elements[1].color=(*high,1)
        l.new(texture.outputs['Fac'],ramp.inputs[0])
        if basalt:
            l.new(ramp.outputs['Color'],p.inputs['Base Color'])
        else:
            scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=1/1.2
            l.new(co.outputs['Object'],scale.inputs[0])
            im=n.new('ShaderNodeTexImage');im.image=material_images['meta-marble-color.jpg']
            im.projection='BOX';im.projection_blend=.17;im.extension='REPEAT'
            l.new(scale.outputs[0],im.inputs['Vector'])
            mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.50
            l.new(ramp.outputs['Color'],mix.inputs[1]);l.new(im.outputs['Color'],mix.inputs[2])
            l.new(mix.outputs[0],p.inputs['Base Color'])
        grain=n.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=110 if basalt else 65
        grain.inputs['Detail'].default_value=2.5
        l.new(co.outputs['Object'],grain.inputs['Vector'])
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38 if basalt else .10
        bump.inputs['Distance'].default_value=.0075 if basalt else .002
        l.new(grain.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
        p.inputs['Roughness'].default_value=.72 if basalt else (.20 if wet else .39)
        p.inputs['IOR'].default_value=1.49 if not basalt else 1.52
        return mat
    if name=='bronze':
        p.inputs['Base Color'].default_value=(.30,.15,.045,1)
        p.inputs['Metallic'].default_value=.84
        p.inputs['Roughness'].default_value=.39
        return mat
    dark=name=='vault';floor=name.startswith('paving');earth=name=='earth';mortar=name=='mortar';plaster=name=='vault_plaster'
    ix=int(name.rsplit('_',1)[-1]) if name.rsplit('_',1)[-1].isdigit() else 3
    tone=1+(ix-3)*.022
    if dark:base=(.36,.295,.22)
    elif plaster:base=(.47,.415,.315)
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
    if args.variant in ("cp2","cp5") and (name.startswith("travertine") or name.startswith("paving") or name=="ornamental_stone"):
        # The bundled generic CC0 1K PBR maps use triplanar world-metres
        # projection (1.2 m per repeat, maker-stated approximate extent).
        # Travertine001 is polished-looking so color contributes only a
        # restrained fraction; pore depth and roughness derive from the
        # rougher Travertine005 maps, remapped to illustrative matte stone.
        metres=n.new("ShaderNodeVectorMath");metres.operation="SCALE";metres.inputs["Scale"].default_value=1.0/1.2
        l.new(coord.outputs["Object"],metres.inputs[0])
        phase=n.new("ShaderNodeVectorMath");phase.operation="ADD"
        phase.inputs[1].default_value=(.191*ix,.317*ix,.437*ix)
        l.new(metres.outputs[0],phase.inputs[0])
        def mapped(name):
            t=n.new("ShaderNodeTexImage");t.image=material_images[name]
            t.projection="BOX";t.projection_blend=.16;t.extension="REPEAT"
            l.new(phase.outputs[0],t.inputs["Vector"]);return t
        color=mapped("stone-color.jpg")
        blend=n.new("ShaderNodeMixRGB");blend.blend_type="MIX";blend.inputs[0].default_value=.28 if floor else .22
        l.new(tint.outputs[0],blend.inputs[1]);l.new(color.outputs["Color"],blend.inputs[2])
        l.new(blend.outputs[0],p.inputs["Base Color"])
        h=mapped("stone-pores.png");bb=n.new("ShaderNodeBump");bb.inputs["Strength"].default_value=.33
        bb.inputs["Distance"].default_value=.008; l.new(h.outputs["Color"],bb.inputs["Height"])
        l.new(bump.outputs["Normal"],bb.inputs["Normal"]);l.new(bb.outputs["Normal"],p.inputs["Normal"])
        rr=mapped("stone-roughness.png");remap=n.new("ShaderNodeMapRange")
        remap.inputs["From Min"].default_value=0;remap.inputs["From Max"].default_value=1
        remap.inputs["To Min"].default_value=.52 if floor else .59
        remap.inputs["To Max"].default_value=.81 if floor else .90
        l.new(rr.outputs["Color"],remap.inputs["Value"]);l.new(remap.outputs["Result"],p.inputs["Roughness"])
    mat.diffuse_color=tuple(x*tone for x in base)+(1.0,)
    return mat

start=time.monotonic()
model=g.Scene(args.variant,split_east_cippi=args.gatti_context,split_north_portal=args.north_portal,source_annular=args.source_annular,cavea_pilot=args.arena_cavea,spectator_access=args.spectator_access,velarium_masts=args.velarium_masts).build();audit=g.validate(model)
if args.context:
    context_audit=ctx.build(model,arch=False)
    audit["context_variant"]="cp3-candidate"
    audit["context"]=context_audit
    context_audit["mesh_by_material"]={k:b.stats() for k,b in model.mesh.items() if k.startswith(("meta_","basalt_","arch_"))}
    context_audit["vertices"]=sum(q["vertices"] for q in context_audit["mesh_by_material"].values())
    context_audit["triangles"]=sum(q["triangles"] for q in context_audit["mesh_by_material"].values())
if args.gatti_context:
    ga,gaudit=gatti.build_independent()
    for name,b in ga.mesh.items():model.mesh[name].indexed(b.v,b.f)
    audit["gatti_context"]=gaudit
    del ga
if args.north_portal:
    nb,na=north.build(source_annular=args.source_annular)
    for name,b in nb.items():model.mesh[name].indexed(b.v,b.f)
    audit["north_portal"]=na
    del nb
if args.source_annular:
    sb,sa=survey.details()
    for name,b in sb.items():model.mesh["survey_new_"+name].indexed(b.v,b.f)
    del sb
    audit["survey_annular"]=sa
if args.articulated_arcade:
    ab,aa=articulation.build()
    for name,b in ab.items():model.mesh[name].indexed(b.v,b.f)
    audit["articulated_arcade"]=aa
    del ab
if args.arena_cavea:
    cb,ca=finish21.build() if args.finished_cavea else access20.build() if args.spectator_access else cavea.build()
    for name,b in cb.items():model.mesh[name].indexed(b.v,b.f)
    audit["cavea_pilot"]=ca
    if args.spectator_access:ca["backing_cut_intervals"]=access20.backing_cut_intervals()
    del cb
if args.summit_portico:
    pb,pa=portico22.build()
    for name,b in pb.items():model.mesh[name].indexed(b.v,b.f)
    audit["summit_portico"]=pa
    del pb
if args.gallery_wrap_plaster:
    wb,wa=wrap28.build()
    for name,b in wb.items():model.mesh[name].indexed(b.v,b.f)
    audit["gallery_wrap_plaster"]=wa
    del wb
if args.cp8_paving:
    cp8_batches,cp8_audit=paving8.build()
    assert set(cp8_batches)=={k for k in model.mesh if k.startswith("paving_")}
    audit["cp8_paving"]=cp8_audit
audit["material_map_names"]=sorted(material_images)
# One batched mesh/material, not thousands of Blender objects.
if args.claudianum_portico_pilot:
    cb31,ca31=claud31.build(args.claudianum_portico_detail,args.claudianum_masonry,args.claudianum_rooms,args.claudianum_frontage)
    for name,b in cb31.items():
        assert name not in model.mesh
        model.mesh[name].indexed(b.v,b.f)
    audit['claud31']=ca31
    del cb31
audit['blender_meshes']=len(model.mesh)
coll=bpy.data.collections.new("Colosseum — " + args.variant.upper() + " archaeological exterior")
scene.collection.children.link(coll)
changed=0
cp8_originals={}
art_originals={}
for name,batch in model.mesh.items():
    m=bpy.data.meshes.new(name)
    m.from_pydata(batch.v,[],batch.f)
    if m.validate():changed+=1
    m.update()
    if name.startswith(("travertine_shaft_","summit_shaft_")):
        # Smooth the physically revolved cylindrical side surface; keep
        # near-horizontal end caps flat and the separate abacus block sharp.
        for face in m.polygons:
            face.use_smooth=abs(face.normal.z)<.95
    obj=bpy.data.objects.new(name,m);coll.objects.link(obj)
    obj.data.materials.append(stone_material(name))
    if args.articulated_arcade and name=="survey_new_vault_plaster":
        art_originals[name]=obj.data.materials[0]
        obj.data.materials[0]=articulation.make_material("articulated_lime",art_bundle)
    if args.source_annular and name.startswith("survey_original_"):
        obj.hide_viewport=True;obj.hide_render=True
    if args.north_portal and name.startswith("north_original_"):
        obj.hide_viewport=True;obj.hide_render=True
    if args.gatti_context and name.startswith("gatti_original_cippus_"):
        obj.hide_viewport=True;obj.hide_render=True
    if args.cp8_paving and name in cp8_batches:
        orig=m
        replacement=cp8_batches[name]
        m8=bpy.data.meshes.new(name+"_cp8")
        m8.from_pydata(replacement.v,[],replacement.f)
        if m8.validate():changed+=1
        m8.update()
        m8.materials.append(mat8.make(name,cp8_bundle))
        obj.data=m8
        cp8_originals[name]=orig
    # Flat faces intentionally articulate individual masonry. The generator
    # itself stores indexed closed extrusions, not image planes.
del model
if args.cp8_paving:del cp8_batches
audit["blender_meshes_requiring_validation_correction"]=changed
assert changed==0, "Unexpected mesh validation correction; inspect before rendering"
cams=bpy.data.collections.new("Eye-height exterior tour • local metres")
scene.collection.children.link(cams)
for p in CAMERAS:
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
if args.variant in ("cp2","cp5"):
    clear_upper=0;upper_backing_hits=0;cippus_hits=0;missing_backing_ids=[]
    upper_z=g.LEVELS[2]["z"]+1.8
    for i in range(g.BAYS):
        s=i*g.PITCH
        if not ray(g.map_oval(s,1.4,upper_z),g.map_oval(s,-3.4,upper_z))[0]:clear_upper+=1
        hit,location,*_=ray(g.map_oval(s,1.4,upper_z),g.map_oval(s,-(survey.BACK+1) if args.source_annular else -16,upper_z))
        if hit and (location-Vector(g.map_oval(s,1.4,upper_z))).length>4.79:upper_backing_hits+=1
        else:missing_backing_ids.append(i)
        pp=g.map_oval((i+.5)*g.PITCH,17.21,2.0)
        if ray(pp,(pp[0],pp[1],.75))[0]:cippus_hits+=1
    assert clear_upper==80,(clear_upper,"upper openings blocked")
    if args.spectator_access:
        # Preserve old opaque-wall requirement as false for intentional
        # source-backed door apertures. Independently precomputed exact
        # geometric ray identities, not observed-count tolerance.
        predicted=access20.expected_upper_backing_openings()
        expected=[v["original_ray_id"] for v in predicted]
        assert missing_backing_ids==expected and upper_backing_hits==80-len(expected),(upper_backing_hits,missing_backing_ids,expected)
        audit["legacy_opaque_upper_gallery_gate_passed"]=(upper_backing_hits==80)
        audit["source_aperture_predicted_upper_backing_openings"]=predicted
        audit["actual_upper_gallery_opening_ids"]=missing_backing_ids
    else:
        assert upper_backing_hits==80,(upper_backing_hits,"upper gallery missing backing")

    assert cippus_hits==80,(cippus_hits,"perimeter post missing")
    audit["actual_blender_upper_opening_rays"]=clear_upper
    audit["actual_blender_upper_gallery_backing_hits"]=upper_backing_hits
    audit["actual_blender_perimeter_post_hits"]=cippus_hits
if args.context:
    context=audit["context"]
    walk=context["walk_probes_xy_m"]
    hit_ground=0;clear_path=0;water_hits=0;body_hits=0
    for x,y in walk:
        hit,loc,*_=ray((x,y,1.22),(x,y,-1.))
        if hit and -.54<=loc.z<=-.39:hit_ground+=1
    for a,b in zip(walk,walk[1:]):
        if not ray((*a,1.22),(*b,1.22))[0]:clear_path+=1
    for i in range(24):
        t=i*math.tau/24
        x=ctx.C[0]+6*math.cos(t);y=ctx.C[1]+6*math.sin(t)
        hit,loc,*_=ray((x,y,2),(x,y,-.30))
        if hit and abs(loc.z-(ctx.BASE+.72))<.025:water_hits+=1
        q=(ctx.C[0]+4.5*math.cos(t),ctx.C[1]+4.5*math.sin(t),ctx.BASE+5.3)
        if ray(q,(*ctx.C,ctx.BASE+5.3))[0]:body_hits+=1
    assert hit_ground==len(walk),(hit_ground,len(walk),"context ground discontinuity")
    assert clear_path==len(walk)-1,(clear_path,len(walk)-1,"context path obstruction")
    assert water_hits==24,(water_hits,"water surface ray miss")
    assert body_hits==24,(body_hits,"fountain body collision proxy miss")
    context["actual_ground_hits"]=hit_ground
    context["actual_clear_path_segments"]=clear_path
    context["actual_water_hits"]=water_hits
    context["actual_fountain_body_hits"]=body_hits
if args.cp8_paving:
    stats={k:0 for k in ("center","side_joint","row_joint")}
    zvals=[]
    for q in audit["cp8_paving"]["probe_specs"]:
        p=q["position_m"]
        hit,loc,*_=ray(p,(p[0],p[1],-1.))
        if hit and -.54<=loc.z<=-.40:
            stats[q["kind"]]+=1
            zvals.append(loc.z)
    expected={k:sum(q["kind"]==k for q in audit["cp8_paving"]["probe_specs"]) for k in stats}
    assert stats==expected,(stats,expected,"candidate pavement support continuity")
    audit["cp8_paving"]["actual_ground_ray_counts"]=stats
    audit["cp8_paving"]["actual_ground_ray_z_range"]=min(zvals),max(zvals)
    clear=0
    start_s=44.70*g.PITCH
    for j in range(81):
        a=g.walk_point(start_s+j*.10,6.7);b=g.walk_point(start_s+(j+1)*.10,6.7)
        if not ray(a,b)[0]:clear+=1
    assert clear==81,(clear,"candidate near walk blocked")
    audit["cp8_paving"]["actual_clear_tour_segments"]=clear
if args.gatti_context:
    q=audit["gatti_context"];ground=0;paved=0;clear=0
    for i in range(101):
        s=(2.5+4.0*i/100)*g.PITCH
        p=g.map_oval(s,21.,1.25);hit,loc,normal,index,obj,matrix=ray(p,(p[0],p[1],-1.))
        if hit and -.55<=loc.z<=-.37:
            ground+=1
            if obj.name.startswith("gatti_road_"):paved+=1
        if i:
            a=g.map_oval((2.5+4.0*(i-1)/100)*g.PITCH,21.,1.25)
            if not ray(a,p)[0]:clear+=1
    assert ground==101 and paved>=85 and clear==100,(ground,paved,clear)
    q["actual_perimeter_ground_hits"]=ground;q["actual_new_perimeter_road_hits"]=paved;q["actual_perimeter_clear_segments"]=clear
    front=sum(y for _,y in gatti.CENTERS[1:6])/5
    openings=0;rear=0
    for (x0,y0),(x1,y1) in zip(gatti.CENTERS[1:5],gatti.CENTERS[2:6]):
        x=(x0+x1)/2
        if not ray((x,front-2.3,1.6),(x,front+4.0,1.6))[0]:openings+=1
        if ray((x,front+3.,1.6),(x,front+8.0,1.6))[0]:rear+=1
    assert openings==4 and rear==4,(openings,rear)
    q["actual_portico_openings"]=openings;q["actual_portico_backing_hits"]=rear
    sockets=0;depths=[]
    for f in (3.5,4.,4.5,5.,5.5):
        for dx in (-.27,-.09,.09,.27):
            for zz in (-.43+.47,-.43+1.08):
                s=f*g.PITCH+dx
                a=g.map_oval(s,16.91-.06,zz);b=g.map_oval(s,16.91+.20,zz)
                hit,loc,normal,index,obj,matrix=ray(a,b)
                if hit and obj.name=="gatti_refined_cippi":
                    dist=(loc-Vector(a)).length-.06
                    if .075<=dist<=.115:sockets+=1;depths.append(dist)
    assert sockets==40,(sockets,"actual cippi socket depth")
    q["actual_cippi_socket_ray_hits"]=sockets;q["actual_cippi_socket_depth_range_m"]=min(depths),max(depths)
    eyes=[]
    for cam in gatti.cameras()[:2]:
        x,y,z=cam["position"];hit,loc,*_=ray((x,y,z),(x,y,-1.))
        assert hit and 1.55<=z-loc.z<=1.76,(cam["name"],z-loc.z)
        eyes.append({"name":cam["name"],"actual_eye_above_ground_m":z-loc.z})
    q["actual_camera_ground_clearance"]=eyes
    north_ground=0;north_paved=0
    for i in range(69):
        x=0.+i*1.0;y=102.0
        hit,loc,normal,index,obj,matrix=ray((x,y,1.25),(x,y,-1.))
        if hit and -.55<=loc.z<=-.37:
            north_ground+=1
            if obj.name.startswith("gatti_road_"):north_paved+=1
    assert north_ground==69 and north_paved>=60,(north_ground,north_paved)
    q["actual_northern_road_ground_hits"]=north_ground
    q["actual_northern_road_stone_hits"]=north_paved
if args.north_portal:
    q=audit["north_portal"];ground=0;stone=0;clear=0
    for p in north.probes():
        hit,loc,normal,index,obj,matrix=ray(p,(p[0],p[1],-.15))
        if hit and -.03<loc.z<.04:
            ground+=1
            if obj.name.startswith("north_floor_"):stone+=1
    assert ground==len(north.probes()) and stone>=43,(ground,stone)
    for s in (-.80,0.,.80):
        for i in range(55):
            a=g.map_oval(north.S+s,.40-i*.20,1.66);b=g.map_oval(north.S+s,.40-(i+1)*.20,1.66)
            if not ray(a,b)[0]:clear+=1
    assert clear==165,clear
    wide=0;solid=0
    for s in (-2.30,-2.20,0.,2.20,2.30):
        if not ray(g.map_oval(north.S+s,1.05,1.8),g.map_oval(north.S+s,-2.40,1.8))[0]:wide+=1
    for s in (-2.56,2.56):
        if ray(g.map_oval(north.S+s,1.05,1.8),g.map_oval(north.S+s,-2.40,1.8))[0]:solid+=1
    assert wide==5 and solid==2,(wide,solid)
    q["actual_floor_support_hits"]=ground;q["actual_source_informed_floor_stone_hits"]=stone;q["actual_radial_eye_segments_clear"]=clear
    q["actual_widened_north_opening_rays"]=wide;q["actual_retained_jamb_rays"]=solid
    eyes=[]
    for cam in north.cameras():
        x,y,z=cam["position"];hit,loc,*_=ray((x,y,z),(x,y,-.6))
        assert hit and 1.56<=z-loc.z<=1.76,(cam["name"],z-loc.z)
        eyes.append({"name":cam["name"],"eye_above_ground_m":z-loc.z})
    q["actual_camera_eye_heights"]=eyes
if args.source_annular:
    q=audit["survey_annular"]
    # Both corridors really connect circumferentially between arches.
    # Walk the centerline at 1.65m over full 80 bays; source supports
    # open arches and continuous arcaded corridors, not exact flooring.
    support=0;segments=0;head=0
    for d0,d1 in survey.intervals():
        d=(d0+d1)/2
        for i in range(320):
            s=i*g.PERIMETER/320
            a=g.map_oval(s,d,1.66);b=g.map_oval(s+g.PERIMETER/320,d,1.66)
            hit,loc,*_=ray(a,g.map_oval(s,d,-.15))
            if hit and -.03<=loc.z<=.03:support+=1
            if not ray(a,b)[0]:segments+=1
            hit,loc,*_=ray(a,g.map_oval(s,d,9.))
            if hit and 6.5<loc.z<7.5:head+=1
    assert support==640 and segments==640 and head==640,(support,segments,head)
    outer=0;solid=0;inner=0
    for i in range(80):
        s=i*g.PITCH
        if not ray(g.map_oval(s,-2.75,1.8),g.map_oval(s,-survey.R2-2.1,1.8))[0]:inner+=1
        if not ray(g.map_oval(s,1.4,1.8),g.map_oval(s,-survey.R2-2.1,1.8))[0]:outer+=1
        s=(i+.5)*g.PITCH
        if ray(g.map_oval(s,-survey.R1+.6,2.),g.map_oval(s,-survey.R1-2.1,2.))[0]:solid+=1
    assert outer==80 and inner==80 and solid==80,(outer,inner,solid)
    # Direct sky/daylight access: from both ring centerlines facing the
    # radial exterior aperture at eye height, no faux light sources.
    daylight=0
    for d0,d1 in survey.intervals():
        for i in range(80):
            s=i*g.PITCH;d=(d0+d1)/2
            if not ray(g.map_oval(s,d,2.),g.map_oval(s,4.,2.))[0]:daylight+=1
    assert daylight==160,daylight
    eyes=[]
    for cam in survey.cameras():
        x,y,z=cam["position"];hit,loc,*_=ray((x,y,z),(x,y,-.6))
        assert hit and 1.55<=z-loc.z<=1.76,(cam["name"],z-loc.z)
        eyes.append({"name":cam["name"],"actual_eye_above_ground_m":z-loc.z})
    q.update(actual_ring_floor_support=support,actual_ring_center_clear_segments=segments,
             actual_ring_vault_overhead=head,actual_full_radial_openings=outer,
             actual_internal_radial_openings=inner,actual_pier_hits=solid,
             actual_unobstructed_radial_daylight_paths=daylight,actual_eye_heights=eyes)
if args.articulated_arcade:
    aq=audit["articulated_arcade"];faces=0;returns=0;bands=0
    # Actual face rays hit independently modeled stone rather than
    # merely a shader on old smooth pier. Probe at course centers,
    # away from intentionally recessed seams and pilaster cap edges.
    for ir,(front,thick) in enumerate([(0.,g.THICK),(-survey.R1,survey.THICK),(-survey.R2,survey.THICK)]):
        ff=[(front-thick,-1)] if ir==0 else [(front,1),(front-thick,-1)]
        for d,sign in ff:
            for i in range(80):
                s=(i+.5)*g.PITCH+.72
                hit,loc,normal,index,obj,matrix=ray(g.map_oval(s,d+sign*.8,2.25),g.map_oval(s,d-sign*.08,2.25))
                if hit and obj.name.startswith("articulated_"):faces+=1
    for ir,(front,thick) in enumerate([(0.,g.THICK),(-survey.R1,survey.THICK),(-survey.R2,survey.THICK)]):
        for i in range(80):
            if i==20:continue
            for side in (-1,1):
                d=front-thick*.5;s=i*g.PITCH+side*g.ARCH_R
                hit,loc,normal,index,obj,matrix=ray(g.map_oval(s-side*.4,d,2.1),g.map_oval(s+side*.05,d,2.1))
                if hit and obj.name.startswith("articulated_"):returns+=1
    for d0,d1 in survey.intervals():
        for i in range(80):
            s=(i+.5)*g.PITCH;d=(d0+d1)/2
            hit,loc,normal,index,obj,matrix=ray(g.map_oval(s,d,1.66),g.map_oval(s,d,8.5))
            if hit and obj.name.startswith("articulated_stone"):bands+=1
    # Near pier/vault coverage must result from actual new physical geometry.
    assert faces>=395 and returns>=465 and bands==160,(faces,returns,bands)
    aq.update(actual_articulated_pier_hits=faces,actual_articulated_return_hits=returns,actual_transverse_band_hits=bands)
if args.arena_cavea:
    q=audit["cavea_pilot"]
    ground=0;clear=0;podium=0;gate=0;seats=0;seatstone=0;seatjoint=0;seatfails=[];seatjoint_locations=[];stairs=0;replacement_support=0;threshold_overlap_hits=[];unchanged_stair_failures=[];eyes=[]
    # Arena support across center and 8 concentric sets.
    for k in range(1,9):
        for i in range(40):
            t=g.TAU*i/40;x=cavea.A*k/9*math.cos(t);y=cavea.B*k/9*math.sin(t)
            hit,loc,n,ii,obj,_=ray((x,y,1.5),(x,y,-.6))
            if hit and obj.name=="arena_sand" and abs(loc.z-cavea.floor_z(x,y))<.012:ground+=1
    # Real unobstructed eye paths across the full arena floor.
    for i in range(80):
        t=g.TAU*i/80
        x=cavea.A*.87*math.cos(t);y=cavea.B*.87*math.sin(t)
        if not ray((x,y,1.5),(-x,-y,1.5))[0]:clear+=1
    for i in range(80):
        t=g.TAU*(i+.5)/80
        if abs(math.sin(t))<math.sin(cavea.GATE_HALF+.02):continue
        hit,loc,n,ii,obj,_=ray(cavea.point(t,-1.,1.5),cavea.point(t,1.2,1.5))
        if hit and obj.name.startswith("cavea_"):podium+=1
    for t in (0.,math.pi):
        if not ray(cavea.point(t,-1.,1.5),cavea.point(t,3.6,1.5))[0]:gate+=1
    expected_threshold_overlaps={(p["row"],p["wedge"],p["tread"]):p["expected_actual_z_m"] for p in access20.expected_upper_threshold_overlap()} if args.spectator_access else {}
    # Each row in each of 16 wedges has visible physically supported
    # stone slab at its center; both intermediate stair treads also checked.
    for j in range(cavea.ROWS):
        mid=cavea.PODIUM_WIDTH+(j+.50)*cavea.TREAD
        top=cavea.ARENA_Z+cavea.PODIUM_HEIGHT+cavea.PODIUM_RISE+(j+1)*cavea.RISE
        for i in range(cavea.AISLES):
            t=g.TAU*(i+.5)/cavea.AISLES
            hit,loc,n,ii,obj,_=ray(cavea.point(t,mid,top+.8),cavea.point(t,mid,top-.6))
            if hit and abs(loc.z-top)<.024 and (obj.name.startswith("cavea_marble") or obj.name=="cavea_joint"):
                seats+=1
                if obj.name=="cavea_joint":
                    seatjoint+=1
                    seatjoint_locations.append({"row":j,"wedge":i,"expected_z":top,"actual_z":float(loc.z),"actual_xy":[float(loc.x),float(loc.y)]})
                else:seatstone+=1
            else:
                seatfails.append({"row":j,"wedge":i,"expected_z":top,"hit":bool(hit),"actual_z":float(loc.z) if hit else None,"object":obj.name if hit else None})
            t=g.TAU*i/cavea.AISLES
            for k in (0,1):
                d=cavea.PODIUM_WIDTH+(j+.25+.5*k)*cavea.TREAD
                z=top-cavea.RISE*(1-k)/2
                region=access20.cut_level(j) if args.spectator_access else None
                if region is not None:
                    zn=access20.floor_target(region)
                    hit,loc,n,ii,obj,_=ray(cavea.point(t,d,zn+.1),cavea.point(t,d,zn-.1))
                    if hit and abs(loc.z-zn)<.024 and obj.name.startswith("cavea_marble"):replacement_support+=1
                    continue
                hit,loc,n,ii,obj,_=ray(cavea.point(t,d,z+.8),cavea.point(t,d,z-.6))
                if hit and obj.name.startswith("cavea_marble") and abs(loc.z-z)<.024:stairs+=1
                elif (j,i,k) in expected_threshold_overlaps and hit and obj.name.startswith("cavea_marble") and abs(loc.z-expected_threshold_overlaps[(j,i,k)])<.024:
                    threshold_overlap_hits.append({"row":j,"wedge":i,"tread":k,"expected_actual_z_m":expected_threshold_overlaps[(j,i,k)],"actual_z_m":float(loc.z)})
                else:unchanged_stair_failures.append({"row":j,"wedge":i,"tread":k,"hit":bool(hit),"expected_z":z,"actual_z":float(loc.z) if hit else None,"object":obj.name if hit else None})
    for c in cavea.cameras():
        x,y,z=c["position"];hit,loc,*_=ray((x,y,z),(x,y,-.8))
        assert hit and 1.60<=z-loc.z<=1.70
        eyes.append({"name":c["name"],"actual_eye_height_m":z-loc.z})
    assert ground==320 and clear==80 and podium>=72 and gate==2,(ground,clear,podium,gate)
    # Retain the previous strict marble-count result as an explicit
    # separate recorded historical gate; it was not met for the
    # physically real 4mm joint model. Do not tune inferred geometry
    # to pass that count. Instead require every support to be real
    # stone or joint and every actual joint hit to be one of the
    # geometrically predeclared original seed-layout seam positions.
    legacy_marble_count_gate=(seatstone>=669)
    predicted={(x["row"],x["wedge"]) for x in q["predicted_joint_midpoints_from_original_stone_layout"]}
    observed={(x["row"],x["wedge"]) for x in seatjoint_locations}
    assert len(predicted)==20
    actual_threshold={(p["row"],p["wedge"],p["tread"]) for p in threshold_overlap_hits}
    assert not unchanged_stair_failures and actual_threshold==set(expected_threshold_overlaps) and seats==cavea.ROWS*cavea.AISLES and stairs+replacement_support+len(threshold_overlap_hits)==cavea.ROWS*cavea.AISLES*2 and stairs+len(threshold_overlap_hits)==q["count"]["aisle_treads"] and replacement_support==q["count"].get("replaced_aisle_treads",0) and observed==predicted,(seats,seatstone,seatjoint,stairs,replacement_support,seatfails,unchanged_stair_failures,threshold_overlap_hits,sorted(expected_threshold_overlaps),seatjoint_locations,sorted(predicted),sorted(observed))
    q["legacy_marble_count_gate_669_passed"]=legacy_marble_count_gate
    q["independent_joint_geometry_match"]=True

    q.update(actual_arena_floor_hits=ground,actual_clear_eye_paths=clear,
      actual_podium_wall_hits=podium,actual_gate_apertures=gate,actual_seat_midpoint_support=seats,actual_seat_stone_hits=seatstone,actual_seat_joint_hits=seatjoint,actual_seat_joint_locations=seatjoint_locations,actual_aisle_tread_support=stairs,actual_eye_heights=eyes)
    if args.spectator_access:
        q["actual_replaced_tread_floor_support"]=replacement_support
        q["legacy_expected_992_uncovered_stairs_gate_passed"]=(stairs==q["count"]["aisle_treads"])
        q["predicted_threshold_overlaps"]=access20.expected_upper_threshold_overlap()
        q["actual_threshold_overlap_hits"]=threshold_overlap_hits
if args.spectator_access:
    q=audit["cavea_pilot"];support=0;head=0;shoulder=0
    failures=[]
    for row,i,t,d,z in access20.test_probes():
        p=Vector(cavea.point(t,d,z));hi=p+Vector((0,0,1.65))
        hit,where,n,ii,obj,_=ray(hi,p-Vector((0,0,.2)))
        ok=bool(hit and obj.name.startswith("cavea_marble") and abs(where.z-z)<.024)
        support+=ok
        free=not ray(hi,p+Vector((0,0,2.05)))[0]
        head+=free
        # Tangent in actual metres, not approximate arc angle.
        tangent=(Vector(cavea.point(t+.001,d,z))-Vector(cavea.point(t-.001,d,z))).normalized()
        a=p+Vector((0,0,1.15))-.33*tangent;b=p+Vector((0,0,1.15))+.33*tangent
        side=not ray(a,b)[0];shoulder+=side
        if not(ok and free and side):failures.append({"row":row,"wedge":i,"q":d,"support":ok,"head":free,"shoulder":side,"floor_hit":bool(hit),"floor_hit_z":float(where.z) if hit else None,"floor_object":obj.name if hit else None})
    upper_steps=0;upper_aperture=0
    for i in range(access20.UPPER_OPENINGS):
        t=i*g.TAU/access20.UPPER_OPENINGS;z=cavea.TOP_Z;d=cavea.TOP_Q
        if not ray(cavea.point(t,d-.12,z+1.65),cavea.point(t,d+.38,z+1.65))[0]:upper_aperture+=1
        for j in range(2):
            qf=d-.28+.28*(j+.5);zf=z+cavea.RISE*(j+1)/2
            hit,loc,n,ii,obj,_=ray(cavea.point(t,qf,zf+.3),cavea.point(t,qf,zf-.15))
            if hit and obj.name.startswith("cavea_marble") and abs(loc.z-zf)<.024:upper_steps+=1
    views=[]
    for c in access20.cameras():
        x,y,z=c["position"];hit,loc,*_=ray((x,y,z),(x,y,z-2.))
        assert hit and 1.60<=z-loc.z<=1.70
        views.append({"name":c["name"],"eye_height_m":z-loc.z})
    assert support==head==shoulder==len(access20.LEVELS)*cavea.AISLES*12 and upper_steps==40 and upper_aperture==20,(support,head,shoulder,upper_steps,upper_aperture,failures)
    q["spectator_access_physical_checks"]={"supported_floor":support,"head_clearance":head,"shoulder_clearance":shoulder,"upper_threshold_steps":upper_steps,"upper_apertures":upper_aperture,"camera_eye_heights":views,"connected_route_tested":False}
if args.summit_portico:
    z=portico22.DECK;d=portico22.D_COLUMN;checks={"pier_column_intersections":0,"clear_architrave_bays":0,"existing_deck_support":0,"timber_row_support":0,"roof_intersection":0}
    fails=[]
    for i in range(g.BAYS):
        p=(i+.5)*g.PITCH;s=i*g.PITCH
        hit,loc,n,ii,obj,_=ray(g.map_oval(p,d-1.1,z+3.),g.map_oval(p,d+1.1,z+3.))
        if hit and obj.name.startswith("summit_shaft"):checks["pier_column_intersections"]+=1
        else:fails.append(("column",i,obj.name if hit else None))
        if not ray(g.map_oval(s,d-1.2,z+3.),g.map_oval(s,d+3.3,z+3.))[0]:checks["clear_architrave_bays"]+=1
        else:fails.append(("bay",i))
        hit,loc,n,ii,obj,_=ray(g.map_oval(s,d-1.15,z+.3),g.map_oval(s,d-1.15,z-.42))
        if hit and obj.name=="survey_new_vault" and abs(loc.z-z)<.025:checks["existing_deck_support"]+=1
        else:fails.append(("support",i,obj.name if hit else None,float(loc.z) if hit else None))
        hit,loc,n,ii,obj,_=ray(g.map_oval(s,d+.15,g.HEIGHT),g.map_oval(s,d+.15,portico22.ENT_TOP-.3))
        if hit and obj.name.startswith("summit_roof"):checks["roof_intersection"]+=1
        else:fails.append(("roof",i,obj.name if hit else None))
        for j in range(portico22.ROWS):
            zz=z+(j+1)*portico22.RISE;dd=portico22.TIER_START+(j+.5)*portico22.ROW_WIDTH
            hit,loc,n,ii,obj,_=ray(g.map_oval(s+.4*g.PITCH,dd,zz+.25),g.map_oval(s+.4*g.PITCH,dd,zz-.15))
            if hit and obj.name.startswith("summit_board") and abs(loc.z-zz)<.025:checks["timber_row_support"]+=1
            else:fails.append(("timber",i,j,obj.name if hit else None,float(loc.z) if hit else None))
    audit["summit_portico"]["actual_physical_checks"]=checks
    assert not fails and list(checks.values())==[80,80,80,320,80],(checks,fails)
if args.gallery_wrap_plaster:
    q=audit["gallery_wrap_plaster"];checks={"background_red":0,"background_ivory":0,"lower_pilaster_front":0,"pilaster_cheek":0,"upper_pilaster_stone":0,"return_red":0,"return_ivory":0};fails=[]
    for i,r in enumerate(q["predeclared_probes"]):
        hit,loc,_,_,obj,_=ray(r["start"],r["end"])
        typ=r["material"]
        ok=hit and (obj.name==typ if typ.startswith("articulated_cp28_") else obj.name.startswith("articulated_stone"))
        if ok:checks[r["kind"]]+=1
        else:fails.append((i,r["kind"],typ,obj.name if hit else None))
    want={"background_red":48,"background_ivory":48,"lower_pilaster_front":48,"pilaster_cheek":96,"upper_pilaster_stone":48,"return_red":66,"return_ivory":66}
    assert checks==want and not fails,(checks,fails)
    q["actual_physical_checks"]=checks
# Diagnose actual camera-visible bowl surfaces and direct sunlight,
# independently of the visual selection. No shader/display changes.
if args.arena_cavea:
    vis={}
    solars=[("original",37.,65.),("afternoon",55.53843321268785,223.82815577351818)]
    for camera_name in ("arena-eye","arena-eye-translated"):
        ob=bpy.data.objects[camera_name];rot=ob.matrix_world.to_quaternion()
        camdir=math.tan(ob.data.angle*.5);stats={};surf=[]
        for y in range(15):
            for x in range(20):
                nd=Vector(((2*(x+.5)/20-1)*camdir,(2*(y+.5)/15-1)*camdir*args.height/args.width,-1))
                d=(rot@nd).normalized();a=ob.location
                hit,l,n,ii,obj,_=ray(a,a+d*160)
                name=obj.name if hit else "sky"
                if name not in stats:stats[name]={"hits":0,"upward_faces":0,"vertical_faces":0,"direct_light":{s[0]:0 for s in solars}}
                qv=stats[name];qv["hits"]+=1
                if not hit:continue
                qv["upward_faces"]+=int(n.z>.7);qv["vertical_faces"]+=int(abs(n.z)<.3)
                for sn,el,az in solars:
                    el,az=math.radians(el),math.radians(az);sv=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))
                    p=l+n*.003
                    qv["direct_light"][sn]+=int(n.dot(sv)>0 and not ray(p,p+sv*150)[0])
                surf.append({"pixel_cell":[x,y],"object":name,"position_m":list(l),"normal":list(n)})
        vis[camera_name]={"grid":[20,15],"first_surface_counts":stats,"hits":surf}
    audit["arena_first_visible_surface_diagnostic"]=vis
if args.claudianum_portico_pilot:
    q=[]
    for label,a,b,want in claud31.gate_plan(args.claudianum_portico_detail,claud31.FULL_N if args.claudianum_frontage else claud31.N):
        start31=Vector(a); delta31=Vector(b)-start31
        hit31,loc31,_,_,obj31,_=scene.ray_cast(deps,start31,delta31.normalized(),distance=delta31.length)
        good31=(not hit31) if want=="clear" else (hit31 and obj31.name.startswith("claud31_"))
        q.append(dict(label=label,expect=want,hit=bool(hit31),object=obj31.name if hit31 else None,pass_=bool(good31)))
    audit["claud31"]["actual_probes"]=q
    (out/"cp31-physical-audit.json").write_text(json.dumps(q,indent=2))
    assert all(x["pass_"] for x in q),q
if args.claudianum_masonry:
    checks32=[]
    for k in range(claud31.FULL_N if args.claudianum_frontage else claud31.N):
        u=k*claud31.P
        for label,x,z,prefix in [('flat_lintel',u,6.58,'claud31_rough_'),('brick_panel_left',u-1.32,4.02,'claud31_brick'),('brick_panel_right',u+1.32,4.02,'claud31_brick'),('upper_keystone',u,claud31.H+4.70+claud31.SP/2+.10,'claud31_smooth')]:
            a=claud31.xyz(x,-1,z);b=claud31.xyz(x,1.15,z)
            hit,loc,_,_,obj,_=ray(a,b)
            checks32.append(dict(bay=k,label=label,expected_prefix=prefix,object=obj.name if hit else None,pass_=bool(hit and obj.name.startswith(prefix))))
    audit["claud31"]["source_correction_rays"]=checks32
    (out/"cp32-masonry-audit.json").write_text(json.dumps(checks32,indent=2))
    assert all(x["pass_"] for x in checks32),checks32
if args.claudianum_rooms:
    probes36=[]
    for label,a,b,name,target in claud31.room_gates(claud31.FULL_N if args.claudianum_frontage else claud31.N,args.claudianum_frontage):
        hit,loc,_,_,obj,_=ray(a,b)
        actual=None;err=None
        if hit:
            o=claud31.xyz(0,0,0);vx=loc.x-o[0];vy=loc.y-o[1]
            actual=(vx*(-claud31.U[0])+vy*(-claud31.U[1])) if label.startswith('back_') else (loc.z-o[2]) if label.startswith('vault_') else vx*claud31.V[0]+vy*claud31.V[1]
            if target is not None:err=abs(actual-target)
        good=not hit if name is None else bool(hit and obj.name.startswith(name) and err is not None and err<=.025)
        probes36.append(dict(label=label,origin=a,end=b,expect=name,source_relative_target_m=target,actual_local_m=actual,error_m=err,object=obj.name if hit else None,pass_=good))
    audit['claud31']['room_probes']=probes36
    (out/'cp36-room-audit.json').write_text(json.dumps(probes36,indent=2))
    assert all(x['pass_'] for x in probes36),probes36
if args.view.startswith("claud37-"):
    support37=[]
    cams37=claud31.frontage_cameras()
    for q in cams37:
        a=q['position'];b=(a[0],a[1],a[2]-2)
        hit,loc,_,_,obj,_=ray(a,b)
        gap=a[2]-loc.z if hit else None
        support37.append(dict(camera=q['name'],ground=obj.name if hit else None,eye_clearance_m=gap,pass_=bool(hit and obj.name.startswith('claud31_floor') and 1.62<=gap<=1.66)))
    for d in (-16.35,-16.1,-15.85):
        for z in (1.20,1.65):
            hit,*_=ray(claud31.xyz(13.5,d,z),claud31.xyz(15.5,d,z))
            support37.append(dict(wide_local_segment=[d,z],pass_=not hit))
    audit['cp37_wide_support']=support37
    (out/'cp37-wide-support.json').write_text(json.dumps(support37,indent=2))
    assert all(x['pass_'] for x in support37),support37
if args.view=="cp52-upward-eye":
    assert args.variant=="cp5" and args.context and not args.source_annular and not args.arena_cavea and not args.gatti_context
    audit["cp52_upward_standing_camera_support"]=statue52.camera_support(ray)
if args.upper_arcade_statue:
    audit["cp52_single_source_statue"]=statue52.install(scene,coll,stone_material,ray,out)
if args.cp53_camera_check:
    assert args.variant=="cp5" and args.context and args.view in ("wide-context","east-approach","north-east")
    c53=masts53.camera_and_original_attic(ray,next(q for q in CAMERAS if q["name"]==args.view))
    (out/"cp53-camera-original-attic-audit.json").write_text(json.dumps(c53,indent=2))
    assert all(q["pass_"] for q in c53),[q for q in c53 if not q["pass_"]][:12]
    audit["cp53_camera_original_attic_gates"]=c53
if args.velarium_masts:
    q53=masts53.actual_gates(ray)
    (out/"cp53-mast-physical-audit.json").write_text(json.dumps(q53,indent=2))
    assert all(q["pass_"] for q in q53),[q for q in q53 if not q["pass_"]][:12]
    audit["cp53_actual_mast_gates"]=q53
audit["camera_views"]=CAMERAS
audit["build_seconds"]=time.monotonic()-start
scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.render.threads_mode='FIXED';scene.render.threads=args.threads
scene.cycles.samples=args.samples
scene.cycles.adaptive_threshold=.13
scene.cycles.use_denoising=False
scene.cycles.max_bounces=6 if args.source_annular else 4
scene.cycles.diffuse_bounces=4 if args.source_annular else 2
scene.cycles.glossy_bounces=2
scene.render.resolution_x=args.width;scene.render.resolution_y=args.height;scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
scene.view_settings.exposure=args.exposure
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
preview_slot=None
guide_links=guide27.configure(scene,out) if args.export_denoise_guides else None
if args.denoised_preview:
    scene.view_layers[0].cycles.denoising_store_passes=True
    scene.use_nodes=True
    tree=scene.node_tree;tree.nodes.clear()
    raw=tree.nodes.new("CompositorNodeRLayers")
    composite=tree.nodes.new("CompositorNodeComposite")
    tree.links.new(raw.outputs["Image"],composite.inputs["Image"])
    dn=tree.nodes.new("CompositorNodeDenoise")
    tree.links.new(raw.outputs["Image"],dn.inputs["Image"])
    for k in ("Denoising Normal","Denoising Albedo"):
        if k in raw.outputs:tree.links.new(raw.outputs[k],dn.inputs[k.split()[-1]])
    dest=tree.nodes.new("CompositorNodeOutputFile")
    dest.base_path=str(out.resolve());dest.format.file_format="PNG";dest.format.color_mode="RGB"
    preview_slot=dest.file_slots[0]
    tree.links.new(dn.outputs["Image"],dest.inputs[0])
def preview_name(name):
    if preview_slot is not None:preview_slot.path=name+"-denoised-preview-"
if args.save_blend:
    bpy.ops.wm.save_as_mainfile(filepath=str((out/'colosseum-pilot.blend').resolve()))
if args.render:
    preview_name(args.view)
    scene.render.filepath=str((out/(args.view+'.png')).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["render"]={"view":args.view,"resolution":[args.width,args.height],"samples":args.samples,"denoised":False,"seconds":time.monotonic()-t,"exposure":args.exposure,"sun_energy":args.sun_energy,"world_strength":args.world_strength,"sun_elevation":args.sun_elevation,"sun_azimuth":args.sun_azimuth,"light_transport":{"max_bounces":scene.cycles.max_bounces,"diffuse_bounces":scene.cycles.diffuse_bounces},"supplementary_denoised_preview":bool(args.denoised_preview)}
(out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
if args.export_denoise_guides:
    audit["actual_denoise_guide_exports"]=guide27.export_pfm(out,guide_links,scene)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
if args.compare_cp8:
    cp8_replacements={ob.name:ob.data for ob in coll.objects if ob.name in cp8_originals}
    for ob in coll.objects:
        if ob.name in cp8_originals:ob.data=cp8_originals[ob.name]
    bpy.context.view_layer.update()
    scene.render.filepath=str((out/(args.view+"-cp5-baseline.png")).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    (out/"cp8-baseline-audit.json").write_text(json.dumps({"camera":next(q for q in CAMERAS if q["name"]==args.view),"render":dict(audit["render"],seconds=time.monotonic()-t),"restored_paving_mesh_names":sorted(cp8_originals),"no_other_mesh_or_material_changes":True},indent=2))
    for ob in coll.objects:
        if ob.name in cp8_replacements:ob.data=cp8_replacements[ob.name]
    bpy.context.view_layer.update()
if args.cp8_second_view:
    scene.camera=bpy.data.objects["terrace-ground-translated"]
    scene.render.filepath=str((out/"terrace-ground-translated.png").resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["cp8_translated_render"]=dict(audit["render"],view="terrace-ground-translated",seconds=time.monotonic()-t)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
    scene.camera=bpy.data.objects[args.view]
if args.compare_gatti:
    hidden=[]
    oldposts=[]
    for ob in coll.objects:
        if ob.name.startswith("gatti_original_cippus_"):
            oldposts.append(ob.name);ob.hide_viewport=False;ob.hide_render=False
        elif ob.name.startswith("gatti_"):
            hidden.append(ob.name);ob.hide_render=True
    assert len(hidden)==len(audit["gatti_context"]["mesh_stats"])
    assert oldposts
    bpy.context.view_layer.update()
    scene.render.filepath=str((out/(args.view+"-cp8-baseline.png")).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    (out/"gatti-baseline-audit.json").write_text(json.dumps({"camera":next(q for q in CAMERAS if q["name"]==args.view),"render":dict(audit["render"],seconds=time.monotonic()-t),"hidden_independent_context_objects":hidden,"restored_original_cippus_batches":oldposts,"cp8_paving_retained":True,"no_ludus_dependency":True},indent=2))
    for name in hidden:bpy.data.objects[name].hide_render=False
    for name in oldposts:bpy.data.objects[name].hide_viewport=True;bpy.data.objects[name].hide_render=True
    bpy.context.view_layer.update()
if args.gatti_second_view:
    scene.camera=bpy.data.objects["gatti-road-translated"]
    scene.render.filepath=str((out/"gatti-road-translated.png").resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["gatti_translated_render"]=dict(audit["render"],view="gatti-road-translated",seconds=time.monotonic()-t)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
    scene.camera=bpy.data.objects[args.view]
if args.compare_north:
    hidden=[];old=[]
    for ob in coll.objects:
        if ob.name.startswith("north_original_"):ob.hide_viewport=False;ob.hide_render=False;old.append(ob.name)
        elif ob.name.startswith("north_"):ob.hide_render=True;hidden.append(ob.name)
    assert len(hidden)==len(audit["north_portal"]["mesh_stats"]) and old
    bpy.context.view_layer.update()
    scene.render.filepath=str((out/(args.view+"-cp11-baseline.png")).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    (out/"north-baseline-audit.json").write_text(json.dumps({"camera":next(q for q in CAMERAS if q["name"]==args.view),"render":dict(audit["render"],seconds=time.monotonic()-t),"restored_original_north_batches":old,"hidden_independent_north_batches":hidden,"cp11_gatti_retained":True},indent=2))
    for name in hidden:bpy.data.objects[name].hide_render=False
    for name in old:bpy.data.objects[name].hide_viewport=True;bpy.data.objects[name].hide_render=True
    bpy.context.view_layer.update()
if args.north_second_view:
    scene.camera=bpy.data.objects["north-portal-translated"]
    scene.render.filepath=str((out/"north-portal-translated.png").resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["north_translated_render"]=dict(audit["render"],view="north-portal-translated",seconds=time.monotonic()-t)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
    scene.camera=bpy.data.objects[args.view]
if args.spectator_view:
    scene.camera=bpy.data.objects["spectator-landing-eye"]
    preview_name("spectator-landing-eye")
    scene.render.filepath=str((out/"spectator-landing-eye.png").resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["spectator_render"]=dict(audit["render"],view="spectator-landing-eye",seconds=time.monotonic()-t)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
    scene.camera=bpy.data.objects[args.view]
if args.cavea_second_view:
    scene.camera=bpy.data.objects["arena-eye-translated"]
    preview_name("arena-eye-translated")
    scene.render.filepath=str((out/"arena-eye-translated.png").resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["cavea_translated_render"]=dict(audit["render"],view="arena-eye-translated",seconds=time.monotonic()-t)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
    scene.camera=bpy.data.objects[args.view]
if args.compare_articulation:
    hidden=[]
    for ob in coll.objects:
        if ob.name.startswith("articulated_"):ob.hide_render=True;hidden.append(ob.name)
    assert len(hidden)==len(audit["articulated_arcade"]["mesh_stats"])
    for name,mat in art_originals.items():bpy.data.objects[name].data.materials[0]=mat
    bpy.context.view_layer.update()
    preview_name(args.view+"-cp15-baseline")
    scene.render.filepath=str((out/(args.view+"-cp15-baseline.png")).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    (out/"articulation-baseline-audit.json").write_text(json.dumps({"camera":next(q for q in CAMERAS if q["name"]==args.view),"render":dict(audit["render"],seconds=time.monotonic()-t),"hidden_independent_masonry":hidden,"restored_vault_materials":sorted(art_originals),"cp15_source_rings_retained":True},indent=2))
    for name in hidden:bpy.data.objects[name].hide_render=False
    for name in art_originals:bpy.data.objects[name].data.materials[0]=articulation.make_material("articulated_lime",art_bundle)
    bpy.context.view_layer.update()
if args.articulation_second_view:
    scene.camera=bpy.data.objects["annular-north-translated"]
    preview_name("annular-north-translated")
    scene.render.filepath=str((out/"annular-north-translated.png").resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["articulation_translated_render"]=dict(audit["render"],view="annular-north-translated",seconds=time.monotonic()-t)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
    scene.camera=bpy.data.objects[args.view]
if args.compare_annular:
    hidden=[];restored=[]
    for ob in coll.objects:
        if ob.name.startswith("survey_original_"):
            ob.hide_viewport=False;ob.hide_render=False;restored.append(ob.name)
        elif ob.name.startswith("survey_new_"):
            ob.hide_render=True;hidden.append(ob.name)
    assert hidden and restored
    bpy.context.view_layer.update()
    scene.render.filepath=str((out/(args.view+"-cp13-baseline.png")).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    (out/"survey-baseline-audit.json").write_text(json.dumps({"camera":next(q for q in CAMERAS if q["name"]==args.view),"render":dict(audit["render"],seconds=time.monotonic()-t),"hidden_candidate_batches":hidden,"restored_original_batches":restored,"cp13_north_portal_retained":True},indent=2))
    for name in hidden:bpy.data.objects[name].hide_render=False
    for name in restored:
        ob=bpy.data.objects[name];ob.hide_viewport=True;ob.hide_render=True
    bpy.context.view_layer.update()
if args.annular_second_view:
    scene.camera=bpy.data.objects["annular-north-translated"]
    scene.render.filepath=str((out/"annular-north-translated.png").resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    audit["survey_translated_render"]=dict(audit["render"],view="annular-north-translated",seconds=time.monotonic()-t)
    (out/"physical-audit.json").write_text(json.dumps(audit,indent=2))
    scene.camera=bpy.data.objects[args.view]
if args.compare_context:
    # Only added context objects are excluded. All earlier geometry,
    # materials, camera, light, exposure and samples remain unchanged.
    hidden=[]
    for ob in coll.objects:
        if ob.name.startswith(("meta_","basalt_","arch_")):
            ob.hide_render=True;hidden.append(ob.name)
    assert len(hidden)==8,hidden
    scene.render.filepath=str((out/(args.view+'-cp2-baseline.png')).resolve())
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    compare={"variant":"cp2 baseline, new context objects hidden",
             "camera":next(q for q in CAMERAS if q["name"]==args.view),
             "hidden_context_objects":hidden,
             "render":dict(audit["render"],seconds=time.monotonic()-t)}
    (out/"matched-baseline-audit.json").write_text(json.dumps(compare,indent=2))

print("ROME_AUDIT",json.dumps(audit,separators=(',',':')))

