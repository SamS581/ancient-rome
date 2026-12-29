"""Evidence-informed visible relief of the Colosseum respect-area travertine paving.

Official archaeology confirms thick travertine blocks, crepidoma steps and
a surrounding respect area. Exact dimensions/original joint pattern of this
outer pavement are not surveyed in the available record. The modern
southern ambulatory restoration's grid and compensation bands inspire a
period-plausible alternative, explicitly not copied as original layout.
All geometry is in metres, the prior walk height and crepidoma extent remain.
"""
from collections import defaultdict
from math import isfinite,sqrt
import random,json,math
import geometry as g

GRADE=-.43
INNER=.90
OUTER=g.PAVING_WIDTH
# Alternating regular bands with one narrower compensation band in each
# group. Normalized to fit prior confirmed outer walk envelope. Widths are
# inferred visible surfaces, not archaeological measurements.
WIDTHS=[1.21,1.31,1.15,.63,1.33,1.18,1.30,1.14,.72,1.33,1.19,1.25,1.18,1.36]
width_scale=(OUTER-INNER)/sum(WIDTHS)
ROWS=[INNER]
for w in WIDTHS:ROWS.append(ROWS[-1]+w*width_scale)
ROWS[-1]=OUTER
def box_surface(s0,s1,d0,d1,rng):
    """Closed volume with actual clipped corners, bevel and nonzero
    bedding overlap. Top remains gently sloped by <=5mm over slab.
    Hidden lower amount is only the rendered exposed skin, not an
    inference of actual foundation or exterior block thickness."""
    # Actual lateral joint 5–10mm; top edges rounded by physical chamfers.
    gap=rng.uniform(.004,.009)
    s0+=gap*.5;s1-=gap*.5;d0+=gap*.5;d1-=gap*.5
    e=min(.010+rng.uniform(0,.009),(s1-s0)*.14,(d1-d0)*.14)
    chamfers=[rng.uniform(.013,.038) for i in range(4)]
    mid_s=(s0+s1)*.5;mid_d=(d0+d1)*.5
    height=GRADE+rng.uniform(-.0025,.0025)
    slope_s=rng.uniform(-.002,.002)/(s1-s0)
    slope_d=rng.uniform(-.002,.002)/(d1-d0)
    def ring(inset,level):
        a,b=s0+inset,s1-inset;c,d=d0+inset,d1-inset
        p=chamfers;cl=[min(k,max(.008,(b-a)*.10),max(.008,(d-c)*.10)) for k in p]
        pts=[(a,c+cl[0]),(a,d-cl[1]),(a+cl[1],d),(b-cl[2],d),
             (b,d-cl[2]),(b,c+cl[3]),(b-cl[3],c),(a+cl[0],c)]
        return [g.map_oval(x,y,level+(x-mid_s)*slope_s+(y-mid_d)*slope_d) for x,y in pts]
    top=ring(e,height)
    mid=ring(0,height-e*.55)
    bottom=ring(0,-.505)
    n=8
    faces=[tuple(range(n)),tuple(reversed(range(2*n,3*n)))]
    for k in (0,n):
        for i in range(n):
            j=(i+1)%n;faces.append((k+j,k+i,k+i+n,k+j+n))
    return top+mid+bottom,faces,{'gap_m':gap,'bevel_m':e,'height_m':height,'bottom_visual_only_m':-.505}

def build():
    rng=random.Random(841996)
    model=g.Scene("cp5")
    # Copy only unchanged two crepidoma bands exactly (same function,
    # parameters and original paving_0 material).
    model.continuous_band(-.3,.45,-.24,0,"paving_0")
    model.continuous_band(.45,.90,-.43,-.24,"paving_0")
    widths=[];gaps=[];bevels=[];heights=[];samples=[]
    for row,(d0,d1) in enumerate(zip(ROWS,ROWS[1:])):
        # The whole curved ring is subdivided into known 80 arch-axis
        # sectors. Inside each, irregular inferred parallel joints stagger
        # per row and absorb local curvature; no sliver filler tiles.
        for i in range(g.BAYS):
            s0=(i-.50)*g.PITCH;s1=s0+g.PITCH
            az=(g.map_oval(s0+g.PITCH*.5,d1,0),g.map_oval(s0+g.PITCH*.5,d0,0))
            # Use curved sector chord length as approximate physical width.
            corners=(g.map_oval(s0,(d0+d1)/2,0),g.map_oval(s1,(d0+d1)/2,0))
            actual=g.norm(g.sub(*corners))
            n=max(4,round(actual/(1.31 if row%2 else 1.42)))
            weights=[rng.uniform(.83,1.19) for j in range(n)]
            # A compensation width is replaced by a slightly narrower
            # but not tiny end unit, keeping broad dressed blocks.
            if row%2:weights[0]*=.83;weights[-1]*=1.11
            cuts=[s0];total=sum(weights)
            for q in weights:cuts.append(cuts[-1]+q*g.PITCH/total)
            cuts[-1]=s1
            for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
                vs,fs,info=box_surface(a,b,d0,d1,rng)
                # Color range controlled by per-slab material grouping.
                material="paving_"+str(rng.choices(range(7),weights=[1,2,3,4,3,2,1])[0])
                model.mesh[material].indexed(vs,fs)
                w=g.norm(g.sub(g.map_oval(a,(d0+d1)*.5,GRADE),g.map_oval(b,(d0+d1)*.5,GRADE)))
                widths.append(w);gaps.append(info['gap_m']);bevels.append(info['bevel_m']);heights.append(info['height_m'])
                # Fixed independent sparse center and same seam rays. Test
                # straight traversals including through joints.
                if i%5==1 and j==n//2:
                    samples.append({'kind':'center','position_m':g.map_oval((a+b)/2,(d0+d1)/2,1.22)})
                    samples.append({'kind':'side_joint','position_m':g.map_oval(b,(d0+d1)/2,1.22)})
                    samples.append({'kind':'row_joint','position_m':g.map_oval((a+b)/2,d1,1.22)})
    stats={k:v.stats() for k,v in model.mesh.items()}
    assert len(widths)>5000
    assert .75<min(widths) and max(widths)<2.0
    assert ROWS[0]==INNER and ROWS[-1]==OUTER
    for b in model.mesh.values():
        for q in b.v:assert all(isfinite(x) for x in q)
        for f in b.f:assert len(f)>=3 and all(0<=i<len(b.v) for i in f)
    audit={'selected':False,'phase':'Flavian Colosseum terrace — near 84 CE; no exact wear reconstruction',
           'material':'Travertine exterior respect area supported, exact visible slab pattern and inferred exposed thickness',
           'row_width_m': [round(b-a,4) for a,b in zip(ROWS,ROWS[1:])],
           'width_min_max_m':[min(widths),max(widths)],
           'surface_height_m':[min(heights),max(heights)],
           'joint_min_max_m':[min(gaps),max(gaps)],'bevel_min_max_m':[min(bevels),max(bevels)],
           'physical_slabs':len(widths),'mesh_stats':stats,
           'vertices':sum(v['vertices'] for v in stats.values()),
           'triangles':sum(v['triangles'] for v in stats.values()),
           'probe_count':len(samples),'probe_specs':samples,
           'historic_block_thickness_measured_for_outer_respect_area':False}
    return model.mesh,audit

def cameras():
    s=44.70*g.PITCH
    return [
      {'name':'terrace-ground-pilot','position':g.walk_point(s,6.7),
       'look_at':g.map_oval(s+9.6,2.6,.25),'fov':78},
      {'name':'terrace-ground-translated','position':g.walk_point(s+2.,6.7),
       'look_at':g.map_oval(s+11.6,2.6,.25),'fov':78},
    ]
if __name__=='__main__':
    _,a=build();print(json.dumps(a,indent=2))
