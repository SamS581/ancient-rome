"""Source-qualified attic mast supports; no inferred awning deployment.
Coordinates follow the existing oval, with three sockets per bay.
All dimensions not specifically documented are marked interpretive.
"""
import math,json
import geometry as g

N=240
SPACING=g.PITCH/3
D=.32
POLE=.40
HOLE_T=.44
HOLE_D=.42
CORBEL_W=.5606
CORBEL_PROJ=.635
CORBEL_Z=g.HEIGHT-5.08
SEAT=CORBEL_Z-.05
TOTAL_MAST=7.50
CROWN_Z=g.HEIGHT-1.03
TOP=SEAT+TOTAL_MAST
CROWN_COURSES=((CROWN_Z,CROWN_Z+.25,.62),(CROWN_Z+.25,CROWN_Z+.35,.65),(CROWN_Z+.35,CROWN_Z+.68,.68),(CROWN_Z+.68,g.HEIGHT,.70))

# Circumferential position follows regular 3 per existing nominal bay;
# the exact ancient placement is not independently surveyed.
def centers():return [i*SPACING for i in range(N)]
def rect(model,s,x0,x1,d0,d1,z0,z1,mat):
    model.annulus(s+x0,s+x1,d0,d1,z0,z1,mat)

def corbel(model,s,mat):
    # Continuous carved bracket back embeds 0.12m in original attic wall.
    # Lower underside is a smooth/chamfered interpretive profile after
    # the Serlio B illustration, not a precise trace of a damaged stone.
    profile=[(-.12,CORBEL_Z-.72),(.10,CORBEL_Z-.72),(.17,CORBEL_Z-.60),(.22,CORBEL_Z-.48),(.38,CORBEL_Z-.34),(.57,CORBEL_Z-.20),(.635,CORBEL_Z-.10),(.635,SEAT),(-.12,SEAT)]
    w=CORBEL_W/2
    a=[g.map_oval(s-w,d,z) for d,z in profile];b=[g.map_oval(s+w,d,z) for d,z in profile]
    k=len(a);fs=[tuple(reversed(range(k))),tuple(range(k,2*k))]
    for i in range(k):j=(i+1)%k;fs.append((i,j,k+j,k+i))
    # s tangent, outward d and z is a left-handed basis: reverse
    # the lower swept profile for outward-facing stone surfaces.
    model.mesh[mat].indexed(a+b,[tuple(reversed(f)) for f in fs])
    # Physical shallow 5cm socket rim, open center. No fake carved decal.
    a0=D-HOLE_D/2;a1=D+HOLE_D/2;t=HOLE_T/2
    for x0,x1,d0,d1 in [(-w,-t,-.12,CORBEL_PROJ),(t,w,-.12,CORBEL_PROJ),(-t,t,-.12,a0),(-t,t,a1,CORBEL_PROJ)]:
        rect(model,s,x0,x1,d0,d1,SEAT,CORBEL_Z,mat)

def crown(model,materials):
    # Retain closed inner wall and two actual stone rails around each void.
    # Profile outer extents (.62-.70m) are inferred to accommodate the measured
    # channel size, not an independent measured antique cornice profile.
    t=HOLE_T/2;a0=D-HOLE_D/2;a1=D+HOLE_D/2
    for z0,z1,outer in CROWN_COURSES:
        mat=materials[0 if z1<=CROWN_Z+.35+1e-8 else 1]
        for s in centers():
            # No face crossing the rectangular passage volume.
            rect(model,s,-t,t,-g.THICK,a0,z0,z1,mat)
            rect(model,s,-t,t,a1,outer,z0,z1,mat)
            rect(model,s,t,SPACING-t,-g.THICK,outer,z0,z1,mat)

def mast(model,s,mat):
    # Explicit square 0.40m shaft through the slot, taper begins above roof.
    # Cap and lower face are actual geometry; no rope, cloth or engineering claim.
    pts=[];h=POLE/2
    for z,r in ((SEAT,h),(g.HEIGHT+.08,h),(TOP,.145)):
        pts.extend(g.map_oval(s+x,D+y,z) for x,y in ((-r,-r),(-r,r),(r,r),(r,-r)))
    fs=[(3,2,1,0),(8,9,10,11)]
    for a in (0,4):
        for i in range(4):j=(i+1)%4;fs.append((a+i,a+j,a+4+j,a+4+i))
    model.mesh[mat].indexed(pts,fs)

def add_corbel(model,s,mat):corbel(model,s,'cp53_corbel_'+mat)
def add_crown_and_masts(model,materials):
    crown(model,['cp53_crown_'+x for x in materials])
    for i,s in enumerate(centers()):mast(model,s,f'cp53_mast_{i%3}')
    model.audit['cp53_source_socket_count']=N
    model.audit['cp53_illustrative_masts']=N
    assert len(centers())==N and 0<POLE<HOLE_D<HOLE_T<CORBEL_W<SPACING
    assert D-HOLE_D/2>0 and D+HOLE_D/2<CORBEL_PROJ
    assert 0<TOP-g.HEIGHT<3

def material(name,old_stone):
    if name.startswith('cp53_corbel_'):return old_stone(name.removeprefix('cp53_corbel_'))
    if name.startswith('cp53_crown_'):return old_stone(name.removeprefix('cp53_crown_'))
    import bpy
    mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface'])
    # Original procedural longitudinal timber grain, no species assumption.
    co=n.new('ShaderNodeTexCoord');sc=n.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(32.,32.,.65);l.new(co.outputs['Object'],sc.inputs[0])
    no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.6;no.inputs['Detail'].default_value=2.8;l.new(sc.outputs[0],no.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB');k=(.89,1.,1.10)[int(name[-1])]
    r.color_ramp.elements[0].color=(.105*k,.052*k,.024*k,1)
    r.color_ramp.elements[1].color=(.29*k,.167*k,.084*k,1)
    l.new(no.outputs['Fac'],r.inputs[0]);l.new(r.outputs['Color'],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.78
    b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.20;b.inputs['Distance'].default_value=.0015;l.new(no.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
    return mat

def actual_gates(ray):
    checks=[]
    # Source-derived void and new wooden geometry remain independently tested.
    # The 0.21m tangent probe lies in the 0.02m slot gap outside the mast.
    # First hit must be at the lower socket bed: no opaque cornice cap, no
    # floating/blocked pocket. Additional outside-to-center rays verify the
    # vertical shaft and intact stone between the channels.
    for i,s in enumerate(centers()):
        h=.21
        a=g.map_oval(s+h,D,TOP+.25);b=g.map_oval(s+h,D,SEAT-.15)
        hit,loc,_,_,ob,_=ray(a,b);ok=bool(hit and ob.name.startswith('cp53_corbel_') and abs(loc.z-SEAT)<.012)
        checks.append(dict(id=i,kind='true_channel_to_seat',hit=ob.name if hit else None,z=loc.z if hit else None,pass_=ok))
        a=g.map_oval(s,D,TOP+.3);b=g.map_oval(s,D,TOP-.25)
        hit,loc,_,_,ob,_=ray(a,b);ok=bool(hit and ob.name.startswith('cp53_mast_') and abs(loc.z-TOP)<.012)
        checks.append(dict(id=i,kind='mast_top',hit=ob.name if hit else None,z=loc.z if hit else None,pass_=ok))
        a=g.map_oval(s+SPACING/2,D,TOP+.25);b=g.map_oval(s+SPACING/2,D,g.HEIGHT-.25)
        hit,loc,_,_,ob,_=ray(a,b);ok=bool(hit and ob.name.startswith('cp53_crown_') and abs(loc.z-g.HEIGHT)<.012)
        checks.append(dict(id=i,kind='stone_between_channels',hit=ob.name if hit else None,z=loc.z if hit else None,pass_=ok))
        # Negative-Z row source support is physically attached against the wall.
        a=g.map_oval(s,.80,CORBEL_Z-.15);b=g.map_oval(s,-.16,CORBEL_Z-.15)
        hit,loc,_,_,ob,_=ray(a,b);ok=bool(hit and ob.name.startswith('cp53_corbel_'))
        checks.append(dict(id=i,kind='physical_bracket_front',hit=ob.name if hit else None,z=loc.z if hit else None,pass_=ok))
    return checks


def camera_and_original_attic(ray,q):
    p=q['position'];checks=[]
    for x,y in ((0.,0.),(-.20,0.),(.20,0.),(0.,-.20),(0.,.20)):
        hit,loc,_,_,ob,_=ray((p[0]+x,p[1]+y,p[2]),(p[0]+x,p[1]+y,-1.))
        gap=p[2]-loc.z if hit else None
        checks.append(dict(kind='standing_ground',local=[x,y],hit=ob.name if hit else None,eye_clearance_m=gap,pass_=bool(hit and 1.60<=gap<=1.76)))
    for x,y in ((-.25,0.),(.25,0.),(0.,-.25),(0.,.25)):
        for z in (p[2]-.45,p[2]):
            hit,*_=ray((p[0],p[1],z),(p[0]+x,p[1]+y,z))
            checks.append(dict(kind='standing_body',local=[x,y,z],pass_=not hit))
    # The original alternating openings/bronze roundels stay below the new
    # mast bases. Test exact source-relative opening versus blocked bay.
    for i in range(g.BAYS):
        s=i*g.PITCH;z=g.ATTIC_Z+4.17
        hit,loc,_,_,ob,_=ray(g.map_oval(s,1.4,z),g.map_oval(s,-3.4,z))
        ok=bool(not hit) if i%2==0 else bool(hit and ob.name=='bronze')
        checks.append(dict(kind='original_attic_open_or_bronze',bay=i,expected='open' if i%2==0 else 'bronze',hit=ob.name if hit else None,pass_=ok))
    return checks
