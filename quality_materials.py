"""CP4 candidate metric material refinements.

This is physically plausible illustration, not ancient measured reflectance.
No modern ruin stains, looting holes, soot or artificial cavity shadows.
Geometry remains unchanged for the first matched material benchmark.
"""
import math
from pathlib import Path

MATERIAL_PARAMETERS={
    "travertine":{"map_repeat_m":1.2,"generic_color_mix":.40,
                   "broad_roughness":[.59,.86],"pore_bump_m":.0045,"fine_bump_m":.0014},
    "paving":{"map_repeat_m":1.2,"generic_color_mix":.34,
              "broad_roughness":[.53,.79],"pore_bump_m":.004,"fine_bump_m":.0012},
    "marble":{"map_repeat_m":1.2,"generic_color_mix":.54,
              "roughness":[.24,.50],"fine_bump_m":.0013,"inferred_cladding_joint_m":.005},
    "wet_marble":{"roughness":[.13,.32],"fine_bump_m":.001,
                  "appearance":"subtle axial wet streaks, not dynamic water-flow simulation"},
    "basalt_like":{"roughness":[.48,.85],"grain_bump_m":.0045,"pits_bump_m":.003,
                   "appearance":"illustrative dark lava tonal families, no specific quarry attribution"},
    "dust":{"appearance":"subtle warm deposits on near-ground exposed materials, no modern ruin or measured patina"},
}

def applies(name):
    return (name.startswith(("travertine","paving","meta_","basalt_"))
            and name!="meta_water") or name in ("ornamental_stone","vault","vault_plaster","mortar","earth")

def build(name, images, center):
    import bpy
    mat=bpy.data.materials.new("CP4_"+name)
    mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    p=n.new("ShaderNodeBsdfPrincipled");out=n.new("ShaderNodeOutputMaterial")
    l.new(p.outputs['BSDF'],out.inputs['Surface'])
    tex=n.new('ShaderNodeTexCoord');pos=tex.outputs['Object']
    geom=n.new('ShaderNodeNewGeometry')
    sep=n.new('ShaderNodeSeparateXYZ');l.new(pos,sep.inputs[0])
    wsep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Normal'],wsep.inputs[0])

    def set_or_link(socket,x):
        if hasattr(x,'is_output'):l.new(x,socket)
        else:socket.default_value=x
    def mathnode(op,a,b=None):
        m=n.new('ShaderNodeMath');m.operation=op
        set_or_link(m.inputs[0],a)
        if b is not None:set_or_link(m.inputs[1],b)
        return m.outputs[0]
    def noise(scale,detail=3.,rough=.65,vector=None):
        node=n.new('ShaderNodeTexNoise')
        l.new(pos if vector is None else vector,node.inputs['Vector'])
        node.inputs['Scale'].default_value=scale
        node.inputs['Detail'].default_value=detail
        node.inputs['Roughness'].default_value=rough
        return node.outputs['Fac']
    def vector_scale(v,scales):
        a=n.new('ShaderNodeVectorMath');a.operation='MULTIPLY'
        l.new(v,a.inputs[0]);a.inputs[1].default_value=scales
        return a.outputs[0]
    def maprange(v,lo,hi,a,b):
        m=n.new("ShaderNodeMapRange");m.clamp=True
        l.new(v,m.inputs['Value'])
        m.inputs['From Min'].default_value=lo;m.inputs['From Max'].default_value=hi
        m.inputs['To Min'].default_value=a;m.inputs['To Max'].default_value=b
        return m.outputs['Result']
    def colorramp(v,lo,hi,a=.12,b=.88):
        r=n.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position=a;r.color_ramp.elements[0].color=(*lo,1)
        r.color_ramp.elements[1].position=b;r.color_ramp.elements[1].color=(*hi,1)
        l.new(v,r.inputs[0]);return r.outputs['Color']
    def mix(a,b,factor,mode='MIX'):
        m=n.new('ShaderNodeMixRGB');m.blend_type=mode
        set_or_link(m.inputs[0],factor);set_or_link(m.inputs[1],a);set_or_link(m.inputs[2],b)
        return m.outputs[0]
    def bump(h,distance,strength,prior=None):
        b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=distance
        b.inputs['Strength'].default_value=strength;l.new(h,b.inputs['Height'])
        if prior is not None:l.new(prior,b.inputs['Normal'])
        return b.outputs['Normal']
    def mapped(filename,phase,scale=1.2):
        v=vector_scale(pos,(1/scale,)*3)
        a=n.new('ShaderNodeVectorMath');a.operation='ADD'
        l.new(v,a.inputs[0]);a.inputs[1].default_value=phase
        t=n.new("ShaderNodeTexImage");t.image=images[filename];t.projection="BOX"
        t.projection_blend=.16;t.extension="REPEAT"
        l.new(a.outputs[0],t.inputs['Vector'])
        return t.outputs['Color']

    broad=noise(1.15,4,.70)
    grain=noise(46,3,.73)
    micro=noise(165,2,.65)
    # Weak color variation follows real physical scale. Dust effect is local
    # to near-ground surfaces and upward faces; no cavity-style baked shading.
    near=maprange(sep.outputs['Z'],-.3,2.1,1.,0.)
    horizontal=maprange(wsep.outputs['Z'],.05,.85,.12,1.)
    precip=mathnode('MULTIPLY',mathnode('MULTIPLY',near,horizontal),maprange(broad,.2,.8,.04,.15))
    ix=int(name.rsplit('_',1)[-1]) if name.rsplit('_',1)[-1].isdigit() else 3
    phase=(.271*ix,.349*ix,.421*ix)
    if name.startswith('travertine') or name.startswith('paving') or name=='ornamental_stone':
        floor=name.startswith('paving')
        params=MATERIAL_PARAMETERS['paving' if floor else 'travertine']
        # restrained strata: sedimentary banding and naturally pitted
        # fabric in Tivoli travertine, not strong polished commercial stripes.
        layer=noise(2.6,4,.75,vector_scale(pos,(.8,.8,7.)))
        m=.012*(ix-3)
        lo=(.29+m,.255+m,.208+m) if floor else (.39+m,.355+m,.29+m)
        hi=(.61+m,.55+m,.455+m) if floor else (.64+m,.595+m,.51+m)
        tone=colorramp(layer,lo,hi,.06,.94)
        swatch=mapped('stone-color.jpg',phase)
        pores=mapped('stone-pores.png',phase)
        rtex=mapped('stone-roughness.png',phase)
        # Natural generic pore pattern affects microscale roughness and
        # bump, not synthetic black pinholes in base color.
        col=mix(tone,swatch,params['generic_color_mix'])
        col=mix(col,(.37,.29,.20,1),precip)
        large=bump(broad,.012,.14)
        small=bump(pores,params['pore_bump_m'],.5,large)
        normal=bump(micro,params['fine_bump_m'],.22,small)
        rough=maprange(rtex,.0,1.,*params['broad_roughness'])
        l.new(col,p.inputs['Base Color']);l.new(normal,p.inputs['Normal']);l.new(rough,p.inputs['Roughness'])
        p.inputs['IOR'].default_value=1.49
    elif name.startswith('meta_'):
        wet=name=='meta_wet_marble'
        base=colorramp(broad,(.57,.53,.47),(.77,.74,.69))
        color=mix(base,mapped('meta-marble-color.jpg',(0.17,.32,.48)),.54)
        fine=bump(micro,.0013,.16)
        if wet:
            streak=noise(11,3,.72,vector_scale(pos,(2.3,2.3,.09)))
            stain=maprange(streak,.22,.8,.03,.26)
            color=mix(color,(.32,.37,.34,1),stain)
            rough=maprange(streak,.2,.8,.13,.32)
            normal=bump(streak,.002,.12,fine)
        else:
            # Thin inferred cladding joints on lower cylinder only. The
            # geometry is already physical; these are shallow material
            # seams, not transparent openings or known ancient panel counts.
            x=mathnode('SUBTRACT',sep.outputs["X"],center[0]);y=mathnode('SUBTRACT',sep.outputs["Y"],center[1])
            theta=mathnode('ARCTAN2',y,x)
            u=mathnode('MULTIPLY',theta,24/math.tau)
            uf=mathnode('FRACT',u)
            seam_u=mathnode('MINIMUM',uf,mathnode('SUBTRACT',1.,uf))
            vert=maprange(seam_u,.002,.016,1.,0.)
            zv=mathnode('MULTIPLY',sep.outputs['Z'],1/1.35)
            zf=mathnode('FRACT',zv)
            hz=mathnode('MINIMUM',zf,mathnode('SUBTRACT',1.,zf))
            horiz=maprange(hz,.001,.009,1.,0.)
            lower=maprange(sep.outputs['Z'],.75,.92,0.,1.)
            upper=maprange(sep.outputs['Z'],6.7,6.9,1.,0.)
            gate=mathnode('MULTIPLY',lower,upper)
            joint=mathnode('MULTIPLY',mathnode('MAXIMUM',vert,horiz),gate)
            color=mix(color,(.39,.36,.31,1),mathnode('MULTIPLY',joint,.48))
            normal=bump(mathnode('SUBTRACT',1.,joint),.0028,.50,fine)
            rough=maprange(broad,.2,.8,.24,.50)
        l.new(color,p.inputs['Base Color']);l.new(normal,p.inputs['Normal']);l.new(rough,p.inputs['Roughness'])
        p.inputs['IOR'].default_value=1.49
    elif name.startswith('basalt_'):
        variation=.009*(ix-2)
        base=colorramp(broad,(.060+variation,.057+variation,.050+variation),
                       (.18+variation,.166+variation,.148+variation),.08,.92)
        inclusions=colorramp(grain,(.62,.59,.53),(.98,.94,.88),.10,.92)
        color=mix(base,inclusions,.24,'MULTIPLY')
        color=mix(color,(.25,.21,.15,1),precip)
        # Roughness/porosity ranges are illustrative, not assigned to one
        # documented lava quarry. Multi-scale pitting is in bump only.
        coarse=bump(grain,.0045,.43)
        fine=bump(micro,.003,.26,coarse)
        l.new(color,p.inputs['Base Color']);l.new(fine,p.inputs['Normal'])
        l.new(maprange(broad,.13,.85,.48,.85),p.inputs['Roughness'])
        p.inputs['IOR'].default_value=1.52
    else:
        lo,hi={
            'vault':((.24,.205,.158),(.42,.365,.285)),
            'vault_plaster':((.36,.315,.245),(.58,.51,.42)),
            'mortar':((.22,.18,.13),(.36,.30,.23)),
            'earth':((.15,.105,.066),(.31,.24,.15))
        }[name]
        color=colorramp(broad,lo,hi)
        l.new(color,p.inputs['Base Color'])
        l.new(bump(grain,.004,.25),p.inputs['Normal'])
        l.new(maprange(grain,0,1,.68,.91),p.inputs['Roughness'])
    return mat
