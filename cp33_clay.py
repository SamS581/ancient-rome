"""CP33 photo-derived surface grain over exact CP32 geometry.
Analog material, no calibrated ancient albedo or modern weathering claim.
"""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).parent/'assets/cp33-material'
def load():
    import bpy
    data=json.loads((ROOT/'manifest.json').read_text())
    assert data['license']=='CC0-1.0'
    imgs={}
    for q in data['crops']:
        for k,v in q['derived'].items():
            p=ROOT/k;assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']
            im=bpy.data.images.load(str(p),check_existing=True); im.colorspace_settings.name='Non-Color'
            assert list(im.size)==v['size'];imgs[k]=im
    assert len(imgs)==15
    return data,imgs
def make(name,bundle,prior):
    import bpy
    data,images=bundle
    if name.startswith('claud31_rough_'):
        # Retain existing CC0 stone fine grain but shift coarse rough exposed
        # stone toward restrained natural travertine mineral contrast.
        mat=prior(); n=mat.node_tree.nodes;l=mat.node_tree.links
        p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
        old=p.inputs['Base Color'].links[0].from_socket
        for ln in list(p.inputs['Base Color'].links):l.remove(ln)
        co=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=3.6;q.inputs['Detail'].default_value=2
        l.new(co.outputs['Object'],q.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.58,.52,.43,1);ramp.color_ramp.elements[1].color=(1.,.96,.89,1)
        l.new(q.outputs['Fac'],ramp.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.63
        l.new(old,mix.inputs[1]);l.new(ramp.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
        p.inputs['Roughness'].default_value=.78
        mat.name=name+' CP33 rough mineral';return mat
    mat=bpy.data.materials.new(name+' CP33 clay');mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0]);p.inputs['IOR'].default_value=1.49
    co=n.new('ShaderNodeTexCoord')
    def ramp(socket,a,b):
        q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].color=(*a,1);q.color_ramp.elements[1].color=(*b,1);l.new(socket,q.inputs[0]);return q.outputs[0]
    def noise(scale,detail):
        q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;l.new(co.outputs['Object'],q.inputs['Vector']);return q.outputs['Fac']
    def bump(socket,dist,strength):
        b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=dist;b.inputs['Strength'].default_value=strength;l.new(socket,b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    if name=='claud31_brick':
        # Visible mortar/recess substrate; no duplicate painted modern grids.
        l.new(ramp(noise(15,3),(.18,.132,.081),(.32,.24,.156)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.88;bump(noise(95,2),.0018,.42)
        return mat
    i=int(name[-1]);ex,ey=data['crops'][i]['physical_repeat_xy_m'];s=n.new('ShaderNodeVectorMath');s.operation='MULTIPLY';s.inputs[1].default_value=(1/ex,1/ex,1/ey);l.new(co.outputs['Object'],s.inputs[0])
    def tex(k):
        q=n.new('ShaderNodeTexImage');q.image=images[f'clay{i}-{k}.png'];q.projection='BOX';q.projection_blend=.08;l.new(s.outputs[0],q.inputs[0]);return q.outputs[0]
    # Preserve warm hue variation of exposed Flavian clay, but palette an
    # analogue assumption, not radiometrically recovered from monument photo.
    tone=.83+i*.075
    fine=ramp(tex('Diffuse'),(.17*tone,.068*tone,.027*tone),(.50*tone,.258*tone,.122*tone))
    broad=ramp(noise(1.7,3),(.23,.105,.052),(.43,.225,.119))
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.57;l.new(broad,mix.inputs[1]);l.new(fine,mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
    rou=ramp(tex('Rough'),(.65,.65,.65),(.91,.91,.91));l.new(rou,p.inputs['Roughness']);bump(tex('Displacement'),.0018,.48)
    return mat
def selected(name):return name.startswith(('claud31_rough_','claud31_brick_relief_')) or name=='claud31_brick'
