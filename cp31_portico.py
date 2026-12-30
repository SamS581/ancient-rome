"""Bounded source-relative Claudianum west front, not a connected reconstruction."""
from collections import defaultdict
import math, random
from geometry import Batch
C=(139.174300939,-100.5278284); U=(-.76262865,-.64683656); V=(.64683656,-.76262865)
P=3.552*188/144; SP=3.552; H=7.104; D=6.45; N=5
FULL_N=8
FULL_DEPTH=(6.45,6.45,6.39,6.61,6.31,6.24,6.20,6.20)
FULL_DOOR=tuple(w*3.552/144 for w in (88,101,93,87,92,93,95,78))
FULL_WINDOW=tuple(w*3.552/144 for w in (62,58,63,60,61,60,60,58))
def xyz(u,d,z):return (C[0]+(200-d)*U[0]+(116+u)*V[0],C[1]+(200-d)*U[1]+(116+u)*V[1],11.57+z)
def cameras():
    return [dict(name=n,position=xyz(u,-7.6,1.65),look_at=xyz(u+2.1,0,3.65),fov=82) for n,u in [('claud31-eye',8.0),('claud31-translated',10.0)]]
def frontage_cameras():
    return [dict(name=n,position=xyz(u,-16.1,1.65),look_at=xyz(17.0,0,5.15),fov=95) for n,u in [('claud37-wide',13.5),('claud37-wide-translated',15.5)]]
class Builder:
    def __init__(self):self.mesh=defaultdict(Batch);self.rng=random.Random(316)
    def ext(self,p,d0,d1,m):
        k=len(p); v=[xyz(u,d,z) for d in (d0,d1) for u,z in p]
        self.mesh['claud31_'+m].indexed(v,[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)])
    def box(self,a,b,c,e,d,f,m):
        if b>a and e>c and f>d:self.ext([(a,c),(b,c),(b,e),(a,e)],d,f,m)
    def opening(self,u,w,z,spring,r,top,l,rgt,d0,d1,m):
        # Segmented solid wall around an actual circular/elliptical head.
        a=u-w/2;b=u+w/2
        self.box(l,a,z,top,d0,d1,m);self.box(b,rgt,z,top,d0,d1,m)
        for i in range(32):
            x=a+w*i/32;y=a+w*(i+1)/32
            h=lambda t:spring+r*math.sqrt(max(0,1-((t-u)/(w/2))**2))
            self.ext([(x,h(x)),(y,h(y)),(y,top),(x,top)],d0,d1,m)
    def arch(self,u,r,z,th,d0,d1,m):
        for i in range(17):
            a=math.pi*i/17+.0015;b=math.pi*(i+1)/17-.0015
            p=[(u+rr*math.cos(t),z+rr*math.sin(t)) for rr,t in ((r,a),(r+th,a),(r+th,b),(r,b))]
            self.ext(p,d0,d1,m)
    def boss(self,u0,u1,z0,z1,d,m):
        # Sculpted rounded ashlar face (inferred depth, source's rough bosses).
        w=u1-u0;h=z1-z0
        rings=[]
        for inset,dep in ((0,d),(.025,d-.04),(.11,d-.16),(.22,d-.195)):
            ix=min(inset,w*.23);iz=min(inset,h*.27)
            rings.append([(u0+ix,z0+iz),(u1-ix,z0+iz),(u1-ix,z1-iz),(u0+ix,z1-iz)])
        v=[xyz(u,dep,z) for ring,dep in zip(rings,(d,d-.04,d-.16,d-.195)) for u,z in ring]
        faces=[(3,2,1,0),(12,13,14,15)]+[(4*j+i,4*j+(i+1)%4,4*(j+1)+(i+1)%4,4*(j+1)+i) for j in range(3) for i in range(4)]
        self.mesh['claud31_'+m].indexed(v,faces)
def rough_boss(b,x0,x1,z0,z1,d):
    # Rough faces between dressed narrow margins. 16 vertices per cross section,
    # irregular convex-ish profile. Not replicated current damage/clamp holes.
    w=x1-x0;h=z1-z0;cx=(x0+x1)/2;cz=(z0+z1)/2
    outline=[(-.5,-.5),(0,-.5),(.5,-.5),(.5,0),(.5,.5),(0,.5),(-.5,.5),(-.5,0)]
    verts=[]; rng=b.rng
    for ring,scale,depth in [(0,1,d),(1,.92,d-.035),(2,.64,d-.145),(3,.37,d-.21)]:
        for a,c in outline:
            jitter=0 if ring==0 else rng.uniform(-.021,.021)
            verts.append(xyz(cx+a*w*scale+jitter,depth+(rng.uniform(-.026,.026) if ring>1 else 0),cz+c*h*scale+jitter*.5))
    verts.append(xyz(cx+rng.uniform(-.08,.08),d-.225,cz+rng.uniform(-.04,.04)))
    f=[tuple(reversed(range(8)))]+[(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(3) for i in range(8)]+[(24+i,24+(i+1)%8,32) for i in range(8)]
    b.mesh['claud31_rough_'+str(rng.randrange(7))].indexed(verts,f)
def flat_lintel(b,u,z0,z1):
    # Piranesi LIII straight lower lintel with radiating voussoir seams.
    w=SP; n=9
    for i in range(n):
        a=-w/2+w*i/n; q=-w/2+w*(i+1)/n
        slope=.10*(i-(n-1)/2)/((n-1)/2)
        b.ext([(u+a+.004,z0+.012),(u+q-.004,z0+.012),(u+q+slope-.004,z1-.012),(u+a+slope+.004,z1-.012)],-.09,.03,'rough_'+str(i%7))
def rough_arch(b,u,r,z,th):
    for i in range(13):
        a=math.pi*i/13+.004;b0=math.pi*(i+1)/13-.004
        p=[(u+rr*math.cos(t),z+rr*math.sin(t)) for rr,t in ((r,a),(r+th,a),(r+th,b0),(r,b0))]
        b.ext(p,-(.16 if i!=6 else .20),.025,'smooth' if i==6 else 'rough_'+str(i%7))
def brick_arch(b,u,w,z,r,t):
    # Wedge bricks follow the documented radial brick opening. Elliptical
    # segment head as CP31, approximate thickness; no exact mortar joint claim.
    n=max(17,int(math.pi*w/.115))
    for i in range(n):
        a=math.pi*i/n+.006; q=math.pi*(i+1)/n-.006
        profile=[(u+(w/2+j*t)*math.cos(v),z+(r+j*t)*math.sin(v)) for j,v in ((0,a),(1,a),(1,q),(0,q))]
        b.ext(profile,.276,.318,'brick_relief_'+str(i%5))
def brick_skin(b,u,z0,z1,op):
    # Thin individually offset face bricks with staggered course seams;
    # conservative exclusion of openings including radial arch surrounds.
    bw=.29; bh=.052; gap=.004; rng=b.rng
    def cutwidth(z,w,base,spring,r):
        if z<base-.001:return 0.
        zw=z-spring
        if zw<=0:return w/2+.27 if z>=base-.001 else 0.
        if zw>=r+.27:return 0.
        return (w/2+.27)*math.sqrt(max(0,1-(zw/(r+.27))**2))
    row=0; z=z0
    while z+bh<z1:
        cut=max([1e-9]+[max(cutwidth(v,*q) for v in (z,z+bh,(z+z+bh)/2)) for q in op])
        # Distinct openings overlap only vertically inside a given course.
        l=u-SP/2; r=u+SP/2
        intervals=[(l,u-cut),(u+cut,r)] if cut>1e-8 else [(l,r)]
        for a,c in intervals:
            x=l-(row%2)*bw/2
            while x<c:
                aa=max(a,x+gap/2);cc=min(c,x+bw-gap/2)
                if cc-aa>.035:
                    b.box(aa,cc,z+gap/2,z+bh-gap/2,.284+rng.uniform(-.006,.006),.321,'brick_relief_'+str(rng.randrange(5)))
                x+=bw
        z+=bh;row+=1
# Section-relative vault reconstruction, only forward 5 bays.
ROOM_SPRING=H-.32-SP/2
ROOM_FACE_DEPTH=1.10
ROOM_VAULT_THICK=.26
UPPER_PASS_D=(1.45,2.55)
def side_ext(b,profile,u0,u1,m):
    k=len(profile);v=[xyz(u,d,z) for u in (u0,u1) for d,z in profile]
    b.mesh['claud31_'+m].indexed(v,[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)])
def room_geometry(b,n=N,frontage=False):
    for tier in range(2):
        z=tier*H
        # Backward wall is actual brick-faced masonry in section, adjacent
        # unknown cut-through mountain remains excluded. Preserve closed rear.
        if not frontage:b.box(-P/2,(N-.5)*P,z+.48,z+H-.25,D-.14,D,'room_wall')
        for k in range(n):
            u=k*P
            # The visible chamber roof is a closed thick barrel vault rather
            # than CP32's thin flat beam passing through entire room.
            dep=FULL_DEPTH[k] if frontage else D
            b.arch(u,SP/2,z+ROOM_SPRING,ROOM_VAULT_THICK,ROOM_FACE_DEPTH,dep-.14,'room_vault')
            if frontage:b.box(u-P/2,u+P/2,z+.48,z+H-.25,dep-.14,dep,'room_wall')
        for k in range(1,n):
            u=(k-.5)*P; a=u-(P-SP)/2; c=u+(P-SP)/2
            dep=max(FULL_DEPTH[k-1],FULL_DEPTH[k]) if frontage else D
            # Supported loadbearing separation below actual crown.
            if tier==0 or (frontage and k%2==0):
                b.box(a,c,z+.48,z+H-.25,ROOM_FACE_DEPTH,dep-.14,'room_wall')
            else:
                d0,d1=UPPER_PASS_D;dc=(d0+d1)/2;rh=(d1-d0)/2
                spring=z+1.80
                b.box(a,c,z+.48,z+H-.25,ROOM_FACE_DEPTH,d0,'room_wall')
                b.box(a,c,z+.48,z+H-.25,d1,dep-.14,'room_wall')
                for i in range(24):
                    d=d0+(d1-d0)*i/24; e=d0+(d1-d0)*(i+1)/24
                    zf=lambda x:spring+rh*math.sqrt(max(0.,1-((x-dc)/rh)**2))
                    side_ext(b,[(d,zf(d)),(e,zf(e)),(e,z+H-.25),(d,z+H-.25)],a,c,'room_wall')
        # Outer support walls already exist; brick facing along inside cheeks.
        for u,sgn in [(-P/2,1),((n-.5)*P,-1)]:
            # Retain inferred side room narrower at outer ends; thin masonry behind outer piers only.
            x=u+sgn*(P-SP)/2
            dep=(FULL_DEPTH[0] if sgn==1 else FULL_DEPTH[-1]) if frontage else D
            b.box(min(u,x),max(u,x),z+.48,z+H-.25,ROOM_FACE_DEPTH,dep-.14,'room_wall')
def room_gates(n=N,frontage=False):
    checks=[]
    for t in range(2):
        z=t*H
        for k in range(n):
            u=k*P;dep=FULL_DEPTH[k] if frontage else D
            checks.append((f'back_{t}_{k}',xyz(u,2.8,z+1.35),xyz(u,dep+.3,z+1.35),'claud31_room_wall',dep-.14))
            checks.append((f'vault_{t}_{k}',xyz(u,3.0,z+3.0),xyz(u,3.0,z+H-.04),'claud31_room_vault',z+ROOM_SPRING+SP/2))
        for k in range(1,n):
            u=(k-.5)*P
            checks.append((f'partition_{t}_{k}',xyz(u-1.05,4.4,z+1.40),xyz(u+1.05,4.4,z+1.40),'claud31_room_wall',u-(P-SP)/2))
            if t and (not frontage or k%2==1):
                checks.append((f'upper_pass_{k}',xyz(u-1.05,2.0,z+1.4),xyz(u+1.05,2.0,z+1.4),None,None))
            elif t and frontage:
                checks.append((f'partition_upper_front_{k}',xyz(u-1.05,2.0,z+1.4),xyz(u+1.05,2.0,z+1.4),'claud31_room_wall',u-(P-SP)/2))
    return checks
def vault_material(name):
    import bpy
    mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0])
    co=n.new('ShaderNodeTexCoord')
    def dot(v):
        q=n.new('ShaderNodeVectorMath');q.operation='DOT_PRODUCT';q.inputs[1].default_value=(*v,0.);l.new(co.outputs['Object'],q.inputs[0]);return q.outputs['Value']
    vec=n.new('ShaderNodeCombineXYZ');l.new(dot(V),vec.inputs['X']);l.new(dot((-U[0],-U[1])),vec.inputs['Y'])
    q=n.new('ShaderNodeTexBrick');q.inputs['Scale'].default_value=1.;q.inputs['Brick Width'].default_value=.29;q.inputs['Row Height'].default_value=.052;q.inputs['Mortar Size'].default_value=.004;q.inputs['Mortar Smooth'].default_value=.003
    q.inputs['Color1'].default_value=(.26,.13,.067,1);q.inputs['Color2'].default_value=(.40,.21,.10,1);q.inputs['Mortar'].default_value=(.37,.29,.20,1)
    l.new(vec.outputs[0],q.inputs['Vector']);l.new(q.outputs['Color'],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.004;bump.inputs['Strength'].default_value=.48;bump.invert=True;l.new(q.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=.83
    return mat
def build(detail,refined=False,rooms=False,frontage=False,forecourt=False):
    assert not refined or detail
    assert not rooms or refined
    assert not frontage or rooms
    assert not forecourt or frontage
    n=FULL_N if frontage else N
    b=Builder(); x0=-P/2;x1=(n-.5)*P
    b.box(x0-8,x1+8,-12,-.10,-18,D+3,'earth')
    b.box(x0-8,x1+8,-.1,0,-18,D+3,'floor')
    # Individually dimensioned stone surface, ancient paving evidenced but pattern inferred.
    if forecourt:
        import cp38_forecourt as f38
        forecourt_audit=f38.build(b,x0-8,x1+8)
    elif not frontage:
        for i in range(34):
            for j in range(18):
                u=x0-8+i*(x1-x0+16)/34;d=-18+j
                b.box(u+.009,u+(x1-x0+16)/34-.009,0,.025,d+.009,d+.991,'floor')
    else:
        oldwidth=(N*P+16)/34
        count=math.ceil((x1-x0+16)/oldwidth)
        for i in range(count):
            for j in range(18):
                u=x0-8+i*oldwidth;d=-18+j
                b.box(u+.009,min(u+oldwidth,x1+8)-.009,0,.025,d+.009,d+.991,'floor')
    if not frontage:b.box(x0,x1,.0,H*2,D,D+2,'stone')
    else:
        for k in range(n):b.box(k*P-P/2,k*P+P/2,0,H*2,FULL_DEPTH[k],FULL_DEPTH[k]+2,'stone')
    b.box(x0-.45,x0,.025,H*2,0,D,'stone');b.box(x1,x1+.45,.025,H*2,0,D,'stone')
    for k in range(n):
        u=k*P;l=u-P/2;r=u+P/2
        dw=FULL_DOOR[k] if frontage else 2.59;ww=FULL_WINDOW[k] if frontage else 1.60;dep=FULL_DEPTH[k] if frontage else D
        for tier in range(2):
            z=tier*H
            b.box(l,r,z-.08,z+.48,.0,dep,'floor')
            # Shared room load wall and opening geometry; no complete ancient plan claimed.
            if refined and tier==0:
                # LIII lower order: large flat architrave above brick infill,
                # not semicircular white arch. Fixed source-scale lower order.
                b.box(l,u-SP/2,z+.48,z+6.37,0,1.1,'stone')
                b.box(u+SP/2,r,z+.48,z+6.37,0,1.1,'stone')
                b.box(l,r,z+6.37,z+H-.26,0,1.10 if rooms else D,'stone')
                flat_lintel(b,u,z+6.37,z+H-.26)
                b.box(l,r,z+H-.26,z+H,-.19,1.10 if rooms else D,'smooth')
            else:
                b.opening(u,SP,z+.48,z+4.70,SP/2,z+H-.45,l,r,0,1.1,'stone')
                if refined:
                    rough_arch(b,u,SP/2,z+4.70,.42)
                else:b.arch(u,SP/2,z+4.70,.24,-.10,.03,'stone')
                b.box(l,r,z+H-.45,z+H,-.16,1.10 if rooms else D,'stone')
            if refined:
                for zz,w in ((z+H-.27,.24),(z+H-.16,.33),(z+H-.07,.27)):
                    b.box(l,r,zz,zz+.075,-w,-.02,'smooth')
            if detail:
                # Lower/upper surviving brick fenestration interpreted as five repeated bays.
                if tier==0:
                    b.opening(u,dw,z+.48,z+1.90,.58,z+2.60,u-SP/2,u+SP/2,.32,.82,'brick')
                    b.box(u-SP/2,u+SP/2,z+2.60,z+3.18,.32,.82,'brick')
                    b.opening(u,ww,z+3.18,z+4.87,.80,z+6.20,u-SP/2,u+SP/2,.32,.82,'brick')
                    if not frontage:b.arch(u,.80,z+4.87,.16,.19,.34,'brick')
                    b.box(u-SP/2,u+SP/2,z+6.20,z+6.65,.32,.82,'brick')
                    if refined:
                        brick_skin(b,u,z+.48,z+6.37,[(dw,z+.48,z+1.90,.58),(ww,z+3.18,z+4.87,.80)])
                        brick_arch(b,u,dw,z+1.90,.58,.26)
                        brick_arch(b,u,ww,z+4.87,.80,.24)
                else:
                    b.opening(u,1.62,z+.48,z+2.16,.32,z+2.76,u-SP/2,u+SP/2,.32,.82,'brick')
                    b.box(u-SP/2,u+SP/2,z+2.76,z+3.40,.32,.82,'brick')
                    b.opening(u,.82,z+3.40,z+4.57,.41,z+6.50,u-SP/2,u+SP/2,.32,.82,'brick')
                    if refined:
                        brick_skin(b,u,z+.48,z+6.50,[(1.62,z+.48,z+2.16,.32),(.82,z+3.40,z+4.57,.41)])
                        brick_arch(b,u,1.62,z+2.16,.32,.18)
                        brick_arch(b,u,.82,z+4.57,.41,.13)
        if detail:
            for st in range(3):b.box(u-1.42,u+1.42,.025,.025+.15*(st+1),-.9+.30*st,-.6+.30*st,'stone')
    for k in range(n+1):
        u=(k-.5)*P
        if detail:
            for tier in range(2):
                z=tier*H
                for j in range(10):
                    zz=z+.40+j*.55
                    if refined: rough_boss(b,u-.51,u+.51,zz+.008,zz+.542,-.04)
                    else:b.boss(u-.51,u+.51,zz+.008,zz+.542,-.04,'stone')
                b.box(u-.30,u+.30,z+.48,z+5.75,-.16,-.09,'smooth')
                for dz,w,depth in [(0,.66,.22),(.18,.78,.30),(.33,.92,.36),(.49,.92,.39)]:
                    b.box(u-w/2,u+w/2,z+5.92+dz,z+6.04+dz,-depth,-.05,'smooth')
            b.box(u-.56,u+.56,0,.35,-.34,0,'smooth')
    if rooms: room_geometry(b,n,frontage)
    return b.mesh,dict(detail=detail,refined=refined,rooms=rooms,frontage=frontage,forecourt=forecourt,forecourt_audit=forecourt_audit if forecourt else None,span=SP,pitch=P,lower_order=H,depth=D,bays=n,source='Piranesi IV LIII/LIV/LV + Ippolito 2009; all location/upper height/pigment/repeated infill inferred',meshes={k:v.stats() for k,v in b.mesh.items()})
def material(name,cp8,gb):
    import cp11_gatti_materials as gm
    if name.startswith('claud31_floor_'):
        import cp38_forecourt as f38
        return f38.material(name,cp8,gb)
    if name.startswith('claud31_rough_'):
        import cp8_material as cm
        return cm.make('paving_'+name[-1],cp8)
    if name.startswith('claud31_brick_relief_'):
        mat=gm.make('gatti_brick',cp8,gb,(V,(-U[0],-U[1])))
        # Brick geometry supplies the courses; avoid painting another offset pattern.
        import bpy
        node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for socket in ('Base Color','Normal'):
            for ln in list(node.inputs[socket].links):mat.node_tree.links.remove(ln)
        i=int(name[-1]);t=1+(.045*(i-2))
        node.inputs['Base Color'].default_value=(.36*t,.17*t,.092*t,1)
        return mat
    if name=='claud31_room_vault':return vault_material(name)
    key={'room_wall':'gatti_brick','stone':'gatti_travertine','smooth':'gatti_travertine','brick':'gatti_brick','floor':'gatti_footpath_stone','earth':'gatti_shoulder'}[name[8:]]
    return gm.make(key,cp8,gb,(V,(-U[0],-U[1])))
def gate_plan(detail,n=N):
    return [(f'door_{k}',xyz(k*P,-1,1.35),xyz(k*P,1.15,1.35),'clear') for k in range(n)]+[(f'window_{k}',xyz(k*P,-1,4.0),xyz(k*P,1.15,4.0),'clear') for k in range(n)]+[(f'pier_{k}',xyz((k-.5)*P,-1,2.8),xyz((k-.5)*P,1.15,2.8),'hit') for k in range(1,n)]+[(f'ground_{k}',xyz(k*P,-5,1.65),xyz(k*P,-5,-.15),'hit') for k in range(n)]
