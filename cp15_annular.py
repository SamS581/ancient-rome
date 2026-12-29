"""Source-scaled two outer annular corridors, experimental reconstruction.

Taylor/Cresy 1822 plate CXVI relative front offsets, not an ancient survey.
Original CP13 exterior untouched. All inferred elevations, mortar layout,
inner arch dimensions and pilot edge remain explicitly provisional.
"""
import math,json,random
from pathlib import Path
import geometry as g
import cp13_north as n
SOURCE=json.loads((Path(__file__).resolve().parent/'proof/cp15-candidate/plan-anchor.json').read_text())
R1,R2=(float(x) for x in SOURCE['mean_radial_offsets_m'][:2])
THICK=1.95
BACK=R2+THICK+2.80 # provisional closed pilot edge, not fourth corridor
S=n.S
def intervals():
 return [(-R1,-g.THICK),(-R2,-(R1+THICK))]
def relocated_rings(a,cavea=False,spectator_access=False):
 """Reuse all original arch and stone functions; move bearing rings across all tiers together."""
 a.arcades(-R1,levels=3,detail=False)
 a.arcades(-R2,levels=3,detail=False)
 for L in g.LEVELS:
  top=L['z']+L['opening']+.17
  a.continuous_band(-(R2+THICK) if cavea and L['z']>20. else -BACK,-g.THICK,top,top+.28,'vault')
  for d0,d1 in intervals():
   r=(d1-d0)/2
   spring=min(L['z']+L['opening']-g.ARCH_R-.22,top-.28-r)
   a.vault_soffit(d0,d1,spring)
 # Bounded inner wall is not an assertion of the third annular location.
 if spectator_access:
  assert cavea
  import cp20_access as access
  access.cut_provisional_backing_wall(a)
 else:
  a.continuous_band(-BACK-.5,-BACK,-.35,20.8 if cavea else g.ATTIC_Z-.45,'vault')
 a.continuous_band(-BACK-.5,-.1,-.42,-.01,'mortar')
 a.continuous_band(-(R2+THICK) if cavea else -BACK-.5,-.12,g.ATTIC_Z-.35,g.ATTIC_Z-.1,'vault')
def details():
 a=g.Scene('cp5');a.rng=random.Random(159601)
 # Thick physical slab flooring added only beyond the previous CP13
 # floor extent; the seven-bay original CP13 floor stays intact.
 lo,hi=-BACK,-11.0
 extent=3.5*g.PITCH
 rows=math.ceil((hi-lo)/.99)
 cols=math.ceil(2*extent/1.60)
 for j in range(rows):
  d0=lo+(hi-lo)*j/rows;d1=lo+(hi-lo)*(j+1)/rows
  for i in range(cols):
   s0=S-extent+2*extent*i/cols;s1=S-extent+2*extent*(i+1)/cols
   # Existing floor bedding top is -.01 m. New tops .010m, with
   # solid backing and fine arris bevel; use already proven CP13 profile.
   n.Portal(a.mesh).block(s0,s1,d0,d1,-.44,.010,'floor_'+str(a.rng.randrange(7)),join=.001,bevel=.006)
 # Neutral stone substrate at seams, not exposed duplicate slab volume.
 # Structural coverage underneath the whole new section is original
 # continuous-band geometry (same technique as CP13).
 # Actual pier pilasters: on the two faces bounding each corridor,
 # near-lateral mass/taper and impost, clear of radial apertures.
 # Source reports pilasters/architraves, profiles and exact placement
 # here inferred and only first order. No beam across open throat.
 for ring,d in enumerate([0.,-R1,-R2]):
  faces=[d-g.THICK] if ring==0 else [d,d-THICK]
  for face in faces:
   inward=face<d
   sign=-1 if inward else 1
   for i in range(g.BAYS):
    s=(i+.5)*g.PITCH
    # Stone projection stays on the pier, never in opening.
    for w,z0,z1,pro in [( .47,.012,.26,.22),(.39,.26,4.42,.14),(.47,4.42,4.60,.21),(.54,4.60,4.72,.27)]:
     d0,d1=sorted((face,face+pro*sign))
     a.rect(s,-w,w,z0,z1,d0,d1,a.stone(),join=.002)
    a.audit['source_informed_interior_pilaster_profiles']+=1
 # The broad, matte vault plaster itself uses CP13 base material; not
 # fictive historical radiometry or a new paint motif.
 return a.mesh,{'floor_block_count':rows*cols,
    'interior_pilaster_profiles':a.audit['source_informed_interior_pilaster_profiles'],
    'source_front_depths_m':[R1,R2],
    'old_front_depths_m':[5.8,10.3],
    'clear_radial_widths_m':[hi-lo for lo,hi in intervals()],
    'bounded_back_wall_m':BACK,'inferred_unverified_arch_widths':True}
def cameras():
 return [
   {'name':'annular-north-eye','position':g.map_oval(S+.28,-4.2,1.656),'look_at':g.map_oval(S+2.10*g.PITCH,-3.32,3.2),'fov':76},
   {'name':'annular-north-translated','position':g.map_oval(S+2.78,-4.45,1.656),'look_at':g.map_oval(S+2.10*g.PITCH,-3.32,3.2),'fov':76},
   {'name':'annular-second-inside','position':g.map_oval(S+.2,-11.55,1.66),'look_at':g.map_oval(S+1.9*g.PITCH,-10.48,3.1),'fov':76},
 ]
