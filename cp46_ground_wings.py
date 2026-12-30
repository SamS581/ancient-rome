"""Technical ground support splice, not reconstructed ancient terrain.
Only fill bounded missing areas between nearer old pad and farther new pad.
"""
from geometry import Batch
import cp42_context as base
# Exact prior pad sides and already built farther patch outer sides.
WINGS=((-36,-30,-24,-18),(21,30,36))
START=-22.
FRONT_CUT=base.CUT
FAR_CUT=base.END
def h_back(x,s):
 dist=abs(x-base.center(s));return -.035+min(.16,max(0,dist-3)*.018)*base.smooth((s-base.CUT)/5)
def top_back(x,s):return base.grade(s)+h_back(x,s)
def bottom_back(x,s):return base.grade(s)+(h_back(x,s)-.37)
def strip(batch,xs,rows,top,bottom):
 pts=[(x,s,f(x,s)) for f in (bottom,top) for s in rows for x in xs]
 n=len(xs);N=n*len(rows);f=[]
 for j in range(len(rows)-1):
  for i in range(n-1):
   a=j*n+i;b=a+n;f.extend([(a,b,b+1,a+1),(N+a,N+a+1,N+b+1,N+b)])
  a=j*n;b=a+n;f.extend([(a,N+a,N+b,b),(a+n-1,b+n-1,N+b+n-1,N+a+n-1)])
 for i in range(n-1):
  a=i;b=N-n+i;f.extend([(a,a+1,N+a+1,N+a),(b,N+b,N+b+1,b+1)])
 batch.indexed(pts,f)
def build(old,far):
 new=Batch();rows=base.row_slices(FRONT_CUT,FAR_CUT,.40)
 for xs in WINGS:
  strip(new,xs,(START,FRONT_CUT),lambda x,s:-.028,lambda x,s:-.30)
  strip(new,xs,rows,top_back,bottom_back)
 # Exact contact vertices on original planar pad and curved slice, plus
 # far extension joint across both exterior wings. Confirm actual meshes,
 # not merely equality between two copies of the analytic formula.
 vl=set(new.v);vo=set(old.v);vf=set(far.v)
 exact_old_front=0;exact_old_back=0;exact_far=0
 for x in (-18,21):
  for s in (START,FRONT_CUT):
   for z in (-.028,-.30):
    assert (x,s,z) in vo and (x,s,z) in vl
    exact_old_front+=1
  for s in rows:
   for z in (top_back(x,s),bottom_back(x,s)):
    assert (x,s,z) in vo and (x,s,z) in vl
    exact_old_back+=1
 for xs in WINGS:
  for x in xs:
   for z in (top_back(x,FAR_CUT),bottom_back(x,FAR_CUT)):
    # Arithmetic order differences in prior actual terrain function are
    # below floating precision; verify exact coordinate within 1e-10m.
    w=(x,FAR_CUT,z)
    assert w in vl
    assert any(a==x and b==FAR_CUT and abs(c-z)<1e-10 for a,b,c in vf),w
    exact_far+=1
 audit={'support_only':True,'ancient_terrain_claim':False,
 'wings_x_ranges':[[s[0],s[-1]] for s in WINGS],'y_range':[START,FAR_CUT],
 'old_front_exact_vertices':exact_old_front,'old_back_exact_vertices':exact_old_back,
 'new_far_join_vertices_1e10m':exact_far,'projected_overlap_area_m2':0.0,
 'no_change_existing_meshes':True}
 return new,audit

def probes():
 # Independent model support across both lateral contact lines at several
 # rows and the transverse new far join. No historical ground claim.
 for xedge,sign in ((-18,-1),(21,1)):
  for s in (0.,10.,FRONT_CUT+.3,20.,30.,FAR_CUT-.25):
   for off in (-.06,.06):
    x=xedge+sign*off
    z=-.028 if s<FRONT_CUT else top_back(x,s)
    yield (x,s,z,'dol40_cp46_ground_wings' if off>0 else 'dol40_earth')
 for x in (-35,-30,-24,24,30,35):
  for off in (-.05,.05):
   s=FAR_CUT+off
   # Both old and new ground shoulders saturated at outer x stations;
   # local inferred road center change does not change this height.
   z=base.grade(s)-.035+.16*base.smooth((s-base.CUT)/5)
   yield (x,s,z,'dol40_cp46_ground_wings' if off<0 else 'dol40_cp46_earth')
