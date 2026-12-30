"""Source-constrained local pavement interpretation, no exact historic road claim.
Piranesi LIV L provides ancient paved toe. Analog Roman polygonal lava road
width and chips sidewalk are from different excavated route, not Claudianum.
"""
import math,random
import context_scene as ctx
import geometry as g
import cp31_portico as c
ROAD_D=(-6.4,-2.2); WIDTH=ROAD_D[1]-ROAD_D[0]; CENTER=sum(ROAD_D)/2
def grade(d):return .025+.042*max(0,1-abs(d-CENTER)/(WIDTH/2))
def soil(u,d):
    # Interpretive bounded rough ground, level at camera to within 4mm.
    return .025+.003*math.sin(u*.67)*math.cos(d*1.13)+.003*math.sin(u*2.4+d*.49)
def roof(b,u0,u1,d0,d1,fn,name,spacing=.60):
    nx=max(1,math.ceil((u1-u0)/spacing));ny=max(1,math.ceil((d1-d0)/spacing))
    v=[]
    for j in range(ny+1):
        d=d0+(d1-d0)*j/ny
        for i in range(nx+1):
            u=u0+(u1-u0)*i/nx;v.append(c.xyz(u,d,fn(u,d)))
    f=[]
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;f.extend(((a,a+1,a+nx+2),(a,a+nx+2,a+nx+1)))
    b.mesh['claud31_'+name].indexed(v,f)
def paver(b,poly,center,rng):
    u0,d0=center;n=len(poly)
    if n<3:return
    # Shrink measured-shape-independent cells a few mm, actual bevel,
    # individual physical convex caps; no repeated rectangular grid.
    mean=(sum(x for x,y in poly)/n,sum(y for x,y in poly)/n)
    inset=lambda p,k:(mean[0]+(p[0]-mean[0])*k,mean[1]+(p[1]-mean[1])*k)
    ring0=[inset(p,.975) for p in poly];ring1=[inset(p,.93) for p in poly]
    h=rng.uniform(-.003,.003)
    low=[c.xyz(u,d,-.070) for u,d in ring0]
    mid=[c.xyz(u,d,grade(d)-.012+h) for u,d in ring0]
    top=[c.xyz(u,d,grade(d)+h) for u,d in ring1]
    verts=low+mid+top;faces=[tuple(reversed(range(n))),tuple(range(2*n,3*n))]
    for r in (0,n):
        faces.extend((r+i,r+(i+1)%n,r+(i+1)%n+n,r+i+n) for i in range(n))
    b.mesh['claud31_floor_lava_'+str(rng.randrange(4))].indexed(verts,faces)
def build(b,u0,u1):
    rng=random.Random(38104)
    lo,hi=ROAD_D
    # Existing local foundation remains below the new surfaces. A continuous
    # compacted substrate fills joints, so no open fissures or floating stones.
    for d0,d1 in [(lo,CENTER),(CENTER,hi)]:roof(b,u0,u1,d0,d1,lambda u,d:grade(d)-.018,'floor_lava_bedding',.45)
    n=math.ceil((u1-u0)/.53);m=math.ceil(WIDTH/.51)
    sx=(u1-u0)/n;sy=WIDTH/m
    points={(i,j):(u0+(i+.5)*sx+rng.uniform(-.17,.17)*sx,lo+(j+.5)*sy+rng.uniform(-.18,.18)*sy) for i in range(n) for j in range(m)}
    count=0;areas=[]
    for (i,j),p in points.items():
        poly=[(u0,lo),(u1,lo),(u1,hi),(u0,hi)]
        for ii in range(max(0,i-2),min(n,i+3)):
            for jj in range(max(0,j-2),min(m,j+3)):
                q=points[(ii,jj)]
                if q==p:continue
                dx=q[0]-p[0];dy=q[1]-p[1];h=(q[0]**2+q[1]**2-p[0]**2-p[1]**2)/2
                poly=ctx.clip(poly,(dx,dy),h)
        if len(poly)<3:continue
        area=abs(sum(x*y2-x2*y for (x,y),(x2,y2) in zip(poly,poly[1:]+poly[:1])))/2
        assert .10<area<.55,(area,i,j)
        areas.append(area);paver(b,poly,p,rng);count+=1
    assert abs(sum(areas)-(u1-u0)*WIDTH)<.01
    # Source analogous edge-set curb and chips sidewalk. No exact local layout.
    for i in range(math.ceil((u1-u0)/.72)):
        x=u0+i*.72;y=min(u1,x+.716)
        for d in (lo,hi):
            b.box(x,y,.015,.097,d-.095,d+.095,'floor_curb')
    # Narrow dressed threshold apron next to original entry steps;
    # variable physical courses and joints, not a huge pale grid.
    for j in range(3):
        d=-2.10+j*.70
        for i in range(math.ceil((u1-u0)/1.12)):
            x=u0+i*1.12-(.32 if j==1 else 0.)
            a=max(u0,x+.006);q=min(u1,x+1.114)
            if q-a>.05:b.box(a,q,0,.025+rng.uniform(-.004,.004),d+.006,d+.694,'floor')
    # Outer footway compact aggregate and uncertain surrounding ground;
    # separate color/material and gently rough surfaces with no fabricated
    # exact archaeological grade. At views near d=-16.1 keep local support.
    roof(b,u0,u1,-7.9,lo-.095,lambda u,d:.035+.003*math.sin(u*1.3+d),'floor_chips',.35)
    roof(b,u0,u1,-18,-7.9,soil,'floor_earth',.4)
    # Sparse aggregate chips concentrated along footway, not on camera path.
    for i in range(1600):
        u=rng.uniform(u0+.03,u1-.03);d=rng.uniform(-7.87,lo-.14);z=.035+.003*math.sin(u*1.3+d)
        r=rng.uniform(.012,.035);h=rng.uniform(.004,.016)
        poly=[(u+r*math.cos(j*math.tau/5),d+r*math.sin(j*math.tau/5)) for j in range(5)]
        v=[c.xyz(x,y,z-.008) for x,y in poly]+[c.xyz(u,d,z+h)]
        f=[tuple(reversed(range(5)))]+[(j,(j+1)%5,5) for j in range(5)]
        b.mesh['claud31_floor_chip_stone'].indexed(v,f)
    return dict(pavers=count,paver_area_m2=[min(areas),max(areas)],covered_lane_m2=sum(areas),width_analogue_m=WIDTH,curb_analogue_m=.19,source_historical_exact=False)
def material(name,cp8,gb):
    import cp11_gatti_materials as gm
    if name.startswith('claud31_floor_lava_') and name[-1].isdigit():key='gatti_road_'+name[-1]
    elif name in ('claud31_floor_lava_bedding','claud31_floor_earth','claud31_floor_chips'):key='gatti_shoulder'
    elif name in ('claud31_floor_curb','claud31_floor_chip_stone'):key='gatti_stone_base'
    else:raise ValueError(name)
    return gm.make(key,cp8,gb,(c.V,(-c.U[0],-c.U[1])))
def gates():
    # Fixed first-hit bands, separate physical curb/transition supports.
    for u in (1.25,7.25,13.5,19.25,27.5,33.0):
        for d,prefix,lo,hi in [(-16.1,'claud31_floor_earth',.016,.034),(-7.35,'claud31_floor_',.023,.061),(-5.10,'claud31_floor_lava_',.010,.080),(-3.10,'claud31_floor_lava_',.010,.080),(-1.35,'claud31_floor',0.,.032),(-6.4,'claud31_floor_curb',.09,.10)]:
            yield (u,d,prefix,lo,hi)
