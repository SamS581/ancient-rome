"""Optional CP23: source-informed north minor-axis viewing box hypothesis.
Only the dimensions, differentiated function and possible roof derive from
archaeological study; precise ancient position, elevation and architecture
are disputed or inferred. Geometry is independent of the prior cavea.
"""
import math
from collections import defaultdict
import cp17_cavea as c
import geometry as g
WIDTH=10.5;DEPTH=4.10
X0=-WIDTH/2;X1=WIDTH/2
# Fit the exact rectangular footprint inside the actual ellipse edge at
# its maximum absolute x, with a small construction separation. This
# prevents the rear stair from physically crossing the existing first
# marble seat, without changing either old seating or source dimensions.
EDGE_Y=(c.B+c.PODIUM_WIDTH)*math.sqrt(1-(X1/(c.A+c.PODIUM_WIDTH))**2)
Y1=EDGE_Y-.035;Y0=Y1-DEPTH
# Existing top terrace level is a local modeling datum, not surveyed
# ancient stair start. A bounded fourteen-step vertical transition.
LOW=c.ARENA_Z+c.PODIUM_HEIGHT+c.PODIUM_RISE
N=14;RISE=.165;TREAD=.27;STAIR_W=.82
Z=LOW+N*RISE
SX0=X1-.30-STAIR_W;SX1=SX0+STAIR_W
Y_STAIR_END=Y1-N*TREAD
Y_FRONT=Y0+.08;CANOPY_BASE=Z+2.70
POSTS=[(x,y) for x in (X0+.4,SX0-.25) for y in (Y0+.38,Y1-.38)]
COL_R=.13
PARAPET=.53

def build():
 m=defaultdict(g.Batch)
 def box(mat,x0,x1,y0,y1,z0,z1):
  assert x0<x1 and y0<y1 and z0<z1
  p=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
  m[mat].indexed(p,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 # An inferred raised masonry platform resting on the existing terrace.
 # Four closed physical parts enclose existing old steps; avoid destroying
 # their geometry and exact tested original layout. No connected route.
 for x0,x1,y0,y1 in [(X0,SX0,Y0,Y1),(SX1,X1,Y0,Y1),(SX0,SX1,Y0,Y_STAIR_END)]:
  box('loggia_core',x0,x1,y0,y1,c.ARENA_Z+.30,Z-.12)
  # Individually jointed slab surface over genuine closed support.
  nx=max(1,round((x1-x0)/1.12));ny=max(1,round((y1-y0)/.82))
  box('loggia_bedding',x0,x1,y0,y1,Z-.13,Z-.008)
  for i in range(nx):
   for j in range(ny):
    xa=x0+(x1-x0)*i/nx;xb=x0+(x1-x0)*(i+1)/nx;ya=y0+(y1-y0)*j/ny;yb=y0+(y1-y0)*(j+1)/ny
    box('loggia_marble_'+str((i+j)%3),xa+.002,xb-.002,ya+.002,yb-.002,Z-.115,Z)
 # Source-proposed fourteen ascent treads. Depth and rise inferred.
 for j in range(N):
  ya=Y1-(j+1)*TREAD;yb=Y1-j*TREAD;zt=LOW+(j+1)*RISE
  box('loggia_core',SX0,SX1,ya,yb,c.ARENA_Z+.30,zt-.07)
  box('loggia_marble_'+str(j%3),SX0,SX1,ya,yb,zt-.07,zt)
 # Plain rectilinear marble-clad outer face, no copied historic relief.
 for j in range(4):
  zl=LOW-1.7+j*(Z-LOW+1.7)/4;zh=LOW-1.7+(j+1)*(Z-LOW+1.7)/4
  for i in range(11):
   a=X0+WIDTH*i/11;b=X0+WIDTH*(i+1)/11
   box('loggia_marble_'+str((i+j)%3),a+.003,b-.003,Y0-.036,Y0+.012,zl+.002,zh-.002)
 box('loggia_trim',X0-.035,X1+.035,Y0-.065,Y0+.065,Z-.16,Z-.045)
 # Low frontal guard, plane panel system inferred (no sculpture/signs).
 box('loggia_trim',X0,X1,Y_FRONT,Y_FRONT+.18,Z,Z+.16)
 # Panels are surface articulation. A continuous physical stone backing
 # supports them and closes all joints, rather than leaving guard holes.
 box('loggia_marble_1',X0,X1,Y_FRONT+.06,Y_FRONT+.18,Z+.16,Z+PARAPET-.09)
 for i in range(10):
  xa=X0+WIDTH*i/10;xb=X0+WIDTH*(i+1)/10
  box('loggia_marble_'+str(i%3),xa+.009,xb-.009,Y_FRONT+.01,Y_FRONT+.16,Z+.16,Z+PARAPET-.09)
 box('loggia_trim',X0-.045,X1+.045,Y_FRONT-.04,Y_FRONT+.21,Z+PARAPET-.09,Z+PARAPET)
 # A physically modeled, removable inferred linen canopy over the
 # otherwise source-constrained platform. No exact depiction from later
 # relief or assertion of ancient color, shape or joinery.
 def pillar(x,y):
  rs=[(Z,.21),(Z+.13,.21),(Z+.20,.16),(Z+2.47,.12),(Z+2.57,.18),(CANOPY_BASE,.18)]
  n=24;p=[(x+r*math.cos(i*g.TAU/n),y+r*math.sin(i*g.TAU/n),z) for z,r in rs for i in range(n)]
  f=[tuple(reversed(range(n))),tuple(range((len(rs)-1)*n,len(rs)*n))]
  for j in range(len(rs)-1):
   for i in range(n):
    k=(i+1)%n;f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
  m['loggia_column'].indexed(p,f)
 for x,y in POSTS:pillar(x,y)
 # Rectangular frame under fabric with slight inward surface sag;
 # fabric edge sits directly on every beam. Material original.
 lo,hi=X0+.28,X1-.28;ya,yb=Y0+.24,Y1-.24;z=CANOPY_BASE+.115
 for y in (ya,yb):
  box('loggia_wood',lo,hi,y-.07,y+.07,CANOPY_BASE-.025,z)
 for x in (lo,hi):
  box('loggia_wood',x-.07,x+.07,ya,yb,CANOPY_BASE-.025,z)
 # Middle supporting crossbars and natural shallow cloth curvature.
 for i in range(1,5):
  x=lo+(hi-lo)*i/5
  box('loggia_wood',x-.055,x+.055,ya,yb,CANOPY_BASE-.026,z)
 nx=40;ny=16
 p=[]
 for i in range(nx+1):
  u=i/nx
  for j in range(ny+1):
   v=j/ny;zz=z+.012-.048*math.sin(math.pi*(u*5%1))*math.sin(math.pi*v)
   p.append((lo+(hi-lo)*u,ya+(yb-ya)*v,zz))
 f=[]
 for i in range(nx):
  for j in range(ny):
   a=i*(ny+1)+j;b=a+ny+1;f.append((a,b,b+1,a+1))
 n=len(p);p+= [(x,y,zz-.009) for x,y,zz in p]
 ff=f+[tuple(i+n for i in reversed(q)) for q in f]
 edge=[i*(ny+1) for i in range(nx+1)]+[nx*(ny+1)+j for j in range(1,ny+1)]+[i*(ny+1)+ny for i in range(nx-1,-1,-1)]+[j for j in range(ny-1,0,-1)]
 for a,b in zip(edge,edge[1:]+edge[:1]):ff.append((b,a,a+n,b+n))
 m['loggia_linen'].indexed(p,ff)
 stats={k:v.stats() for k,v in m.items()}
 assert DEPTH-N*TREAD>.30 and abs(WIDTH*DEPTH-43.05)<1e-8
 assert abs(WIDTH*DEPTH-N*TREAD*STAIR_W-39.9504)<.001
 assert len(POSTS)==4 and Y1<=c.B+c.PODIUM_WIDTH+1e-8
 assert all(math.isfinite(v) for b in m.values() for p in b.v for v in p)
 return m,{'minor_axis_north_hypothesis':True,'precise_imperial_position_contested':True,'platform_width_m':WIDTH,'platform_depth_m':DEPTH,'rear_edge_y_m':Y1,'modeled_ellipse_boundary_y_at_box_width_m':EDGE_Y,'construction_gap_m':.035,'gross_platform_m2':WIDTH*DEPTH,'usable_platform_m2_approx':WIDTH*DEPTH-N*TREAD*STAIR_W,'source_14_step_proposal':N,'inferred_stair_rise_m':RISE,'inferred_stair_tread_m':TREAD,'inferred_platform_z_m':Z,'inferred_canopy':'bounded cloth over four posts; archaeological roof possible not proven','no_connected_route_claim':True,'mesh_stats':stats}

def material(name,finishimgs,oldmarble):
 import bpy
 import cp21_finish as f
 if name not in ('loggia_wood','loggia_linen'):
  i=int(name[-1]) if name[-1].isdigit() else 2
  return f.make_material('cavea_marble_wall_'+str(i),finishimgs,oldmarble)
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs['Surface'])
 co=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';l.new(co.outputs['Object'],v.inputs[0])
 v.inputs[1].default_value=(20.,1.8,32.) if name=='loggia_wood' else (140.,140.,140.)
 no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3.;no.inputs['Detail'].default_value=2.;l.new(v.outputs[0],no.inputs['Vector'])
 r=n.new('ShaderNodeValToRGB')
 if name=='loggia_linen':
  r.color_ramp.elements[0].color=(.49,.42,.30,1);r.color_ramp.elements[1].color=(.80,.72,.54,1)
  p.inputs['Roughness'].default_value=.93
 else:
  r.color_ramp.elements[0].color=(.11,.045,.014,1);r.color_ramp.elements[1].color=(.37,.19,.07,1)
  p.inputs['Roughness'].default_value=.78
 l.new(no.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.0006 if name=='loggia_linen' else .001;l.new(no.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
 return m

if __name__=='__main__':
 import json
 print(json.dumps(build()[1],indent=2))
