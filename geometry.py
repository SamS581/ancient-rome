"""Deterministic, metrically explicit Colosseum exterior pilot — model-space metres.

No external assets. Core is usable outside Blender, with source-constrained
geometry separate from inferred detail. Axis-aligned local frame, not georeferenced.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from bisect import bisect_right
from collections import defaultdict
import json, math, random

TAU=math.tau
PI=math.pi
A,B=94.5,78.0
BAYS=80
HEIGHT=48.5
PAVING_WIDTH=17.5
LEVELS=(
    {"name":"Tuscan","z":0.0,"opening":7.05,"cornice":2.35,"plinth":2.35},
    {"name":"Ionic","z":12.33,"opening":6.45,"cornice":2.10,"plinth":1.95},
    {"name":"Corinthian","z":23.41,"opening":6.40,"cornice":2.10,"plinth":1.95},
)
# Course heights, cornice outlines and upper attic partition are interpretive.
HAUNCH=0.58
ATTIC_Z=LEVELS[-1]["z"]+LEVELS[-1]["opening"]+HAUNCH+LEVELS[-1]["cornice"]+LEVELS[-1]["plinth"]
ARCH_R=2.10
THICK=2.70

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(sum(v*v for v in a))
def unit(a):
    n=norm(a)
    if n<1e-12:raise ValueError("degenerate")
    return mul(a,1/n)

# Equal arc spacing, preserving the four axial entrances. Ellipse is an
# approximation to the as-built oval, not a measured survey of the masonry.
N=8192
TS=[i*TAU/N for i in range(N+1)]
SS=[0.]
for t0,t1 in zip(TS,TS[1:]):
    SS.append(SS[-1]+(t1-t0)*math.sqrt((A*math.sin((t0+t1)/2))**2+(B*math.cos((t0+t1)/2))**2))
PERIMETER=SS[-1]
PITCH=PERIMETER/BAYS

def param(s):
    s=s%PERIMETER
    i=bisect_right(SS,s)-1
    return TS[i]+(TS[i+1]-TS[i])*(s-SS[i])/(SS[i+1]-SS[i])

def map_oval(s,d,z):
    t=param(s);n=unit((math.cos(t)/A,math.sin(t)/B,0.))
    return (A*math.cos(t)+d*n[0],B*math.sin(t)+d*n[1],z)

@dataclass
class Batch:
    v:list=field(default_factory=list)
    f:list=field(default_factory=list)
    def poly(self,points):
        s=len(self.v);self.v.extend(points);self.f.append(tuple(range(s,s+len(points))))
    def indexed(self, points, faces):
        start=len(self.v);self.v.extend(points)
        for f in faces:
            if len(f)<3:continue
            a,b,c=(points[i] for i in f[:3])
            if norm(cross(sub(b,a),sub(c,a)))<1e-10:continue
            self.f.append(tuple(start+i for i in f))
    def stats(self):
        return {"vertices":len(self.v),"faces":len(self.f),"triangles":sum(len(f)-2 for f in self.f)}

class Scene:
    def __init__(self):
        self.mesh=defaultdict(Batch);self.rng=random.Random(842);self.audit=defaultdict(int)
    def stone(self,kind="travertine"):
        return kind+"_"+str(self.rng.randrange(7))
    def poly(self,mat,pts):
        # Avoid zero-area faces at coincident arch endpoints.
        if len(pts)<3:return
        if norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))<1e-10:return
        self.mesh[mat].poly(pts)
    def extrude(self,s,profile,d0,d1,mat):
        """Extrude CCW (arc-distance, height) convex polygon across wall depth."""
        front=[map_oval(s+x,d1,z) for x,z in profile]
        back=[map_oval(s+x,d0,z) for x,z in profile]
        k=len(front)
        faces=[tuple(range(k)),tuple(reversed(range(k,k+k)))]
        for i,j in zip(range(k),[*range(1,k),0]):
            faces.append((j,i,k+i,k+j))
        self.mesh[mat].indexed(front+back,faces)
    def rect(self,s,x0,x1,z0,z1,d0,d1,mat,join=.013):
        j=min(join,(x1-x0)*.15,(z1-z0)*.15)
        if x1-x0<=2*j or z1-z0<=2*j:return
        self.extrude(s,[(x0+j,z0+j),(x1-j,z0+j),(x1-j,z1-j),(x0+j,z1-j)],d0,d1,mat)
    def courses(self,s,x0,x1,z0,z1,d0,d1,kind="travertine",height=.57):
        count=max(1,math.ceil((z1-z0)/height))
        for j in range(count):
            lo=z0+(z1-z0)*j/count;hi=z0+(z1-z0)*(j+1)/count
            length=x1-x0;nx=max(1,round(length/1.35))
            cuts=[x0]+[x0+length*k/nx+self.rng.uniform(-.12,.12) for k in range(1,nx)]+[x1]
            for l,r in zip(cuts,cuts[1:]):self.rect(s,l,r,lo,hi,d0,d1,self.stone(kind))
    def annulus(self,s0,s1,d0,d1,z0,z1,mat):
        q=[map_oval(s0,d0,z1),map_oval(s0,d1,z1),map_oval(s1,d1,z1),map_oval(s1,d0,z1)]
        q0=[(x,y,z0) for x,y,z in q]
        faces=[(0,1,2,3),(7,6,5,4)]
        for i,j in zip(range(4),[1,2,3,0]):faces.append((j,i,i+4,j+4))
        self.mesh[mat].indexed(q+q0,faces)
    def continuous_band(self,d0,d1,z0,z1,mat,segments=BAYS*3):
        for i in range(segments):
            self.annulus(i*PERIMETER/segments,(i+1)*PERIMETER/segments,d0,d1,z0,z1,mat)
    def cylinder(self,s,d,profile,mat,sides=18,oval=1.):
        """Revolved engaged shaft/capital: actual 3D, buried rear half."""
        t=param(s);p=map_oval(s,d,0);u=unit((-A*math.sin(t),B*math.cos(t),0))
        n=unit((math.cos(t)/A,math.sin(t)/B,0))
        rings=[]
        for z,r in profile:
            rings.append([add(add((p[0],p[1],z),mul(u,r*math.cos(i*TAU/sides))),mul(n,r*oval*math.sin(i*TAU/sides))) for i in range(sides)])
        # tangent x outward normal = -Z, so reverse ring order for top caps.
        faces=[tuple(range(sides)),tuple(reversed(range((len(rings)-1)*sides,len(rings)*sides)))]
        for k in range(len(rings)-1):
            low=k*sides;high=(k+1)*sides
            for i in range(sides):
                j=(i+1)%sides;faces.append((low+j,low+i,high+i,high+j))
        self.mesh[mat].indexed([v for ring in rings for v in ring],faces)
    def arcades(self,offset=0,levels=3,detail=True):
        thickness=THICK if detail else 1.95
        for li,L in enumerate(LEVELS[:levels]):
            z,h=L["z"],L["opening"];spring=z+h-ARCH_R;R=ARCH_R+(.52 if detail else .35)
            top=z+h+HAUNCH;half=PITCH/2
            for i in range(BAYS):
                s=i*PITCH;ri=ARCH_R;ro=R
                # Plane of the opening is fixed at source width/height; the
                # 2.4 m measured pier leaves slight model spacing differences.
                if detail:
                    self.courses(s,-half,-ro,z,top,offset-thickness,offset)
                    self.courses(s,ro,half,z,top,offset-thickness,offset)
                    self.courses(s,-ro,-ri,z,spring,offset-thickness,offset)
                    self.courses(s,ri,ro,z,spring,offset-thickness,offset)
                else:
                    for x0,x1,z1 in [(-half,-ro,top),(ro,half,top),(-ro,-ri,spring),(ri,ro,spring)]:
                        self.rect(s,x0,x1,z,z1,offset-thickness,offset,"vault",join=.001)
                # Solid 2.7 m deep ring with 15 individual radial voussoirs.
                steps=15 if detail else 9
                for j in range(steps):
                    t0=j*PI/steps+.002;t1=(j+1)*PI/steps-.002
                    self.extrude(s,[(ri*math.cos(t1),spring+ri*math.sin(t1)),(ri*math.cos(t0),spring+ri*math.sin(t0)),
                    (ro*math.cos(t0),spring+ro*math.sin(t0)),(ro*math.cos(t1),spring+ro*math.sin(t1))],offset-thickness,offset+.018,self.stone())
                # Narrow haunch joints, solid wedges between arch and cornice.
                for j in range(steps):
                    t0=j*PI/steps;t1=(j+1)*PI/steps
                    x0=ro*math.cos(t1);x1=ro*math.cos(t0)
                    zz0=spring+ro*math.sin(t1);zz1=spring+ro*math.sin(t0)
                    # Near crown, avoid degenerate top triangles at exact radius.
                    self.extrude(s,[(x0+.003,zz0+.008),(x1-.003,zz1+.008),(x1-.003,top-.008),(x0+.003,top-.008)],
                        offset-thickness,offset,self.stone())
                self.audit["outer_arches" if detail else "inner_arches"]+=1
                if li>0:
                    self.rect(s,-ri,ri,z,z+.57,offset-.5,offset+.04,self.stone(),join=.006)
                if detail:
                    # Shaft, bases, collar beads and profile are original
                    # approximations; Ionic/Corinthian sculptural details TBD.
                    p=s+half;bh=.45+(li>0)*.12;ch=.62+li*.10
                    self.rect(p,-.78,.78,z,z+bh,offset-.35,offset+.68,self.stone(),join=.006)
                    self.cylinder(p,offset+.045,[(z+bh,.65),(z+bh+.09,.66),(z+bh+.17,.54),(z+bh+.28,.50),
                      (top-ch-.16,.435),(top-ch,.455),(top-ch+.13,.50),(top-.16,.70),(top-.10,.70)],
                      self.stone(),18,1.0)
                    self.rect(p,-.79,.79,top-.16,top+.02,offset-.35,offset+.74,self.stone(),join=.004)
            # Profiled bands give real shadow relief rather than drawn stripes.
            e=L["cornice"];pl=L["plinth"]
            for u,v,p in [(0,.12,.06),(.12,.27,.16),(.27,.72,.08),(.72,.85,.22),(.85,1,.31)]:
                self.continuous_band(offset-thickness,offset+(p if detail else .02),top+e*u,top+e*v,self.stone())
            if detail:
                for i in range(BAYS):self.courses(i*PITCH,-PITCH/2,PITCH/2,top+e,top+e+pl,offset-thickness,offset)
            else:self.continuous_band(offset-thickness,offset,top+e,top+e+pl,"vault")
            self.continuous_band(offset-thickness,offset+(.13 if detail else .01),top+e+pl-.13,top+e+pl,self.stone())
    def attic(self):
        z=ATTIC_Z;end=HEIGHT-1.03
        for i in range(BAYS):
            s=i*PITCH;half=PITCH/2
            if i%2==0:
                # Real opening through attic; inferred size and height.
                low=z+3.18;high=low+1.92;wr=.95
                self.courses(s,-half,half,z,low,-THICK,0)
                self.courses(s,-half,-wr,low,high,-THICK,0)
                self.courses(s,wr,half,low,high,-THICK,0)
                self.courses(s,-half,half,high,end,-THICK,0)
                self.rect(s,-1.15,1.15,low-.16,low,-.45,.11,self.stone(),join=.006)
                self.rect(s,-1.15,1.15,high,high+.19,-.45,.12,self.stone(),join=.006)
                self.audit["attic_windows"]+=1
            else:
                self.courses(s,-half,half,z,end,-THICK,0)
                # Shield attachment concept; no invented figured decoration.
                c=z+4.17;profile=[(1.08*math.cos(t*TAU/28),c+1.08*math.sin(t*TAU/28)) for t in range(28)]
                self.extrude(s,profile,.012,.11,"bronze")
                self.audit["inferred_bronze_roundels"]+=1
            p=s+half
            self.rect(p,-.70,.70,z,z+.45,-.28,.37,self.stone())
            self.rect(p,-.52,.52,z+.45,end-.72,-.28,.23,self.stone())
            self.rect(p,-.73,.73,end-.72,end,-.28,.41,self.stone())
            for j in [-1,0,1]:
                # Corbel sockets are source-supported concept; shape inferred.
                x=j*1.47;self.rect(s,x-.13,x+.13,end-1.43,end-1.10,-.10,.29,self.stone(),join=.006)
        self.continuous_band(-THICK,.20,end,end+.35,self.stone())
        self.continuous_band(-THICK,.38,end+.35,HEIGHT,self.stone())
    def terrace(self):
        self.continuous_band(-.3,.45,-.24,0,"paving_0")
        self.continuous_band(.45,.90,-.43,-.24,"paving_0")
        # Terrace is exterior walk at z=-.43. Original blocks indicated by the
        # archaeological park; our individual tile pattern and slope inferred.
        rings=14;start=.90;dr=(PAVING_WIDTH-start)/rings
        for j in range(rings):
            d0=start+j*dr;d1=d0+dr
            count=round((PERIMETER+TAU*(d0+d1)*.5)/1.32)
            phase=(j%2)*.5
            for i in range(count):
                s0=(i+phase)*PERIMETER/count+.007;s1=(i+phase+1)*PERIMETER/count-.007
                self.annulus(s0,s1,d0+.009,d1-.009,-.48,-.43,self.stone("paving"))
                self.audit["paving_blocks"]+=1
        self.continuous_band(.8,PAVING_WIDTH,-.52,-.47,"mortar")
        self.continuous_band(PAVING_WIDTH,55,-.70,-.49,"earth",segments=320)
        # Distant bare ground only; no claim to ancient surrounding topography.
        self.continuous_band(55,180,-.86,-.52,"earth",segments=320)
    def radial_vaults(self):
        # Darker second/third outlines and approximate annular ceiling slabs
        # establish tangible spatial depth at the walkable exterior. Public
        # interior access omitted until archaeologically modeled.
        self.arcades(-5.80,levels=2,detail=False)
        self.arcades(-10.30,levels=2,detail=False)
        for L in LEVELS[:2]:
            z=L["z"]+L["opening"]+.17
            self.continuous_band(-10.3,-2.7,z,z+.28,"vault")
        self.continuous_band(-13,-11.0,-.35,22.7,"vault")
        self.continuous_band(-14,-.1,-.42,-.01,"mortar")
    def build(self):
        self.terrace();self.arcades();self.attic();self.radial_vaults()
        return self
    def summary(self):
        return {"outer_dimensions_m":[2*A,2*B,HEIGHT],"bay_pitch_m":PITCH,"perimeter_m":PERIMETER,
        "counts":dict(self.audit),"mesh_by_material":{k:b.stats() for k,b in sorted(self.mesh.items())},
        "vertices":sum(len(b.v) for b in self.mesh.values()),"triangles":sum(b.stats()['triangles'] for b in self.mesh.values()),
        "scope":"Complete schematic exterior; approximate two innermost ring outlines and paving. No measured survey or photorealism claim."}

# Arc-length coordinate walking positions in an unmeasured local frame.
# Every checkpoint tests distance to facade and outer terrace boundaries.
def walk_point(s,d=10.0,eye=1.65):
    assert 1.05<=d<=PAVING_WIDTH-.2
    return map_oval(s,d,eye-.43)

def camera_targets():
    # East-axis, north-east approach, and close oblique facade. This is a
    # virtual exterior, not real GNSS/camera poses.
    return [
      {"name":"east-approach","position":walk_point(-38.8,13.8),"look_at":map_oval(-8,0,17.2),"fov":72},
      {"name":"north-east","position":walk_point(PERIMETER*.14,14.8),"look_at":map_oval(PERIMETER*.18,0,22.0),"fov":74},
      {"name":"close-portico","position":walk_point(PERIMETER*.32,4.8),"look_at":map_oval(PERIMETER*.34,0,5.1),"fov":68},
      # Outside the evidence-based terrace, on illustrative context terrain.
      {"name":"wide-context","position":map_oval(-20,68,1.65-.52),"look_at":(0.,0.,21.),"fov":74},
    ]

def validate(s):
    a=s.summary();assert abs(PERIMETER-543)<5
    assert a["counts"]["outer_arches"]==240
    assert a["counts"]["inner_arches"]==320
    assert a["counts"]["attic_windows"]==40
    assert a["counts"]["inferred_bronze_roundels"]==40
    assert 33<ATTIC_Z<40
    for i,L in enumerate(LEVELS):
        assert 4.2==2*ARCH_R
        assert PITCH/2 > ARCH_R+.52
        if i<len(LEVELS)-1:assert abs(L["z"]+L["opening"]+HAUNCH+L["cornice"]+L["plinth"]-LEVELS[i+1]["z"])<1e-8
    for b in s.mesh.values():
        for v in b.v:assert all(math.isfinite(x) for x in v)
        for f in b.f:assert len(f)>=3 and all(0<=i<len(b.v) for i in f)
    # Probe entire continuous exterior path at 80 samples per lap.
    for i in range(80):
        p=walk_point(i*PITCH,10)
        assert abs(p[2]-1.22)<1e-8
        assert norm(sub(p,map_oval(i*PITCH,0,1.22)))>9.99
    a["tested_walk_samples"]=80
    a["tests_passed"]=True
    return a

if __name__=="__main__":
    print(json.dumps(validate(Scene().build()),indent=2))

