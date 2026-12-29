"""CP7 source-based material pilot, independently loadable atop CP5 geometry."""
from pathlib import Path
import hashlib,json,math
import bpy
ROOT=Path(__file__).resolve().parent
def load():
    m=json.loads((ROOT/'assets/cp7-materials.json').read_text())
    assert m['license']=='CC0-1.0' and not m['historical_material_measured']
    images={}
    for name,info in m['derived'].items():
        p=ROOT/'assets/cp7-material'/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256'],name
        im=bpy.data.images.load(str(p),check_existing=True)
        im.colorspace_settings.name=info['color_space']
        assert list(im.size)==info['mirrored_dimensions']
        images[name]=im
    return m,images

def apply(mat,name,bundle):
    """Return True only for affected physical materials.

    Crops sample disjoint interior areas, preserving prior mesh joints.
    Bounding surface normals choose triplanar texture projection; both
    coordinates remain in metres since all batched geometry is world-local.
    Two decorrelated samples per map softly blended at centimetre/meter scale
    avoid visible mirror symmetry and repeated motifs over the whole facade.
    """
    if not (name.startswith(('travertine','paving','basalt_')) or name in ('ornamental_stone','earth','vault_plaster','mortar','vault')):return False
    data,images=bundle;n=mat.node_tree.nodes;l=mat.node_tree.links
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    if not p.inputs['Base Color'].is_linked:return False
    def previous(key):
        s=p.inputs[key]
        return s.links[0].from_socket if s.is_linked else None
    oldc=previous('Base Color');oldr=previous('Roughness');oldn=previous('Normal')
    ix=int(name[-1]) if name[-1].isdigit() else 2
    shaft=name.startswith('travertine_shaft')
    floor=name.startswith('paving');basalt=name.startswith('basalt_')
    soil=name in ('earth','mortar')
    inner=name in ('vault','vault_plaster')
    family='walk' if basalt or soil else 'dressed'
    co=n.new('ShaderNodeTexCoord')
    variation=n.new('ShaderNodeTexNoise');variation.inputs['Scale'].default_value=4.2 if floor or basalt else 2.1
    variation.inputs['Detail'].default_value=2.
    l.new(co.outputs['Object'],variation.inputs['Vector'])
    mask=n.new('ShaderNodeMapRange');mask.inputs['From Min'].default_value=.28;mask.inputs['From Max'].default_value=.74
    l.new(variation.outputs['Fac'],mask.inputs['Value'])
    def sample(j,purpose,phase):
        ext='.jpg' if purpose=='color' else '.png'
        key=family+str(j)+('-'+purpose)+ext
        ex,ey=data['derived'][key]['meter_extent_xy']
        # Horizontal stones receive isotropic in-plane projection by using
        # the measured aspect of both map dimensions. On facade xy/z each
        # patch is physically ~source extent, rather than normalized UV.
        # For horizontal direction, preserve source aspect as closely as
        # triplanar box permits; this is not a measured ancient distribution.
        ex=max(.24,ex);ey=max(.20,ey) if family=='dressed' else max(.13,ey)
        scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(1/ex,1/(ey if floor or basalt or soil else ex),1/ey)
        l.new(co.outputs['Object'],scale.inputs[0])
        shift=n.new('ShaderNodeVectorMath');shift.operation='ADD';shift.inputs[1].default_value=phase
        l.new(scale.outputs[0],shift.inputs[0])
        tex=n.new('ShaderNodeTexImage');tex.image=images[key];tex.projection='BOX';tex.projection_blend=.10
        l.new(shift.outputs[0],tex.inputs['Vector'])
        return tex.outputs['Color']
    def mix(a,b,f):
        node=n.new('ShaderNodeMixRGB');node.blend_type='MIX'
        if isinstance(f,(int,float)):node.inputs[0].default_value=f
        else:l.new(f,node.inputs[0])
        l.new(a,node.inputs[1]);l.new(b,node.inputs[2]);return node.outputs[0]
    def field(purpose):
        a=sample(ix%4,purpose,(.13*ix,.37*ix,.63*ix))
        b=sample((ix+1)%4,purpose,(.57+.19*ix,.33+.31*ix,.91+.17*ix))
        return mix(a,b,mask.outputs['Result'])
    texc=field('color')
    # The photograph represents a different stone, so retain structural
    # material palette; lighten dressed stone with real fine variation only.
    if basalt or soil or inner:
        # Preserve dark volcanic or earthy palette via grayscale grain,
        # not direct brown/green color of modern pavers.
        bw=n.new('ShaderNodeRGBToBW');l.new(texc,bw.inputs[0])
        rem=n.new('ShaderNodeMapRange');rem.inputs['From Min'].default_value=.08;rem.inputs['From Max'].default_value=.65
        rem.inputs['To Min'].default_value=.63;rem.inputs['To Max'].default_value=1.38
        l.new(bw.outputs[0],rem.inputs['Value'])
        mult=n.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.78 if basalt else .55
        l.new(oldc,mult.inputs[1]);l.new(rem.outputs['Result'],mult.inputs[2]);newc=mult.outputs[0]
    else:
        # Moderately blend referenced cut-stone scan, avoid copying ancient
        # centuries-long damage. Shafts keep more smooth finishing.
        newc=mix(oldc,texc,.54 if shaft else (.76 if not floor else .72))
    l.new(newc,p.inputs['Base Color'])
    newrough=field('rough')
    rem=n.new('ShaderNodeMapRange');rem.inputs['To Min'].default_value=.43 if shaft else .52
    rem.inputs['To Max'].default_value=.81 if shaft else .89
    l.new(newrough,rem.inputs['Value']);l.new(rem.outputs['Result'],p.inputs['Roughness'])
    height=field('height');bump=n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.38 if shaft else (.57 if floor or basalt else .46)
    bump.inputs['Distance'].default_value=.004 if shaft else (.008 if floor or basalt else .007)
    l.new(height,bump.inputs['Height'])
    if oldn:l.new(oldn,bump.inputs['Normal'])
    l.new(bump.outputs['Normal'],p.inputs['Normal'])
    return True
