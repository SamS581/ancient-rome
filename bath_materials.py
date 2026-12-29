"""Original physical CP6 material analogs for inferred bath approach.

No images of the ancient building or exact Roman albedo: brick-faced
structure, stone plaster, vegetation and roof colors are period-plausible
illustrations, tuned at world-meter scale. Map evidence cannot prove
the materials of every facade or precise plant species.
"""
def make(name,old_stone_material,axes):
    import bpy
    if name.startswith("bath_approach_paving_"):
        return old_stone_material("basalt_"+name[-1])
    if name in ("bath_stair_stone","bath_platform_stone"):
        return old_stone_material("travertine_"+("3" if name=="bath_stair_stone" else "1"))
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    p=n.new("ShaderNodeBsdfPrincipled");out=n.new("ShaderNodeOutputMaterial")
    l.new(p.outputs["BSDF"],out.inputs["Surface"])
    c=n.new("ShaderNodeTexCoord");pos=c.outputs["Object"]
    def noise(scale,detail=3,rough=.67,vector=None):
        t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=scale
        t.inputs["Detail"].default_value=detail;t.inputs["Roughness"].default_value=rough
        l.new(pos if vector is None else vector,t.inputs["Vector"]);return t.outputs["Fac"]
    def mathnode(op,a,b=None):
        t=n.new("ShaderNodeMath");t.operation=op
        if hasattr(a,"is_output"):l.new(a,t.inputs[0])
        else:t.inputs[0].default_value=a
        if b is not None:
            if hasattr(b,"is_output"):l.new(b,t.inputs[1])
            else:t.inputs[1].default_value=b
        return t.outputs[0]
    def dot(v,axis):
        t=n.new("ShaderNodeVectorMath");t.operation="DOT_PRODUCT"
        l.new(v,t.inputs[0]);t.inputs[1].default_value=(*axis,0.)
        return t.outputs["Value"]
    def scale_vec(v,scale):
        t=n.new("ShaderNodeVectorMath");t.operation="MULTIPLY"
        l.new(v,t.inputs[0]);t.inputs[1].default_value=scale;return t.outputs[0]
    def ramp(value,low,high,a=.15,b=.85):
        t=n.new("ShaderNodeValToRGB");t.color_ramp.elements[0].position=a
        t.color_ramp.elements[0].color=(*low,1);t.color_ramp.elements[1].position=b
        t.color_ramp.elements[1].color=(*high,1);l.new(value,t.inputs[0]);return t.outputs["Color"]
    def bump(value,dist,strength,previous=None):
        t=n.new("ShaderNodeBump");t.inputs["Distance"].default_value=dist;t.inputs["Strength"].default_value=strength
        l.new(value,t.inputs["Height"])
        if previous is not None:l.new(previous,t.inputs["Normal"])
        return t.outputs["Normal"]
    broad=noise(1.1,4);grain=noise(42,3)
    if name=="bath_retaining_brick":
        # Thin facing courses, illustrative late first-century brick and
        # mortar proportions. Project horizontally along the true local
        # facade axis and vertically in metres, not generated UV scale.
        u,v=axes
        geom=n.new("ShaderNodeNewGeometry");normal=geom.outputs["Normal"]
        nu=mathnode("ABSOLUTE",dot(normal,u));nv=mathnode("ABSOLUTE",dot(normal,v))
        use_u=mathnode("GREATER_THAN",nv,nu)
        uu=mathnode("MULTIPLY",dot(pos,u),use_u)
        vv=mathnode("MULTIPLY",dot(pos,v),mathnode("SUBTRACT",1.,use_u))
        sep=n.new("ShaderNodeSeparateXYZ");l.new(pos,sep.inputs[0])
        xy=n.new("ShaderNodeCombineXYZ");l.new(mathnode("ADD",uu,vv),xy.inputs["X"]);l.new(sep.outputs["Z"],xy.inputs["Y"])
        brick=n.new("ShaderNodeTexBrick");l.new(xy.outputs[0],brick.inputs["Vector"])
        brick.inputs["Scale"].default_value=1.
        brick.inputs["Brick Width"].default_value=.30;brick.inputs["Row Height"].default_value=.051
        brick.inputs["Mortar Size"].default_value=.005
        brick.inputs["Mortar Smooth"].default_value=.003
        brick.inputs["Color1"].default_value=(.32,.165,.085,1)
        brick.inputs["Color2"].default_value=(.49,.265,.13,1)
        brick.inputs["Mortar"].default_value=(.43,.36,.25,1)
        l.new(brick.outputs["Color"],p.inputs["Base Color"])
        fine=bump(grain,.002,.28)
        l.new(bump(mathnode("SUBTRACT",1.,brick.outputs["Fac"]),.007,.40,fine),p.inputs["Normal"])
        p.inputs["Roughness"].default_value=.79
    elif name=="bath_roof_tile":
        # Low relief repeated tile-like ridges are a material study,
        # not a known precise roof covering/layout.
        col=ramp(broad,(.21,.065,.028),(.46,.21,.105))
        ridges=noise(12,2,.6,scale_vec(pos,(.5,3.8,1.7)))
        l.new(col,p.inputs["Base Color"]);l.new(bump(ridges,.013,.3,bump(grain,.002,.23)),p.inputs["Normal"])
        p.inputs["Roughness"].default_value=.70
    elif name in ("bath_garden_soil","bath_hillside_earth","bath_hillside_earth_refined"):
        # Broad organically mottled soil and muted green coverage: the
        # precise ancient hill grade and plant cover are unknown.
        low=(.08,.071,.038) if name=="bath_garden_soil" else (.17,.125,.075)
        high=(.19,.24,.07) if name=="bath_garden_soil" else (.31,.29,.13)
        if name=="bath_hillside_earth_refined":
            # Actual hachure-guided physical surface gets uneven multi-
            # scale warm mineral soil/grass patches, no featureless green.
            broad=noise(.47,4,.78)
            low=(.115,.082,.042);high=(.31,.25,.105)
        col=ramp(broad,low,high)
        l.new(col,p.inputs["Base Color"]);l.new(bump(grain,.014,.43,bump(noise(4,3),.035,.16) if name=="bath_hillside_earth_refined" else None),p.inputs["Normal"])
        p.inputs["Roughness"].default_value=.88
    elif name=="bath_tree_bark":
        fibers=noise(5.5,4,.73,scale_vec(pos,(2.6,2.6,.35)))
        l.new(ramp(fibers,(.055,.032,.016),(.22,.13,.057)),p.inputs["Base Color"])
        l.new(bump(fibers,.014,.42),p.inputs["Normal"]);p.inputs["Roughness"].default_value=.84
    elif name=="bath_tufa_analog":
        # Original regional porous volcanic-stone analog, not an identified
        # specific exposed Roman quarry outcrop.
        l.new(ramp(broad,(.21,.17,.12),(.42,.35,.25)),p.inputs["Base Color"])
        l.new(bump(grain,.012,.34),p.inputs["Normal"])
        p.inputs["Roughness"].default_value=.84
    elif name.startswith("bath_leaf_") or name=="bath_slope_leaf":
        ix=int(name[-1]) if name.startswith("bath_leaf_") else 1;f=.012*ix
        l.new(ramp(broad,(.032+f,.082+f,.018),(.11+f,.25+f,.047)),p.inputs["Base Color"])
        p.inputs["Roughness"].default_value=.61
        # Thin actual geometric blades, subtly translucent in back-light.
        sub=p.inputs.get("Subsurface Weight")
        if sub is not None:sub.default_value=.035
    else:
        # Warm pale exterior facing as a generic material; exact finished
        # Baths of Titus surface is not established by this project.
        l.new(ramp(broad,(.44,.36,.26),(.69,.59,.43)),p.inputs["Base Color"])
        l.new(bump(grain,.003,.29),p.inputs["Normal"]);p.inputs["Roughness"].default_value=.72
    mat.diffuse_color=(.4,.3,.2,1)
    return mat
