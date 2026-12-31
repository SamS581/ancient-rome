"""Bounded optional late-Flavian axial-hall hypothesis, metres.
Tucci 2022 source dimensions vs alternative narrower hexastyle; no cult
furniture, Severan floor pattern, exact georeference or connected route.
"""
from cp54_pacis import *
from cp56_portico_continuity import mesh_prefix,tiles
import math
RF=.297
HALL_AXIS=118*RF;WALL=3.5*RF;OUTER=121.5*RF
FRONT=64.;MIDY=55.;BACK=FRONT+HALL_AXIS;SECOND=BACK-WALL/2-20.
# Corrected landing extends 0.60m ahead of original platform. This provides
# independent 0.17m support margin at the widest column plinth footprint.
OLD_PLATFORM_FRONT=FRONT-.75;LANDING_FRONT=FRONT-1.35
Y0=MIDY-OUTER/2;Y1=MIDY+OUTER/2; CY0=MIDY-HALL_AXIS/2;CY1=MIDY+HALL_AXIS/2
CH=60*RF;D=6*RF;PITCH60=15*RF
COLY=tuple(MIDY+(i-2.5)*PITCH60 for i in range(6));ROWS=(FRONT,SECOND)
# Six real shafts between two wider angular piers; inner bearing line one
# regular module from last actual shaft. Width and exact pier profile inferred.
PIER_CLEAR=(COLY[0]-PITCH60,COLY[-1]+PITCH60)
FLOOR=PLATFORM;BASE60=.89;CAP60=2.08;SHAFT60=CH-BASE60-CAP60
TOP60=FLOOR+CH;ENT60=3.20;EAVE=TOP60+ENT60;RISE=4.45
CAM60={'shrine-eye':((37.,29.5,1.65),(65.,55.,10.1)),'shrine-translated':((39.,29.5,1.65),(67.,55.,10.1))}
def col60(p,x,y):
 z=FLOOR;a=z+BASE60;b=a+SHAFT60
 p.box('cp60_white_plinth',x-1.18,x+1.18,y-1.18,y+1.18,z,z+.17)
 p.lathe('cp60_white_base',x,y,[(z+.17,1.04,0),(z+.24,1.10,0),(z+.36,1.10,0),(z+.50,.96,0),(z+.58,.94,0),(z+.67,1.02,0),(z+.79,.95,0),(a,D/2,0)],segments=128)
 p.lathe('cp60_shaft_core',x,y,[(a,.73,0),(b,.63,0)],segments=96)
 # Fluted yellow stone hypothesis, 8 inferred drummed courses with true
 # joints and solid core; no later repairs/modern damage copied.
 for k in range(8):
  lo=k/8;hi=(k+1)/8;prof=[]
  for j in range(7):
   t=lo+(hi-lo)*j/6;zz=a+SHAFT60*t+(.001 if k and j==0 else -.001 if k<7 and j==6 else 0)
   r=D/2-.10*t+.027*math.sin(math.pi*t);d=.048*min(1,t*35,(1-t)*35)
   prof.append((zz,r,d))
  p.lathe('cp60_giallo_shafts',x,y,prof,24,192)
 p.lathe('cp60_white_capital_core',x,y,[(b,.790,0),(b+.13,.85,0),(b+.34,.89,0),(b+.62,.85,0),(b+1.13,1.00,0),(b+1.57,1.12,0),(b+1.87,1.25,0)],segments=128)
 pp=Pacis()
 for ring in range(2):
  for k in range(8):pp.capital_leaf(x,y,b+.16+ring*.54,math.tau*(k+ring*.5)/8,.89+ring*.035,1.07+ring*.12,.94,.36)
 leaf=pp.mesh['white_capital_leaf'];p.mesh['cp60_white_capital_leaf'].indexed(leaf.v,leaf.f)
 p.box('cp60_white_abacus',x-1.27,x+1.27,y-1.27,y+1.27,b+1.87,TOP60)
def pier60(p,x,lo,hi):
 # Source corner piers and wall alignment; wide bearing face is inferred,
 # not a fictitious additional free-standing shaft.
 p.box('cp60_pier_core',x-1.02,x+1.02,lo,hi,FLOOR,TOP60)
 p.box('cp60_white_pier_base',x-1.14,x+1.14,lo-.05,hi+.05,FLOOR,FLOOR+.18)
 p.box('cp60_white_pier_cap',x-1.18,x+1.18,lo-.05,hi+.05,TOP60-.56,TOP60)
 # Straight shallow fluted pier-face profile as a representative of observed
 # fluted pilaster fragments; no exact unknown relief motif.
 n=8;w=(hi-lo-.18)/n
 for i in range(n):
  y=lo+.09+i*w
  p.box('cp60_white_pier_arrises',x-1.08,x-1.02,y+.06*w,y+.20*w,FLOOR+BASE60,TOP60-CAP60)
def add_roof60(p):
 # Source pitched roof with inferred tilt/thickness. Whole building
 # roof is closed, not a flat view billboard. Solid dark timber underside.
 xa=FRONT-1.26;xb=BACK+WALL/2+.42
 for ya,yb,za,zb in [(Y0-.55,MIDY,EAVE,EAVE+RISE),(MIDY,Y1+.55,EAVE+RISE,EAVE)]:
  p.mesh['cp60_roof_shell'].indexed([(xa,ya,za),(xb,ya,za),(xb,yb,zb),(xa,yb,zb),(xa,ya,za+.23),(xb,ya,za+.23),(xb,yb,zb+.23),(xa,yb,zb+.23)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 # Closed undecorated structural tympanum and back, no asserted iconography.
 for x0,x1 in [(FRONT-1.18,FRONT-.84),(BACK-WALL/2,BACK+WALL/2)]:
  v=[(x,y,z) for x in (x0,x1) for y,z in [(Y0,EAVE),(Y1,EAVE),(MIDY,EAVE+RISE)]]
  p.mesh['cp60_white_plain_gable'].indexed(v,[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)])
 # Solid ceiling at spring level, timber framing only visually inferred;
 # no false exposed structural truss dimensions.
 p.box('cp60_wood_ceiling',FRONT-.72,BACK+WALL/2,Y0,Y1,EAVE-.24,EAVE)
 for x in (FRONT+.9,SECOND,SECOND+4.8,SECOND+9.6,SECOND+14.4,BACK-1.2):
  p.box('cp60_wood_tie',x-.17,x+.17,Y0+.13,Y1-.13,EAVE-.58,EAVE-.24)
def extend_shrine(p):
 before={n:(len(b.v),len(b.f),mesh_prefix(b,len(b.v),len(b.f))) for n,b in p.mesh.items()}
 assert abs((Y1-Y0)-OUTER)<1e-9 and abs(BACK-WALL/2-SECOND-20.)<1e-9
 assert len(COLY)==6 and all(abs(b-a-PITCH60)<1e-9 for a,b in zip(COLY,COLY[1:]))
 # New bounded pad adjoining exact older y=35 edge. Former scene unaffected.
 p.box('cp60_ground_extension',25.,104.,35.,80.,-.36,0.)
 assert FRONT-1.18-LANDING_FRONT>=.16 and FRONT-1.14-LANDING_FRONT>=.20
 # Preserve original hall slab grid exactly; add adjoining terminal landing
 # panel/bed rather than shifting all original tile coordinates.
 p.box('cp60_platform_bed',OLD_PLATFORM_FRONT,BACK+WALL/2,Y0,Y1,-.02,FLOOR-.055)
 tiles(p,'cp60_white_floor',OLD_PLATFORM_FRONT,BACK+WALL/2,Y0,Y1,FLOOR-.055,FLOOR,dx=1.18,dy=1.18)
 p.box('cp60_landing_bed',LANDING_FRONT,OLD_PLATFORM_FRONT,Y0,Y1,-.02,FLOOR-.055)
 tiles(p,'cp60_white_floor',LANDING_FRONT,OLD_PLATFORM_FRONT,Y0,Y1,FLOOR-.055,FLOOR,dx=1.18,dy=1.18)
 # Same five-step rise as source surrounding portico; hall not separate
 # raised temple podium. Exact stair layout a regional inference.
 for i in range(5):
  x0=LANDING_FRONT-(5-i)*RUN;x1=x0+RUN;z=(i+1)*RISER
  p.box('cp60_stair_bed',x0,x1,Y0,Y1,-.02,z-.04)
  for j in range(math.ceil((Y1-Y0)/1.18)):
   y0=Y0+j*1.18;y1=min(Y1,y0+1.18)
   if y1-y0>.006:p.box('cp60_white_treads',x0,x1,y0+.002,y1-.002,z-.04,z)
 for x in ROWS:
  for y in COLY:col60(p,x,y)
  pier60(p,x,Y0,PIER_CLEAR[0]);pier60(p,x,PIER_CLEAR[1],Y1)
  # Physically separate supported architrave bands with full rows.
  for y0,y1 in zip((Y0,*COLY),( *COLY,Y1)):
   for d0,d1,h0,h1,n in [(-1.14,1.14,0,.44,'architrave'),(-1.20,1.20,.44,.89,'architrave'),(-1.27,1.27,.89,1.30,'architrave'),(-1.16,1.16,1.30,2.38,'frieze'),(-1.33,1.33,2.38,2.57,'cornice'),(-1.43,1.43,2.57,2.82,'cornice'),(-1.51,1.51,2.82,ENT60,'cornice')]:
    p.box('cp60_white_'+n,x+d0,x+d1,y0,y1,TOP60+h0,TOP60+h1)
 # Cella inner side walls, no upper windows invented; entirely open front.
 # No unsupported exact floor/cladding design. Side walls begin behind row2.
 for y0,y1 in [(Y0,Y0+WALL),(Y1-WALL,Y1)]:
  p.box('cp60_hall_wall',SECOND+1.02,BACK-WALL/2,y0,y1,FLOOR,EAVE)
 p.box('cp60_hall_wall',BACK-WALL/2,BACK+WALL/2,Y0,Y1,FLOOR,EAVE)
 # Source broad marble veneer noted within hall; period placement and pattern
 # unknown. Modest geometrically articulated neutral slab assembly, no
 # invented iconography, later opus-sectile pavement or altar.
 for y0,y1 in [(Y0+WALL,Y0+WALL+.045),(Y1-WALL-.045,Y1-WALL)]:
  for i in range(math.ceil((BACK-WALL/2-(SECOND+1.02))/2.0)):
   xa=SECOND+1.02+i*2;xb=min(BACK-WALL/2,xa+2)
   if xb-xa<=.012:continue
   for z0 in (FLOOR+.24,FLOOR+2.70,FLOOR+5.16,FLOOR+7.62,FLOOR+10.08,FLOOR+12.54,FLOOR+15.0):
    p.box('cp60_white_wall_veneer',xa+.006,xb-.006,y0,y1,z0,z0+2.448)
 for i in range(math.ceil((Y1-Y0-2*WALL)/2.)):
  ya=Y0+WALL+i*2;yb=min(Y1-WALL,ya+2)
  if yb-ya>.012:
   for z0 in (FLOOR+.24,FLOOR+2.70,FLOOR+5.16,FLOOR+7.62,FLOOR+10.08,FLOOR+12.54,FLOOR+15.0):
    p.box('cp60_white_wall_veneer',BACK-WALL/2-.045,BACK-WALL/2,ya+.006,yb-.006,z0,z0+2.448)
 add_roof60(p)
 # Pronaos side edges open; no implausible 14m marble architrave.
 # Inferred timber eave connectors seat on the two transverse orders.
 for y0,y1 in [(Y0,Y0+WALL),(Y1-WALL,Y1)]:
  p.box('cp60_wood_side_beam',FRONT+1.51,SECOND-1.51,y0,y1,EAVE-.58,EAVE-.24)
 old={n:len(p.mesh[n].v)==nv and len(p.mesh[n].f)==nf and mesh_prefix(p.mesh[n],nv,nf)==h for n,(nv,nf,h) in before.items()};assert all(old.values())
 p.audit.update({'cp60_axial_hypothesis':True,'prior_meshes_exact_cp60':old,'source_rf_m':RF,'source_wall_axis_m':HALL_AXIS,'source_wall_thickness_m':WALL,'source_outer_width_m':OUTER,'source_col_height_m':CH,'source_lower_diameter_m':D,'source_col_pitch_m':PITCH60,'six_free_column_axes_m':COLY,'two_row_x_m':ROWS,'source_cella_depth_m':20.,'corrected_landing_front_m':LANDING_FRONT,'old_platform_front_m':OLD_PLATFORM_FRONT,'front_column_support_margin_m':FRONT-1.18-LANDING_FRONT,'front_pier_base_support_margin_m':FRONT-1.14-LANDING_FRONT,'inferred_pier_inner_limits_m':PIER_CLEAR,'source_scope_cp60':'bounded 2022 Tucci axial shrine interpretation, inferred angle piers/roof details, alternative hexastyle, no furnishings or historical walk claim','mesh_stats':{n:b.stats() for n,b in p.mesh.items()}})
 return p
if __name__=='__main__':
 from cp55_mature import replant
 from cp56_portico_continuity import extend
 from cp59_transverse_front import extend_front
 print(json.dumps(extend_shrine(extend_front(extend(replant(Pacis().build())))).audit,indent=2))
