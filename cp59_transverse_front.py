"""CP59 bounded NW transverse facade, late-Flavian interpretation. Source bounds
are architectural not surveyed in CP56 relative coordinates. No entrance claim.
"""
from cp54_pacis import *
from cp56_portico_continuity import mesh_prefix,tiles
import math
# Tucci 2017 pp29,57: 22 smooth africano columns across approx 105.9m centers.
PITCH_FRONT=105.9/21
AXES_FRONT=tuple(3.55+i*PITCH_FRONT for i in range(8))
XW=-37.75; XC=-36.75; YMIN=2.75; YMAX=AXES_FRONT[-1]+PITCH_FRONT/2
PAVE_X=XW+12.; Z=.04; H=11.88; EH=1.75; HT=Z+H+EH
CAM59={'front-corner-eye':((-15.5,15.5,1.65),(-37.,12.0,5.6)),'front-corner-translated':((-13.5,15.5,1.65),(-35.,12.0,5.6))}
# Profile height inferred from Tucci's proposed 40RF total; alternative official
# 15.4m total architectural order is not depicted. Cap/base section inferred.
def col(p,y):
 a=Z+.80; b=Z+H-1.30
 p.box('cp59_white_base_plinth',XC-.80,XC+.80,y-.80,y+.80,Z,Z+.15)
 p.lathe('cp59_white_base',XC,y,[(Z+.15,.72,0),(Z+.20,.76,0),(Z+.30,.76,0),(Z+.40,.66,0),(Z+.48,.63,0),(Z+.54,.69,0),(Z+.64,.69,0),(a,.60,0)],segments=96)
 p.lathe('cp59_africano_core',XC,y,[(a,.53,0),(b,.46,0)],segments=64)
 for k in range(4):
  lo=k/4;hi=(k+1)/4;prof=[]
  for j in range(7):
   t=lo+(hi-lo)*j/6;zz=a+(b-a)*t+(.001 if k and j==0 else -.001 if k<3 and j==6 else 0)
   r=.60-.07*t+.014*math.sin(math.pi*t);prof.append((zz,r,0))
  p.lathe('cp59_africano_drums',XC,y,prof,segments=96)
 p.lathe('cp59_white_capital_core',XC,y,[(b,.53,0),(b+.08,.57,0),(b+.19,.60,0),(b+.36,.57,0),(b+.79,.68,0),(b+1.03,.78,0),(b+1.15,.84,0)],segments=96)
 # Representative acanthus relief, no copying an exact lost capital.
 pp=Pacis()
 for ring in range(2):
  for k in range(8):pp.capital_leaf(XC,y,b+.12+ring*.34,math.tau*(k+ring*.5)/8,.57+ring*.02,.71+ring*.08,.64,.34)
 leaf=pp.mesh['white_capital_leaf'];p.mesh['cp59_white_capital_leaf'].indexed(leaf.v,leaf.f)
 p.box('cp59_white_abacus',XC-.84,XC+.84,y-.84,y+.84,b+1.15,Z+H)
def extend_front(p):
 before={n:(len(b.v),len(b.f),mesh_prefix(b,len(b.v),len(b.f))) for n,b in p.mesh.items()}
 assert len(AXES_FRONT)==8 and abs(PITCH_FRONT*21-105.9)<1e-9
 # Only near 8 axes, no unsupported entrance locations or full wall. Ground
 # beyond the old pad is only extended under this bounded physical strip.
 p.box('cp59_ground_extension',XW-.75,PAVE_X,35.,YMAX,-.36,0.)
 p.box('cp59_paving_bed',XW,PAVE_X,YMIN,YMAX,0,.025)
 tiles(p,'cp59_white_luni_paving',XW,PAVE_X,YMIN,YMAX,.025,Z,dx=1.18,dy=.94)
 # Join old forecourt without overlaying its step or replacing ground mesh.
 # Front wall had a temporary brick-faced concrete structure 0.75m thick.
 # Peperino blocks on outer (non-court) side; inside finish uncertain.
 p.box('cp59_front_wall_core',XW-.75,XW,YMIN,YMAX,0.,HT)
 for k in range(math.ceil((YMAX-YMIN)/1.2)):
  y0=YMIN+k*1.2;y1=min(YMAX,y0+1.2)
  if y1-y0>.01:
   for j in range(math.ceil(HT/.55)):
    z0=j*.55;z1=min(HT,z0+.55)
    if z1-z0>.01:p.box('cp59_peperino_outer_blocks',XW-.88,XW-.75,y0+.004,y1-.004,z0+.004,z1-.004)
 # Plain wall finish and restrained base only; no undocumented windows,
 # decoration or door claims. Engaged entablature reaches back to wall.
 p.box('cp59_front_inner_finish',XW,XW+.035,YMIN,YMAX,.20,HT-.12)
 p.box('cp59_white_wall_plinth',XW,XW+.13,YMIN,YMAX,Z,.20)
 for y in AXES_FRONT:
  col(p,y)
  # Distinct engaged projections at each axis, not a false second roof.
  for x0,x1,h0,h1 in [(XW,XC+.76,0,.25),(XW,XC+.82,.25,.49),(XW,XC+.88,.49,.71),(XW,XC+.76,.71,1.27),(XW,XC+1.,1.27,1.40),(XW,XC+1.07,1.40,1.53),(XW,XC+1.16,1.53,EH)]:
   p.box('cp59_white_engaged_entablature',x0,x1,y-.87,y+.87,Z+H+h0,Z+H+h1)
 # Continuous wall-side bands join individual projections without overlapping.
 for i in range(len(AXES_FRONT)+1):
  y0=YMIN if i==0 else AXES_FRONT[i-1]+.87
  y1=YMAX if i==len(AXES_FRONT) else AXES_FRONT[i]-.87
  if y1<=y0:continue
  for x1,h0,h1 in [(XW+.15,0,.25),(XW+.18,.25,.49),(XW+.22,.49,.71),(XW+.15,.71,1.27),(XW+.28,1.27,1.4),(XW+.36,1.4,1.53),(XW+.45,1.53,EH)]:
   p.box('cp59_white_wall_entablature',XW,x1,y0,y1,Z+H+h0,Z+H+h1)
 # Exact previous mesh preservation (not merely prefix).
 old_exact={n:len(p.mesh[n].v)==nv and len(p.mesh[n].f)==nf and mesh_prefix(p.mesh[n],nv,nf)==h for n,(nv,nf,h) in before.items()}
 assert all(old_exact.values()); assert AXES_FRONT[0]-.80>=YMIN-1e-10
 p.audit.update({'cp59_front_hypothesis':True,'prior_meshes_exact':old_exact,'source_axes_total':22,'source_center_span_m':105.9,'modeled_near_axes_m':AXES_FRONT,'pitch_m':PITCH_FRONT,'shaft_lower_diameter_m':1.2,'column_order_height_m':H,'inferred_entablature_height_m':EH,'wall_core_m':.75,'source_luni_strip_m':12.,'strip_alternative_m':14.81,'old_pad_end_y_m':35.,'modeled_wall_y_range_m':[YMIN,YMAX],'source_scope':'Late Flavian front wall hypothesis; near eight out of source twenty-two columns, virtual coordinates only; no entrances or route claim','mesh_stats':{n:b.stats() for n,b in p.mesh.items()}})
 return p
if __name__=='__main__':
 from cp55_mature import replant
 from cp56_portico_continuity import extend
 p=extend_front(extend(replant(Pacis().build())));print(json.dumps(p.audit,indent=2))
