"""Candidate late-Flavian context, independent of Blender.

Original geometry: literature-constrained Meta Sudans, a bounded interpreted
paved intersection and an optional Arch of Titus massing (location and grade
uncertain). Historical atlas position is an approximate anchor, never survey.
"""
import argparse
import json
import math
import random
from pathlib import Path
import geometry as g
import context_fountain as cf

HERE=Path(__file__).resolve().parent
ANCHORS=json.loads((HERE/'proof/context-anchor-candidate.json').read_text())
C=tuple(ANCHORS['landmarks']['Meta Sudans']['estimated_local_m'])
A=tuple(ANCHORS['landmarks']['Arch of Titus']['estimated_local_m'])
AXIS=tuple(ANCHORS['arch_of_titus_axis_candidate'])
BASE=-.50
EYE=1.65
SPACING=.56


def norm(p): return math.hypot(*p)
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def add(a,b): return (a[0]+b[0],a[1]+b[1])
def mul(a,k): return (a[0]*k,a[1]*k)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]
def dist(a,b): return norm(sub(a,b))
def segment_dist(p,a,b):
    ab=sub(b,a)
    t=max(0,min(1,dot(sub(p,a),ab)/dot(ab,ab)))
    return dist(p,add(a,mul(ab,t)))

def outside_terrace(p):
    # Conservative proxy to the true normal-offset ellipse; a tiny paved
    # seam is allowed at selected bay 45, without overlapping the posts.
    return math.hypot(p[0]/(g.A+17.40),p[1]/(g.B+17.40))>=1

# The park records a junction on the triumphal route. Only this junction
# is asserted; these precise paths, width and paver arrangement are inferred.
TERRACE=g.map_oval(45*g.PITCH,17.2,0)[:2]
GATE=g.map_oval(45*g.PITCH,18.3,0)[:2]
SOUTH=(C[0]+5.0,C[1]-13.5)
SW=(C[0]-16,C[1]-14)
WEST=(C[0]-36,C[1]-9)
NORTHWEST=(C[0]-20,C[1]+20)
ROUTES=((GATE,SOUTH,SW,WEST),(SW,NORTHWEST))
WALK=(TERRACE,GATE,SOUTH,SW,WEST)


def in_zone(p):
    if dist(p,C)<8.20 or not outside_terrace(p):return False
    if dist(p,C)<18.5:return True
    return any(segment_dist(p,a,b)<4.2 for seq in ROUTES for a,b in zip(seq,seq[1:]))


def clip(poly, n, h):
    # Keep points where n dot p <= h. Voronoi cells share exact bisectors.
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da=dot(n,a)-h; db=dot(n,b)-h
        if da<=1e-10:out.append(a)
        if (da<0)!=(db<0):
            t=da/(da-db)
            out.append(add(a,mul(sub(b,a),t)))
    return out


def make_pavers(batches):
    rng=random.Random(961)
    seeds={(i,j):(C[0]+SPACING*(i+rng.uniform(-.27,.27)),
                  C[1]+SPACING*(j+rng.uniform(-.27,.27)))
           for i in range(-78,48) for j in range(-52,60)}
    count=0
    for (i,j),p in seeds.items():
        if not in_zone(p):continue
        x,y=p
        poly=[(x-.9,y-.9),(x+.9,y-.9),(x+.9,y+.9),(x-.9,y+.9)]
        for ii in range(i-2,i+3):
            for jj in range(j-2,j+3):
                q=seeds.get((ii,jj))
                if q is None or q==p:continue
                n=sub(q,p);h=(dot(q,q)-dot(p,p))/2
                poly=clip(poly,n,h)
                if len(poly)<3:break
            if len(poly)<3:break
        if len(poly)<3:continue
        # Boundary is assembled out of whole stones (rather than cut cells).
        # Skip if any corner touches basin or conservation terrace envelope.
        if not all(in_zone(v) for v in poly):continue
        mid=(sum(v[0] for v in poly)/len(poly),sum(v[1] for v in poly)/len(poly))
        z=BASE+rng.uniform(.055,.090)
        shoulder=[add(mid,mul(sub(v,mid),.975)) for v in poly]
        top=[add(mid,mul(sub(v,mid),.91)) for v in poly]
        k=len(poly)
        verts=[(x,y,z) for x,y in top]+[(x,y,z-.018) for x,y in shoulder]+[(x,y,BASE+.004) for x,y in shoulder]
        faces=[tuple(range(k)),tuple(reversed(range(2*k,3*k)))]
        for start in (0,k):
            for a in range(k):
                b=(a+1)%k
                faces.append((start+b,start+a,start+a+k,start+b+k))
        batches['basalt_'+str(rng.randrange(5))].indexed(verts,faces)
        count+=1
    return count


def make_arch(batches):
    # The present-day mapped pylon centers are a potentially later location.
    # This is explicitly a switchable massing hypothesis, not selected
    # Flavian orientation. No modern restoration inscription or invented
    # relief is applied. Surveyed elevation, relief and polychromy unknown.
    u=AXIS; v=(-u[1],u[0])
    base=10.0  # illustrative crest, NOT ancient survey
    def vertex(x,d,z):
        p=add(A,add(mul(u,x),mul(v,d)))
        return (p[0],p[1],z+base)
    def ext(profile,d0,d1,mat='arch_marble'):
        k=len(profile)
        a=[vertex(x,d0,z) for x,z in profile];b=[vertex(x,d1,z) for x,z in profile]
        fs=[tuple(range(k)),tuple(reversed(range(k,2*k)))]
        for i in range(k):
            j=(i+1)%k;fs.append((j,i,i+k,j+k))
        batches[mat].indexed(a+b,fs)
    def rect(x0,x1,z0,z1,d0,d1,mat='arch_marble'):
        ext([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],d0,d1,mat)
    # Approximate width 13.5 m, depth 4.75 m, height 15.4 m; opening 5.4 × 8.3 m.
    for lo,hi in ((-6.75,-2.70),(2.70,6.75)):
        rect(lo,hi,0,5.60,-2.375,2.375)
    # Exact semicircle opening top (r=2.7, spring 5.6); extrude its exterior
    # ring to a common entablature base without a hole above the crown.
    for i in range(24):
        t0=i*math.pi/24;t1=(i+1)*math.pi/24
        x0=2.7*math.cos(t0);x1=2.7*math.cos(t1)
        z0=5.6+2.7*math.sin(t0);z1=5.6+2.7*math.sin(t1)
        ext([(x1,z1),(x0,z0),(x0,10.8),(x1,10.8)],-2.375,2.375)
    rect(-6.75,-2.70,5.6,10.8,-2.375,2.375)
    rect(2.70,6.75,5.6,10.8,-2.375,2.375)
    rect(-6.75,6.75,10.8,11.0,-2.375,2.375)
    rect(-6.48,6.48,11.0,15.12,-2.24,2.24)
    rect(-6.75,6.75,15.12,15.4,-2.375,2.375)
    return {'conditional':True,'unselected_original_location':True,'center_m':A,
            'axis_candidate':AXIS,'illustrative_grade_m':base,'members':[13.5,4.75,15.4],
            'opening_width_height_m':[5.4,8.3]}


def build(scene,arch=False):
    f=cf.generate(*C); fa=cf.verify(f,C)
    for s in f:
        # Preserve water and wet marble as separate physical materials.
        scene.mesh['meta_'+s.material].indexed(s.v,s.f)
    n=make_pavers(scene.mesh)
    assert n>2500,n
    ar=make_arch(scene.mesh) if arch else None
    # Path from the known terrace to the interpreted plaza. The route itself
    # is a CP3 candidate, not a mapped historic walking line, and no playable
    # navigation system is claimed.
    probes=[]
    posts=[g.map_oval((i+.5)*g.PITCH,17.21,0)[:2] for i in range(g.BAYS)]
    for a,b in zip(WALK,WALK[1:]):
        count=max(2,math.ceil(dist(a,b)/.25))
        for i in range(count):
            p=add(a,mul(sub(b,a),i/count))
            probes.append(p)
    probes.append(WALK[-1])
    assert min(dist(p,C) for p in probes)>8.8
    assert min(dist(p,q) for p in probes for q in posts)>1.0
    assert all(in_zone(p) or not outside_terrace(p) for p in probes)
    return {'historical_snapshot':'ca. 95–96 CE late-Flavian contextual candidate; exact dates/grades uncertain',
            'fountain':fa, 'arch_conditional_massing':ar,'inferred_paving_cells':n,
            'walk_probes_xy_m':probes,'walk_length_m':sum(dist(a,b) for a,b in zip(WALK,WALK[1:])),
            'minimum_fountain_clearance_m':min(dist(p,C)-8 for p in probes),
            'minimum_post_center_distance_m':min(dist(p,q) for p in probes for q in posts),
            'historical_route_measured':False,'selected':False}


def cameras():
    # Two actual eye-height cameras on the provisional paving. CP2 renders
    # the same poses on bare context ground for matched visual comparison.
    p=(C[0]-16,C[1]-14)
    q=(C[0]-23,C[1]-13)
    return [
      {'name':'fountain-approach','position':(*p,BASE+.07+EYE),'look_at':(-71.0,-28.0,16.5),'fov':80},
      {'name':'fountain-west','position':(*q,BASE+.07+EYE),'look_at':(*C,7.8),'fov':74}
    ]


if __name__=='__main__':
    import collections
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--arch',action='store_true');a=p.parse_args()
    # Only small candidate context meshes: no full Colosseum scene allocation.
    s=type('Context',(),{'mesh':collections.defaultdict(g.Batch)})()
    audit=build(s,a.arch)
    audit['mesh_by_material']={k:b.stats() for k,b in s.mesh.items()}
    audit['vertices']=sum(len(b.v) for b in s.mesh.values())
    audit['triangles']=sum(b.stats()['triangles'] for b in s.mesh.values())
    audit['camera_views']=cameras()
    a.out.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps({k:v for k,v in audit.items() if k not in {'walk_probes_xy_m','fountain'}},indent=2))
