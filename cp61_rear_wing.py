"""Optional source-bounded near rear portico wing adjoining the CP60 hypothesis.
No replacement of CP60/59/56 geometry, no asserted corner route or rear halls.
"""
from cp54_pacis import *
from cp56_portico_continuity import mesh_prefix,tiles
from cp60_axial_shrine import FRONT,Y0 as SHRINE_Y0,LANDING_FRONT
import math
A=2.75;B=SHRINE_Y0
AXES61=tuple(float(4*i) for i in range(1,10))
# Local x along wing -> world y, local y inward/outward -> world -x from FRONT.
VFR=FRONT-LANDING_FRONT
VREAR=-12.15; WALLBACK=VREAR-.70
WING_ENT=2.10
WING_EAVE=TOP+WING_ENT
ATTIC_H=4.0
# Original CP56 source column construction used unchanged, separate batches.
def transform(q):
 return (FRONT-q[1],q[0],q[2])
def slab(p,name,a,b,y0,y1,z0,z1):
 p.box(name,a,b,y0,y1,z0,z1)
def wing_geometry(attic=False):
 w=Pacis()
 # New localized pad beyond old x73 coverage, only under wing and y<35,
 # local coords rotated from source-relative axes. Abuts old pad at x73
 # and shrine ground at y35, no existing ground overlap.
 w.box('ground_extra',A,35.,FRONT-78.4,FRONT-73.,-.36,0.)
 # Roof/wing far end omitted at old corner tread plane to preserve existing
 # geometry; no claims that this incomplete end is an ancient opening.
 w.box('platform_bedding',A,B,WALLBACK,VFR,-.02,PLATFORM-.055)
 tiles(w,'marble_floor',A,B,VREAR,VFR,PLATFORM-.055,PLATFORM,dx=1.18,dy=1.18)
 for i in range(5):
  v1=VFR+(5-i)*RUN;v0=v1-RUN;z=(i+1)*RISER
  w.box('stair_backing',A,B,v0,v1,-.02,z-.04)
  for j in range(math.ceil((B-A)/1.18)):
   y0=A+j*1.18;y1=min(B,y0+1.18)
   if y1-y0>.006:w.box('white_stair_tread',y0+.002,y1-.002,v0,v1,z-.04,z)
 for y in AXES61:w.column(y)
 # Actual source backing wall and representative physical marble cladding,
 # differentiated bands not exact ancient pattern. No rear rooms or doors.
 w.box('rear_tuff_wall',A,B,WALLBACK,VREAR-.12,PLATFORM-.055,WING_EAVE)
 w.box('white_wall_bed',A,B,VREAR-.12,VREAR,PLATFORM-.055,PLATFORM)
 for ya,yb in zip(AXES61,AXES61[1:]):
  pa=ya+.53;pb=yb-.53
  for k in range(3):
   z0=PLATFORM+.25+k*2.5;z1=min(TOP-.12,z0+2.48)
   w.panel('rear_panel_yellow' if k==1 else 'rear_panel_white',pa,pb,VREAR-.12,VREAR,z0,z1)
  w.box('wall_plinth',pa-.06,pb+.06,VREAR-.12,VREAR+.04,PLATFORM,PLATFORM+.25)
 # Complete end half-bays with source-compatible neutral marble, no false door.
 for pa,pb in ((A,AXES61[0]-.53),(AXES61[-1]+.53,B)):
  if pb-pa>.08:
   for k in range(3):
    z0=PLATFORM+.25+k*2.5;z1=min(TOP-.12,z0+2.48)
    w.panel('rear_panel_white' if k!=1 else 'rear_panel_yellow',pa,pb,VREAR-.12,VREAR,z0,z1)
 for y in AXES61:
  w.box('pilaster_base',y-.62,y+.62,VREAR-.12,VREAR+.25,PLATFORM,PLATFORM+BASE)
  w.box('flat_pilaster_white',y-.45,y+.45,VREAR-.12,VREAR+.19,PLATFORM+BASE,TOP-CAP)
  w.box('flat_pilaster_cap',y-.61,y+.61,VREAR-.12,VREAR+.30,TOP-CAP,TOP)
 # Direct paper's 2.10m entablature from clamp rows (alternate 1.7m),
 # band distribution inferred, no unknown sculptural panel.
 bands=[(-.60,.60,0,.23,'architrave'),(-.64,.64,.23,.50,'architrave'),(-.70,.70,.50,.84,'architrave'),(-.61,.61,.84,1.56,'frieze'),(-.75,.75,1.56,1.68,'cornice'),(-.84,.84,1.68,1.81,'cornice'),(-.98,.98,1.81,2.10,'cornice')]
 for ya in (0,VREAR+.14):
  for d0,d1,h0,h1,n in bands:w.box('white_'+n,A,B,ya+d0,ya+d1,TOP+h0,TOP+h1)
  for i in range(math.ceil((B-A)/.245)):
   a=A+.12+i*.245
   if a+.11<=B:w.box('white_dentils',a,a+.11,ya+.57,ya+.81,TOP+1.67,TOP+1.82)
 # Roof structure: source Tucci wooden shallow vault (official alternate
 # flat ceiling), not literal source exact profile. Attic independent choice.
 for k in range(28):
  t0=k/28;t1=(k+1)/28
  v0=VREAR+t0*(-VREAR);v1=VREAR+t1*(-VREAR)
  z0=TOP+1.35+1.48*math.sin(math.pi*t0);z1=TOP+1.35+1.48*math.sin(math.pi*t1)
  w.mesh['wood_ceiling'].indexed([(A,v0,z0),(B,v0,z0),(B,v1,z1),(A,v1,z1),(A,v0,z0+.12),(B,v0,z0+.12),(B,v1,z1+.12),(A,v1,z1+.12)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 for a in AXES61:w.box('wood_tie_beams',a-.10,a+.10,VREAR+.2,-.2,TOP+1.20,TOP+1.47)
 # Roof shell sits above curved ceiling. Front eave/coping no undocumented
 # sculptural motif. Optional disputed 4m attic conceals roof.
 RE= WING_EAVE+.14;RIDGE=WING_EAVE+2.18
 for v0,v1,z0,z1 in [(VREAR-.91,VREAR/2,RE,RIDGE),(VREAR/2,.98,RIDGE,RE)]:
  w.mesh['roof_tile_underlay'].indexed([(A,v0,z0),(B,v0,z0),(B,v1,z1),(A,v1,z1),(A,v0,z0+.16),(B,v0,z0+.16),(B,v1,z1+.16),(A,v1,z1+.16)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 # Actual timber eave bearings meet both roof-shell slope and masonry;
 # do not float the roof above the source entablature/wall.
 def roof_z(v):
  if v<=VREAR/2:return RE+(RIDGE-RE)*(v-(VREAR-.91))/((VREAR/2)-(VREAR-.91))
  return RE+(RIDGE-RE)*(.98-v)/(.98-VREAR/2)
 for v0,v1 in ((-.18,.18),(VREAR-.64,VREAR-.28)):
  q=[(A,v0,WING_EAVE),(B,v0,WING_EAVE),(B,v1,WING_EAVE),(A,v1,WING_EAVE),(A,v0,roof_z(v0)),(B,v0,roof_z(v0)),(B,v1,roof_z(v1)),(A,v1,roof_z(v1))]
  w.mesh['wood_eave_support'].indexed(q,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 if attic:
  # Optional disputed source attic coverage only; no statue/relief claims.
  w.box('attic_plain',A,B,-.54,.54,WING_EAVE,WING_EAVE+ATTIC_H)
  w.box('attic_coping',A,B,-.70,.70,WING_EAVE+ATTIC_H,WING_EAVE+ATTIC_H+.14)
 return w
def extend_rearwing(p,attic=False):
 before={n:(len(b.v),len(b.f),mesh_prefix(b,len(b.v),len(b.f))) for n,b in p.mesh.items()}
 assert len(AXES61)==9 and all(abs(v-u-4)<1e-9 for u,v in zip(AXES61,AXES61[1:]))
 assert AXES61[0]-.665>A and AXES61[-1]+.665<B
 assert FRONT-.665>LANDING_FRONT
 w=wing_geometry(attic)
 for name,b in w.mesh.items():
  p.mesh['cp61_'+name].indexed([transform(q) for q in b.v],b.f)
 old={n:len(p.mesh[n].v)==nv and len(p.mesh[n].f)==nf and mesh_prefix(p.mesh[n],nv,nf)==h for n,(nv,nf,h) in before.items()}
 assert all(old.values())
 p.audit.update({'cp61_wing_hypothesis':True,'cp61_attic_hypothesis':attic,'prior_meshes_exact_cp61':old,'source_total_axes_including_existing_corner':10,'modeled_new_axes_m':AXES61,'source_pitch_m':4.,'source_nominal_span_m':36.,'source_inferred_wing_depth_m':12.15,'source_entablature_height_m':WING_ENT,'source_attic_alternative_m':ATTIC_H,'bounded_wing_extent_m':[A,B],'source_scope61':'near rear wing only, old corner gap deliberately unresolved; 2.1m entablature source hypothesis, disputed attic separate flag, no rear rooms or connected route','mesh_stats':{n:b.stats() for n,b in p.mesh.items()}})
 return p
if __name__=='__main__':
 from cp55_mature import replant
 from cp56_portico_continuity import extend
 from cp59_transverse_front import extend_front
 from cp60_axial_shrine import extend_shrine
 print(json.dumps(extend_rearwing(extend_shrine(extend_front(extend(replant(Pacis().build()))))).audit,indent=2))
