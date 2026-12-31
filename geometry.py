"""Deterministic, metrically explicit Colosseum exterior pilot — model-space metres.

No external assets. Core is usable outside Blender, with source-constrained
geometry separate from inferred detail. Axis-aligned local frame, not georeferenced.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from bisect import bisect_right
from collections import defaultdict
import json, math, random
import relief_profiles as rp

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
    def __init__(self,variant="cp2",split_east_cippi=False,split_north_portal=False,source_annular=False,cavea_pilot=False,spectator_access=False,velarium_masts=False):
        self.split_east_cippi=split_east_cippi
        self.split_north_portal=split_north_portal
        self.source_annular=source_annular
        self.cavea_pilot=cavea_pilot
        self.spectator_access=spectator_access
        self.velarium_masts=velarium_masts
        self.hero_batch=False
        assert variant in ("cp1","cp2","cp5")
        self.variant=variant
        self.mesh=defaultdict(Batch);self.rng=random.Random(842);self.audit=defaultdict(int)
    def mesh_for(self,mat):
        return self.mesh[("north_original_"+mat) if self.hero_batch else mat]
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
        self.mesh_for(mat).indexed(front+back,faces)
    def rect(self,s,x0,x1,z0,z1,d0,d1,mat,join=.013):
        j=min(join,(x1-x0)*.15,(z1-z0)*.15)
        # Tight dressed-ashlar joints are an inferred near-surface study,
        # not a measured Roman joint width. Backing remains opaque.
        if self.variant=="cp5" and (mat.startswith("travertine") or mat.startswith("gatti_original_cippus_")) and join>=.004:
            j=min(j,.0035+.0015*(.5+.5*math.sin(s*3.49+x0*29.1+z0*27.3)))
        if x1-x0<=2*j or z1-z0<=2*j:return
        if self.variant in ("cp2","cp5") and (mat.startswith("travertine") or mat.startswith("gatti_original_cippus_")) and d1-d0>.08 and join>=.004:
            # A full-width backing physically closes the deep joint; only the
            # shallow face edges are beveled. No painted lines or full-depth
            # transparent slots. The chip profile is an inferred visual detail.
            max_bevel=.014 if self.variant!="cp5" else .006+.004*(.5+.5*math.sin(s*1.77+x0*11.1+z0*15.7))
            bevel=min(max_bevel,.13*(x1-x0),.13*(z1-z0),.27*(d1-d0))
            def ring(inset,d):
                return [map_oval(s+x,d,z) for x,z in [(x0+inset,z0+inset),(x1-inset,z0+inset),(x1-inset,z1-inset),(x0+inset,z1-inset)]]
            j2=min(j+bevel,.24*(x1-x0),.24*(z1-z0))
            front=ring(j2,d1);edge=ring(j,d1-bevel);back=ring(0,d0)
            faces=[(0,1,2,3),(11,10,9,8)]
            for k in (0,4):
                for i,jj in zip(range(4),[1,2,3,0]):faces.append((k+jj,k+i,k+i+4,k+jj+4))
            self.mesh_for(mat).indexed(front+edge+back,faces)
            self.audit["shallow_beveled_ashlars"]+=1
        else:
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
    def scroll(self,s,x,z,d,scale,mirror):
        """Original Ionic-inspired raised coil, not an individual scanned capital."""
        mat="ornamental_stone"
        pts=[map_oval(s+x+mirror*scale*(1-u)*math.cos(u*TAU*1.35),
                     d,z+scale*(1-u)*math.sin(u*TAU*1.35)) for u in [i/34 for i in range(35)]]
        rings=[]
        for i,p in enumerate(pts):
            tangent=unit(sub(pts[min(i+1,len(pts)-1)],pts[max(i-1,0)]))
            t=param(s+x);rad=unit((math.cos(t)/A,math.sin(t)/B,0))
            side=unit(cross(tangent,rad));rad=unit(cross(side,tangent))
            r=.040-.018*i/(len(pts)-1)
            rings.append([add(p,add(mul(side,r*math.cos(j*TAU/8)),mul(rad,r*math.sin(j*TAU/8)))) for j in range(8)])
        faces=[tuple(reversed(range(8))),tuple(range((len(rings)-1)*8,len(rings)*8))]
        for k in range(len(rings)-1):
            for i in range(8):faces.append((k*8+i,k*8+(i+1)%8,(k+1)*8+(i+1)%8,(k+1)*8+i))
        self.mesh[mat].indexed([p for row in rings for p in row],faces)
    def ionic_capital(self,s,z,offset):
        # Volutes are supported as order-specific ornament; shape and spacing inferred.
        for sign in (-1,1):
            x=sign*.48
            profile=[(x+.22*math.cos(k*TAU/24),z+.23*math.sin(k*TAU/24)) for k in range(24)]
            self.extrude(s,profile,offset+.56,offset+.71,"ornamental_stone")
            if self.variant!="cp5":self.scroll(s,x,z,offset+.738,.185,sign)
            else:self.audit["inferred_blocked_out_ionic_volutes"]+=1
        self.rect(s,-.29,.29,z-.13,z+.13,offset+.51,offset+.67,"ornamental_stone",join=.005)
        self.audit["ionic_capitals_with_volutes"]+=1
    def acanthus_leaf(self,s,x,z,d,h,w,lean):
        # Two curved lobed blade faces share a central ridge. Morphology is
        # informed by Roman acanthus capital examples; no exact surviving leaf copied.
        widths=(.12,.52,.83,.64,.94,.60,.72,.36,.02)
        points=[];rows=len(widths)
        for i,b in enumerate(widths):
            t=i/(rows-1);xc=x+lean*t
            dz=d+.04+.13*t+.09*math.sin(t*PI*.9)
            for j in (-1,0,1):
                depth=dz+(.027+.022*math.sin(t*PI))*(1-abs(j))
                points.append(map_oval(s+xc+j*b*w,depth,z+h*t-(.03 if j else 0)*math.sin(t*PI)))
        faces=[]
        for i in range(rows-1):
            k=i*3
            faces.extend(((k,k+1,k+4,k+3),(k+1,k+2,k+5,k+4)))
        self.mesh["ornamental_stone"].indexed(points,faces)
    def corinthian_capital(self,s,z,offset,attic=False):
        # Multiple layered acanthus-like reliefs and small upper scrolls.
        d=offset+.37 if attic else offset+.55
        if self.variant=="cp5" and not attic:
            # Desgodetz text and Coner drawing describe blocked-out third
            # order ornament. Two broad leaf masses, no invented fine
            # acanthus undercuts or spiral engraving.
            for tier,xs in [(0,(-.39,-.13,.13,.39)),(1,(-.46,0,.46))]:
                for x in xs:
                    zz=z+tier*.23;ww=.112;h=.42-.035*tier
                    profile=[(x-ww*.65,zz),(x+ww*.65,zz),
                             (x+ww,zz+h*.48),(x+ww*.70,zz+h*.81),
                             (x,zz+h),(x-ww*.70,zz+h*.81),(x-ww,zz+h*.48)]
                    self.extrude(s,profile,d,d+.14+.035*tier,"ornamental_stone")
            for sign in (-1,1):
                xx=sign*.44;zz=z+.51
                profile=[(xx+.10*math.cos(i*TAU/20),zz+.10*math.sin(i*TAU/20)) for i in range(20)]
                self.extrude(s,profile,d+.05,d+.17,"ornamental_stone")
            self.audit["third_order_blocked_out_capitals"]+=1
            self.audit["corinthian_capitals_with_leaf_relief"]+=1
            return
        for x in [-.39,-.13,.13,.39]:
            self.acanthus_leaf(s,x,z,d,.45,.13,x*.12)
        for x in [-.49,0,.49]:
            self.acanthus_leaf(s,x,z+.24,d+.045,.40,.13,x*.16)
        for sign in (-1,1):
            self.scroll(s,sign*.485,z+.51,d+.22,.105,sign)
        self.audit["corinthian_capitals_with_leaf_relief"]+=1
    def profile_band(self,base_d,top,height,tier,mat,segments=320):
        # Continuous, true-volume stepped/sloped section, not stripes
        # painted into a texture, with per-level evidence-constrained shape.
        style=rp.cornice(tier)
        section=[(base_d-THICK,top)]+[(base_d+projection,top+t*height) for t,projection in style]+[(base_d-THICK,top+height)]
        points=[map_oval(j*PERIMETER/segments,d,z) for d,z in section for j in range(segments)]
        faces=[]
        for i in range(len(section)):
            k=(i+1)%len(section)
            for j in range(segments):
                q=(j+1)%segments
                faces.append((i*segments+j,i*segments+q,k*segments+q,k*segments+j))
        self.mesh[mat].indexed(points,faces)
        self.audit["source_constrained_cornice_ring_profiles"]+=1
    def arch_band_detail(self,s,spring,ri,ro,offset):
        # Two bands noted by Desgodetz for first-order arch: narrow,
        # distinct physical projection, whole underlying ring stays solid.
        mid=ri+(ro-ri)*.44
        for k in range(15):
            a=k*PI/15+.0018;b=(k+1)*PI/15-.0018
            for lo,hi,depth in [(ri+.007,mid-.005,.063),(mid+.005,ro-.008,.108)]:
                profile=[(lo*math.cos(b),spring+lo*math.sin(b)),
                         (lo*math.cos(a),spring+lo*math.sin(a)),
                         (hi*math.cos(a),spring+hi*math.sin(a)),
                         (hi*math.cos(b),spring+hi*math.sin(b))]
                self.extrude(s,profile,offset+.013,offset+depth,self.stone())
                self.audit["ground_arch_raised_band_segments"]+=1
        # Dressing at arch impost / spring, does not intrude into aperture.
        for x0,x1 in [(-ro-.055,-ri-.008),(ri+.008,ro+.055)]:
            self.rect(s,x0,x1,spring-.12,spring-.04,offset-.02,offset+.105,self.stone(),join=.001)
            self.rect(s,x0,x1,spring-.04,spring+.037,offset-.02,offset+.148,self.stone(),join=.001)
        self.audit["ground_arch_impost_pairs"]+=1
    def cornice_supports(self,tier,top,height,offset):
        if tier=="Tuscan":
            count=round(PERIMETER/.33);w=.095;frac=(.675,.727);d=(.137,.245)
            key="first_order_inferred_dentils"
        elif tier=="Corinthian":
            count=round(PERIMETER/.53);w=.145;frac=(.69,.763);d=(.12,.27)
            key="third_order_inferred_square_modillions"
        else:return
        for i in range(count):
            s=i*PERIMETER/count
            self.rect(s,-w,w,top+height*frac[0],top+height*frac[1],
                      offset+d[0],offset+d[1],self.stone(),join=.001)
        self.audit[key]+=count
    def arcades(self,offset=0,levels=3,detail=True):
        thickness=THICK if detail else 1.95
        for li,L in enumerate(LEVELS[:levels]):
            z,h=L["z"],L["opening"];spring=z+h-ARCH_R;R=ARCH_R+(.52 if detail else .35)
            top=z+h+HAUNCH;half=PITCH/2
            for i in range(BAYS):
                s=i*PITCH;ri=ARCH_R;ro=R
                self.hero_batch=self.split_north_portal and detail and li==0 and i==20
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
                if self.variant=="cp5" and detail and li==0:self.arch_band_detail(s,spring,ri,ro,offset)
                # Narrow haunch joints, solid wedges between arch and cornice.
                for j in range(steps):
                    t0=j*PI/steps;t1=(j+1)*PI/steps
                    x0=ro*math.cos(t1);x1=ro*math.cos(t0)
                    zz0=spring+ro*math.sin(t1);zz1=spring+ro*math.sin(t0)
                    # Near crown, avoid degenerate top triangles at exact radius.
                    self.extrude(s,[(x0+.003,zz0+.008),(x1-.003,zz1+.008),(x1-.003,top-.008),(x0+.003,top-.008)],
                        offset-thickness,offset,self.stone())
                self.audit["outer_arches" if detail else "inner_arches"]+=1
                self.hero_batch=False
                if li>0:
                    self.rect(s,-ri,ri,z,z+.57,offset-.5,offset+.04,self.stone(),join=.006)
                if detail:
                    # Shaft, bases, collar beads and profile are original
                    # approximations; Ionic/Corinthian sculptural details TBD.
                    p=s+half;bh=.45+(li>0)*.12;ch=.62+li*.10
                    self.rect(p,-.78,.78,z,z+bh,offset-.35,offset+.68,self.stone(),join=.006)
                    if self.variant=="cp5":
                        profile=rp.shaft(L["name"],z+bh,top-.12,ch)
                        shaft_material=self.stone().replace("travertine_","travertine_shaft_")
                        shaft_offset=offset+(.056 if li<2 else 0.)
                        self.cylinder(p,shaft_offset,profile,shaft_material,36,1.0)
                        self.audit["source_constrained_refined_shafts"]+=1
                    else:
                        self.cylinder(p,offset+.045,[(z+bh,.65),(z+bh+.09,.66),(z+bh+.17,.54),(z+bh+.28,.50),
                          (top-ch-.16,.435),(top-ch,.455),(top-ch+.13,.50),(top-.16,.70),(top-.10,.70)],
                          self.stone(),18,1.0)
                    self.rect(p,-.79,.79,top-.16,top+.02,offset-.35,offset+.74,self.stone(),join=.004)
                    if self.variant in ("cp2","cp5"):
                        if li==1:self.ionic_capital(p,top-.44,offset)
                        if li==2:self.corinthian_capital(p,top-.84,offset)
            # Profiled bands give real shadow relief rather than drawn stripes.
            e=L["cornice"];pl=L["plinth"]
            if self.variant=="cp5" and detail:
                self.profile_band(offset,top,e,L["name"],self.stone())
                self.cornice_supports(L["name"],top,e,offset)
            else:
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
            if self.variant in ("cp2","cp5"):self.corinthian_capital(p,end-.72,0,attic=True)
            for j in [-1,0,1]:
                # Corbel sockets are source-supported concept; shape inferred.
                mat=self.stone()
                if self.velarium_masts:
                    import cp53_masts as m53
                    m53.add_corbel(self,s+j*PITCH/3,mat)
                else:
                    x=j*1.47;self.rect(s,x-.13,x+.13,end-1.43,end-1.10,-.10,.29,mat,join=.006)
        m0=self.stone();m1=self.stone()
        if self.velarium_masts:
            import cp53_masts as m53
            m53.add_crown_and_masts(self,[m0,m1])
        else:
            self.continuous_band(-THICK,.20,end,end+.35,m0)
            self.continuous_band(-THICK,.38,end+.35,HEIGHT,m1)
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
        if self.variant in ("cp2","cp5"):
            # The original perimeter cippi are evidenced by surviving posts.
            # Choose the eighty aligned-column arrangement, which is debated;
            # the profile/spacing are illustrative, not archaeological survey.
            for i in range(BAYS):
                s=(i+.5)*PITCH
                m1=self.stone();m2=self.stone()
                # Optional measured eastern-five experiment separates only
                # the three existing overlapping cippi as original meshes.
                # Both RNG selections still occur; CP5 default unchanged.
                if self.split_east_cippi and i in (3,4,5):
                    m1="gatti_original_cippus_"+m1[-1]
                    m2="gatti_original_cippus_"+m2[-1]
                self.rect(s,-.36,.36,-.43,1.18,16.94,17.49,m1,join=.007)
                self.extrude(s,[(-.36,1.18),(.36,1.18),(.26,1.28),(-.26,1.28)],16.94,17.49,m2)
                self.audit["illustrative_perimeter_cippi"]+=1
        self.continuous_band(PAVING_WIDTH,55,-.70,-.49,"earth",segments=320)
        # Distant bare ground only; no claim to ancient surrounding topography.
        self.continuous_band(55,180,-.86,-.52,"earth",segments=320)
    def vault_soffit(self,d0,d1,spring,segments=BAYS*2):
        """Annular barrel-vault approximation spanning one ambulatory.
        Width comes from modeled offsets; rise and thickness are inferred.
        The viewer sees curved solid geometry, not an occlusion billboard.
        """
        middle=(d0+d1)/2;radius=(d1-d0)/2
        steps=10
        for i in range(segments):
            a=i*PERIMETER/segments;b=(i+1)*PERIMETER/segments
            for j in range(steps):
                t0=PI*j/steps;t1=PI*(j+1)/steps
                dA=middle+radius*math.cos(t0);dB=middle+radius*math.cos(t1)
                zA=spring+radius*math.sin(t0);zB=spring+radius*math.sin(t1)
                shell=[map_oval(a,dB,zB),map_oval(a,dA,zA),map_oval(b,dA,zA),map_oval(b,dB,zB)]
                above=[(x,y,z+.22) for x,y,z in shell]
                self.mesh["vault_plaster"].indexed(shell+above,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        self.audit["inferred_annular_barrel_vaults"]+=1
    def radial_vaults(self):
        # Two source-informed inner concentric arcade outlines. CP2 extends
        # to the upper order, reconstructs curved gallery soffits, and models
        # the bounding seating-support annulus. It is NOT a historical survey
        # of the interior or a delivered internal public route.
        num=3 if self.variant in ("cp2","cp5") else 2
        self.arcades(-5.80,levels=num,detail=False)
        self.arcades(-10.30,levels=num,detail=False)
        for L in LEVELS[:num]:
            z=L["z"]+L["opening"]+.17
            self.continuous_band(-10.3,-2.7,z,z+.28,"vault")
            if self.variant in ("cp2","cp5"):
                spring=L["z"]+L["opening"]-ARCH_R-.22
                self.vault_soffit(-5.8,-2.7,spring)
                self.vault_soffit(-10.3,-7.75,spring)
        self.continuous_band(-13,-11.0,-.35,ATTIC_Z-.45 if self.variant in ("cp2","cp5") else 22.7,"vault")
        self.continuous_band(-14,-.1,-.42,-.01,"mortar")
        if self.variant in ("cp2","cp5"):
            self.continuous_band(-13,-.12,ATTIC_Z-.35,ATTIC_Z-.1,"vault")
    def build(self):
        self.terrace();self.arcades();self.attic()
        if not self.source_annular:
            self.radial_vaults()
        else:
            # Exact original ring batches and RNG are isolated, so matching
            # CP13 can be restored without constructing a second exterior.
            shared=self.mesh;before=self.rng.getstate();counts=dict(self.audit)
            self.mesh=defaultdict(Batch);self.radial_vaults();old=self.mesh
            after=self.rng.getstate();self.audit=defaultdict(int,counts)
            self.rng.setstate(before);self.mesh=defaultdict(Batch)
            import cp15_annular as survey
            survey.relocated_rings(self,cavea=self.cavea_pilot,spectator_access=self.spectator_access);new=self.mesh
            assert self.rng.getstate()==after
            self.mesh=shared
            for name,b in old.items():self.mesh['survey_original_'+name]=b
            for name,b in new.items():self.mesh['survey_new_'+name]=b
            self.rng.setstate(after)
        return self
    def summary(self):
        return {"variant":self.variant,"outer_dimensions_m":[2*A,2*B,HEIGHT],"bay_pitch_m":PITCH,"perimeter_m":PERIMETER,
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
    assert a["counts"]["inner_arches"]==(480 if s.variant in ("cp2","cp5") else 320)
    if s.variant in ("cp2","cp5"):
        assert a["counts"]["ionic_capitals_with_volutes"]==80
        assert a["counts"]["corinthian_capitals_with_leaf_relief"]==160
        assert a["counts"]["illustrative_perimeter_cippi"]==80
        assert a["counts"]["inferred_annular_barrel_vaults"]==6
        assert a["counts"]["shallow_beveled_ashlars"]>1000
    if s.variant=="cp5":
        assert a["counts"]["source_constrained_refined_shafts"]==240
        assert a["counts"]["source_constrained_cornice_ring_profiles"]==3
        assert a["counts"]["ground_arch_raised_band_segments"]==80*15*2
        assert a["counts"]["ground_arch_impost_pairs"]==80
        assert a["counts"]["inferred_blocked_out_ionic_volutes"]==160
        assert a["counts"]["third_order_blocked_out_capitals"]==80
        assert a["counts"]["first_order_inferred_dentils"]>1000
        assert a["counts"]["third_order_inferred_square_modillions"]>500
        a["historical_profiles"]=rp.verify()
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
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--variant",choices=["cp1","cp2","cp5"],default="cp2")
    print(json.dumps(validate(Scene(p.parse_args().variant).build()),indent=2))

