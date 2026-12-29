"""Small unselected late-Flavian Meta Sudans geometry study, in local metres.

The exact carved profiles, basin level and sphere are inferred. Source-based
nominal dimensions are 16 m basin diameter and 17 m central height; source
evidence is itemized in CP3-CONTEXT-PREP.md. The atlas position is approximate.
No Blender import, textures, imagery, or archaeological survey claim.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
import json
import math
from pathlib import Path

N = 96
BASE = -0.50  # inferred provisional grade, not yet linked to local terrain survey


@dataclass
class Solid:
    name: str
    material: str
    v: list
    f: list


def revolved(name, material, center, profile, closed_profile=False):
    # Build one indexed ring per profile point, retaining a single axis
    # vertex at radius zero. Positive profile traversal from bottom to top
    # on the exterior gives outward normals. Closed interior rim profiles
    # are separate solids, with real thickness.
    v, rings, faces = [], [], []
    for radius, y in profile:
        if radius == 0.0:
            ring = [len(v)]
            v.append((center[0], center[1], BASE+y))
        else:
            ring = list(range(len(v),len(v)+N))
            v.extend((center[0]+radius*math.cos(i*math.tau/N),
                      center[1]+radius*math.sin(i*math.tau/N),BASE+y)
                     for i in range(N))
        rings.append(ring)
    pairs = list(zip(rings, rings[1:]))
    if closed_profile:
        pairs.append((rings[-1],rings[0]))
    elif len(rings[0])!=1 or len(rings[-1])!=1:
        raise ValueError("Axis closure required")
    for a,b in pairs:
        for i in range(N):
            j=(i+1)%N
            if len(a)==1:
                face=(a[0],b[j],b[i])
            elif len(b)==1:
                face=(a[i],a[j],b[0])
            else:
                face=(a[i],a[j],b[j],b[i])
            faces.append(face)
    return Solid(name,material,v,faces)


def generate(cx,cy):
    c=(cx,cy)
    # A simplified basin, with separately revolved rim and a closed bottom.
    # The central column's diameter is a 7 m working approximation based on
    # Nocera's synthesis of previous excavation publications, not a new survey.
    rim=revolved("fountain_basin_rim","marble",c,
                 [(8.,0.),(8.,.36),(7.98,.41),(7.96,.92),(7.91,1.01),
                  (7.80,1.05),(7.60,1.05),(7.55,.98),(7.55,.30),(7.56,0.)],True)
    basin=revolved("fountain_basin_bed","marble",c,
                   [(0.,0.),(7.58,0.),(7.58,.31),(0.,.31)])
    shaft=revolved("fountain_main_body","marble",c,
                   [(0.,.25),(3.50,.25),(3.50,.68),(3.42,.83),
                    (3.38,1.12),(3.26,1.32),(3.26,4.10),(3.44,4.18),
                    (3.44,4.42),(3.12,4.56),(3.12,6.74),(2.94,6.91),
                    (3.03,7.03),(3.03,7.29),(2.71,7.45),(0.,7.45)])
    cone=revolved("fountain_taper","wet_marble",c,
                  [(0.,7.44),(2.70,7.44),(2.73,7.68),(2.50,8.20),
                   (2.18,9.40),(1.85,10.67),(1.53,12.10),(1.17,13.62),
                   (.78,15.10),(.60,15.79),(.53,15.95),(0.,15.95)])
    # Only one possible termination; exact shape uncertain. The sphere is a
    # separate candidate so it can be switched or removed without remodeling.
    radius=.55
    crown=[(0.,17.-2*radius)]
    crown.extend((radius*math.sin(i*math.pi/24),
                  17.-radius-radius*math.cos(i*math.pi/24)) for i in range(1,24))
    crown.append((0.,17.))
    finial=revolved("fountain_disputed_sphere","marble",c,crown)
    # Water is an actual shallow annulus, not a photograph. The water level
    # is illustrative; the geometry has no hydrodynamic evidence or jets yet.
    water=revolved("fountain_water","water",c,
                   [(7.54,.34),(7.54,.72),(3.24,.72),(3.24,.34)],True)
    return [rim,basin,shaft,cone,finial,water]


def verify(solids, center):
    # Independent topology, numeric and size checks. Each solid must be
    # watertight with consistently directed edges. Visual occlusion and exact
    # grade joining are intentionally reserved for a later Blender test.
    report={}
    for s in solids:
        edges=Counter()
        directed=Counter()
        volume=0.0
        for face in s.f:
            assert len(set(face))==len(face)
            assert min(face)>=0 and max(face)<len(s.v)
            for a,b in zip(face,face[1:]+face[:1]):
                edges[tuple(sorted((a,b)))]+=1
                directed[(a,b)]+=1
            a,b,c=(s.v[idx] for idx in face[:3])
            p=[b[i]-a[i] for i in range(3)];q=[c[i]-a[i] for i in range(3)]
            cross=(p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0])
            assert sum(x*x for x in cross)>1e-13
            for k in range(1,len(face)-1):
                b,c=(s.v[face[i]] for i in (k,k+1))
                volume+=sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3]) for i in range(3))/6
        assert all(math.isfinite(k) for v in s.v for k in v)
        assert all(count==2 for count in edges.values()),s.name
        assert all(directed[(b,a)]==1 for a,b in directed),s.name
        assert volume>0,s.name
        report[s.name]={"verts":len(s.v),"faces":len(s.f),"watertight":True,
                        "outward_winding":True,"signed_volume_m3":volume}
    radius=max(math.hypot(x-center[0],y-center[1]) for s in solids for x,y,z in s.v)
    height=max(z for s in solids for x,y,z in s.v)-BASE
    assert abs(radius-8)<1e-10
    assert abs(height-17)<1e-10
    # Conservative clearance test against expanded ideal CP1 oval.
    # It is a geometric proxy only; accurate ancient grades have not been fitted.
    min_ellipse=min(math.hypot(x/(94.5+17.5),y/(78+17.5))
                    for s in solids for x,y,z in s.v)
    assert min_ellipse>1
    return {"selected":False,"center_m":center,"nominal_basin_diameter_m":2*radius,
            "nominal_height_m":height,"minimum_expanded_ellipse_norm":min_ellipse,
            "grade_m_inferred":BASE,"solid_checks":report}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("anchor_json",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--mesh-json",type=Path)
    a=p.parse_args()
    pos=json.loads(a.anchor_json.read_text())["landmarks"]["Meta Sudans"]["estimated_local_m"]
    solids=generate(*pos)
    audit=verify(solids,pos)
    a.out.write_text(json.dumps(audit,indent=2)+"\n")
    if a.mesh_json:
        a.mesh_json.write_text(json.dumps([s.__dict__ for s in solids]))
    print(json.dumps(audit,indent=2))
