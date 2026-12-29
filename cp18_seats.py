"""Source-relative wedge seats, independent of CP17 baseline.

Taylor/Cresy Plate CXXIX fragments V/W show shallow rear thickness
and flat front bearing shelf, not a projecting decorated nosing.
The observed fragments were sunk at stair access; applying the
bearing form to ordinary row blocks is an explicit hypothesis.
"""
import cp17_cavea as c
import geometry as g
import math
# Pixel-traced horizontal projection from the original low-resolution
# archival scan; no confidence claimed in absolute dimensions.
FRAGMENTS={
 'V':{'front':41,'break':178,'rear':519,'flat_bearing_fraction':137/478},
 'W':{'front':40,'break':106,'rear':515,'flat_bearing_fraction':66/475},
}
REAR_THICKNESS_FRACTION=.23 # cross-section relative, inferred approximation
FRONT_BEDDING_JOINT=.008 # inferred workmanship, not measured
ARRIS=.005 # unchanged CP17 top 5mm bevel
def prism(batch,t0,t1,q0,profile):
    # Profile in metres (q offset,z). Faces of both end caps and sides.
    p=[c.point(t,q0+q,z) for t in (t0,t1) for q,z in profile]
    n=len(profile)
    f=[tuple(range(n)),tuple(reversed(range(n,2*n))),
       *((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))]
    def volume():
        o=p[0]
        return sum(sum(x*y for x,y in zip(g.sub(p[x0],o),g.cross(g.sub(p[x1],o),g.sub(p[x2],o))))/6
              for face in f for x0,x1,x2 in [(face[0],face[i],face[i+1]) for i in range(1,len(face)-1)])
    if volume()<0:f=[tuple(reversed(face)) for face in f]
    assert volume()>0
    batch.indexed(p,f)

class ProfileBuilder(c.Builder):
    in_seat=False
    def split(self,*args,**kwargs):
        self.in_seat=kwargs.get('label')=='seat_blocks'
        try:return super().split(*args,**kwargs)
        finally:self.in_seat=False
    def block(self,t0,t1,q0,q1,z0,z1,mat,bevel=.005,gap=.002):
        if not(self.in_seat and mat.startswith('cavea_marble_')):
            return super().block(t0,t1,q0,q1,z0,z1,mat,bevel,gap)
        d=q1-q0;h=z1-z0;r=(c.A+c.B+q0+q1)/2
        a,b=t0+gap/r,t1-gap/r
        # V/W bearing variants alternate deterministically by sector.
        # Original top bounds and seeded ray joint identities retained.
        f=FRAGMENTS['V' if self.seat_sector_i%2 else 'W']['flat_bearing_fraction']
        qf=d*f
        zf=z0+FRONT_BEDDING_JOINT;zr=z1-h*REAR_THICKNESS_FRACTION
        # Rear slope continues the original virtually planar support;
        # bevel the exposed top front and rear arris at unchanged scale.
        body=[(0,zf),(qf,zf),(d,zr),(d,z1-ARRIS),(d-ARRIS,z1),
              (ARRIS,z1),(0,z1-ARRIS)]
        # Recessed bearing backing closes the true void underneath the
        # wedge. Its upper surface tracks the source-derived underside.
        # Front recess creates a restrained physical masonry bed joint.
        core=[(FRONT_BEDDING_JOINT,z0),(d,z0),(d,zr),(qf,zf),
              (FRONT_BEDDING_JOINT,zf)]
        prism(self.mesh[mat],a,b,q0,body)
        prism(self.mesh['cavea_core'],t0,t1,q0,core)
        self.count['source_relative_wedge_seats']+=1
        self.count['closed_seat_bearing_cores']+=1

def build():
    # Do not modify any process-wide baseline class after builder returns.
    old=c.Builder;c.Builder=ProfileBuilder
    try:m,q=c.build()
    finally:c.Builder=old
    q['seat_profile_is_hypothesis']=True
    q['source_fragments_trace']=FRAGMENTS
    q['rear_thickness_fraction_approx']=REAR_THICKNESS_FRACTION
    q['front_bedding_recess_m_inferred']=FRONT_BEDDING_JOINT
    assert q['count']['source_relative_wedge_seats']==q['count']['seat_blocks']
    assert q['count']['closed_seat_bearing_cores']==q['count']['seat_blocks']
    return m,q
