"""Bounded source-informed vomitoria in two reconstructed cavea levels.

Original Taylor/Cresy record describes middle and third 16 stairs plus
20 access openings in upper wall. Section-relative row placement is an
inference, not surveyed original location or continuous route.
"""
import cp17_cavea as c
import geometry as g
import math
LEVELS=(21,35) # section-relative approximate opening foot row
CUT_ROWS=6 # rise over 6*17in allows head beneath seat slope
SIDE=.0027
ROOF_HEAD=2.25
ROOF_DEPTH=1.20
UPPER_OPENINGS=20
UPPER_HALF=.013
ZBASE=c.ARENA_Z+c.PODIUM_HEIGHT+c.PODIUM_RISE
def portal(row):
    return c.PODIUM_WIDTH+row*c.TREAD,ZBASE+row*c.RISE
def cut_level(row):
    return next((j for j in LEVELS if j<=row<j+CUT_ROWS),None)
def floor_target(row):
    return portal(row)[1]
class AccessBuilder(c.Builder):
    def cavea(self):
        pitch=g.TAU/c.AISLES
        # Same CP17 deterministic stone divisions, rows, and all original
        # seat midpoint identities. Replace only aisle treads at recesses.
        for j in range(c.ROWS):
            q0=c.PODIUM_WIDTH+j*c.TREAD;q1=q0+c.TREAD
            z=ZBASE+(j+1)*c.RISE
            for i in range(c.AISLES):
                center=i*pitch
                a=center+c.AISLE_HALF;b=center+pitch-c.AISLE_HALF
                self.split(a,b,q0,q1,z-c.RISE-.045,z-c.RISE-.012,'cavea_core',span=2.,bevel=0.,gap=0.,label='cavea_seat_bedding')
                self.split(a,b,q0,q1,z-c.RISE-.012,z,'cavea_marble_',span=1.12,label='seat_blocks')
                if cut_level(j) is not None:
                    self.count['replaced_aisle_treads']+=2
                    continue
                for k in (0,1):
                    lo=q0+c.TREAD*k/2;hi=lo+c.TREAD/2;zt=ZBASE+j*c.RISE+c.RISE*(k+1)/2
                    self.block(center-c.AISLE_HALF,center+c.AISLE_HALF,lo,hi,zt-c.RISE*.5-.06,zt,'cavea_marble_2',.005,.001)
                    self.count['aisle_treads']+=1
        for row in LEVELS:
            q,z=portal(row)
            L=CUT_ROWS*c.TREAD
            for i in range(c.AISLES):
                center=i*pitch;a=center-c.AISLE_HALF;b=center+c.AISLE_HALF
                # The flat cut descends behind the arena-facing aisle.
                # Actual cheek walls and closed support, not a black plane.
                for j in range(CUT_ROWS):
                    lo=q+c.TREAD*j;hi=q+c.TREAD*(j+1)
                    self.block(a,b,lo,hi,z-.25,z,'cavea_marble_2',0,0)
                    ztop=z+c.RISE*(j+1)
                    for t0,t1 in ((a,a+SIDE),(b-SIDE,b)):
                        self.block(t0,t1,lo,hi,z-.1,ztop,'cavea_marble_1',.003,0)
                # Covered, bounded corridor just beyond the mouth.
                # Truncated after 1.2m; no inferred access to the outer rings.
                end=q+L
                self.block(a,b,end,end+ROOF_DEPTH,z-.25,z,'cavea_marble_2',0,0)
                for t0,t1 in ((a,a+SIDE),(b-SIDE,b)):
                    self.block(t0,t1,end,end+ROOF_DEPTH,z-.1,z+ROOF_HEAD+.18,'cavea_core',0,0)
                self.block(a,b,end,end+ROOF_DEPTH,z+ROOF_HEAD,z+ROOF_HEAD+.18,'cavea_core',0,0)
                self.block(a,b,end+ROOF_DEPTH-.10,end+ROOF_DEPTH,z,z+ROOF_HEAD,'cavea_core',0,0)
                self.block(a,b,end-.12,end+.10,z+ROOF_HEAD-.08,z+ROOF_HEAD+.18,'cavea_marble_1',.004,0)
                self.count['bounded_recessed_vomitoria']+=1
        # 20 rectangular upper wall access mouths recorded in archival text.
        # Positions evenly distributed in ellipse: exact phase uncertain.
        q=c.TOP_Q;z=c.TOP_Z;top=z+c.TOP_WALL_H
        for i in range(UPPER_OPENINGS):
            center=g.TAU*i/UPPER_OPENINGS;a=center-UPPER_HALF;b=center+UPPER_HALF
            # Build separated wall bays around aperture without fake dark panels.
            after=center+g.TAU/UPPER_OPENINGS-UPPER_HALF
            for j in range(16):
                t0=b+(after-b)*j/16;t1=b+(after-b)*(j+1)/16
                self.block(t0,t1,q,q+.36,z-.12,top,'cavea_core',0,0)
                self.block(t0,t1,q-.05,q+.39,top-.14,top,'cavea_marble_1',.003,.001)
            self.block(a,b,q,q+.36,z+2.75,top,'cavea_core',0,0)
            self.block(a,b,q-.05,q+.39,top-.14,top,'cavea_marble_1',.003,.001)
            # Two steps in bounded doorway depth only; no guessed route beyond.
            for j in range(2):
                lo=q-.28+.28*j;hi=q-.28+.28*(j+1);zt=z+c.RISE*(j+1)/2
                self.block(a,b,lo,hi,z-.12,zt,'cavea_marble_2',.004,0)
            self.count['upper_wall_openings']+=1
            self.count['upper_threshold_treads']+=2

def build():
    b=AccessBuilder();b.floor();b.gates_and_podium();b.cavea()
    # Metadata mirrors CP17 but altered count is explicit.
    stats={k:v.stats() for k,v in b.mesh.items()}
    m=b.mesh
    q={'source_shoulder_clear_axes_m':list(c.SHOULDER),'inferred_arena_axes_m':[2*c.A,2*c.B],
       'arena_z_inferred':c.ARENA_Z,'podium_width_m':c.PODIUM_WIDTH,'podium_height_proposed_m':c.PODIUM_HEIGHT,
       'row_tread_m':c.TREAD,'row_rise_m':c.RISE,'modeled_cavea_rows':c.ROWS,
       'historical_row_estimate_approx':48,'predicted_joint_midpoints_from_original_stone_layout':b.predicted_joint_midpoints,
       'row_slope_deg':math.degrees(math.atan(c.RISE/c.TREAD)),
       'count':dict(b.count),'mesh_stats':stats,
       'vertices':sum(v['vertices'] for v in stats.values()),
       'triangles':sum(v['triangles'] for v in stats.values())}
    assert b.count['aisle_treads']+b.count['replaced_aisle_treads']==c.ROWS*c.AISLES*2
    assert b.count['bounded_recessed_vomitoria']==len(LEVELS)*c.AISLES
    q.update({'section_relative_portal_rows':list(LEVELS),'cut_rows_per_mouth':CUT_ROWS,
              'roof_head_m_inferred':ROOF_HEAD,'bounded_corridor_depth_m':ROOF_DEPTH,
              'upper_openings_source_count':20,'exact_portal_position_or_full_route_claim':False})
    return m,q
def cameras():
    t=5*g.TAU/c.AISLES
    q,z=portal(LEVELS[0])
    return [{'name':'spectator-landing-eye','position':c.point(t,q+.7,z+1.65),'look_at':(10.,-12.,7.),'fov':82},
            {'name':'spectator-landing-translated','position':c.point(t,q+2.7,z+1.65),'look_at':(10.,-12.,7.),'fov':82}]
def test_probes():
    # centers for all bounded openings. Actual ray verify eye height,
    # head/shoulder and support; not complete public navigation.
    for row in LEVELS:
        q,z=portal(row)
        for i in range(c.AISLES):
            t=i*g.TAU/c.AISLES
            for j in range(12):
                d=q+.15+j*(CUT_ROWS*c.TREAD+ROOF_DEPTH-.35)/11
                yield row,i,t,d,z

def expected_upper_backing_openings():
    """Independently intersect original upper-gallery rays with both modeled
    faces of new upper wall, then test angular gap; no observed IDs used."""
    import cp15_annular as survey
    result=[]
    height=g.LEVELS[2]['z']+1.8
    assert c.TOP_Z<height<c.TOP_Z+2.75
    for i in range(g.BAYS):
        p=g.map_oval(i*g.PITCH,1.4,height)
        v=g.sub(g.map_oval(i*g.PITCH,-survey.BACK-1,height),p)
        intersection=[]
        for q in (c.TOP_Q,c.TOP_Q+.36):
            A=c.A+q;B=c.B+q
            aa=(v[0]/A)**2+(v[1]/B)**2
            bb=2*(p[0]*v[0]/A**2+p[1]*v[1]/B**2)
            cc=(p[0]/A)**2+(p[1]/B)**2-1
            t=(-bb-math.sqrt(bb*bb-4*aa*cc))/(2*aa)
            assert 0<=t<=1
            x,y=p[0]+v[0]*t,p[1]+v[1]*t
            theta=math.atan2(y/B,x/A)%g.TAU
            intersection.append(abs(math.remainder(theta,g.TAU/UPPER_OPENINGS)))
        if max(intersection)<UPPER_HALF:
            result.append({'original_ray_id':i,'face_angular_deltas_rad':intersection,'ray_z_m':height})
    return result

def expected_upper_threshold_overlap():
    """Exact prior stair midpoint identities inside new first upper tread.
    Independently predicted from angular and radial design bounds."""
    result=[]
    q0=c.TOP_Q-.28;q1=c.TOP_Q
    for j in range(c.ROWS):
        if cut_level(j) is not None:continue
        for i in range(c.AISLES):
            t=g.TAU*i/c.AISLES
            delta=abs(math.remainder(t,g.TAU/UPPER_OPENINGS))
            if delta>=UPPER_HALF:continue
            for k in (0,1):
                d=c.PODIUM_WIDTH+(j+.25+.5*k)*c.TREAD
                if q0<d<q1:
                    result.append({'row':j,'wedge':i,'tread':k,'q_m':d,
                        'angle_delta_rad':delta,'expected_actual_z_m':c.TOP_Z+c.RISE/2})
    return result

def backing_cut_intervals():
    """Physical lower provisional CP15 backing wall slots for upper passage.
    Determine original outer-ellipse arc intervals whose faces overlap
    the new CP20 aperture in the separate cavea ellipse frame.
    """
    import cp15_annular as survey
    from bisect import bisect_right
    def cavea_coord(t,d):
        n=g.unit((math.cos(t)/g.A,math.sin(t)/g.B,0.))
        x=g.A*math.cos(t)+n[0]*d;y=g.B*math.sin(t)+n[1]*d
        lo,hi=0.,c.TOP_Q+2.
        for _ in range(48):
            q=(lo+hi)/2
            if (x/(c.A+q))**2+(y/(c.B+q))**2>1:lo=q
            else:hi=q
        q=(lo+hi)/2
        theta=math.atan2(y/(c.B+q),x/(c.A+q))
        return theta,q
    def root(target,d):
        lo,hi=target-.10,target+.10
        for _ in range(45):
            mid=(lo+hi)/2
            theta,q=cavea_coord(mid,d)
            if math.remainder(theta-target,g.TAU)<0:lo=mid
            else:hi=mid
        return (lo+hi)/2
    def arc(t):
        turns=math.floor(t/g.TAU)
        u=t-turns*g.TAU
        i=bisect_right(g.TS,u)-1
        return turns*g.PERIMETER+g.SS[i]+(g.SS[i+1]-g.SS[i])*(u-g.TS[i])/(g.TS[i+1]-g.TS[i])
    ranges=[]
    for i in range(c.AISLES):
        center=i*g.TAU/c.AISLES
        # Union of both wall faces' portal edges; 2mm geometric
        # clearance avoids coincident boundary surfaces and overlap.
        d0,d1=-survey.BACK-.5,-survey.BACK
        t0=min(root(center-c.AISLE_HALF,d) for d in (d0,d1))
        t1=max(root(center+c.AISLE_HALF,d) for d in (d0,d1))
        lo,hi=arc(t0)-.002,arc(t1)+.002
        ranges.append({'wedge':i,'arc_lo_m':lo,'arc_hi_m':hi})
    return ranges

def cut_provisional_backing_wall(scene):
    """Keep entire backing below new upper passage floor, cut 16 slots
    only through its existing upper 0.884m where crossing the passage.
    The wall was provisional CP15, not measured historical fabric.
    """
    import cp15_annular as survey
    z=portal(LEVELS[1])[1]-.02
    end=20.8
    intervals=[]
    for q in backing_cut_intervals():
        lo,hi=q['arc_lo_m'],q['arc_hi_m']
        if lo<0:intervals.extend([(0.,hi),(lo+g.PERIMETER,g.PERIMETER)])
        elif hi>g.PERIMETER:intervals.extend([(lo,g.PERIMETER),(0.,hi-g.PERIMETER)])
        else:intervals.append((lo,hi))
    intervals.sort()
    d0,d1=-survey.BACK-.5,-survey.BACK
    # Entire lower structure identical. Original ring segment spacing
    # maintained away from new doorway cuts.
    scene.continuous_band(d0,d1,-.35,z,'vault')
    for i in range(g.BAYS*3):
        a=i*g.PERIMETER/(g.BAYS*3);b=(i+1)*g.PERIMETER/(g.BAYS*3)
        cuts=sorted(set([a,b]+[x for lo,hi in intervals for x in (lo,hi) if a<x<b]))
        for lo,hi in zip(cuts,cuts[1:]):
            mid=(lo+hi)/2
            if any(a<=mid<=b for a,b in intervals):continue
            scene.annulus(lo,hi,d0,d1,z,end,'vault')
